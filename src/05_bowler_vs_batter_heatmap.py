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

print("Loading deliveries...")
deliveries = pd.read_csv(PROCESSED / 'deliveries.csv')
print(f"deliveries: {deliveries.shape}")

# ══════════════════════════════════════════════════════════════════════════════
# BUILD MATCHUP TABLE
# ══════════════════════════════════════════════════════════════════════════════
print("\nBuilding matchup table (may take 1-2 min)...")
legal = deliveries[deliveries['extras_wides'] == 0].copy()
legal['is_boundary'] = legal['runs_batter'].isin([4, 6]).astype(int)
legal['is_dot']      = (legal['runs_batter'] == 0).astype(int)

matchup = legal.groupby(['batter', 'bowler']).agg(
    balls      = ('runs_batter', 'count'),
    runs       = ('runs_batter', 'sum'),
    wickets    = ('is_wicket', 'sum'),
    boundaries = ('is_boundary', 'sum'),
    dots       = ('is_dot', 'sum'),
).reset_index()

matchup['economy']        = matchup['runs'] / (matchup['balls'] / 6)
matchup['dismissal_rate'] = matchup['wickets'] / matchup['balls'] * 100
matchup['boundary_pct']   = matchup['boundaries'] / matchup['balls'] * 100
matchup['dot_pct']        = matchup['dots'] / matchup['balls'] * 100
matchup['SR']             = matchup['runs'] / matchup['balls'] * 100

matchup_filtered = matchup[matchup['balls'] >= 12].copy()
print(f"Matchup pairs with ≥12 balls: {len(matchup_filtered)}")

# ══════════════════════════════════════════════════════════════════════════════
# SELECT TOP BATTERS & BOWLERS FOR HEATMAP
# ══════════════════════════════════════════════════════════════════════════════
top_batters = (
    deliveries.groupby('batter')['runs_batter'].sum()
    .sort_values(ascending=False).head(20).index.tolist()
)
top_bowlers = (
    deliveries.groupby('bowler')['is_wicket'].sum()
    .sort_values(ascending=False).head(20).index.tolist()
)

heat_data = matchup_filtered[
    matchup_filtered['batter'].isin(top_batters) &
    matchup_filtered['bowler'].isin(top_bowlers)
].copy()
print(f"Heatmap pairs: {len(heat_data)}")

# ══════════════════════════════════════════════════════════════════════════════
# HELPER: PIVOT + PLOT HEATMAP
# ══════════════════════════════════════════════════════════════════════════════
def plot_heatmap(metric, title, cmap, figname):
    pivot = heat_data.pivot_table(index='batter', columns='bowler', values=metric)
    pivot = pivot.dropna(thresh=3, axis=0).dropna(thresh=3, axis=1)

    fig, ax = plt.subplots(figsize=(16, 10))
    sns.heatmap(
        pivot, annot=True, fmt='.1f', cmap=cmap, linewidths=0.5,
        linecolor='#1a1a1a', ax=ax, cbar_kws={'shrink': 0.6},
        annot_kws={'size': 8}
    )
    ax.set_title(title, fontsize=15, fontweight='bold', pad=16)
    ax.set_xlabel('Bowler', fontsize=11)
    ax.set_ylabel('Batter', fontsize=11)
    ax.tick_params(axis='x', rotation=45, labelsize=8)
    ax.tick_params(axis='y', rotation=0, labelsize=8)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / figname, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  Saved {figname}")

# ══════════════════════════════════════════════════════════════════════════════
# HEATMAP 1: STRIKE RATE
# ══════════════════════════════════════════════════════════════════════════════
print("\n[1/3] Strike rate heatmap...")
plot_heatmap(
    'SR',
    'Batter Strike Rate vs Bowler — Top 20 × Top 20 (min 12 balls)',
    'RdYlGn',
    'matchup_strike_rate.png'
)

# ══════════════════════════════════════════════════════════════════════════════
# HEATMAP 2: DISMISSAL RATE
# ══════════════════════════════════════════════════════════════════════════════
print("\n[2/3] Dismissal rate heatmap...")
plot_heatmap(
    'dismissal_rate',
    'Dismissal Rate per 100 Balls — Bowler vs Batter',
    'Reds',
    'matchup_dismissal_rate.png'
)

# ══════════════════════════════════════════════════════════════════════════════
# HEATMAP 3: DOT BALL %
# ══════════════════════════════════════════════════════════════════════════════
print("\n[3/3] Dot ball % heatmap...")
plot_heatmap(
    'dot_pct',
    'Dot Ball % — Bowler Containment vs Each Batter',
    'Blues',
    'matchup_dot_pct.png'
)

# ══════════════════════════════════════════════════════════════════════════════
# EXTREME MATCHUPS PRINTOUT
# ══════════════════════════════════════════════════════════════════════════════
print("\n=== BOWLER DOMINANT MATCHUPS (SR < 80, ≥18 balls) ===")
dominated = matchup_filtered[
    (matchup_filtered['SR'] < 80) & (matchup_filtered['balls'] >= 18)
].sort_values('SR').head(15)
print(dominated[['batter', 'bowler', 'balls', 'runs', 'wickets', 'SR', 'dot_pct']].to_string(index=False))

print("\n=== BATTER DOMINANT MATCHUPS (SR > 180, ≥18 balls) ===")
dominated2 = matchup_filtered[
    (matchup_filtered['SR'] > 180) & (matchup_filtered['balls'] >= 18)
].sort_values('SR', ascending=False).head(15)
print(dominated2[['batter', 'bowler', 'balls', 'runs', 'wickets', 'SR', 'boundary_pct']].to_string(index=False))

# Save full matchup table for PowerBI
matchup_filtered.to_csv(PROCESSED / 'matchup_matrix.csv', index=False)
print("\n  Saved matchup_matrix.csv")

print("\n✅ 05_bowler_vs_batter_heatmap.py done!")
