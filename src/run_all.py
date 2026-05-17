"""
IPL Crunch '26 — Run all analysis scripts in order.
Run from the project root: python src/run_all.py
"""
import subprocess
import sys
import time
from pathlib import Path

SRC = Path(__file__).parent

SCRIPTS = [
    ('03_toss_phase_analysis.py',       'Toss & Phase Analysis'),
    ('04_batter_bowler_analysis.py',    'Batter & Bowler Analysis'),
    ('05_bowler_vs_batter_heatmap.py',  'Bowler vs Batter Heatmaps'),
    ('06_home_ground_advantage_decay.py','Home Ground Advantage Decay'),
]

def run(script_name, label):
    path = SRC / script_name
    print(f"\n{'='*60}")
    print(f"▶  {label}")
    print(f"   {path}")
    print('='*60)
    t0     = time.time()
    result = subprocess.run([sys.executable, str(path)], check=False)
    elapsed = time.time() - t0
    if result.returncode == 0:
        print(f"✅  Done in {elapsed:.1f}s")
    else:
        print(f"❌  FAILED (exit code {result.returncode}) after {elapsed:.1f}s")
    return result.returncode

if __name__ == '__main__':
    total_start = time.time()
    failures    = []

    for script, label in SCRIPTS:
        code = run(script, label)
        if code != 0:
            failures.append(script)

    print(f"\n{'='*60}")
    print(f"Total time: {time.time() - total_start:.1f}s")
    if failures:
        print(f"❌  {len(failures)} script(s) failed: {failures}")
        sys.exit(1)
    else:
        print("✅  All scripts completed successfully!")
