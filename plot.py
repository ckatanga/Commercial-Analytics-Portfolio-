"""Draw the reference scenario chart from the Monte Carlo results."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np
import json

base=Path(__file__).resolve().parent
data = base
spec=json.loads((data/'run_settings.json').read_text())
d=pd.read_csv(data/'demand.csv')
risk=pd.read_csv(data/'risk.csv').query("copper=='target'")
mix=pd.read_csv(data/'mix_sweep.csv').set_index('solar_share')
late=pd.read_csv(data/'late_years.csv').query('year==2035 and solar==.55').iloc[0]
target=d.query("copper=='target'").set_index('year')
hold=d.query("copper=='hold'").set_index('year')
year=target.index
anchor=target.loc[2031]
assert spec['paths']==10000 and anchor.tonnes==3000000 and np.isclose(anchor.extra_MW,1269.867404)
ink='#122F43'
gray='#466173'
muted='#5D707D'
light='#DCE5E9'
copper='#AB481F'
jade='#007963'
blue='#3055A0'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10.5,'text.color':ink,
                     'xtick.color':gray,'ytick.color':gray,'axes.spines.top':False,
                     'axes.spines.left':False,'axes.spines.right':False,'axes.edgecolor':light})
fig=plt.figure(figsize=(11,13.8),dpi=180,facecolor='white')
def text(x,y,s,size=11,color=ink,bold=False,align='left'):
    return fig.text(x,y,s,ha=align,va='center',fontsize=size,color=color,
                    fontweight='bold' if bold else 'normal')
def rule(x,X,y,col=light,lw=1):
    fig.add_artist(Line2D([x,X],[y,y],color=col,linewidth=lw,solid_capstyle='butt',transform=fig.transFigure))
def block(x,y,w,h,color):
    fig.add_artist(Rectangle((x,y),w,h,facecolor=color,edgecolor='none',transform=fig.transFigure,zorder=-2))
def panel(y,h,ylimits,ticks):
    ax=fig.add_axes([.102,y,.789,h])
    ax.set_xlim(2026.93,2035.1)
    ax.set_xticks(year)
    ax.set_ylim(*ylimits)
    ax.set_yticks(ticks)
    ax.tick_params(axis='both',length=0,pad=8,labelsize=10)
    ax.set_axisbelow(True)
    ax.grid(axis='y',color=light,linewidth=.75)
    ax.axvline(2031,color='#84A0AA',linewidth=1,ls=(0,(3,3)),zorder=1)
    ax.get_xticklabels()[4].set(fontweight='bold',color=ink)
    return ax
def key(x,y,title,color,ls='-'):
    fig.add_artist(Line2D([x,x+.032],[y,y],lw=2.5,ls=ls,color=color,transform=fig.transFigure))
    text(x+.041,y,title,10.2,gray)
text(.053,.966,'ZAMBIA    /    POWER PLANNING                                         2027 – 2035',10.7,jade,True)
text(.948,.966,'10,000 SIMULATED PATHS',10.7,gray,True,'right')
rule(.053,.948,.951,ink,1.1)
text(.053,.918,'Power for three million tonnes of copper',25.4,ink,True)
text(.053,.888,'At 5.03 MWh per extra tonne, the increase from 930,000 tonnes requires another',12.3,gray)
text(.053,.867,f'{anchor.extra_grid_TWh:.2f} TWh of annual grid supply, equivalent to {anchor.extra_MW:,.0f} MW running around the clock.',12.3,ink,True)
text(.053,.823,'Domestic electricity required at the grid',15.3,ink,True)
text(.948,.823,'TWh per year',10.5,gray,False,'right')
key(.055,.795,'3 million tonnes by 2031',jade)
key(.374,.795,'930,000 tonnes held flat',gray,'--')
block(.685,.790,.032,.01,'#C6E9E1')
text(.727,.795,'Target path, 5th–95th percentile',10,gray)
ax=panel(.596,.176,(16,40),range(16,41,6))
ax.fill_between(year,target.p05_TWh,target.p95_TWh,color='#C6E9E1',alpha=.85)
for series,color,ls in [(target,jade,'-'),(hold,gray,'--')]:
    a=series.domestic_TWh
    ax.plot(year,a,lw=2.7,color=color,linestyle=ls,marker='o',ms=5,zorder=3,mec='white',mew=.8)
    ax.text(2035.2,a.iloc[-1],f'{a.iloc[-1]:.2f}',color=color,va='center',weight='bold',fontsize=10.7)
ax.annotate('',(2031,anchor.domestic_TWh-.4),(2031,hold.loc[2031].domestic_TWh+.4),
            arrowprops=dict(arrowstyle='<->',lw=1.4,color=ink))
ax.text(2031.13,26.1,f'+{anchor.extra_grid_TWh:.2f} TWh',color=ink,weight='bold',va='center',fontsize=10.4)
text(.053,.550,'Risk of losing more than 1% of annual domestic demand',15.3,ink,True)
text(.053,.526,'Each case reaches three million tonnes in 2031. The shares below apply to new generating capacity.',10.8,gray)
key(.055,.502,'500 MW added each year',copper)
key(.383,.502,'10 GW, 90% solar added',blue)
key(.687,.502,'10 GW, 70% solar added',jade)
ax=panel(.314,.166,(-2,85),range(0,81,20))
ax.yaxis.set_major_formatter(PercentFormatter(xmax=100,decimals=0))
for name,color,marker in [('paced',copper,'o'),('solar90',blue,'s'),('mix70',jade,'D')]:
    w=risk[risk.supply==name].set_index('year').material_probability*100
    ax.plot(year,w,lw=2.6,color=color,marker=marker,ms=5.7,zorder=3,mec='white',mew=.8)
    ax.text(2035.2,w.iloc[-1],f'{w.iloc[-1]:.1f}%',color=color,va='center',weight='bold',fontsize=10.7)
    ax.text(2031.12,w.loc[2031]+4,f'{w.loc[2031]:.2f}%',color=color,va='center',weight='bold',fontsize=10,
            bbox=dict(fc='white',ec='none',pad=.5,alpha=.9))
text(.053,.266,'Four ways to reach 10,000 MW by January 2031',15.3,ink,True)
text(.053,.244,'The 5,533.5 MW baseline includes proposed plants. New dispatchable capacity delivers 85% of its rating every hour.',10.6,gray)
cols=[.065,.467,.623,.775,.935]
for j,title in enumerate(['New solar / dispatchable','New dispatchable','Any gap','Gap over 1%','Extra firm MW¹']):
    text(cols[j],.217,title,10.4,gray,True,'right' if j else 'left')
rule(.053,.948,.204)
for i,k in enumerate([.90,.70,.60,.55]):
    r=mix.loc[k]
    y=.191-i*.023
    if i==3:block(.053,y-.0115,.895,.023,'#E4F3EF')
    cells=[f'{k:.0%}  /  {1-k:.0%}',f'{r.new_dispatch_mw:,.0f} MW',f'{r.probability:.2%}',f'{r.material_probability:.2%}',f'{r.firm_MW_95:,.0f}']
    for j,item in enumerate(cells):text(cols[j],y,item,11,jade if i==3 else ink,i==3,'right' if j else 'left')
text(.054,.096,'¹ Additional constant supply needed for at least 95% of 2031 paths to meet all demand. Figures are rounded.',9.8,gray)
text(.054,.078,f'With the 55/45 fleet held flat, the risk of any gap rises to {late.probability:.2%} by 2035. About {late.firm_MW_95:.0f} extra firm MW restore 95% coverage.',10,jade,True)
rule(.053,.948,.063)
text(.054,.048,'The annual build adds 400 MW solar and 100 MW dispatchable each January from 2028. The 10 GW cases stop adding in 2031.',9,muted)
text(.054,.032,'Results depend on assumed mine loads, water and outages. The model allows flexible hydro scheduling and omits grid congestion.',9,muted)
text(.054,.016,'Inputs include the 2027 Budget Speech, ERB 2025 report and Ministry of Energy strategy. See the workbook for sources and limits.',9,muted)
output = base / 'run_charts'
output.mkdir(exist_ok=True)
fig.savefig(output / 'Zambia_Copper_Power_Outlook.png', dpi=180)
plt.close(fig)
