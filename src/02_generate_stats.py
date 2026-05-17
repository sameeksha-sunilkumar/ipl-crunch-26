import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # no GUI, saves directly to file
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

os.chdir(r'C:\Users\DELL\ipl-crunch-26')

OUTPUT_DIR = Path('outputs/charts')
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED  = Path('data/processed')

print("Loading data...")
matches    = pd.read_csv(PROCESSED/'matches.csv')
deliveries = pd.read_csv(PROCESSED/'deliveries.csv',
                         usecols=['match_id','season','batting_team','bowling_team',
                                  'phase','batter','bowler','runs_batter','runs_total',
                                  'is_wicket','dismissed_player','extras_wides'])
print(f"matches: {matches.shape} | deliveries: {deliveries.shape}")

# ── Era helper ─────────────────────────────────────────────────────────────
def era(season):
    s = int(str(season)[:4])
    if s <= 2012: return '2008-12'
    elif s <= 2018: return '2013-18'
    else: return '2019-25'

matches['era'] = matches['season'].apply(era)

# ══════════════════════════════════════════════════════════════════════════════
# 1. TOSS ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
print("\n[1/6] Toss analysis...")
valid = matches.dropna(subset=['toss_win_match_win']).copy()
print(f"  Overall toss win rate: {valid['toss_win_match_win'].mean()*100:.1f}%")

era_order = ['2008-12','2013-18','2019-25']
era_toss  = valid.groupby('era')['toss_win_match_win'].mean()*100
era_toss  = era_toss.reindex(era_order)

fig, ax = plt.subplots(figsize=(8,5))
ax.bar(era_toss.index, era_toss.values, color=['#e76f51','#2a9d8f','#264653'])
ax.axhline(50, linestyle='--', color='gray')
ax.set_title('Toss Win → Match Win % by Era', fontweight='bold')
ax.set_ylabel('Win %'); ax.set_ylim(40,65)
for bar, val in zip(ax.patches, era_toss.values):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.5,
            f'{val:.1f}%', ha='center')
plt.tight_layout()
plt.savefig(OUTPUT_DIR/'toss_analysis.png', dpi=100)
plt.close()
print("  Saved toss_analysis.png")

# ══════════════════════════════════════════════════════════════════════════════
# 2. PHASE IMPACT
# ══════════════════════════════════════════════════════════════════════════════
print("\n[2/6] Phase impact...")
del_m = deliveries[['match_id','batting_team','phase','runs_total']].copy()
del_m = del_m.merge(matches[['match_id','winner']], on='match_id', how='left')
del_m['batting_won'] = (del_m['batting_team'] == del_m['winner']).astype(int)

phase_runs = del_m.groupby(['match_id','phase','batting_won'])['runs_total'].sum().reset_index()
phase_summary = phase_runs.groupby(['phase','batting_won'])['runs_total'].mean().unstack()
phase_summary.columns = ['Lost','Won']
phase_summary = phase_summary.reindex(['Powerplay','Middle','Death'])
phase_summary.to_csv(PROCESSED/'phase_summary.csv')

fig, ax = plt.subplots(figsize=(9,5))
x = np.arange(3); w = 0.35
phases = ['Powerplay','Middle','Death']
ax.bar(x-w/2, phase_summary.loc[phases,'Won'],  w, label='Winners', color='#2a9d8f')
ax.bar(x+w/2, phase_summary.loc[phases,'Lost'], w, label='Losers',  color='#e76f51')
ax.set_xticks(x); ax.set_xticklabels(phases, fontsize=12)
ax.set_ylabel('Avg Runs')
ax.set_title('Avg Runs per Phase — Winners vs Losers', fontweight='bold')
ax.legend(); plt.tight_layout()
plt.savefig(OUTPUT_DIR/'phase_impact.png', dpi=100)
plt.close()
print("  Saved phase_impact.png")

# Phase run diff per match
phase_diff = phase_runs.pivot_table(
    index=['match_id','phase'], columns='batting_won', values='runs_total'
).reset_index()
phase_diff.columns = ['match_id','phase','loser_runs','winner_runs']
phase_diff['run_diff'] = phase_diff['winner_runs'] - phase_diff['loser_runs']
phase_diff.to_csv(PROCESSED/'phase_run_diff.csv', index=False)
print("  Saved phase_run_diff.csv")

# ══════════════════════════════════════════════════════════════════════════════
# 3. TOP BATTERS
# ══════════════════════════════════════════════════════════════════════════════
print("\n[3/6] Batter stats...")
batter_stats = deliveries.groupby('batter').agg(
    runs    = ('runs_batter','sum'),
    balls   = ('runs_batter','count'),
    fours   = ('runs_batter', lambda x: (x==4).sum()),
    sixes   = ('runs_batter', lambda x: (x==6).sum()),
    innings = ('match_id','nunique'),
).reset_index()

dismissals = (deliveries[deliveries['dismissed_player'].notna()]
              .groupby('dismissed_player').size()
              .reset_index(name='dismissals')
              .rename(columns={'dismissed_player':'batter'}))

batter_stats = batter_stats.merge(dismissals, on='batter', how='left')
batter_stats['dismissals']  = batter_stats['dismissals'].fillna(1)
batter_stats['average']     = (batter_stats['runs'] / batter_stats['dismissals']).round(2)
batter_stats['strike_rate'] = (batter_stats['runs'] / batter_stats['balls'] * 100).round(2)

top_batters = (batter_stats[batter_stats['innings'] >= 20]
               .sort_values('runs', ascending=False).head(20))

batter_stats.to_csv(PROCESSED/'batter_stats.csv', index=False)
top_batters.to_csv(PROCESSED/'top_batters.csv', index=False)
print("  Saved batter_stats.csv, top_batters.csv")

# ══════════════════════════════════════════════════════════════════════════════
# 4. TOP BOWLERS
# ══════════════════════════════════════════════════════════════════════════════
print("\n[4/6] Bowler stats...")
bowler_stats = deliveries.groupby('bowler').agg(
    runs_conceded = ('runs_total','sum'),
    balls_bowled  = ('runs_total','count'),
    wickets       = ('is_wicket','sum'),
).reset_index()

bowler_stats['overs']   = (bowler_stats['balls_bowled'] / 6).round(1)
bowler_stats['economy'] = (bowler_stats['runs_conceded'] / bowler_stats['overs']).round(2)
bowler_stats['average'] = (bowler_stats['runs_conceded'] / bowler_stats['wickets'].replace(0,np.nan)).round(2)
bowler_stats['SR']      = (bowler_stats['balls_bowled'] / bowler_stats['wickets'].replace(0,np.nan)).round(2)

top_bowlers = (bowler_stats[bowler_stats['balls_bowled'] >= 200]
               .sort_values('wickets', ascending=False).head(20))

bowler_stats.to_csv(PROCESSED/'bowler_stats.csv', index=False)
top_bowlers.to_csv(PROCESSED/'top_bowlers.csv', index=False)
print("  Saved bowler_stats.csv, top_bowlers.csv")

# ══════════════════════════════════════════════════════════════════════════════
# 5. CLUTCH STATS (Death overs)
# ══════════════════════════════════════════════════════════════════════════════
print("\n[5/6] Clutch stats...")
death = deliveries[deliveries['phase'] == 'Death'].copy()

clutch_bat = death.groupby('batter').agg(
    death_runs  = ('runs_batter','sum'),
    death_balls = ('runs_batter','count'),
).reset_index()
clutch_bat['death_sr'] = (clutch_bat['death_runs'] / clutch_bat['death_balls'] * 100).round(2)
clutch_bat = clutch_bat[clutch_bat['death_balls'] >= 80].sort_values('death_sr', ascending=False).head(15)
clutch_bat.to_csv(PROCESSED/'clutch_batters.csv', index=False)

clutch_bowl = death.groupby('bowler').agg(
    death_runs  = ('runs_total','sum'),
    death_balls = ('runs_total','count'),
    death_wkts  = ('is_wicket','sum'),
).reset_index()
clutch_bowl['death_economy'] = (clutch_bowl['death_runs'] / (clutch_bowl['death_balls']/6)).round(2)
clutch_bowl = clutch_bowl[clutch_bowl['death_balls'] >= 60].sort_values('death_economy').head(15)
clutch_bowl.to_csv(PROCESSED/'clutch_bowlers.csv', index=False)

# Career arc top 5
top5 = top_batters.head(5)['batter'].tolist()
career = deliveries[deliveries['batter'].isin(top5)].copy()
career['season_year'] = career['season'].astype(str).str[:4].astype(int)
career_arc = career.groupby(['batter','season_year'])['runs_batter'].sum().reset_index()
career_arc.to_csv(PROCESSED/'career_arc.csv', index=False)
print("  Saved clutch_batters.csv, clutch_bowlers.csv, career_arc.csv")

# ══════════════════════════════════════════════════════════════════════════════
# 6. HOME ADVANTAGE DECAY
# ══════════════════════════════════════════════════════════════════════════════
print("\n[6/6] Home advantage...")
HOME_CITY = {
    'Mumbai Indians':'Mumbai',
    'Chennai Super Kings':'Chennai',
    'Royal Challengers Bangalore':'Bangalore',
    'Royal Challengers Bengaluru':'Bangalore',
    'Kolkata Knight Riders':'Kolkata',
    'Delhi Capitals':'Delhi',
    'Delhi Daredevils':'Delhi',
    'Sunrisers Hyderabad':'Hyderabad',
    'Rajasthan Royals':'Jaipur',
    'Punjab Kings':'Mohali',
    'Kings XI Punjab':'Mohali',
    'Lucknow Super Giants':'Lucknow',
    'Gujarat Titans':'Ahmedabad',
    'Deccan Chargers':'Hyderabad',
    'Pune Warriors':'Pune',
    'Rising Pune Supergiant':'Pune',
    'Rising Pune Supergiants':'Pune',
    'Gujarat Lions':'Rajkot',
}

valid_h = matches.dropna(subset=['winner','city']).copy()

def is_home(team, city):
    home = HOME_CITY.get(team,'')
    return 1 if home and home.lower() in str(city).lower() else 0

valid_h['t1_home'] = valid_h.apply(lambda r: is_home(r['team1'], r['city']), axis=1)
valid_h['t2_home'] = valid_h.apply(lambda r: is_home(r['team2'], r['city']), axis=1)

def home_won(row):
    if row['winner'] == row['team1']: return row['t1_home']
    if row['winner'] == row['team2']: return row['t2_home']
    return np.nan

valid_h['home_won']      = valid_h.apply(home_won, axis=1)
valid_h['had_home_team'] = ((valid_h['t1_home']==1) | (valid_h['t2_home']==1)).astype(int)

home_matches = valid_h[(valid_h['had_home_team']==1)].dropna(subset=['home_won'])
home_matches['season_year'] = home_matches['season'].astype(str).str[:4].astype(int)

season_home = home_matches.groupby('season_year').agg(
    total=('home_won','count'), wins=('home_won','sum')
).reset_index()
season_home['home_win_pct'] = (season_home['wins'] / season_home['total'] * 100).round(1)
season_home.to_csv(PROCESSED/'home_advantage_by_season.csv', index=False)

# Team level
records = []
for _, row in home_matches.iterrows():
    for tc in ['team1','team2']:
        records.append({
            'team': row[tc],
            'is_home': row[f't{"1" if tc=="team1" else "2"}_home'],
            'won': 1 if row['winner']==row[tc] else 0
        })
rec_df = pd.DataFrame(records)
team_home = rec_df.groupby(['team','is_home']).agg(
    matches=('won','count'), wins=('won','sum')
).reset_index()
team_home['win_pct'] = (team_home['wins'] / team_home['matches'] * 100).round(1)
team_pivot = team_home.pivot(index='team', columns='is_home', values='win_pct').reset_index()
team_pivot.columns = ['team','away_win_pct','home_win_pct']
team_pivot['home_advantage'] = (team_pivot['home_win_pct'] - team_pivot['away_win_pct']).round(1)
team_pivot = team_pivot.dropna().sort_values('home_advantage', ascending=False)
team_pivot.to_csv(PROCESSED/'home_advantage_by_team.csv', index=False)

# Chart
fig, axes = plt.subplots(1,2, figsize=(14,5))
ax = axes[0]
ax.fill_between(season_home['season_year'], season_home['home_win_pct'], alpha=0.2, color='#2a9d8f')
ax.plot(season_home['season_year'], season_home['home_win_pct'],
        color='#2a9d8f', marker='o', linewidth=2)
ax.axhline(50, linestyle='--', color='gray')
z = np.polyfit(season_home['season_year'], season_home['home_win_pct'], 1)
p = np.poly1d(z)
ax.plot(season_home['season_year'], p(season_home['season_year']),
        color='#e76f51', linestyle='--', linewidth=2, label=f'Trend ({z[0]:.2f}%/yr)')
ax.set_title('Home Win % Per Season', fontweight='bold')
ax.set_ylabel('Home Win %'); ax.legend()

ax2 = axes[1]
colors = ['#264653','#2a9d8f','#e9c46a']
era_labels = ['2008-12','2013-18','2019-25']
home_matches2 = home_matches.copy()
home_matches2['era'] = home_matches2['season_year'].apply(
    lambda y: '2008-12' if y<=2012 else ('2013-18' if y<=2018 else '2019-25'))
era_home = home_matches2.groupby('era').agg(
    total=('home_won','count'), wins=('home_won','sum')
).reset_index()
era_home['pct'] = era_home['wins']/era_home['total']*100
era_home = era_home.set_index('era').reindex(era_labels)
bars = ax2.bar(era_home.index, era_home['pct'], color=colors)
ax2.axhline(50, linestyle='--', color='gray')
ax2.set_title('Home Win % by Era', fontweight='bold')
ax2.set_ylabel('Home Win %'); ax2.set_ylim(40,70)
for bar, val in zip(bars, era_home['pct']):
    ax2.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.5,
             f'{val:.1f}%', ha='center', fontweight='bold')
plt.tight_layout()
plt.savefig(OUTPUT_DIR/'home_ground_decay.png', dpi=100)
plt.close()
print("  Saved home_ground_decay.png, home_advantage_by_season.csv, home_advantage_by_team.csv")

# ══════════════════════════════════════════════════════════════════════════════
# MATCHUP MATRIX (lightweight version)
# ══════════════════════════════════════════════════════════════════════════════
print("\nBuilding matchup matrix (may take 1-2 min)...")
legal = deliveries[deliveries['extras_wides']==0].copy()
legal['is_boundary'] = legal['runs_batter'].isin([4,6]).astype(int)
legal['is_dot']      = (legal['runs_batter']==0).astype(int)

matchup = legal.groupby(['batter','bowler']).agg(
    balls      = ('runs_batter','count'),
    runs       = ('runs_batter','sum'),
    wickets    = ('is_wicket','sum'),
    boundaries = ('is_boundary','sum'),
    dots       = ('is_dot','sum'),
).reset_index()

matchup = matchup[matchup['balls'] >= 12].copy()
matchup['SR']             = (matchup['runs']/matchup['balls']*100).round(1)
matchup['dismissal_rate'] = (matchup['wickets']/matchup['balls']*100).round(2)
matchup['boundary_pct']   = (matchup['boundaries']/matchup['balls']*100).round(1)
matchup['dot_pct']        = (matchup['dots']/matchup['balls']*100).round(1)
matchup.to_csv(PROCESSED/'matchup_matrix.csv', index=False)
print("  Saved matchup_matrix.csv")

print("\n✅ ALL DONE!")
print(f"   Charts  → {OUTPUT_DIR}")
print(f"   CSVs    → {PROCESSED}")
print("\nFiles ready for Power BI:")
for f in sorted(PROCESSED.glob('*.csv')):
    print(f"   {f.name}")