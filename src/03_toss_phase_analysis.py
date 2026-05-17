import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

BASE       = Path(__file__).parent.parent
PROCESSED  = BASE / 'data' / 'processed'
OUTPUT_DIR = BASE / 'outputs' / 'charts'
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Loading data...")
matches    = pd.read_csv(PROCESSED / 'matches.csv')
deliveries = pd.read_csv(PROCESSED / 'deliveries.csv')
print(f"matches: {matches.shape} | deliveries: {deliveries.shape}")

def era(season):
    s = int(str(season)[:4])
    if s <= 2012: return '2008-12'
    elif s <= 2018: return '2013-18'
    else: return '2019-25'

matches['era']    = matches['season'].apply(era)
deliveries['era'] = deliveries['season'].apply(era)

# ══════════════════════════════════════════════════════════════════════════════
# 1. TOSS DECISION PREFERENCE BY ERA
# ══════════════════════════════════════════════════════════════════════════════
print("\n[1/3] Toss decision by era...")
decision_era     = matches.groupby(['era', 'toss_decision']).size().unstack(fill_value=0)
decision_era_pct = decision_era.div(decision_era.sum(axis=1), axis=0) * 100

fig, ax = plt.subplots(figsize=(9, 5))
decision_era_pct.plot(kind='bar', ax=ax, color=['#e76f51', '#2a9d8f'], edgecolor='white')
ax.set_title('Toss Decision Preference by Era', fontweight='bold')
ax.set_ylabel('% of matches')
ax.set_xlabel('')
ax.legend(title='Decision')
ax.tick_params(axis='x', rotation=0)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'toss_decision_era.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved toss_decision_era.png")

# ══════════════════════════════════════════════════════════════════════════════
# 2. TOSS WIN → MATCH WIN % BY ERA & DECISION
# ══════════════════════════════════════════════════════════════════════════════
print("\n[2/3] Toss win rate by era & decision...")
valid = matches.dropna(subset=['toss_win_match_win']).copy()
valid['era'] = valid['season'].apply(era)

grid = valid.groupby(['era', 'toss_decision'])['toss_win_match_win'].mean() * 100
grid = grid.unstack()

fig, ax = plt.subplots(figsize=(9, 5))
grid.plot(kind='bar', ax=ax, color=['#264653', '#e9c46a'], edgecolor='white')
ax.axhline(50, linestyle='--', color='gray', linewidth=1)
ax.set_title('Toss Win → Match Win % by Era & Decision', fontweight='bold')
ax.set_ylabel('Win %')
ax.set_xlabel('')
ax.set_ylim(40, 65)
ax.legend(title='Toss Decision')
ax.tick_params(axis='x', rotation=0)
for bar in ax.patches:
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
            f'{bar.get_height():.1f}%', ha='center', fontsize=9)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'toss_era_decision.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved toss_era_decision.png")

# ══════════════════════════════════════════════════════════════════════════════
# 3. PHASE RUN DIFFERENTIAL — VIOLIN PLOT
# ══════════════════════════════════════════════════════════════════════════════
print("\n[3/3] Phase run differential...")
del_m = deliveries.merge(matches[['match_id', 'winner']], on='match_id', how='left')
del_m['batting_won'] = (del_m['batting_team'] == del_m['winner']).astype(int)

phase_match = del_m.groupby(['match_id', 'inning', 'phase', 'batting_won'])['runs_total'].sum().reset_index()

winners_phase = phase_match[phase_match['batting_won'] == 1].groupby(['match_id', 'phase'])['runs_total'].sum()
losers_phase  = phase_match[phase_match['batting_won'] == 0].groupby(['match_id', 'phase'])['runs_total'].sum()

phase_diff = (winners_phase - losers_phase).reset_index()
phase_diff.columns = ['match_id', 'phase', 'run_diff']

phase_summary = phase_diff.groupby('phase')['run_diff'].agg(['mean', 'median', 'std']).round(2)
phase_summary = phase_summary.reindex(['Powerplay', 'Middle', 'Death'])
print(phase_summary)

fig, ax = plt.subplots(figsize=(10, 6))
order  = ['Powerplay', 'Middle', 'Death']
colors = ['#457b9d', '#2a9d8f', '#e76f51']

for i, (phase, color) in enumerate(zip(order, colors)):
    data  = phase_diff[phase_diff['phase'] == phase]['run_diff'].dropna()
    parts = ax.violinplot(data, positions=[i], showmedians=True, showmeans=False)
    for pc in parts['bodies']:
        pc.set_facecolor(color)
        pc.set_alpha(0.7)
    parts['cmedians'].set_color('white')

ax.axhline(0, linestyle='--', color='gray', linewidth=1)
ax.set_xticks([0, 1, 2])
ax.set_xticklabels(order, fontsize=12)
ax.set_ylabel('Run Differential (Winner − Loser)')
ax.set_title('Phase Run Differential Distribution — Winners vs Losers', fontweight='bold')
plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'phase_swing_violin.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved phase_swing_violin.png")

# Save CSVs
phase_diff.to_csv(PROCESSED / 'phase_run_diff.csv', index=False)
phase_match.to_csv(PROCESSED / 'phase_match_runs.csv', index=False)
print("  Saved phase_run_diff.csv, phase_match_runs.csv")

print("\n✅ 03_toss_phase_analysis.py done!")
