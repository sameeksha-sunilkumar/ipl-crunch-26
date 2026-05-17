import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from pathlib import Path

BASE       = Path(__file__).parent.parent
PROCESSED  = BASE / 'data' / 'processed'
OUTPUT_DIR = BASE / 'outputs' / 'charts'
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Loading matches...")
matches = pd.read_csv(PROCESSED / 'matches.csv')
print(f"matches: {matches.shape}")

# ══════════════════════════════════════════════════════════════════════════════
# FRANCHISE → HOME CITY MAPPING
# ══════════════════════════════════════════════════════════════════════════════
HOME_CITY = {
    'Mumbai Indians':               'Mumbai',
    'Chennai Super Kings':          'Chennai',
    'Royal Challengers Bangalore':  'Bangalore',
    'Royal Challengers Bengaluru':  'Bangalore',
    'Kolkata Knight Riders':        'Kolkata',
    'Delhi Capitals':               'Delhi',
    'Delhi Daredevils':             'Delhi',
    'Sunrisers Hyderabad':          'Hyderabad',
    'Rajasthan Royals':             'Jaipur',
    'Punjab Kings':                 'Mohali',
    'Kings XI Punjab':              'Mohali',
    'Lucknow Super Giants':         'Lucknow',
    'Gujarat Titans':               'Ahmedabad',
    'Deccan Chargers':              'Hyderabad',
    'Kochi Tuskers Kerala':         'Kochi',
    'Pune Warriors':                'Pune',
    'Rising Pune Supergiant':       'Pune',
    'Rising Pune Supergiants':      'Pune',
    'Gujarat Lions':                'Rajkot',
}

def is_home(row, team_col):
    team = row[team_col]
    city = str(row.get('city', '')).strip()
    home = HOME_CITY.get(team, '')
    return 1 if home and home.lower() in city.lower() else 0

def home_won(row):
    if row['winner'] == row['team1']: return row['team1_home']
    if row['winner'] == row['team2']: return row['team2_home']
    return np.nan

# ══════════════════════════════════════════════════════════════════════════════
# BUILD HOME MATCH FLAGS
# ══════════════════════════════════════════════════════════════════════════════
print("\nBuilding home flags...")
valid = matches.dropna(subset=['winner', 'city']).copy()
valid['team1_home'] = valid.apply(is_home, axis=1, team_col='team1')
valid['team2_home'] = valid.apply(is_home, axis=1, team_col='team2')
valid['home_won']   = valid.apply(home_won, axis=1)
valid['had_home_team'] = ((valid['team1_home'] == 1) | (valid['team2_home'] == 1)).astype(int)

home_matches = valid[valid['had_home_team'] == 1].dropna(subset=['home_won'])
home_matches = home_matches.copy()
home_matches['season_year'] = home_matches['season'].astype(str).str[:4].astype(int)
print(f"Matches with a home team: {len(home_matches)} / {len(valid)}")

# ══════════════════════════════════════════════════════════════════════════════
# HOME WIN % BY SEASON
# ══════════════════════════════════════════════════════════════════════════════
print("\nComputing season-level home win %...")
season_home = home_matches.groupby('season_year').agg(
    total = ('home_won', 'count'),
    wins  = ('home_won', 'sum')
).reset_index()
season_home['home_win_pct'] = season_home['wins'] / season_home['total'] * 100
print(season_home.to_string(index=False))

# ══════════════════════════════════════════════════════════════════════════════
# ERA-LEVEL SUMMARY
# ══════════════════════════════════════════════════════════════════════════════
def era_label(year):
    if year <= 2012: return '2008-12\nEarly'
    elif year <= 2018: return '2013-18\nMiddle'
    else: return '2019-25\nModern'

season_home['era'] = season_home['season_year'].apply(era_label)
era_home = season_home.groupby('era').agg(
    total = ('total', 'sum'),
    wins  = ('wins', 'sum')
).reset_index()
era_home['home_win_pct'] = era_home['wins'] / era_home['total'] * 100
era_home = era_home.set_index('era').reindex(['2008-12\nEarly', '2013-18\nMiddle', '2019-25\nModern'])
print("\nEra summary:")
print(era_home)

# ══════════════════════════════════════════════════════════════════════════════
# CHART 1 & 2: SEASON TREND + ERA BAR
# ══════════════════════════════════════════════════════════════════════════════
print("\n[1/3] Season trend + era bar chart...")
fig, axes = plt.subplots(1, 2, figsize=(15, 6))

ax = axes[0]
ax.fill_between(season_home['season_year'], season_home['home_win_pct'],
                alpha=0.25, color='#2a9d8f')
ax.plot(season_home['season_year'], season_home['home_win_pct'],
        color='#2a9d8f', marker='o', linewidth=2.5, markersize=7)
ax.axhline(50, linestyle='--', color='gray', linewidth=1, label='50% baseline')

z = np.polyfit(season_home['season_year'], season_home['home_win_pct'], 1)
p = np.poly1d(z)
ax.plot(season_home['season_year'], p(season_home['season_year']),
        color='#e76f51', linestyle='--', linewidth=2, label=f'Trend (slope={z[0]:.2f}%/yr)')

ax.set_title('Home Win % Per Season — IPL 2008–2025', fontweight='bold', fontsize=13)
ax.set_ylabel('Home Win %')
ax.set_xlabel('Season')
ax.set_ylim(30, 75)
ax.legend()
ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))

ax2 = axes[1]
colors = ['#264653', '#2a9d8f', '#e9c46a']
bars   = ax2.bar(era_home.index, era_home['home_win_pct'], color=colors, width=0.55, edgecolor='white')
ax2.axhline(50, linestyle='--', color='gray', linewidth=1)
ax2.set_title('Home Win % by Era', fontweight='bold', fontsize=13)
ax2.set_ylabel('Home Win %')
ax2.set_ylim(40, 70)
for bar, val in zip(bars, era_home['home_win_pct']):
    ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.8,
             f'{val:.1f}%', ha='center', fontweight='bold', fontsize=12)

plt.suptitle('IPL Home Ground Advantage Decay', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'home_ground_decay.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved home_ground_decay.png")

# ══════════════════════════════════════════════════════════════════════════════
# TEAM-LEVEL HOME vs AWAY WIN RATE
# ══════════════════════════════════════════════════════════════════════════════
print("\n[2/3] Team home advantage...")
records = []
for _, row in home_matches.iterrows():
    for team_col in ['team1', 'team2']:
        records.append({
            'team':    row[team_col],
            'is_home': row[f'{team_col}_home'],
            'won':     1 if row['winner'] == row[team_col] else 0
        })

rec_df    = pd.DataFrame(records)
team_home = rec_df.groupby(['team', 'is_home']).agg(
    matches = ('won', 'count'),
    wins    = ('won', 'sum')
).reset_index()
team_home['win_pct'] = team_home['wins'] / team_home['matches'] * 100

team_pivot = team_home.pivot(index='team', columns='is_home', values='win_pct').reset_index()
team_pivot.columns = ['team', 'away_win_pct', 'home_win_pct']
team_pivot['home_advantage'] = team_pivot['home_win_pct'] - team_pivot['away_win_pct']
team_pivot = team_pivot.dropna().sort_values('home_advantage', ascending=False)
print(team_pivot.round(1).to_string(index=False))

# ══════════════════════════════════════════════════════════════════════════════
# CHART 3: TEAM HOME ADVANTAGE BAR
# ══════════════════════════════════════════════════════════════════════════════
print("\n[3/3] Team home advantage chart...")
fig, ax = plt.subplots(figsize=(12, 7))
colors  = ['#2a9d8f' if v >= 0 else '#e76f51' for v in team_pivot['home_advantage']]
ax.barh(team_pivot['team'], team_pivot['home_advantage'], color=colors)
ax.axvline(0, color='black', linewidth=1)
ax.set_title('Home Advantage per Franchise\n(Home Win% − Away Win%)', fontweight='bold', fontsize=13)
ax.set_xlabel('Home Advantage (percentage points)')
plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'team_home_advantage.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved team_home_advantage.png")

# Save CSVs for PowerBI
season_home.to_csv(PROCESSED / 'home_advantage_by_season.csv', index=False)
team_pivot.to_csv(PROCESSED / 'home_advantage_by_team.csv', index=False)
print("  Saved home_advantage_by_season.csv, home_advantage_by_team.csv")

print("\n✅ 06_home_ground_advantage_decay.py done!")
