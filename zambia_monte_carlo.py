"""Paired Zambia adequacy simulations. From this folder run
python zambia_monte_carlo.py --jobs 3
Outputs are CSV and settings. Use --save-draws for compressed, replayable arrays.
"""
import argparse, math, time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
import pandas as pd
from scipy.special import ndtr
from framework import *

TOL=0.001  # MWh per year. Excludes numerical round-off.
YEAR=tuple(range(2027,2036))
def triangular(u,values):
    a,b,d=values
    if a==d:return np.full_like(u,float(a))
    return np.where(u < (b-a)/(d-a), a+np.sqrt(u*(d-a)*(b-a)), d-np.sqrt((1-u)*(d-a)*(d-b)))

def draws(c):
    """Draw fixed path characteristics and correlated normal scores for each calendar year."""
    n=c['paths']
    rng=np.random.default_rng(np.random.SeedSequence([c['seed'],0]))
    def mix(u,v,r):return r*u+math.sqrt(1-r*r)*v
    def ar(r):
        a=rng.normal(size=(len(YEAR),n))
        for i in range(1,len(a)):a[i]=mix(a[i-1],a[i],r)
        return a
    z=ar(c['hydro_persistence'])
    kar=mix(z,ar(c['hydro_persistence']),c['kariba_kafue_latent_corr'])
    im=mix(z,ar(0),c['imports_kafue_latent_corr'])
    s=z.shape
    tr=lambda u,key:triangular(u,c[key])
    a={'itt':tr(ndtr(z),'itt_inflow_bcm'),'local':tr(ndtr(z),'kgu_local_bcm'),
       'kariba':tr(ndtr(kar),'kariba_after_2027_bcm'),'imports':tr(ndtr(im),'imports_mw'),
       'ror':tr(ndtr(z),'ror_cf'),'hydro_avail':tr(rng.random(s),'hydro_availability'),
       'solar_cf':tr(rng.random(s),'solar_cf'),'weather':np.maximum(.1,1+rng.normal(0,c['nonmine_weather_sd'],s))}
    for k,w in [('intensity','intensity_mwh_t'),('growth','nonmine_growth')]:
        a[k]=np.tile(tr(rng.random(n),w),(len(YEAR),1))
    delay=rng.choice(c['thermal_delay_months'],n,p=c['thermal_delay_prob'])
    a['delay']=np.tile(delay,(len(YEAR),1))
    return [{k:v[j].copy() for k,v in a.items()} for j in range(len(YEAR))]

def weekly_year(c,p,y,H):
    n=c['paths']
    rng=np.random.default_rng(np.random.SeedSequence([c['seed'],y]))
    # Each 300 MW block is represented by two equal parts. The 135 MW block has one.
    nw=(H+167)//168
    av={}
    for k,num in zip(v2.COAL,(2,1,2,2)):
        prob=p['coal1_avail'] if k=='coal1' else p['newcoal_avail']
        av[k]=rng.binomial(num,prob,(n,nw))*(p[k+'_mw']/num)
    av['sun']=np.maximum(0,1+rng.normal(0,c['solar_weekly_sd'],(n,nw)))
    return av

def one_year(args):
    c,p,monthly,hourly,y,a,batch=args
    start=time.monotonic()
    n=c['paths'];H=hours(y)
    q=dict(p,year=y)
    f=v2.build_profiles(q,monthly,hourly,y)
    if H!=len(f['demand']):raise ArithmeticError('Calendar mismatch')
    if y==2027:a['kariba'][:]=p['kariba_bcm']
    drawdown=(p['itt_open_bcm']-p['itt_close_bcm']) if y==2027 else 0.
    lag=p['lag_days']*24
    req=(p['itt_min_m3s']*(H-lag)+p['prior_release_m3s']*lag)*3600/1e9
    if np.min(a['itt']+drawdown)<req:raise ValueError('Insufficient water for environmental and transit floors')
    caps,budgets,limit=hydro_inputs(p,a['kariba'],a['itt'],a['local'],a['hydro_avail'],drawdown)
    baseflat=p['peak_mw']*p['load_factor']*p['mining_share']
    other=f['demand']-baseflat
    factor=(1+a['growth'])**(y-2027)*a['weather']
    mine=np.stack([mine_mw(c,y,k,a['intensity']) for k in DEMAND],axis=0)
    total=mine*H/1e6+factor*other.sum()/1e6
    peak=mine+factor*other.max()
    week=np.arange(H)//168
    av=weekly_year(c,p,y,H)
    start_months=12*(y-2027)+f['m']
    sun=f['solar']/p['solar_mw']/p['solar_cf']
    ror=f['ror']/p['ror_cf']
    oil=p['hfo_mw']*p['hfo_avail']+p['diesel_mw']*p['diesel_avail']
    ens=np.empty((len(FLEET),len(DEMAND),n));need=ens.copy()
    a['coal_mean']=np.empty(n);a['solar_actual']=np.empty(n)
    for i in range(0,n,batch):
        s=slice(i,min(n,i+batch))
        coal=av['coal1'][s][:,week]+av['coal2'][s][:,week]
        for k in v2.COAL[2:]:
            tranche=av[k][s][:,week]
            on=p[k+'_start']-1+a['delay'][s,None]
            active=start_months>=on
            tranche*=active
            # Start at minimum, then ramp to available capacity. Include deferred January starts.
            for j in np.unique(on):
                if 12*(y-2027)<=j<12*(y-2026):
                    start_h=np.searchsorted(start_months,j)
                    length=min(H-start_h,math.ceil((1-p['coal_min'])/max(p['coal_ramp'],1e-12)))
                    if length:
                        tranche[on[:,0]==j,start_h:start_h+length]*=np.minimum(1,p['coal_min']+p['coal_ramp']*np.arange(length))
            coal+=tranche
        a['coal_mean'][s]=coal.mean(axis=1)
        pv=np.minimum(.95,av['sun'][s][:,week]*sun*a['solar_cf'][s,None])
        a['solar_actual'][s]=pv.mean(axis=1)
        rest=other*factor[s,None]+p['firm_export_mw']-coal-oil-a['imports'][s,None]-ror*a['ror'][s,None]
        # The residual excludes mines and the optional constant-power addition.
        for b,fleet in enumerate(FLEET):
            if y==2027 and b>0:
                ens[b,:,s]=ens[0,:,s];need[b,:,s]=need[0,:,s]
                continue
            solar,firm=additions(c,p,y,fleet)
            residual=rest-pv*(p['solar_mw']+solar)
            balance,k=envelope(residual,caps[s],budgets[s],limit[s])
            ceiling=(balance/k).min(axis=1)
            for d in range(len(DEMAND)):
                load=mine[d,s]-firm*c['new_dispatchable_available']
                need[b,d,s]=load-ceiling
                ens[b,d,s]=np.maximum(0,(k*load[:,None]-balance).max(axis=1))
    if (np.any(ens<0) or np.any(ens>total[None,:,:]*1e6+TOL) or
        not np.all(np.isfinite(ens)) or not np.all(np.isfinite(need))):
        raise ArithmeticError('Energy bounds failed or unserved exports')
    if np.any((ens>TOL)&(need<=0)) or np.any((ens<TOL)&(need>TOL)):
        raise ArithmeticError('MW and MWh tests disagree')
    print(y,'completed',n,'paths in',round(time.monotonic()-start,1),'s',flush=True)
    return dict(year=y,ens=ens/1e6,need=need,peak=peak,total=total,mining_mw=mine,drivers=a)

def interval(k,n):
    z=1.959963985
    p=k/n
    m=(p+z*z/(2*n))/(1+z*z/n)
    r=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return max(0.,m-r),min(1.,m+r)

def save(c,p,res,dest,save_draws=False):
    rows=[];per=[];selected=[];sens=[];annual=[];drivers=[]
    n=c['paths']
    for j,o in enumerate(res):
        y=o['year'];H=hours(y)
        a=o['drivers']
        if save_draws:
            np.savez_compressed(dest/f'paths_{y}.npz',**{k:v for k,v in o.items() if k!='drivers'},**a,
                                fleets=FLEET,copper=DEMAND)
        for k,v in a.items():
            drivers.append(dict(year=y,driver=k,mean=v.mean(),p05=np.quantile(v,.05),p50=np.median(v),p95=np.quantile(v,.95)))
        for d,case in enumerate(DEMAND):
            cu=tonnes(c,y,case);inc=cu-c['copper_2026_t'];I=c['intensity_mwh_t'][1]
            mine=mine_mwh(c,cu,I)
            mine_avg=mine/H/(1-c['transmission_loss'])
            flat=p['peak_mw']*p['load_factor']*p['mining_share']
            factor=(1+c['nonmine_growth'][1])**(y-2027)
            other=factor*(p['peak_mw']*p['load_factor']-flat)
            annual.append(dict(year=y,copper=case,tonnes=cu,extra_t=inc,extra_meter_TWh=inc*I/1e6,
                         extra_grid_TWh=inc*I/(1-c['transmission_loss'])/1e6,extra_MW=inc*I/H/(1-c['transmission_loss']),
                         mines_meter_TWh=mine/1e6,mines_grid_MW=mine_avg,other_grid_MW=other,
                         domestic_TWh=(mine_avg+other)*H/1e6,peak_MW=mine_avg+factor*(p['peak_mw']-flat),
                         median_TWh=np.median(o['total'][d]),p05_TWh=np.quantile(o['total'][d],.05),
                         p95_TWh=np.quantile(o['total'][d],.95),median_peak_MW=np.median(o['peak'][d])))
        for b,fleet in enumerate(FLEET):
            solar,firm=additions(c,p,y,fleet)
            for d,case in enumerate(DEMAND):
                e=o['ens'][b,d];gap=o['need'][b,d];tot=o['total'][d]
                event=e>TOL/1e6;material=e>tot*c['material_fraction']
                lo,hi=interval(int(event.sum()),n)
                req=max(0,np.sort(gap)[math.ceil(c['firm_coverage']*n)-1])
                if np.sum(gap<=req+1e-6)<math.ceil(c['firm_coverage']*n):raise ArithmeticError('Firm quantile failed')
                rows.append(dict(year=y,supply=fleet,copper=case,paths=n,events=event.sum(),
                         probability=event.mean(),mc_low=lo,mc_high=hi,material_events=material.sum(),material_probability=material.mean(),
                         mean_ens_TWh=e.mean(),median_ens_TWh=np.median(e),p95_ens_TWh=np.quantile(e,.95),
                         mean_unserved_share=np.mean(e/tot),firm_MW_95=req,
                         extra_solar_MW=solar,extra_dispatchable_MW=firm,full_nameplate_MW=nameplate(p)+solar+firm,
                         expected_demand_TWh=tot.mean(),expected_served_TWh=(tot-e).mean(),
                         median_firm_need_MW=max(0,np.median(gap)),reliability_after_firm=(gap<=req+1e-6).mean()))
                if case=='target' and fleet=='paced':
                    for k in ['itt','kariba','imports','intensity','growth','delay','solar_actual','coal_mean','hydro_avail']:
                        v=a[k]
                        if np.ptp(v)>1e-12:
                            l,h=np.quantile(v,[.2,.8])
                            for name,mask in [('low',v<=l),('high',v>=h)]:
                                sens.append(dict(year=y,factor=k,slice=name,boundary=l if name=='low' else h,paths=mask.sum(),
                                    prob=event[mask].mean(),mean_ens_TWh=e[mask].mean()))
        for t in range(min(n,20)):
            selected.append(dict(path=t+1,year=y,**{k:v[t] for k,v in a.items()},paced_target_TWh=o['total'][-1,t],
                             paced_target_ens_TWh=o['ens'][1,-1,t],paced_target_firm_MW=max(0,o['need'][1,-1,t])))
        if (np.min(o['ens'][:,-1]-o['ens'][:,0]) < -1e-7 or np.min(o['ens'][0]-o['ens'][1]) < -1e-7):
            raise ArithmeticError('Paired monotonicity failure')
    for b,fleet in enumerate(FLEET):
        for d,case in enumerate(DEMAND):
            e=np.stack([o['ens'][b,d] for o in res])
            t=np.stack([o['total'][d] for o in res])
            event=e>TOL/1e6
            multiple=(event[:-1]&event[1:]).any(axis=0)
            per.append(dict(supply=fleet,copper=case,any_year=event.any(axis=0).mean(),
                       any_material=(e>c['material_fraction']*t).any(axis=0).mean(),mean_years=event.sum(axis=0).mean(),
                       consecutive=multiple.mean(),all_years=event.all(axis=0).mean(),
                       cumulative_mean_TWh=e.sum(axis=0).mean(),cumulative_p95_TWh=np.quantile(e.sum(axis=0),.95)))
    for data,fn in [(rows,'risk'),(annual,'demand'),(per,'period'),(sens,'sensitivity'),(selected,'sample_paths'),(drivers,'drivers')]:
        pd.DataFrame(data).to_csv(dest/(fn+'.csv'),index=False)
    (dest/'run_settings.json').write_text(json.dumps(c,indent=2)+'\n',encoding='utf8')
    pd.DataFrame([p]).to_csv(dest/'v2_inputs.csv',index=False)

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--settings',type=Path,default=HERE/'settings.json')
    a.add_argument('--out',type=Path,default=HERE/'run')
    a.add_argument('--paths',type=int)
    a.add_argument('--seed',type=int)
    a.add_argument('--jobs',type=int,default=1)
    a.add_argument('--batch',type=int,default=48)
    a.add_argument('--save-draws',action='store_true')
    opt=a.parse_args()
    c,p,m,h=load(opt.settings)
    if opt.paths is not None:c['paths']=opt.paths
    if opt.seed is not None:c['seed']=opt.seed
    if c['paths']<1 or c['seed']<0 or min(opt.jobs,opt.batch)<1:raise ValueError('Check run arguments.')
    dest=opt.out
    if dest.exists() and any(dest.iterdir()):dest=dest/datetime.now().strftime('run_%Y%m%d_%H%M%S_%f')
    dest.mkdir(parents=True,exist_ok=True)
    a=draws(c)
    tasks=[(c,p,m,h,y,a[i],opt.batch) for i,y in enumerate(YEAR)]
    if opt.jobs==1:res=list(map(one_year,tasks))
    else:
        with ProcessPoolExecutor(min(9,opt.jobs)) as ex:res=list(ex.map(one_year,tasks))
    save(c,p,res,dest,opt.save_draws)
    print('Completed',dest)

if __name__=='__main__':main()
