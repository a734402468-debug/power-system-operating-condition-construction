"""Generate Figures 3–7 with the current numbering and panel layouts.

Run python Figure_data/plot_figures.py from the analysis directory.
"""
from pathlib import Path
import argparse
import subprocess
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import StrMethodFormatter
import numpy as np
from plot_cases import (HERE, COLORS, INK, MARKERS, WIDTH, axes, fig3, panel,
                        rows, save, signed)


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
    # Keep the AC checks even though Table 5 now reports these quantities.
    limits = {'basic':500., 'tightened':2.}
    assert all(float(r['B1_abs_limit_1e-5_pu']) == limits[r['voltage_band']] for r in raw)
    for r in results.values():
        assert abs(float(r['B1_AC_delta_U_1e-5_pu'])) <= limits[r['voltage_band']]
        assert (float(r['min_relative_increase_pct']) <= float(r['AC_relative_increase_pct'])
                <= float(r['max_relative_increase_pct']))

    fig=plt.figure(figsize=(WIDTH,2.52))
    axes4=[axes(fig,[x,.120,.421,.635]) for x in (.094,.570)]
    axes4[1].sharey(axes4[0])
    axes4[0].set_ylabel(r'Change in active demand $\Delta P$ (MW)')
    axes4[0].yaxis.set_major_formatter(StrMethodFormatter('{x:.1f}'))
    axes4[1].tick_params(labelleft=False)
    for t,ax in enumerate(axes4,1):
        intervals={(float(r['min_relative_increase_pct']),float(r['max_relative_increase_pct']))
                   for r in raw if int(r['target']) == t}
        assert len(intervals)==1
        lo,hi=intervals.pop()
        panel(ax,f'({"ab"[t-1]}) Level {t} ({lo:.1f}–{hi:.1f}% increase)',9.7,pad=7)
        ax.set(xlim=(-.50,3.50),ylim=(-1.40,1.20),yticks=[-1,-.5,0,.5,1])
        ax.set_xticks(range(4),[f'L{n}' for n in range(1,5)])
        ax.axhline(0,color=INK,lw=.60,zorder=1)
        for j,g in enumerate(groups):
            r=results[(t,)+g]
            values=[float(r[f'L{k}_delta_P_read_MW']) for k in range(1,5)]
            ax.bar(np.arange(4)+.237*(j-1),values,width=.213,color=COLORS[j],zorder=2)
    labels=['Free allocation, wider band','Free allocation, tighter band',
            'Proportional sharing, wider band']
    keys=[Patch(facecolor=col,label=txt) for col,txt in zip(COLORS,labels)]
    fig.legend(handles=keys,loc='upper center',bbox_to_anchor=(.50,1.00),frameon=False,
               ncol=3,handlelength=1.35,handletextpad=.50,columnspacing=1.85,
               borderpad=.10,fontsize=8.9)
    save(fig,out,4,'Changes in active demand at two Line 1 loading targets')


def fig5(out):
    # The Line 2 checks accompany Figure 5 in the text.
    line = rows('Figure_6_line_2.csv')
    assert [int(r['case']) for r in line] == [19, 21]
    assert all(float(r['lower_change']) <= float(r['AC_change']) <= float(r['upper_change'])
               for r in line)
    raw=rows('Figure_6_outputs.csv')
    assert len(raw) == 6
    cases=(19,21)
    names=('G1','G2','BAL')
    info={(int(r['case']),r['source']):r for r in raw}
    assert set(info)=={(case,source) for case in cases for source in names}
    fig=plt.figure(figsize=(WIDTH,2.24))
    for j,(k,unit,x,lim,ticks) in enumerate([
        ('P','MW',.067,(-20,20),range(-12,13,6)),
        ('Q','Mvar',.579,(-.70,1.76),[-.5,0,.5,1,1.5])]):
        ax=axes(fig,[x,.224,.403,.620],grid='x',left=False)
        label=('(a) Active power' if j==0 else '(b) Reactive power')
        ax.set(xlim=lim,ylim=(2.44,-.44),xticks=ticks,
               xlabel=label+rf' $\Delta {k}$ ({unit})')
        ax.set_yticks(range(3),names)
        if j: ax.xaxis.set_major_formatter(StrMethodFormatter('{x:.1f}'))
        ax.axvline(0,color=INK,lw=.7)
        for i,case in enumerate(cases):
            ys=np.arange(3)+(-.155 if i==0 else .155)
            values=[float(info[case,source][f'AC_delta_{k}_{unit}']) for source in names]
            ax.hlines(ys,0,values,lw=1.15,color=COLORS[i],zorder=2)
            ax.plot(values,ys,marker=MARKERS[i],ms=4.5,mew=.9,
                    markerfacecolor='white' if i else COLORS[i],
                    color=COLORS[i],zorder=3,ls='none')
            for val,y in zip(values,ys):
                if abs(val)>=.001:
                    ax.annotate(signed(val,3),(val,y),xytext=((4.7 if val>=0 else -4.7),0),
                                textcoords='offset points',ha='left' if val>=0 else 'right',
                                va='center',fontsize=8.5)
    keys=[Line2D([],[],ls='none',marker=MARKERS[i],color=COLORS[i],ms=4.8,
                 markerfacecolor='white' if i else COLORS[i],label=f'Case {case}')
          for i,case in enumerate(cases)]
    fig.legend(handles=keys,loc='upper center',bbox_to_anchor=(.515,1.008),
               ncol=2,frameon=False,handlelength=1,handletextpad=.45,columnspacing=2,fontsize=9)
    save(fig,out,5,'Aggregate generator and balancing source responses in Cases 19 and 21')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O so all checks are active.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=HERE.parent/'article_figures')
    out=parser.parse_args().out.resolve()
    out.mkdir(exist_ok=True,parents=True)
    plt.rcParams.update({
        'font.family':'STIXGeneral','mathtext.fontset':'stix','font.size':8.5,
        'axes.unicode_minus':True,'axes.labelsize':9,'text.color':INK,
        'axes.labelcolor':INK,'xtick.color':INK,'ytick.color':INK,
        'axes.edgecolor':INK,'axes.linewidth':.6,'pdf.fonttype':42,'ps.fonttype':42,
        'figure.facecolor':'white','savefig.facecolor':'white'})
    for f in (fig3, fig4, fig5):
        f(out)
    for folder, script in [('Operating_conditions', 'plot_voltage.py'),
                           ('Figure_5', 'plot_voltage_limits.py')]:
        path = HERE.parent / folder / script
        subprocess.run([sys.executable, str(path), '--out', str(out)], check=True)
    for i in (6, 7):
        print(out / f'Figure_{i}.pdf')
