"""Reproduce the two-panel figure from the regional load sensitivities.

Run with Python 3, NumPy, SciPy, and Matplotlib. The JSON file contains
the affine model of the four observed voltages and the line loading as
functions of the four load factors. Each factor scales both P and Q.
All output files are written alongside this script.
"""
from pathlib import Path
import csv
import json
import numpy as np
from scipy.optimize import linprog
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / 'regional_inputs.json').read_text(encoding='utf-8'))
inputs = data['load_order']
P = np.array(data['base_P_MW'])
eps = data['sum_tolerance_MW']
bands = data['voltage_bands_pu']
levels = data['loading_targets_percent']
bounds = tuple(np.array(data['factor_range']) - 1)
tol = {'primal_feasibility_tolerance':1e-10, 'dual_feasibility_tolerance':1e-10}

def response(key):
    r = data['responses'][key]
    slopes = np.array(r['coefficients'])
    return r['intercept'] + slopes.sum(), slopes

u0, U = response('B1_pu')
loading0, loading = response('line_loading_percent')
threshold = 1e6 * (bands['B1'][1] - u0)
assert np.isclose(threshold, 20.) and np.isclose(threshold, (u0 - bands['B1'][0])*1e6)
assert np.isclose(data['total_P_MW'], P.sum())

def constraints(task, tied):
    # Work in increments alpha_i - 1. A shared column enforces equal factors.
    S = np.eye(len(inputs))
    for pair in tied.split('/'):
        if pair == 'none':
            continue
        i,j = [inputs.index('L'+k) for k in pair]
        S[j] = S[i]
    S = S[:, S.any(axis=0)]
    rows = []
    rhs = []
    def add(a, lower, upper):
        v = np.asarray(a) @ S
        norm = np.max(np.abs(v))
        assert norm > 0
        rows.extend([v/norm, -v/norm])
        rhs.extend([upper/norm, -lower/norm])
    add(P, -eps, eps)
    if task == 'Transfer':
        for side, sign in [('decreasing', -1.), ('increasing', 1.)]:
            target = sign * data['transfer_MW']
            add(P*np.isin(inputs,data[side]), target-eps, target+eps)
    elif task in levels:
        lo, hi = levels[task]
        add(loading, lo-loading0, hi-loading0)
    if task != 'Maximum':
        for bus, (lo, hi) in bands.items():
            if bus != 'B1':
                base, slopes = response(bus + '_pu')
                add(slopes, lo-base, hi-base)
    return S, np.array(rows), np.array(rhs)

def extrema(task, tied):
    # Only B1's voltage band is removed. Every other target retains its interval.
    S,A,b = constraints(task, tied)
    w = 1e6 * (U @ S)
    results = [linprog(s*w, A_ub=A, b_ub=b, bounds=bounds, method='highs',
                       options=tol) for s in (1, -1)]
    if all(r.status == 2 for r in results):
        return None, None, None
    assert all(r.success for r in results)
    low, high = results[0].fun, -results[1].fun
    return low, high, max(0., low, -high)

def loading_ceiling():
    # Keep only the factor bounds, total demand and common factor for L1 and L2.
    S,A,b = constraints('Maximum', '12')
    r = linprog(-(loading @ S), A_ub=A, b_ub=b, bounds=bounds, method='highs', options=tol)
    assert r.success
    return loading0 - r.fun

pairs = ['12','13','14','23','24','34']
rules = ['none','13','24','13/24']
def calculate():
    results = {}
    with (HERE/'allocation_voltage.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['Task','Loads with a common factor within each pair',
                         'B1 minimum change (1e-6 p.u.)','B1 maximum change (1e-6 p.u.)',
                         'B1 minimum absolute change (1e-6 p.u.)','Locally feasible at 20'])
        for task, groups in [('Lower',['none']+pairs), ('Higher',['none']+pairs), ('Transfer',rules)]:
            for tied in groups:
                low,high,absmin = extrema(task, tied)
                results[task,tied]=absmin
                writer.writerow([task,tied,low,high,absmin,
                                 absmin is not None and absmin <= threshold])
    assert loading_ceiling() < levels['Lower'][0]
    print('Maximum line loading if L1 and L2 share a factor, with all voltage bounds removed',
          f'{loading_ceiling():.9f}%')
    print('Magnitudes of the exchange sensitivities (1e-6 p.u./MW)')
    for side in ('decreasing','increasing'):
        i,j = [inputs.index(k) for k in data[side]]
        print(side, 1e6*abs(U[i]/P[i] - U[j]/P[j]))
    return results

def plot(values):
    plt.rcParams.update({
        'font.family':'STIXGeneral', 'font.size':9.2, 'mathtext.fontset':'stix',
        'pdf.fonttype':42, 'ps.fonttype':42, 'axes.unicode_minus':True,
        'axes.linewidth':.6, 'xtick.direction':'out', 'ytick.direction':'out',
        'lines.solid_capstyle':'round', 'text.color':'#192429',
        'axes.labelcolor':'#192429', 'xtick.color':'#192429', 'ytick.color':'#192429'
    })
    width, height = 155, 67
    fig = plt.figure(figsize=(width/25.4, height/25.4), facecolor='white')
    ax = fig.add_axes([.110, .190, .419, .607])
    bx = fig.add_axes([.648, .190, .327, .607])
    blue, rust, black = '#145889','#ad4a12','#182b32'
    muted, faint = '#636e76', '#e4e9ec'
    def frame(axis, limit, ticks, rows, labels):
        axis.set(xlim=(0,limit),ylim=(-.57,rows-.43),xticks=ticks,
                 yticks=range(rows),yticklabels=labels[::-1])
        axis.tick_params(axis='y',length=0,pad=5.8,labelsize=9.6)
        axis.tick_params(axis='x',length=2.7,pad=3,labelsize=9.2,width=.6)
        axis.spines[['left','right','top']].set_visible(False)
        axis.spines['bottom'].set_color(muted)
        for t in ticks:
            if t != 20:
                axis.axvline(t, color=faint, linewidth=.55,zorder=0)
        axis.axvline(threshold,color='#525d64',linewidth=.93,ls=(0,(3,2.4)),zorder=1)
        axis.set_xlabel(r'Minimum $|\Delta U_{\mathrm{B1}}|$ ($10^{-6}$ p.u.)',labelpad=4.2,fontsize=9.7)
    frame(ax,85,[0,20,40,60,80],6,['L'+p[0]+'–L'+p[1] for p in pairs])
    ax.tick_params(axis='y',pad=14)
    frame(bx,30,[0,5,10,15,20,25,30],4,['None','L1–L3','L2–L4','Both pairs'])
    fig.text(.009,.948,'(a)   Line loading',fontweight='bold',fontsize=10.4,ha='left',va='center')
    fig.text(.562,.948,'(b)   Load transfer',fontweight='bold',fontsize=10.4,ha='left',va='center')
    style1=dict(marker='o',ms=5.5,mfc=blue,mec=blue,mew=.7,ls='none')
    style2=dict(marker='s',ms=5.0,mfc='white',mec=rust,mew=1.2,ls='none')
    style3=dict(marker='D',ms=5.1,mfc=black,mec=black,mew=.6,ls='none')
    def key(x,y,style,txt):
        fig.add_artist(Line2D([x],[y],transform=fig.transFigure,**style))
        fig.text(x+.016,y,txt,ha='left',va='center',fontsize=9.15)
    key(.021,.855,style1,'Lower target')
    key(.181,.855,style2,'Higher target')
    key(.577,.855,style3,'0.50 MW')
    fig.add_artist(Line2D([.768,.805],[.855,.855],color='#525d64',lw=.93,
                          ls=(0,(3,2.4)),transform=fig.transFigure))
    fig.text(.816,.855,'Voltage limit',ha='left',va='center',fontsize=9.15)
    for i,pair in enumerate(pairs):
        y = 5-i
        a,b = values['Lower',pair], values['Higher',pair]
        if a is None:
            assert b is None
            ax.text(24,y,'No local solution',fontsize=9.0,ha='left',va='center',style='italic',color=muted,
                    bbox=dict(boxstyle='square,pad=0.02',facecolor='white',edgecolor='none'))
            continue
        # Connecting segments span the two targets.
        ax.plot([a,b],[y,y],color='#acb6bd',lw=.85,zorder=1.5)
        ax.plot(a,y,zorder=3,clip_on=False,**style1)
        ax.plot(b,y,zorder=3,clip_on=False,**style2)
        def label(value,dx,dy,alignment,colour):
            txt=f'{value:.1f}' if abs(value)>.05 else '0'
            ax.annotate(txt,(value,y),xytext=(dx,dy),textcoords='offset points',
                        fontsize=8.8,color=colour,ha=alignment,va='center',
                        bbox=dict(boxstyle='square,pad=0.02',facecolor='white',edgecolor='none'))
        if a==0:
            label(a,-5,0,'right',blue)
            label(b,-5,0,'right',rust)
        else:
            label(a,-5,0,'right',blue)
            label(b,5,0,'left',rust)
    for i,rule in enumerate(rules):
        x,y = values['Transfer',rule],3-i
        bx.plot([0,x],[y,y],lw=1.1,color='#788e9a',zorder=1.5)
        bx.plot(x,y,zorder=3,clip_on=False,**style3)
        bx.annotate(f'{x:.3f}',(x,y),xytext=(6,0),textcoords='offset points',
                    fontsize=9.1,color=black,ha='left',va='center',
                    bbox=dict(boxstyle='square,pad=0.02',facecolor='white',edgecolor='none'))
    fig.savefig(HERE/'allocation_voltage.pdf', metadata={'CreationDate':None,'ModDate':None,
                'Title':'Minimum voltage deviations with proportional load allocation'})
    plt.close(fig)

if __name__ == '__main__':
    plot(calculate())
