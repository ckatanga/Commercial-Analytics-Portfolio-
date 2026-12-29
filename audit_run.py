"""Reconcile the supplied reference workbook, CSV files and compressed simulation arrays."""
from pathlib import Path
import argparse
import json
import numpy as np
import pandas as pd
from openpyxl import load_workbook

folder=Path(__file__).resolve().parent/'reference'
cfg=json.loads((folder/'run_settings.json').read_text())
def table(name):
    return pd.read_csv(folder/f'{name}.csv')
def close(actual,expected):
    np.testing.assert_allclose(actual,expected,rtol=1e-9,atol=1e-8)
def audit(draws=None):
    book=load_workbook(folder/'Zambia_Copper_Power_2027_2035.xlsx',read_only=True,data_only=True)
    tab={sheet.title:list(sheet.values) for sheet in book}
    book.close()
    assert len(tab)==9
    r=table('risk').set_index(['year','supply','copper'])
    demand=table('demand')
    per=table('period').set_index(['supply','copper'])
    fleets=['fixed','paced','solar90','mix70']
    for y in range(2027,2036):
        for b,f in enumerate(fleets):
            row=r.loc[(y,f,'target')]
            close(tab['Summary'][16+b][2+y-2027],row.probability)
            close(tab['Summary'][23+b][2+y-2027],row.material_probability)
    for i,t in enumerate(table('risk').itertuples()):
        close(tab['Annual risk'][6+i][7:12], [t.probability,t.material_probability,t.mean_ens_TWh*1000,t.p95_ens_TWh*1000,t.firm_MW_95])
    for i,t in enumerate(table('period').itertuples()):
        close(tab['Nine years'][6+i][3:10],[t.any_year,t.any_material,t.mean_years,t.consecutive,t.all_years,t.cumulative_mean_TWh,t.cumulative_p95_TWh])
    if draws is not None:
        if json.loads((draws/'run_settings.json').read_text()) != cfg:
            raise ValueError('For the full audit, use the 10,000-path reference settings and seed.')
        events=[];mat=[];energy=[]
        for y in range(2027,2036):
            with np.load(draws/f'paths_{y}.npz',allow_pickle=False) as z:
                ens=z['ens']; total=z['total']; need=z['need']
                fleets=z['fleets'].tolist(); copper=z['copper'].tolist()
                assert ens.shape==(4,4,cfg['paths']) and np.all(ens>=0)
                assert np.all(ens<=total[None,:,:]+1e-9)
                above=ens>1e-9
                big=ens>cfg['material_fraction']*total[None,:,:]
                events.append(above);mat.append(big);energy.append(ens)
                for b,f in enumerate(fleets):
                    for j,k in enumerate(copper):
                        row=r.loc[(y,f,k)]
                        e=ens[b,j]
                        close([row.probability,row.material_probability,row.mean_ens_TWh,row.p95_ens_TWh,row.expected_demand_TWh],
                              [above[b,j].mean(),big[b,j].mean(),e.mean(),np.quantile(e,.95),total[j].mean()])
                        q=max(0,np.sort(need[b,j])[int(np.ceil(cfg['firm_coverage']*cfg['paths']))-1])
                        close(row.firm_MW_95,q)
                        if k=='target':
                            close(tab['Summary'][16+b][2+y-2027],row.probability)
                            close(tab['Summary'][23+b][2+y-2027],row.material_probability)
        for b,f in enumerate(fleets):
            for j,k in enumerate(copper):
                row=per.loc[(f,k)]
                close([row.any_year,row.any_material,row.cumulative_mean_TWh],
                      [np.any(events,axis=0)[b,j].mean(),np.any(mat,axis=0)[b,j].mean(),np.sum(energy,axis=0)[b,j].mean()])
        print('All nine regenerated sets of simulation paths match the published summaries.')
    for i,x in enumerate(demand.itertuples()):
        close(tab['Demand'][6+i][5:12],[x.extra_grid_TWh,x.extra_MW,x.mines_meter_TWh,x.mines_grid_MW,x.other_grid_MW,x.domestic_TWh,x.peak_MW])
    c=tab['Copper test']
    assert c[6][2]==3000000 and c[7][2]=='In range'
    limits=table('thresholds_2031').values
    close(np.asarray([row[1:6] for row in tab['Limits'][6:]]),limits)
    for b,f in enumerate(fleets):
        row=c[22+b]
        close(row[4],np.mean(limits[:,b+1]<3000000))
        threshold=int(np.floor(np.sort(limits[:,b+1])[500]))
        assert row[7]==('Below range' if threshold<930000 else min(3000000,threshold))
    cases=table('conditions_2031').set_index(['fleet','test'])
    for row in c[31:41]:
        close(row[2:6],[cases.loc[(f,row[1]),'p_any'] for f in fleets])
    for i,case in enumerate(table('mix_sweep').itertuples()):
        close(tab['Capacity mix'][7+i][7:12],[case.probability,case.material_probability,case.mean_ens_TWh*1000,case.p95_ens_TWh*1000,case.firm_MW_95])
    for i,case in enumerate(table('late_years').itertuples()):
        close(tab['Capacity mix'][24+i][4:8],[case.probability,case.material_probability,case.mean_ens_TWh*1000,case.firm_MW_95])
    assert np.max(abs(table('dispatch_check').difference_GWh))<1e-6
    assert np.max(abs(table('path_check').difference_GWh))<.00315
    print('Checked 144 annual estimates, 16 period estimates, 36 demand rows, 40,000 limits, 10 mixes and the 12 dispatch comparisons.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draws',type=Path,help='Also verify a full run produced using --save-draws.')
    audit(parser.parse_args().draws)
