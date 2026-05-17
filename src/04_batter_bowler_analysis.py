import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from pathlib import Path

BASE       = Path(__file__).parent.parent
PROCESSED  = BASE / 'data' / 'processed'
OUTPUT_DIR = BASE / 'outputs' / 'charts'
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Loading data...")
matches     = pd.read_csv(PROCESSED / 'matches.csv')
deliveries  = pd.read_csv(PROCESSED / 'deliveries.csv')
top_batters = pd.read_csv(PROCESSED / 'top_batters.csv')
top_bowlers = pd.read_csv(PROCESSED / 'top_bowlers.csv')

def era(season):
    s = int(str(season)[:4])
    if s <= 2012: return '2008-12'
    elif s <= 2018: return '2013-18'
    else: return '2019-25'

deliveries['era'] = deliveries['season'].apply(era)
print(f"matches: {matches.shape} | deliveries: {deliveries.shape}")

# ══════════════════════════════════════════════════════════════════════════════
# 1. BATTER STRIKE RATE vs AVERAGE BUBBLE CHART
# ══════════════════════════════════════════════════════════════════════════════
print("\n[1/4] Batter SR vs Average...")
fig, ax = plt.subplots(figsize=(12, 7))

ax.scatter(top_batters['strike_rate'], top_batters['average'],
           s=top_batters['runs'] / 50, alpha=0.7,
           color='#2a9d8f', edgecolors='white', linewidth=0.5)

for _, row in top_batters.iterrows():
    ax.annotate(row['batter'], (row['strike_rate'], row['average']),
                fontsize=7.5, alpha=0.85,
                xytext=(4, 2), textcoords='offset points')

ax.axvline(top_batters['strike_rate'].mean(), linestyle='--', color='gray', linewidth=1, label='Avg SR')
ax.axhline(top_batters['average'].dropna().mean(), linestyle='--', color='#e76f51', linewidth=1, label='Avg Avg')
ax.set_xlabel('Strike Rate', fontsize=12)
ax.set_ylabel('Batting Average', fontsize=12)
ax.set_title('Top Batters — Strike Rate vs Average\n(Bubble size = Total Runs)', fontweight='bold')
ax.legend()
plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'batter_sr_vs_avg.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved batter_sr_vs_avg.png")

# ══════════════════════════════════════════════════════════════════════════════
# 2. BOWLER ECONOMY vs WICKETS BUBBLE CHART
# ══════════════════════════════════════════════════════════════════════════════
print("\n[2/4] Bowler Economy vs Wickets...")
fig, ax = plt.subplots(figsize=(12, 7))

ax.scatter(top_bowlers['economy'], top_bowlers['wickets'],
           s=top_bowlers['overs'] / 2, alpha=0.7,
           color='#e76f51', edgecolors='white', linewidth=0.5)

for _, row in top_bowlers.iterrows():
    ax.annotate(row['bowler'], (row['economy'], row['wickets']),
                fontsize=7.5, alpha=0.85,
                xytext=(4, 2), textcoords='offset points')

ax.axvline(top_bowlers['economy'].mean(), linestyle='--', color='gray', linewidth=1, label='Avg Economy')
ax.axhline(top_bowlers['wickets'].mean(), linestyle='--', color='#2a9d8f', linewidth=1, label='Avg Wickets')
ax.set_xlabel('Economy Rate', fontsize=12)
ax.set_ylabel('Total Wickets', fontsize=12)
ax.set_title('Top Bowlers — Economy vs Wickets\n(Bubble size = Overs bowled)', fontweight='bold')
ax.legend()
plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'bowler_economy_vs_wickets.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved bowler_economy_vs_wickets.png")

# ══════════════════════════════════════════════════════════════════════════════
# 3. DEATH OVER CLUTCH STATS
# ══════════════════════════════════════════════════════════════════════════════
print("\n[3/4] Death over clutch stats...")
death = deliveries[deliveries['phase'] == 'Death'].copy()

# Clutch batters
clutch_bat = death.groupby('batter').agg(
    death_runs  = ('runs_batter', 'sum'),
    death_balls = ('runs_batter', 'count'),
).reset_index()
clutch_bat['death_sr'] = clutch_bat['death_runs'] / clutch_bat['death_balls'] * 100
clutch_bat = clutch_bat[clutch_bat['death_balls'] >= 100].sort_values('death_sr', ascending=False).head(15)

fig, ax = plt.subplots(figsize=(11, 6))
bars = ax.barh(clutch_bat['batter'], clutch_bat['death_sr'], color='#264653')
ax.set_title('Death Over Strike Rate (min 100 balls faced)', fontweight='bold')
ax.set_xlabel('Strike Rate')
for bar, val in zip(bars, clutch_bat['death_sr']):
    ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2,
            f'{val:.1f}', va='center', fontsize=9)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'clutch_batters_death.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved clutch_batters_death.png")

# Clutch bowlers
clutch_bowl = death.groupby('bowler').agg(
    death_runs  = ('runs_total', 'sum'),
    death_balls = ('runs_total', 'count'),
    death_wkts  = ('is_wicket', 'sum'),
).reset_index()
clutch_bowl['death_economy'] = clutch_bowl['death_runs'] / (clutch_bowl['death_balls'] / 6)
clutch_bowl = clutch_bowl[clutch_bowl['death_balls'] >= 60].sort_values('death_economy').head(15)

fig, ax = plt.subplots(figsize=(11, 6))
bars = ax.barh(clutch_bowl['bowler'], clutch_bowl['death_economy'], color='#e76f51')
ax.set_title('Death Over Economy (min 60 balls bowled)', fontweight='bold')
ax.set_xlabel('Economy Rate')
for bar, val in zip(bars, clutch_bowl['death_economy']):
    ax.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height() / 2,
            f'{val:.2f}', va='center', fontsize=9)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'clutch_bowlers_death.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved clutch_bowlers_death.png")

# ══════════════════════════════════════════════════════════════════════════════
# 4. CAREER ARC — TOP 5 BATTERS
# ══════════════════════════════════════════════════════════════════════════════
print("\n[4/4] Career arc...")
top5   = top_batters.head(5)['batter'].tolist()
career = deliveries[deliveries['batter'].isin(top5)].copy()
career['season_year'] = career['season'].astype(str).str[:4].astype(int)
career_arc = career.groupby(['batter', 'season_year'])['runs_batter'].sum().reset_index()

fig, ax = plt.subplots(figsize=(13, 6))
colors = ['#e76f51', '#2a9d8f', '#264653', '#e9c46a', '#457b9d']
for batter, color in zip(top5, colors):
    d = career_arc[career_arc['batter'] == batter]
    ax.plot(d['season_year'], d['runs_batter'], marker='o', label=batter,
            color=color, linewidth=2.2, markersize=6)

ax.set_title('Career Run Arc — Top 5 IPL Batters', fontweight='bold')
ax.set_xlabel('Season')
ax.set_ylabel('Runs')
ax.legend()
ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'career_arc_batters.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved career_arc_batters.png")

# Save CSVs
clutch_bat.to_csv(PROCESSED / 'clutch_batters.csv', index=False)
clutch_bowl.to_csv(PROCESSED / 'clutch_bowlers.csv', index=False)
career_arc.to_csv(PROCESSED / 'career_arc.csv', index=False)
print("  Saved clutch_batters.csv, clutch_bowlers.csv, career_arc.csv")

print("\n✅ 04_batter_bowler_analysis.py done!")
