"""Check six paired stochastic draws against v2's chronological water constraints.
Combined PV and available thermal output enter as a curtailable hourly resource.
This keeps the Monte Carlo fleet envelope and isolates water timing.
"""
from zambia_monte_carlo import *
import argparse
RUNS=[(2027,'paced',1),(2031,'paced',2),(2031,'solar90',3),(2031,'mix70',4),
      (2031,'mix70',5),(2035,'paced',6)]
def solve_path(arg):
    y,fleet,idx=arg
    i=idx-1
    c,p,m,h=load()
    a=draws(c)[y-2027]
    H=hours(y)
    week=np.arange(H)//168
    av=weekly_year(c,p,y,H)
    proxy,firm=additions(c,p,y,fleet)
    q=dict(p,year=y,hydro_avail=a['hydro_avail'][i],itt_inflow_bcm=a['itt'][i],
           kgu_local_bcm=a['local'][i],import_mw=a['imports'][i]+firm*c['new_dispatchable_available'])
    if y>2027:
        q['kariba_bcm']=a['kariba'][i]
        q['itt_open_bcm']=p['itt_close_bcm']
    f=v2.build_profiles(q,m,h,y)
    f['demand']=(f['demand']-p['peak_mw']*p['load_factor']*p['mining_share'])*(1+a['growth'][i])**(y-2027)*a['weather'][i]+mine_mw(c,y,'target',a['intensity'][i])
    f['ror']*=a['ror'][i]/p['ror_cf']
    f['solar']=np.minimum(.95,f['solar']/p['solar_mw']/p['solar_cf']*av['sun'][i][week]*a['solar_cf'][i])*(p['solar_mw']+proxy)
    for k in v2.COAL:
        part=av[k][i][week].copy()
        if k in v2.COAL[2:]:
            m0=p[k+'_start']-1+a['delay'][i]-12*(y-2027)
            if m0>=0:
                t0=np.searchsorted(f['m'],m0)
                part[:t0]=0
                part[t0:]*=np.minimum(1.,p['coal_min']+p['coal_ramp']*np.arange(H-t0))
        q[k+'_mw']=0.
        f['solar']+=part
    fast=full_screen(q,f)
    o,_,cost=v2.solve_dispatch(q,f)
    check=v2.check(o,q,f,cost)
    ens=o.shed.sum()/1000
    if fast>ens+.001:raise ArithmeticError((arg,fast,ens))
    print(arg,fast,ens,flush=True)
    return dict(year=y,supply=fleet,path=idx,copper='target',screen_GWh=fast,hourly_LP_GWh=ens,
                difference_GWh=ens-fast,max_balance_error_MW=check['balance_mw'],hours=H)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs',type=int,default=1)
    parser.add_argument('--out',type=Path,default=HERE/'run_checks'/'path_check.csv')
    a=parser.parse_args()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(a.jobs) as ex: rows=list(ex.map(solve_path,RUNS))
    pd.DataFrame(rows).to_csv(a.out,index=False)
