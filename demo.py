import pandas as pd
from pathlib import Path

P = Path('data/processed')

matches     = pd.read_csv(P/'matches.csv')
batter_stats = pd.read_csv(P/'batter_stats.csv')
bowler_stats = pd.read_csv(P/'bowler_stats.csv')
season_home  = pd.read_csv(P/'home_advantage_by_season.csv')

valid = matches.dropna(subset=['toss_win_match_win'])

def era(s):
    y = int(str(s)[:4])
    return '2008-12' if y<=2012 else '2013-18' if y<=2018 else '2019-25'

matches['era'] = matches['season'].apply(era)
valid['era']   = valid['season'].apply(era)

print("=== TOSS WIN RATE ===")
print(f"Overall: {valid['toss_win_match_win'].mean()*100:.1f}%")
print(valid.groupby('era')['toss_win_match_win'].mean()*100)

print("\n=== HOME ADVANTAGE ===")
print(season_home[['season_year','home_win_pct']].to_string(index=False))
early = season_home[season_home['season_year']<=2012]['home_win_pct'].mean()
modern = season_home[season_home['season_year']>=2019]['home_win_pct'].mean()
print(f"Early era avg: {early:.1f}% | Modern era avg: {modern:.1f}% | Decay: {early-modern:.1f}%")

print("\n=== TOP 5 BATTERS ===")
top = batter_stats[batter_stats['innings']>=20].sort_values('runs',ascending=False).head(5)
print(top[['batter','runs','average','strike_rate']].to_string(index=False))

print("\n=== TOP 5 BOWLERS ===")
top_b = bowler_stats[bowler_stats['balls_bowled']>=200].sort_values('wickets',ascending=False).head(5)
print(top_b[['bowler','wickets','economy','average']].to_string(index=False))

print("\n=== TOTAL MATCHES & SEASONS ===")
print(f"Matches: {len(matches)} | Seasons: {matches['season'].nunique()}")