"""Follow the 60/40 and 55/45 additions through 2035 with no further growth after 2031."""
from zambia_monte_carlo import *
def run(y):
    c,p,m,h=load()
    c.update(solar_heavy_share=.60,balanced_solar_share=.55)
    z=one_year((c,p,m,h,y,draws(c)[y-2027],48))
    entries=[]
    for j,v in enumerate([.60,.55],2):
        e=z['ens'][j,-1]
        g=z['need'][j,-1]
        entries.append(dict(year=y,solar=v,dispatchable=1-v,probability=(e>TOL/1e6).mean(),
            material_probability=np.mean(e>c['material_fraction']*z['total'][-1]),
            mean_ens_TWh=e.mean(),firm_MW_95=max(0.,np.sort(g)[math.ceil(c['firm_coverage']*c['paths'])-1])))
    return entries
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs',type=int,default=1)
    parser.add_argument('--out',type=Path,default=HERE/'run_checks'/'late_years.csv')
    a=parser.parse_args()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(a.jobs) as ex: rows=list(ex.map(run,range(2031,2036)))
    df=pd.DataFrame([r for pair in rows for r in pair])
    df.to_csv(a.out,index=False)
    print(df.to_string(index=False))
