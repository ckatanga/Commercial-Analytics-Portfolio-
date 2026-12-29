"""Grid search of the 2031 supply composition, holding total nameplate MW fixed."""
from zambia_monte_carlo import *
import argparse

def solve_pair(pair):
    c,p,m,h=load()
    args=draws(c)[4]
    c.update(solar_heavy_share=pair[0],balanced_solar_share=pair[1])
    r=one_year((c,p,m,h,2031,args,48))
    out=[]
    for j,fraction in enumerate(pair,2):
        solar,therm=additions(c,p,2031,FLEET[j])
        ens=r['ens'][j,-1]
        need=r['need'][j,-1]
        paths=len(need)
        out.append(dict(solar_share=fraction,dispatchable_share=1-fraction,new_solar_mw=solar,
                     new_dispatch_mw=therm,deliverable_dispatch_mw=therm*c['new_dispatchable_available'],
                     paths=paths,events=np.sum(ens>TOL/1e6),probability=np.mean(ens>TOL/1e6),
                     material_probability=np.mean(ens>c['material_fraction']*r['total'][-1]),
                     mean_ens_TWh=np.mean(ens),p95_ens_TWh=np.quantile(ens,.95),
                     firm_MW_95=max(0.,np.sort(need)[math.ceil(paths*c['firm_coverage'])-1])))
    return out

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs',type=int,default=1)
    parser.add_argument('--out',type=Path,default=HERE/'run_checks'/'mix_sweep.csv')
    a=parser.parse_args()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    pairs=[(.90,.70),(.85,.80),(.75,.65),(.60,.55),(.50,.45)]
    with ProcessPoolExecutor(a.jobs) as ex: tables=list(ex.map(solve_pair,pairs))
    df=pd.DataFrame([row for tab in tables for row in tab]).sort_values('solar_share',ascending=False)
    df.to_csv(a.out,index=False)
    print(df.to_string(index=False))
