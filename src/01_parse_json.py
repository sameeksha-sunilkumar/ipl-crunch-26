"""
parse_json.py
-------------
Parses all Cricsheet IPL JSON files into two flat DataFrames:
  - matches.csv   : one row per match (meta + outcome)
  - deliveries.csv: one row per ball (ball-by-ball)

Usage:
    python src/parse_json.py
"""

import os
import json
import pandas as pd
from pathlib import Path

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def parse_match_info(match_id: str, data: dict) -> dict:
    info = data.get("info", {})
    toss = info.get("toss", {})
    outcome = info.get("outcome", {})
    by = outcome.get("by", {})
    event = info.get("event", {})

    teams = info.get("teams", [None, None])
    toss_winner = toss.get("winner")
    match_winner = outcome.get("winner")

    return {
        "match_id": match_id,
        "date": info.get("dates", [None])[0],
        "season": info.get("season"),
        "venue": info.get("venue"),
        "city": info.get("city"),
        "team1": teams[0] if len(teams) > 0 else None,
        "team2": teams[1] if len(teams) > 1 else None,
        "toss_winner": toss_winner,
        "toss_decision": toss.get("decision"),
        "toss_winner_batted": (
            "yes" if (
                (toss.get("decision") == "bat") or
                (toss.get("decision") == "field" and toss_winner != teams[0])
            ) else "no"
        ),
        "toss_win_match_win": (
            1 if toss_winner == match_winner else 0
        ) if match_winner else None,
        "winner": match_winner,
        "win_by_runs": by.get("runs"),
        "win_by_wickets": by.get("wickets"),
        "result": outcome.get("result"),           # 'tie', 'no result', etc.
        "player_of_match": ", ".join(info.get("player_of_match", [])),
        "event_name": event.get("name"),
        "match_number": event.get("match_number"),
        "stage": event.get("stage"),
    }


def parse_deliveries(match_id: str, data: dict) -> list[dict]:
    rows = []
    info = data.get("info", {})
    teams = info.get("teams", [])
    season = info.get("season")
    venue = info.get("venue")
    city = info.get("city")
    date = info.get("dates", [None])[0]

    for inning_num, inning in enumerate(data.get("innings", []), start=1):
        batting_team = inning.get("team")
        bowling_team = [t for t in teams if t != batting_team]
        bowling_team = bowling_team[0] if bowling_team else None

        for over_data in inning.get("overs", []):
            over_num = over_data.get("over")

            for ball_num, delivery in enumerate(over_data.get("deliveries", []), start=1):
                runs = delivery.get("runs", {})
                wickets = delivery.get("wickets", [])
                extras = delivery.get("extras", {})
                review = delivery.get("review", {})

                # Phase classification
                if over_num < 6:
                    phase = "Powerplay"
                elif over_num < 15:
                    phase = "Middle"
                else:
                    phase = "Death"

                wicket_kind = wickets[0].get("kind") if wickets else None
                dismissed_player = (
                    wickets[0].get("player_out") if wickets else None
                )
                fielders = (
                    [f.get("name") for f in wickets[0].get("fielders", [])]
                    if wickets else []
                )

                rows.append({
                    "match_id": match_id,
                    "season": season,
                    "date": date,
                    "venue": venue,
                    "city": city,
                    "batting_team": batting_team,
                    "bowling_team": bowling_team,
                    "inning": inning_num,
                    "over": over_num,
                    "ball": ball_num,
                    "phase": phase,
                    "batter": delivery.get("batter"),
                    "non_striker": delivery.get("non_striker"),
                    "bowler": delivery.get("bowler"),
                    "runs_batter": runs.get("batter", 0),
                    "runs_extras": runs.get("extras", 0),
                    "runs_total": runs.get("total", 0),
                    "extras_wides": extras.get("wides", 0),
                    "extras_noballs": extras.get("noballs", 0),
                    "extras_byes": extras.get("byes", 0),
                    "extras_legbyes": extras.get("legbyes", 0),
                    "is_wicket": 1 if wickets else 0,
                    "wicket_kind": wicket_kind,
                    "dismissed_player": dismissed_player,
                    "fielders": ", ".join(fielders) if fielders else None,
                })

    return rows


def main():
    json_files = list(RAW_DIR.glob("*.json"))
    if not json_files:
        print(f"[ERROR] No JSON files found in {RAW_DIR.resolve()}")
        print("  → Make sure you extracted the ipl_json.zip contents into data/raw/")
        return

    print(f"[INFO] Found {len(json_files)} JSON files. Parsing...")

    all_matches = []
    all_deliveries = []
    errors = []

    for fp in json_files:
        match_id = fp.stem
        try:
            with open(fp, "r", encoding="utf-8") as f:
                data = json.load(f)
            all_matches.append(parse_match_info(match_id, data))
            all_deliveries.extend(parse_deliveries(match_id, data))
        except Exception as e:
            errors.append((fp.name, str(e)))

    matches_df = pd.DataFrame(all_matches)
    deliveries_df = pd.DataFrame(all_deliveries)

    # Type cleanup
    matches_df["date"] = pd.to_datetime(matches_df["date"], errors="coerce")
    deliveries_df["date"] = pd.to_datetime(deliveries_df["date"], errors="coerce")
    matches_df["season"] = matches_df["season"].astype(str)
    deliveries_df["season"] = deliveries_df["season"].astype(str)

    # Save
    matches_path = PROCESSED_DIR / "matches.csv"
    deliveries_path = PROCESSED_DIR / "deliveries.csv"
    matches_df.to_csv(matches_path, index=False)
    deliveries_df.to_csv(deliveries_path, index=False)

    print(f"\n✅ Done!")
    print(f"   matches.csv    → {len(matches_df)} rows  ({matches_path})")
    print(f"   deliveries.csv → {len(deliveries_df)} rows  ({deliveries_path})")

    if errors:
        print(f"\n⚠️  {len(errors)} files failed:")
        for fname, err in errors:
            print(f"   {fname}: {err}")


if __name__ == "__main__":
    main()
