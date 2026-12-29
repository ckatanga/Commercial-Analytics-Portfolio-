"""Optional independent v2 chronological re-solves for central inputs."""
from framework import *
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
import argparse,time
RUNS=[(2027,'paced','target'),(2031,'paced','target'),(2031,'solar90','target'),
      (2031,'mix70','target'),(2035,'paced','target'),(2031,'paced','slower')]

def solve(args):
    y,fleet,case=args
    start=time.monotonic()
    c,p,mo,hr=load()
    q,f=mode_case(c,p,mo,hr,y,fleet,case)
    fast=full_screen(q,f)
    o,_,cost=v2.solve_dispatch(q,f)
    checks=v2.check(o,q,f,cost)
    ens=o.shed.sum()/1000
    if fast>ens+0.001:raise ArithmeticError((args,fast,ens))
    print(y,fleet,case,round(fast,4),round(ens,4),round(time.monotonic()-start),flush=True)
    return dict(year=y,supply=fleet,copper=case,demand_GWh=f['demand'].sum()/1000,
                peak_MW=f['demand'].max(),screen_GWh=fast,hourly_LP_GWh=ens,
                difference_GWh=ens-fast,max_balance_error_MW=checks['balance_mw'],
                hydro_error_million_m3=checks['system_mm3'],hours=len(o))
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--jobs',default=1,type=int)
    a.add_argument('--out',type=Path,default=HERE/'run_checks'/'dispatch_check.csv')
    args=a.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(args.jobs) as ex:
        rows=list(ex.map(solve,RUNS))
    pd.DataFrame(rows).to_csv(args.out,index=False)
