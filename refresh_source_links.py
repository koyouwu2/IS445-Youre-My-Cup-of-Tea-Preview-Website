"""Refresh the source snapshots after editing any project source."""
from pathlib import Path
import shutil
ROOT = Path(__file__).resolve().parent
for name in ('app.py','flavor_atlas.py','tea_match_ranker.py','tea_comparison.py','spoken_bubbles/index.html','AI_DISCLOSURE.md'):
    target = ROOT / 'static' / 'source' / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / name, target)
