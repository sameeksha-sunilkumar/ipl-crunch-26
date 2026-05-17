# 🏏 IPL Crunch '26

> **Wooble IPL Data Analytics Challenge — Serious Submission**

A comprehensive IPL data analytics project covering ball-by-ball analysis of 1,226 matches (2008–2026) using Python and Power BI.

---

## 📁 Project Structure

```
ipl-crunch-26/
├── data/
│   ├── raw/                        ← Cricsheet JSON files (not committed)
│   └── processed/                  ← Generated CSVs (auto-created by scripts)
├── src/
│   ├── 01_parse_json.py            ← JSON → matches.csv + deliveries.csv
│   ├── 02_generate_stats.py        ← All core stats + charts (toss, phase, batters, bowlers)
│   ├── 03_toss_phase_analysis.py   ← Deep toss + phase violin plots
│   ├── 04_batter_bowler_analysis.py← Bubble charts, clutch stats, career arcs
│   ├── 05_bowler_vs_batter_heatmap.py ← Head-to-head matchup heatmaps
│   ├── 06_home_ground_advantage_decay.py ← Home advantage trend + team breakdown
│   └── run_all.py                  ← Runs scripts 03–06 in sequence
├── powerbi/
│   └── ipl_crunch_26.pbix          ← Power BI dashboard
├── report/
│   └── ipl_crunch_26_report.pdf    ← Full analysis report
├── outputs/
│   └── charts/                     ← All saved PNGs
├── requirements.txt
└── README.md
```

---

## 🚀 Quickstart

```bash
# 1. Clone
git clone https://github.com/<your-username>/ipl-crunch-26.git
cd ipl-crunch-26

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add raw data
#    Download: https://cricsheet.org/downloads/ipl_json.zip
#    Extract all .json files into data/raw/

# 4. Parse JSON → CSV (run once)
python src/01_parse_json.py

# 5. Generate all stats + charts
python src/02_generate_stats.py

# 6. Run deep analysis scripts
python src/run_all.py
```

---

## 📊 Analysis Modules

| Script | Topic | Key Outputs |
|---|---|---|
| `01` | JSON parsing, data ingestion | matches.csv, deliveries.csv |
| `02` | Toss, phase, batters, bowlers, matchup matrix | 5+ CSVs, 4 charts |
| `03` | Deep toss + phase violin plots | toss_decision_era.png, phase_swing_violin.png |
| `04` | Career arcs, clutch stats, bubble charts | career_arc_batters.png, clutch_*.png |
| `05` | **Bowler vs Batter matchup heatmaps** ← Surprise Insight #1 | matchup_strike_rate.png, matchup_dismissal_rate.png |
| `06` | **Home ground advantage decay** ← Surprise Insight #2 | home_ground_decay.png, team_home_advantage.png |

---

## 🔍 Key Findings

- **Toss advantage is minimal** — only 51.6% win rate, barely above random, consistent across all three eras
- **Death overs decide matches** — the largest run differential between winners and losers occurs in overs 16–20
- **Home advantage has decayed by 5.9%** — from 53.4% in the early era to 47.4% in the modern era; home teams now win less than 50% of the time
- **Matchup heatmaps defy conventional wisdom** — several elite batters are systematically neutralised by specific bowlers regardless of reputation
- **Virat Kohli leads with 9,155 runs**; KL Rahul has the best average (45.33) among the top five
- **Sunil Narine** is the most economical bowler (6.82 RPO); **Jasprit Bumrah** has the best bowling average (21.84)

---

## 📦 Data Source

[Cricsheet.org](https://cricsheet.org) — freely available ball-by-ball IPL data in JSON format

---

## 🛠️ Tools Used

- Python (pandas, numpy, matplotlib, seaborn)
- Power BI Desktop
- Git / GitHub