"""Common assumptions, v2 integration and the annual hydro dispatch envelope."""
import calendar
import json
from pathlib import Path
import numpy as np
from v2 import zambia_dispatch_fixed as v2

HERE = Path(__file__).resolve().parent
FLEET = ('fixed','paced','solar90','mix70')
DEMAND = ('hold','slower','later','target')
TRI = ('intensity_mwh_t','nonmine_growth','kariba_after_2027_bcm','itt_inflow_bcm',
       'kgu_local_bcm','ror_cf','hydro_availability','imports_mw','solar_cf')

def load(fp=HERE/'settings.json'):
    cfg=json.loads(Path(fp).read_text(encoding='utf-8'))
    base,monthly,hourly=v2.load_inputs(HERE/'v2'/'zambia_dispatch_inputs_v2.xlsx')
    base=base['Base_2027']
    if (cfg['first_year'],cfg['last_year'])!=(2027,2035):
        raise ValueError('This model uses 2027 to 2035 and the 2026 base.')
    for k in TRI:
        z=cfg[k]
        if len(z)!=3 or not np.isfinite(z).all() or not 0<=z[0]<=z[1]<=z[2]:
            raise ValueError(k+' requires a lower bound, mode and upper bound.')
    if cfg['intensity_mwh_t'][0]<=0 or cfg['copper_2026_t']<=0 or cfg['firm_coverage']<=0:
        raise ValueError('The copper baseline, intensity range and reliability goal must be positive.')
    for k in ('solar_cf','hydro_availability','ror_cf'):
        if cfg[k][-1]>1: raise ValueError(k+' cannot exceed one')
    for k in ('thermal_delay_prob',):
        if (len(cfg[k])!=len(cfg['thermal_delay_months']) or min(cfg[k])<0 or
            not np.isclose(sum(cfg[k]),1)): raise ValueError('Invalid probabilities')
    for k in ('hydro_persistence','kariba_kafue_latent_corr','imports_kafue_latent_corr',
              'solar_heavy_share','balanced_solar_share','new_dispatchable_available',
              'firm_coverage','material_fraction'):
        if not 0<=cfg[k]<=1: raise ValueError(k+' out of range')
    if not 0<=cfg['transmission_loss']<1 or cfg['build_target_year']<=2027 or min(cfg['target_year'],cfg['slower_year'],cfg['later_year'])<=2026:
        raise ValueError('Invalid losses or target year')
    if not (cfg['copper_2025_t']<=cfg['copper_2026_t']<=min(cfg['target_t'],cfg['slower_t'],cfg['later_t'])):
        raise ValueError('Use non-decreasing copper scenarios.')
    if min(cfg['thermal_delay_months'])<0 or any(int(d)!=d for d in cfg['thermal_delay_months']):
        raise ValueError('Thermal delays must be whole months, non-negative.')
    if base['batt_mw'] or base['extra_flat_mw'] or base['transit_floor']!=1 or base['load_factor']>=1:
        raise ValueError('Use the supplied v2 Base_2027, without storage or an extra load.')
    if base['itt_close_bcm']>base['itt_open_bcm'] or cfg['nameplate_target_mw']<nameplate(base):
        raise ValueError('Check the reservoir floor or the target MW.')
    if min(cfg['paced_solar_mw_per_year'],cfg['paced_dispatchable_mw_per_year'],cfg['nonmine_weather_sd'],
           cfg['solar_weekly_sd'],cfg['mining_distribution_2025_mwh'],cfg['mining_transmission_2025_mwh'])<0:
        raise ValueError('Negative capacity, volatility or historical load.')
    return cfg,base,monthly,hourly

def hours(y):return (365+calendar.isleap(y))*24
def nameplate(p):
    return sum(p[k+'_mw'] for k in v2.BIG+v2.COAL+['ror','solar','hfo','diesel'])

def tonnes(c,y,case):
    a=c['copper_2026_t']
    if case=='hold':return float(a)
    if case not in DEMAND:raise KeyError(case)
    t=c[case+'_year']
    return a*(c[case+'_t']/a)**min(1,(y-2026)/(t-2026))

def mine_mwh(c,t,intensity):
    return (c['mining_transmission_2025_mwh']+c['mining_distribution_2025_mwh']
            +(t-c['copper_2025_t'])*intensity)

def mine_mw(c,y,case,i):
    return mine_mwh(c,tonnes(c,y,case),i)/(1-c['transmission_loss'])/hours(y)

def additions(c,p,y,fleet):
    """Nameplate added over completed v2 fleet. In service from January of each year."""
    if fleet=='fixed':return 0.,0.
    if fleet=='paced':return ((y-2027)*c['paced_solar_mw_per_year'],(y-2027)*c['paced_dispatchable_mw_per_year'])
    if fleet not in FLEET:raise KeyError(fleet)
    mw=(c['nameplate_target_mw']-nameplate(p))*min(1,(y-2027)/(c['build_target_year']-2027))
    f=c['solar_heavy_share'] if fleet=='solar90' else c['balanced_solar_share']
    return mw*f,mw*(1-f)

def hydro_inputs(p,kariba,itt,local,av,draw):
    """Capacities MW, annual station budgets MWh, cumulative hydro power limit MW."""
    rel=itt+draw
    vol=np.stack(np.broadcast_arrays(kariba,rel,rel+local,rel+local),axis=-1)
    energy=vol*np.array([p[k+'_kwh_m3'] for k in v2.BIG])*1e6
    cap=np.asarray(av)[...,None]*np.array([p[k+'_mw'] for k in v2.BIG])
    limit=cap.sum(axis=-1)-p['reserve_mw']
    if np.min(limit)<0 or np.min(energy)<0:raise ValueError('Infeasible hydro limit')
    return cap,energy,limit

def envelope(residual,cap,budget,limit):
    """Maximum possible hydro over the k highest hours less their cumulative residual.

    Input residual excludes the constant mining block. A negative margin means a
    deficit. This is exact for the relaxed, independent annual station budgets.
    """
    ordered=np.sort(residual,axis=1)[:,::-1]
    k=np.arange(1,ordered.shape[1]+1,dtype=float)
    room=np.zeros_like(ordered)
    for j in range(cap.shape[1]):
        room+=np.minimum(cap[:,j,None]*k,budget[:,j,None])
    np.minimum(room,limit[:,None]*k,out=room)
    room-=np.cumsum(ordered,axis=1)
    return room,k

def measure(room,k,load):
    """Minimum ENS MWh, and signed extra perfectly flat MW needed to serve all load."""
    x=np.asarray(load).reshape(-1,1)
    e=np.maximum(0,(x*k-room).max(axis=1))
    need=x[:,0]-(room/k).min(axis=1)
    return e,need

def mode_case(c,p,mo,hr,y,fleet,case):
    """Construct the same deterministic inputs for a full v2 solve and fast check."""
    q=p.copy()
    solar,extra=additions(c,p,y,fleet)
    q.update(year=y,solar_mw=p['solar_mw']+solar,import_mw=c['imports_mw'][1]+extra*c['new_dispatchable_available'],
             hydro_avail=c['hydro_availability'][1],solar_cf=c['solar_cf'][1],ror_cf=c['ror_cf'][1],
             itt_inflow_bcm=c['itt_inflow_bcm'][1],kgu_local_bcm=c['kgu_local_bcm'][1])
    if y>2027:
        q.update(itt_open_bcm=p['itt_close_bcm'],kariba_bcm=c['kariba_after_2027_bcm'][1],
                 coal3_start=1,coal4_start=1)
    f=v2.build_profiles(q,mo,hr,y)
    v2flat=p['peak_mw']*p['load_factor']*p['mining_share']
    mine=mine_mw(c,y,case,c['intensity_mwh_t'][1])
    f['demand']=(f['demand']-v2flat)*(1+c['nonmine_growth'][1])**(y-2027)+mine
    return q,f

def full_screen(q,f):
    """The check keeps the minimum thermal startup schedule used in v2."""
    supply=f['solar']+f['ror']+q['import_mw']+q['hfo_mw']*q['hfo_avail']+q['diesel_mw']*q['diesel_avail']
    for k in v2.COAL:
        th=v2.coal_limit(q,k,f['m'])
        starts=np.flatnonzero(np.diff(th)>0)+1
        for b in starts:
            th[b:]*=np.minimum(1,q['coal_min']+q['coal_ramp']*np.arange(len(th)-b))
        supply+=th
    cap,en,lim=hydro_inputs(q,q['kariba_bcm'],q['itt_inflow_bcm'],q['kgu_local_bcm'],q['hydro_avail'],
                             q['itt_open_bcm']-q['itt_close_bcm'])
    room,k=envelope((f['demand']+q['firm_export_mw']-supply)[None,:],cap[None,:],en[None,:],np.atleast_1d(lim))
    return measure(room,k,np.array([0.]))[0][0]/1000
