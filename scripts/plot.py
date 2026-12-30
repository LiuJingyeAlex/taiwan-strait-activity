"""Optional README figure. Run after build.py with Matplotlib installed."""
from datetime import date, timedelta
from collections import defaultdict
from statistics import mean
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from build import ROOT, OUT, AIR, NAVY, read

ink, grey, teal, amber = '#132E44', '#425D70', '#007D79', '#BF542C'
series = defaultdict(list)
for row in read(OUT / 'comparable_daily.csv'):
    series[row['report_date'][:7]].append(row)
months = sorted(series)
# Omit both partial boundary months, but retain all represented days in the CSV.
months = [m for m in months if '2022-12' <= m <= '2026-10']
assert len(months) == 47
fig = plt.figure(figsize=(12, 6.9), facecolor='#FAFBFA')
def label(x, y, text, size, color=ink, weight='normal', ha='left'):
    fig.text(x, y, text, fontsize=size, color=color, weight=weight, ha=ha)
label(.055,.936,'TAIWAN STRAIT    /    DAILY REPORTS',10,teal,'bold')
label(.955,.936,'DEC 2022   –   OCT 2026',10,grey,'bold','right')
label(.055,.862,'Reported activity around Taiwan',24,ink,'bold')
label(.055,.81,'Monthly averages over eligible 24-hour reports. Coverage varies by month.',12,grey)
for i,(field,name,col) in enumerate([(AIR,'Aircraft sorties',teal),(NAVY,'Naval counts',amber),
                                    (None,'Eligible days',ink)]):
    base = [.565,.315,.138][i]
    height = [.157,.157,.084][i]
    ax=fig.add_axes([.091,base,.86,height], facecolor='none')
    y=[mean(int(r[field]) for r in series[m]) if field else len(series[m]) for m in months]
    x=list(range(len(months)))
    ax.set_xlim(-.65,46.65)
    ax.set_ylim(0, max(y)*1.08 if field else 32)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=3,integer=True,prune='upper'))
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, colors=grey, labelsize=9, pad=7)
    ax.set_axisbelow(True)
    ax.yaxis.grid(True,color='#D8E1E5',lw=.7)
    ax.set_xticks([])
    for j,m in enumerate(months):
        if m.endswith('-01'):
            ax.axvline(j-.5,color='#D1DBDE',lw=.8,ls='--')
    if field:
        ax.fill_between(x,0,y,color=col,alpha=.085)
        ax.plot(x,y,color=col,lw=2.2,marker='o',ms=3.2)
    else:
        ax.bar(x,y,color='#59748A',width=.74)
        ax.set_yticks([0,15,30])
        ids=[i for i,m in enumerate(months) if m[5:] in ('01','07')]+[46]
        ax.set_xticks(ids,[date.fromisoformat(months[j]+'-01').strftime('%b %Y') for j in ids])
    label(.055,base+height+.016,name,11,col,'bold')
label(.055,.047,'Source: Taiwan Ministry of National Defense daily bulletins. Naval units vary by report. Partial boundary months omitted.',9,grey)
fig.savefig(ROOT / 'docs/monthly.png',dpi=150,metadata={'Software':'Matplotlib'})
