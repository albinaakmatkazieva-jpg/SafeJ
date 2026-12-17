"""Shared settings: paths, Bishkek bounding box, exchange rate, H3 resolution, categories."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
RAW.mkdir(parents=True, exist_ok=True)
PROCESSED.mkdir(parents=True, exist_ok=True)

BBOX = (42.79, 74.45, 42.93, 74.74)

CENTER = (42.8766, 74.6037)

USD_RATE = 87.45

H3_RES = 9

CATEGORIES = ["cafe", "restaurant", "pharmacy", "barber", "grocery", "clinic"]

SEED = 42
