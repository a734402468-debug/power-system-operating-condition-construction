"""Generate the four numerical figures from the accompanying study data.

From the analysis directory: python Figure_data/plot_cases.py
Dependencies: Python 3, Matplotlib, NumPy and SciPy. No simulator or API access.
"""
from pathlib import Path
import argparse
import csv
import shutil
import tempfile
import subprocess
import sys
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import StrMethodFormatter
import numpy as np

HERE = Path(__file__).resolve().parent
BLUE, RUST, GREEN = '#355F7D', '#B77643', '#608775'
INK, GRID, GREY, PALE = '#223039', '#dce4e8', '#536674', '#eaf0f3'
WIDTH = 159/25.4
COLORS = (BLUE, RUST, GREEN)
MARKERS = ('o', 's', '^')


def rows(file):
    with (HERE/file).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def signed(x, digits):
    return f'{x:+.{digits}f}'.replace('-', '−')


def panel(ax, title, size=9.5, pad=9):
    ax.set_title(title, fontsize=size, weight='bold', loc='left', pad=pad)


def axes(fig, rect, grid='y', left=True):
    ax = fig.add_axes(rect)
    ax.set_axisbelow(True)
    ax.spines[['right', 'top']].set_visible(False)
    ax.spines['left'].set_visible(left)
    ax.tick_params(length=2.7, pad=3, width=.6)
    if not left:
        ax.tick_params(axis='y', length=0, pad=4)
    ax.grid(axis=grid, linewidth=.45, color=GRID)
    return ax


def save(fig, out, number, title):
    file = out/f'Figure_{number}.pdf'
    fig.savefig(file, format='pdf', metadata={'Title':title})
    plt.close(fig)
    print(file)


def fig3(out):
    load = rows('Figure_3a_loads.csv')
    bus = rows('Figure_3b_voltages.csv')
    assert [r['load'] for r in load] == [f'L{i}' for i in range(1,7)]
    assert [r['bus'] for r in bus] == ['1','2']
    fig = plt.figure(figsize=(WIDTH,3.2))
    a = axes(fig,[.10,.285,.3963,.59])
    b = axes(fig,[.6433,.285,.3387,.59])
    panel(a,'(a) Case 2: load redistribution')
    panel(b,'(b) Case 7: voltage requirements')
    v = [float(r['delta_P_read_MW']) for r in load]
    a.set(xlim=(-.55,5.55),ylim=(-.223,.13),yticks=[-.2,-.1,0,.1],
          ylabel=r'Load-input change $\Delta P$ (MW)')
    a.set_xticks(range(len(load)),[r['load'] for r in load])
    a.yaxis.set_major_formatter(StrMethodFormatter('{x:.1f}'))
    for ax in (a,b):
        ax.axhline(0,color=INK,lw=.7,zorder=3)
    for i,r in enumerate(load):
        if r['input_status']=='fixed':
            assert v[i]==0
            a.plot(i,v[i],marker='s',mfc='white',mec=INK,ms=5,mew=.8,zorder=5)
            a.annotate('fixed',(i,v[i]),xytext=(0,7),textcoords='offset points',
                       ha='center',va='bottom',fontsize=8.5)
        else:
            a.bar(i,v[i],.64,color=BLUE if r['side']=='sending' else GREEN)
    for name,color in [('A',BLUE),('B',GREEN)]:
        ids = [i for i,r in enumerate(load) if r['group']==name]
        lo,hi = min(ids)-.4,max(ids)+.4
        t=a.get_xaxis_transform()
        a.plot([lo,lo,hi,hi],[-.139,-.17,-.17,-.139],color=color,lw=.7,clip_on=False,transform=t)
        a.text((lo+hi)/2,-.197,'Group '+name+'\n'+signed(sum(v[i] for i in ids),3)+' MW',
               transform=t,ha='center',va='top',color=color,linespacing=1.08)
    b.set(xlim=(-.55,1.55),ylim=(-255,255),yticks=range(-200,201,100),
          ylabel=r'Voltage change $\Delta U$ ($10^{-6}$ p.u.)')
    b.set_xticks([0,1],[f"Bus {r['bus']}\n{r['role'].capitalize()}" for r in bus])
    for i,r in enumerate(bus):
        l,h,y=[100*float(r[k+'_1e-4_pu']) for k in ['lower','upper','AC_delta_U']]
        assert l<=y<=h
        b.add_patch(Rectangle((i-.30,l),.60,h-l,fc=PALE,ec='none'))
        b.hlines([l,h],i-.3,i+.3,color=GREY,ls=(0,(3,2)),lw=.7)
        b.plot(i,y,marker='o',ms=5.8,mfc=BLUE,mec='white',mew=.7,zorder=5)
        b.annotate(signed(y,3),(i,y),xytext=(0,7 if i==0 else -9),textcoords='offset points',
                   color=BLUE,ha='center',va='bottom' if i==0 else 'top',fontsize=8.2)
    b.legend(handles=[Patch(fc=PALE,ec=GREY,lw=.5,label='Required interval'),
              Line2D([],[],ls='',marker='o',ms=5,color=BLUE,label='AC result')],
              loc='upper center',bbox_to_anchor=(.5,-.203),frameon=False,borderpad=0,
              borderaxespad=0,handlelength=1.3,handletextpad=.6,labelspacing=.24)
    save(fig,out,3,'Load redistribution in Case 2 and bus voltage changes in Case 7')


def fig4(out):
    raw=rows('Figure_4_allocation.csv')
    assert len(raw)==8
    groups=[('free','basic'),('free','tightened'),('proportional','basic')]
    results={(int(r['target']),r['allocation'],r['voltage_band']):r
             for r in raw if r['status']=='verified'}
    assert set(results)=={(t,*g) for t in (1,2) for g in groups}
    omitted=[r for r in raw if r['status']!='verified']
    assert all(r['status']=='no local candidate' and r['AC_relative_increase_pct']=='NA'
               and r['allocation']=='proportional' and r['voltage_band']=='tightened' for r in omitted)
    fig=plt.figure(figsize=(445.453125/72,340/72))
    left,right,width,height=.093,.606,.389,.300
    upper=[axes(fig,[x,.552,width,height]) for x in (left,right)]
    c=axes(fig,[left,.100,width,height])
    d=axes(fig,[right,.100,width,height],grid='x')
    for t,ax in enumerate(upper,1):
        panel(ax,f'({"ab"[t-1]}) Load adjustment: target {t}',9.7)
        ax.set(xlim=(-.52,3.52),ylim=(-1.45,1.30),yticks=[-1,-.5,0,.5,1],
               ylabel=r'Load-input change $\Delta P$ (MW)')
        ax.set_xticks(range(4),[f'Load {n}' for n in range(1,5)])
        ax.yaxis.set_major_formatter(StrMethodFormatter('{x:.1f}'))
        ax.axhline(0,color=INK,lw=.7)
        for j,g in enumerate(groups):
            r=results[(t,)+g]
            values=[float(r[f'L{k}_delta_P_read_MW']) for k in range(1,5)]
            ax.bar(np.arange(4)+.23*(j-1),values,width=.204,color=COLORS[j])
    panel(c,'(c) Voltage change: Bus 1',9.7)
    panel(d,'(d) Line-loading requirements',9.7)
    c.set(xlim=(-.48,1.48),ylim=(-2,88),yticks=range(0,81,20),
          ylabel=r'Voltage change $\Delta U$ ($10^{-6}$ p.u.)')
    c.set_xticks([0,1],['Target 1','Target 2'])
    d.set(xlim=(.92,2.10),ylim=(1.52,-.52),xticks=[1,1.25,1.5,1.75,2],
          xlabel='Relative line-loading increase (%)')
    d.set_yticks([0,1],['Target 1','Target 2'])
    d.xaxis.set_major_formatter(StrMethodFormatter('{x:.2f}'))
    for i in [0,1]:
        rs=[results[(i+1,)+g] for g in groups]
        intervals={(float(r['min_relative_increase_pct']),float(r['max_relative_increase_pct'])) for r in rs}
        assert len(intervals)==1
        lo,hi=intervals.pop()
        d.add_patch(Rectangle((lo,i-.35),hi-lo,.7,facecolor=PALE,edgecolor='#94aab6',lw=.6,zorder=1))
        for j,r in enumerate(rs):
            col=COLORS[j]
            x,y=i+.22*(j-1),10*float(r['B1_AC_delta_U_1e-5_pu'])
            bound=10*float(r['B1_abs_limit_1e-5_pu'])
            assert abs(y)<=bound
            if r['voltage_band']=='tightened':
                c.hlines(bound,x-.105,x+.105,color=col,lw=1.1,zorder=2)
            c.vlines(x,0,y,linewidth=2.2,color=col,alpha=.78)
            style=dict(marker=MARKERS[j],ms=6.2,mfc=col,mec='white',mew=.65,zorder=3,ls='none')
            c.plot(x,y,**style)
            c.annotate(f'{y:.3f}',(x,y),ha='center',va='bottom',color=col,
                       xytext=(0,5.5),textcoords='offset points',fontsize=7.8,
                       bbox=dict(fc='white',ec='none',pad=.12))
            load=float(r['AC_relative_increase_pct'])
            assert lo<=load<=hi
            d.plot(load,i+.21*(j-1),**style)
    c.plot([.03,.095],[.945,.945],color=RUST,lw=1,transform=c.transAxes)
    c.text(.115,.945,'Upper bound (tightened only)',fontsize=7.9,va='center',color=GREY,transform=c.transAxes)
    d.text(.985,.965,'Shading: required interval',fontsize=7.85,ha='right',va='top',
           transform=d.transAxes,color=GREY,bbox=dict(fc='white',ec='none',pad=.12))
    labels=['Free allocation\nBasic voltage band','Free allocation\nTightened voltage band',
            'Proportional allocation\nBasic voltage band']
    keys=[Line2D([],[],ls='none',marker=m,color=color,ms=6,label=txt)
          for color,m,txt in zip(COLORS,MARKERS,labels)]
    fig.legend(handles=keys,loc='upper center',bbox_to_anchor=(.50,.998),frameon=False,
               ncol=3,handlelength=1,handletextpad=.5,columnspacing=1.9,borderpad=.15,fontsize=8.5)
    save(fig,out,4,'Load allocation and voltage changes at two line-loading targets')


def fig5(out):
    """Solve the local linear programs with the archived sensitivities."""
    base=HERE.parent/'Figure_5'
    with tempfile.TemporaryDirectory() as name:
        work=Path(name)
        for f in ('allocation_voltage.py','regional_inputs.json'):
            shutil.copyfile(base/f,work/f)
        subprocess.run([sys.executable,str(work/'allocation_voltage.py')],check=True)
        reference=rows('Figure_5_voltage.csv')
        actual=rows(work/'allocation_voltage.csv')
        assert len(actual)==len(reference)==18
        for a,b in zip(actual,reference):
            assert list(a)==list(b)
            for k in a:
                if a[k]!=b[k]:
                    assert math.isclose(float(a[k]),float(b[k]),rel_tol=1e-8,abs_tol=1e-7)
        target=out/'Figure_5.pdf'
        shutil.copyfile(work/'allocation_voltage.pdf',target)
        print(target)


def fig6(out):
    raw=rows('Figure_6_outputs.csv')
    line=rows('Figure_6_line_2.csv')
    cases=[int(r['case']) for r in line]
    assert cases==[19,21]
    units={'MW':'Active-power increment (kW)',
           'percentage points':r'Loading increment ($10^{-3}$ percentage points)'}
    names=['G1','G2','BAL']
    info={(int(r['case']),r['source']):r for r in raw}
    assert len(info)==6
    fig=plt.figure(figsize=(WIDTH,3.75))
    for j,(k,unit,text,x,lim,ticks) in enumerate([
        ('P','MW','(a) Active-power response',.084,(-19.9,19.5),range(-12,13,6)),
        ('Q','Mvar','(b) Reactive-power response',.595,(-.88,1.90),[-.5,0,.5,1,1.5])]):
        ax=axes(fig,[x,.405,.386,.430],grid='x',left=False)
        panel(ax,text)
        ax.set(xlim=lim,ylim=(2.49,-.49),xticks=ticks,
               xlabel=rf'Actual output change $\Delta {k}$ ({unit})')
        ax.set_yticks(range(3),names)
        if j: ax.xaxis.set_major_formatter(StrMethodFormatter('{x:.1f}'))
        ax.axhline(1.5,ls=(0,(3,3)),color='#aab8bf',lw=.5)
        ax.axvline(0,color=INK,lw=.75)
        for i,case in enumerate(cases):
            ys=np.arange(3)+(-.17 if i==0 else .17)
            values=[float(info[case,source][f'AC_delta_{k}_{unit}']) for source in names]
            ax.barh(ys,values,height=.25,color=COLORS[i],zorder=2)
            ax.plot(values,ys,marker=MARKERS[i],ms=3,mew=0,color=COLORS[i],zorder=3,ls='none')
            for val,y in zip(values,ys):
                if abs(val)>=.001:
                    ax.annotate(signed(val,3),(val,y),xytext=((4 if val>=0 else -4),0),
                                textcoords='offset points',ha='left' if val>=0 else 'right',
                                va='center',fontsize=8.5)
    labels=['Case 19: load and generation adjustment','Case 21: generation redistribution']
    keys=[Line2D([],[],ls='none',marker=MARKERS[i],color=COLORS[i],ms=5.5,label=l)
          for i,l in enumerate(labels)]
    fig.legend(handles=keys,loc='upper center',bbox_to_anchor=(.53,.995),
               ncol=2,frameon=False,handlelength=1,handletextpad=.45,columnspacing=2,fontsize=8.6)
    fig.text(.078,.262,'Line 2 target verification',weight='bold',fontsize=9.2)
    for y,lw in [(.239,.75),(.184,.45),(.061,.75)]:
        fig.add_artist(Line2D([.078,.988],[y,y],color=INK,lw=lw,transform=fig.transFigure))
    def record(y,fields):
        for x,t,align in zip([.132,.212,.742,.906],fields,['center','left','center','center']):
            fig.text(x,y,t,ha=align,va='center',fontsize=8.5)
    record(.211,['Case','Quantity (unit)','Required interval','AC result'])
    for i,r in enumerate(line):
        y=.146-i*.051
        u=r['change_unit']
        lo,hi,value=[float(r[k]) for k in ['lower_change','upper_change','AC_change']]
        assert lo<=value<=hi
        fig.add_artist(Line2D([.091],[y],color=COLORS[i],marker=MARKERS[i],mew=0,ms=4.2,
                              transform=fig.transFigure))
        # Rescale the MW and percentage-point increments to distinguish each
        # AC result from the corresponding lower limit at the displayed precision.
        record(y,[r['case'],units[u],f'[{1000*lo:g}, {1000*hi:g}]',f'{1000*value:.3f}'])
    save(fig,out,6,'Aggregate generator and balancing source responses in Cases 19 and 21')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=HERE.parent/'reproduced_figures')
    out=parser.parse_args().out.resolve()
    out.mkdir(exist_ok=True,parents=True)
    plt.rcParams.update({
        'font.family':'STIXGeneral','mathtext.fontset':'stix','font.size':8.5,
        'axes.unicode_minus':True,'axes.labelsize':9,'text.color':INK,
        'axes.labelcolor':INK,'xtick.color':INK,'ytick.color':INK,
        'axes.edgecolor':INK,'axes.linewidth':.6,'pdf.fonttype':42,'ps.fonttype':42,
        'figure.facecolor':'white','savefig.facecolor':'white'})
    for f in (fig3,fig4,fig5,fig6):
        f(out)

