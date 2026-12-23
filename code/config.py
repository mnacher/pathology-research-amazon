"""Paths used by every step. Run the scripts from the repository root or from code/."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SEARCH = ROOT / 'data' / 'search'
RAW = ROOT / 'data' / 'raw'
PROC = ROOT / 'data' / 'processed'
GEO = ROOT / 'data' / 'geo'
FIG = ROOT / 'results' / 'figures'
TAB = ROOT / 'results' / 'tables'
WORK = ROOT / 'work'          # intermediate pickles (not versioned)
for p in (PROC, FIG, TAB, WORK):
    p.mkdir(parents=True, exist_ok=True)
