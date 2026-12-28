"""Recalculate the archived voltage extrema and draw Figure 7."""
import argparse
import csv
import math
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from allocation_voltage import (HERE, data, extrema, levels, loading_ceiling,
                                pairs, rules, threshold)


def checked_extrema():
    """Evaluate every archived row without writing to the original results."""
    expected = {(level, group) for level in ('Lower', 'Higher') for group in ['none'] + pairs}
    expected.update(('Transfer', group) for group in rules)
    results = {}
    source = HERE.parent / 'Figure_data' / 'Figure_5_voltage.csv'
    with source.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream)
        next(reader)
        for task, group, lo, hi, minimum, feasible in reader:
            key = task, group
            assert key in expected and key not in results, key
            actual = extrema(task, group)
            for x, archived in zip(actual, (lo, hi, minimum)):
                if x is None:
                    assert archived == '', key
                else:
                    assert math.isclose(x, float(archived), rel_tol=1e-8, abs_tol=1e-7), key
            m = results[key] = actual[2]
            assert str(m is not None and m <= threshold) == feasible, key
    assert len(results) == 18 and set(results) == expected
    assert loading_ceiling() < levels['Lower'][0]
    print('All 18 local voltage intervals match the archived results.')
    return results


def plot(values, out):
    """Plot the two studies. A dash denotes an empty feasible set, never zero."""
    ink, grid, blue, rust = '#223039', '#dce4e8', '#245980', '#a95621'
    plt.rcParams.update({
        'font.family':'STIXGeneral', 'font.size':8.9, 'mathtext.fontset':'stix',
        'pdf.fonttype':42, 'ps.fonttype':42, 'axes.unicode_minus':True,
        'axes.linewidth':.6, 'xtick.direction':'out', 'ytick.direction':'out',
        'lines.solid_capstyle':'round', 'text.color':ink,
        'axes.labelcolor':ink, 'xtick.color':ink, 'ytick.color':ink
    })
    fig = plt.figure(figsize=(159/25.4, 2.83), facecolor='white')
    ax = fig.add_axes([.117, .177, .433, .603])
    bx = fig.add_axes([.665, .177, .306, .603])
    limit_style = dict(color='#50626b',linewidth=.9,ls=(0,(3,2.4)))
    lower = dict(marker='o',ms=5.1,mfc=blue,mec=blue,mew=.65,ls='none')
    higher = dict(marker='s',ms=4.8,mfc='white',mec=rust,mew=1.05,ls='none')
    transfer = dict(marker='D',ms=4.7,mfc=ink,mec=ink,mew=.55,ls='none')
    keys = [Line2D([],[],label=txt,**style) for txt,style in (
        ('Lower target',lower),('Higher target',higher),('Load transfer',transfer),
        (f'Voltage limit ({threshold:.0f})',limit_style))]
    fig.legend(handles=keys,loc='upper center',bbox_to_anchor=(.50,1.),frameon=False,
               ncol=4,handlelength=1.7,handletextpad=.35,columnspacing=1.85,
               borderpad=.10,fontsize=9.0)

    def equality(rule):
        if rule == 'none':
            return 'None'
        return '\n'.join(rf'$\alpha_{i}=\alpha_{j}$' for i,j in rule.split('/'))

    def frame(axis, limit, ticks, groups, title):
        count = len(groups)
        axis.set(xlim=(0,limit),ylim=(-.57,count-.43),xticks=ticks,
                 yticks=range(count),yticklabels=[equality(g) for g in groups[::-1]])
        axis.tick_params(axis='y',length=0,pad=16 if axis is ax else 7,labelsize=9.2)
        axis.tick_params(axis='x',length=2.7,pad=3,labelsize=8.7,width=.6)
        axis.spines[['left','right','top']].set_visible(False)
        axis.spines['bottom'].set_color(ink)
        for tick in ticks:
            if not np.isclose(tick, threshold):
                axis.axvline(tick,color=grid,linewidth=.50,zorder=0)
        axis.axvline(threshold,zorder=1,**limit_style)
        axis.set_title(title,fontsize=9.7,weight='bold',loc='left',pad=7)
        axis.set_xlabel(r'Minimum $|\Delta U_{\mathrm{B1}}|$ ($10^{-6}$ p.u.)',
                        labelpad=3.5,fontsize=9.2)
    frame(ax,87,[0,20,40,60,80],pairs,'(a) Line 1 loading')
    frame(bx,31,[0,5,10,15,20,25,30],rules,f"(b) {data['transfer_MW']:.2f} MW transfer")

    def label(axis,x,y,offset,color,precision):
        text = '0' if x == 0 else f'{x:.{precision}f}'
        axis.annotate(text,(x,y),xytext=(offset,0),textcoords='offset points',
                      color=color,ha='left' if offset>0 else 'right',va='center',
                      fontsize=8.8,bbox=dict(facecolor='white',edgecolor='none',pad=.12))
    for y,pair in enumerate(reversed(pairs)):
        a,b = values['Lower',pair], values['Higher',pair]
        if a is None:
            assert b is None
            ax.text(.53,y,'—',transform=ax.get_yaxis_transform(),
                    ha='center',va='center',fontsize=12,color=ink)
            continue
        ax.plot([a,b],[y,y],color='#97a8b2',lw=.95,zorder=1.5)
        ax.plot(a,y,zorder=3,clip_on=False,**lower)
        ax.plot(b,y,zorder=3,clip_on=False,**higher)
        label(ax,a,y,-5.4,blue,1)
        label(ax,b,y,-5.4 if b < threshold else 5.4,rust,1)
    for y,rule in enumerate(reversed(rules)):
        x = values['Transfer',rule]
        bx.plot([0,x],[y,y],lw=1.05,color='#7993a1',zorder=1.5)
        bx.plot(x,y,zorder=3,clip_on=False,**transfer)
        label(bx,x,y,5.6,ink,3)
    fig.savefig(out/'Figure_7.pdf', metadata={'CreationDate':None,'ModDate':None,
                'Title':'Minimum voltage deviations with shared load scaling factors'})
    plt.close(fig)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O so all checks are active.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=HERE.parent / 'article_figures')
    out = parser.parse_args().out.resolve()
    out.mkdir(exist_ok=True, parents=True)
    plot(checked_extrema(), out)
