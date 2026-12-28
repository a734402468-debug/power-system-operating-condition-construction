"""Reproduce the four panels of Figure 6 from the voltage and load tables."""
from pathlib import Path
import csv
import argparse
import matplotlib
from check_q_limits import check, summarize
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
if not __debug__:
    raise RuntimeError('Run without -O so all checks are active.')
base=Path(__file__).resolve().parent
with (base/'voltage_response.csv').open(newline='',encoding='utf-8') as f:
    data=[d for d in csv.DictReader(f) if d['case']=='5']
increments=sorted({float(d['increase_MW']) for d in data})
states=['Original','Light load','Heavy load','Load redistribution','Generation redispatch']
def val(i,j,r,k):
    row,=[d for d in data if float(d['increase_MW'])==increments[i] and d['reference']==states[j] and d['growth_rates']==r]
    return float(row[k+'_drop_micro_pu'])
plt.rcParams.update({'pdf.fonttype':42,'font.family':'STIXGeneral','mathtext.fontset':'stix','font.size':8.5,
                     'text.color':'#223039','axes.labelcolor':'#223039','axes.labelsize':9,
                     'xtick.color':'#223039','ytick.color':'#223039','axes.titleweight':'bold',
                     'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.6,
                     'axes.edgecolor':'#465057','xtick.major.width':.6,'ytick.major.width':.6,
                     'xtick.major.size':2.8,'ytick.major.size':2.8,'axes.labelpad':4,'axes.titlepad':9})
fig=plt.figure(figsize=(159/25.4,5.44))
a=fig.add_axes([.094,.595,.39,.306])
b=fig.add_axes([.681,.595,.298,.306])
blue='#196187';orange='#BB5D22';shade='#eaf2ef';ink='#303438'
modes=[('Separate','o',blue),('Common','D',orange)]
a.axhspan(1000,1500,color=shade,lw=0)
b.axvspan(1000,1100,color=shade,lw=0)
for y in [1000,1500]:a.axhline(y,ls=(0,(4,2)),lw=.83,color='#537968')
b.axvline(1000,ls=(0,(4,2)),lw=.83,color='#537968')
for x in [.5,1.5,2.5,3.5]:a.axvline(x,lw=.5,c='#cdd3d5',zorder=0)
for i in range(5):
    for j in range(5):
        # Separate the five reference conditions without moving the group center.
        x=i+(j-2)*.155
        yy=[val(i,j,r,'AC') for r,_,_ in modes]
        a.plot([x,x],yy,c='#879094',lw=.58,zorder=1)
        for k,(r,m,c) in enumerate(modes):
            a.plot(x,yy[k],marker=m,mec='white',mew=.35,ms=3.5 if k==0 else 3.0,mfc=c,ls='none',zorder=3)
a.set(xlim=(-.48,4.48),ylim=(800,1750),ylabel=r'Voltage drop at Bus 101 ($10^{-6}$ p.u.)',xlabel='Increase in active demand (MW)')
a.set_xticks(range(5),[f'{g:.3f}' for g in increments],fontsize=8)
a.set_yticks([800,1000,1250,1500,1750])
a.set_title('(a)  Original controls',loc='left',size=9.5)
for j in range(5):
    for k,(r,m,c) in enumerate(modes):
        y=4-j+(.13 if k==0 else -.13)
        x1,x2=[val(2,j,r,t) for t in ('predicted','AC')]
        b.plot([x1,x2],[y,y],lw=.95,c=c)
        b.plot(x1,y,marker='|',ms=7.1,mew=1,c=c)
        b.plot(x2,y,marker=m,ms=5.1 if k==0 else 4.7,mew=.35,mec='white',color=c)
for y in [.5,1.5,2.5,3.5]:b.axhline(y,lw=.5,color='#cdd3d5')
b.set(ylim=(-.5,4.5),xlim=(950,1100),xlabel=r'Voltage drop ($10^{-6}$ p.u.)')
b.set_yticks(range(5),['Redispatched\ngeneration','Redistributed\nload','Heavy load','Light load','Original'],fontsize=8.5)
b.tick_params(axis='y',length=0,pad=5)
b.set_xticks([950,1000,1050,1100])
b.set_title('(b)  Original controls, 11.100 MW',loc='left',size=9.5)
h=[Line2D([],[],ls='none',marker=m,c=c,ms=5,label=r+' growth rate'+('s' if k==0 else '')) for k,(r,m,c) in enumerate(modes)]
h.extend([Line2D([],[],ls='none',marker='|',ms=8,c=ink,label='Local prediction (b)'),Patch(facecolor=shade,edgecolor='#709380',lw=.55,label='Target band')])
fig.legend(handles=h,ncol=4,loc='upper center',frameon=False,bbox_to_anchor=(.51,1.009),handletextpad=.4,handlelength=1.4,columnspacing=1.55,fontsize=8.5)

# At 10.511 MW the band in (c) is a projection of the linearized constraints.
# Points in (d) are drops relative to the recalculated reference, measured by AC.
comparisons = summarize()
check(comparisons)
samples = {(r['reference'], r['allocation']): r for r in comparisons
           if r['q_limits']=='on' and r['tolerance_kVA']==1
           and abs(r['increase_MW']-increments[1])<1e-8}
assert len(samples)==15
c = fig.add_axes([.174,.095,.339,.292])
d = fig.add_axes([.641,.095,.338,.292])
for ax in (c,d):
    for y in [.5,1.5,2.5,3.5]:
        ax.axhline(y, lw=.5, color='#cdd3d5', zorder=0)
    ax.set_ylim(-.5,4.5)
    ax.set_yticks(range(5))
    ax.tick_params(axis='y',length=0,pad=5)
c.set_yticklabels(['Redispatched\ngeneration','Redistributed\nload','Heavy load','Light load','Original'],fontsize=8.5)
c.set(xlim=(-.12,4.95), xlabel='Increase at L4 (MW)')
c.set_xticks([0,1,2,3,4,5])
d.set_yticklabels([])
d.set(xlim=(775,2300),xlabel=r'Voltage drop ($10^{-6}$ p.u.)')
d.set_xticks([800,1000,1500,2000,2300])
d.tick_params(axis='x',labelsize=8)
d.axvspan(1000,1500,color=shade,lw=0,zorder=-2)
for x in [1000,1500]:
    d.axvline(x,ls=(0,(4,2)),lw=.83,color='#537968',zorder=-1)
c.set_title('(c)  With reactive limits, 10.511 MW',loc='left',size=9.5)
d.set_title('(d)  With reactive limits, 10.511 MW',loc='left',size=9.5)
sea='#007769'
bar='#86bfb5'
codes=[('Separate','o',blue,.205,'Original allocation'),
       ('Common','D',orange,0,'Common rate'),
       ('Reallocated','^',sea,-.205,'Reallocated')]
for j,state in enumerate(states):
    y=4-j
    row=samples[state,'Reallocated']
    lo,hi=row['L4_low_MW'],row['L4_high_MW']
    c.fill_betweenx([y-.332,y+.332],lo,hi,facecolor=bar,alpha=.52,lw=0,zorder=1)
    for k,marker,col,dy,_ in codes:
        row=samples[state,k]
        for ax,x in [(c,row['L4_set_change_MW']),(d,row['AC_drop_micro_pu'])]:
            ax.plot(x,y+dy,marker=marker,ms=5.1 if k!='Common' else 4.65,
                    mec='white',mew=.35,ls='none',mfc=col,zorder=3)
h=[Line2D([],[],ls='none',marker=m,c=co,ms=5,label=t) for _,m,co,_,t in codes]
h += [Patch(facecolor=bar,alpha=.52,label='Local interval (c)')]
fig.legend(handles=h,ncol=4,loc='upper center',frameon=False,bbox_to_anchor=(.51,.493),
           handletextpad=.4,handlelength=1.4,columnspacing=1.45,fontsize=8.5)
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out',type=Path,default=base)
out=parser.parse_args().out.resolve()
out.mkdir(parents=True,exist_ok=True)
fig.savefig(out/'Figure_6.pdf',bbox_inches='tight',pad_inches=.05,
            metadata={'Title':'Voltage response to a fixed increase in active demand','CreationDate':None})
