"""Export 2031 volume thresholds and changes in any-deficit frequency.
Supply in each of these additional tests is assumed to be available every hour.
"""
import argparse
import pandas as pd
from framework import *

def assess(data,out):
    c=json.loads((data/'run_settings.json').read_text())
    p=pd.read_csv(data/'v2_inputs.csv').iloc[0].to_dict()
    y=2031
    if not (data/'paths_2031.npz').exists():
        raise FileNotFoundError('Use --data with a completed run made with --save-draws.')
    a=np.load(data/'paths_2031.npz',allow_pickle=False)
    assert tuple(a['fleets'])==FLEET and tuple(a['copper'])==DEMAND
    gaps=a['need'][:,-1]
    rate=a['intensity']
    t=tonnes(c,y,'target')
    kw=hours(y)*(1-c['transmission_loss'])
    # Added constant MW shifts every cumulative capacity cut by exactly k times the MW.
    # Convert capacity slack into an implied volume boundary using each path's intensity.
    if np.min(rate)<=0:raise ValueError('A volume threshold needs strictly positive intensity')
    bounds=t-gaps*kw/rate
    rows=[]
    series=[]
    for bi,s in enumerate(FLEET):
        for j,d in enumerate(DEMAND):
            if not np.array_equal(bounds[bi]<tonnes(c,y,d),a['ens'][bi,j]>1e-9):
                raise ArithmeticError('Annual threshold does not match dispatch')
        for label,change in [('Sampled inputs',0.),('Firm exports removed',p['firm_export_mw']),('Imports down 150 MW',-150),
                             ('500 extra firm MW',500),('1000 extra firm MW',1000),('1500 extra firm MW',1500)]:
            rows.append(dict(fleet=s,test=label,p_any=np.mean(gaps[bi]>change)))
        for v in c['intensity_mwh_t']:
            delta=(v-rate)*(t-c['copper_2025_t'])/kw
            rows.append(dict(fleet=s,test=f'Fixed intensity {v:.2f} MWh/t',p_any=np.mean(gaps[bi]+delta>0)))
        # Transfer only the Ministry IRP Table 5.6 mining demand for 2040 to 2031.
        # Hold the rest of the system and all sampled supply conditions unchanged.
        difference=14.853e6/kw-a['mining_mw'][-1]
        rows.append(dict(fleet=s,test='IRP mine load, 14.853 TWh',p_any=np.mean(gaps[bi]+difference>0)))
        for v in range(1000000,3000001,100000):
            series.append(dict(fleet=s,copper_t=v,p_any=np.mean(bounds[bi]<v)))
    out.mkdir(parents=True,exist_ok=True)
    df=pd.DataFrame(bounds.T,columns=FLEET)
    df.index+=1
    df.to_csv(out/'thresholds_2031.csv',index_label='path')
    pd.DataFrame(rows).to_csv(out/'conditions_2031.csv',index=False)
    pd.DataFrame(series).to_csv(out/'tonnage_2031.csv',index=False)
    print('95% adequacy volume limits in tonnes, given the linear model')
    print([int(np.floor(w)) for w in np.sort(bounds,axis=1)[:,len(rate)-int(np.ceil(c['firm_coverage']*len(rate)))]])
    print(pd.DataFrame(rows).pivot(index='test',columns='fleet',values='p_any'))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data',type=Path,default=HERE/'run')
    parser.add_argument('--out',type=Path)
    a=parser.parse_args()
    assess(a.data,a.out or a.data)
