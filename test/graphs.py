"""Regenerates every graph in report/graphs from results.csv and results_grid.csv.
Run from the repo root:  python report/make_graphs.py
Needs: pandas, matplotlib"""
import os
import pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

os.makedirs('report/graphs', exist_ok=True)
d = pd.read_csv('results.csv'); g = pd.read_csv('results_grid.csv')
pairs = [(2, 0), (3, 0), (3, 1), (4, 1), (4, 2)]
labels = [f"Q={q}\nCS={c}" for q, c in pairs]
col = {'SJF': '#1f77b4', 'ACS': '#d62728', 'RR': '#7f7f7f'}

# 1) per test case: avg waiting / turnaround for each (Q, CS) pair
for tc in ['TC1', 'TC2', 'TC3', 'TC4', 'TC5']:
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    for a, m, t in zip(ax, ['avgWaiting', 'avgTurnaround'], ['Average Waiting Time', 'Average Turnaround Time']):
        for s in ['SJF', 'ACS', 'RR']:
            v = [d[(d.testcase == tc) & (d.scheduler == s) & (d.Q == q) & (d.CS == c)][m].iloc[0] for q, c in pairs]
            a.plot(range(5), v, marker='o', color=col[s], ls='--' if s == 'RR' else '-',
                   label='Plain RR (baseline)' if s == 'RR' else s)
        a.set_xticks(range(5)); a.set_xticklabels(labels, fontsize=8)
        a.set_title(f"{tc}: {t}"); a.set_ylabel('time units'); a.grid(alpha=.3)
    ax[0].legend(fontsize=8); plt.tight_layout(); plt.savefig(f'report/graphs/{tc}_pairs.png', dpi=150); plt.close()

# 2) relation between Q and CS (ACS): one curve per CS value
for tc in ['TC1', 'TC2', 'TC3', 'TC4']:
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    for a, m, t in zip(ax, ['avgWaiting', 'avgTurnaround'], ['Avg Waiting', 'Avg Turnaround']):
        for c in range(4):
            x = g[(g.testcase == tc) & (g.scheduler == 'ACS') & (g.CS == c)]
            a.plot(x.Q, x[m], marker='o', label=f'CS={c}')
        a.set_xlabel('Time quantum Q'); a.set_ylabel('time units')
        a.set_title(f"ACS {tc}: {t} vs Q"); a.grid(alpha=.3)
    ax[0].legend(fontsize=8); plt.tight_layout(); plt.savefig(f'report/graphs/{tc}_ACS_Q_vs_CS.png', dpi=150); plt.close()

# 3) effect of Tier 2 demotion: ACS vs plain Round Robin (Q=3, CS=1)
x = d[(d.Q == 3) & (d.CS == 1) & (d.scheduler.isin(['ACS', 'RR']))]
fig, ax = plt.subplots(1, 3, figsize=(11, 3.6))
for a, m, t in zip(ax, ['avgResponse', 'cpuUtil', 'contextSwitches'], ['Avg Response Time', 'CPU Utilization (%)', 'Context switches']):
    p = x.pivot(index='testcase', columns='scheduler', values=m)
    p[['ACS', 'RR']].plot.bar(ax=a, color=[col['ACS'], col['RR']], rot=0)
    a.set_title(t); a.set_xlabel(''); a.grid(alpha=.3, axis='y')
plt.suptitle('Effect of Tier 2 demotion (ACS) vs plain Round Robin, Q=3, CS=1', fontsize=10)
plt.tight_layout(); plt.savefig('report/graphs/demotion_effect.png', dpi=150); plt.close()
print('graphs written to report/graphs')
