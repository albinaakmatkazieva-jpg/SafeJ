"""Generate fake input data to smoke-test the pipeline. Overwrites data/raw."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from config import BBOX, CENTER, RAW

rng = np.random.default_rng(0)
S, W, N, E = BBOX


def pts(n, spread=0.035):
    lat = np.clip(rng.normal(CENTER[0], spread, n), S, N)
    lon = np.clip(rng.normal(CENTER[1], spread * 1.4, n), W, E)
    return lat, lon


cats = ["cafe", "restaurant", "pharmacy", "barber", "university", "school",
        "office", "mall", "grocery", "bus_stop", "bank", "clinic"]
lat, lon = pts(4000)
pd.DataFrame({"osm_id": [f"node/{i}" for i in range(4000)],
              "category": rng.choice(cats, 4000), "name": "",
              "lat": lat, "lon": lon}).to_csv(RAW / "osm_pois.csv", index=False)

lat, lon = pts(6000, 0.045)
pd.DataFrame({"osm_id": [f"way/{i}" for i in range(6000)], "building": "apartments",
              "levels": rng.choice([np.nan, 4, 5, 9, 12], 6000),
              "footprint_m2": rng.uniform(200, 1500, 6000).round(1),
              "lat": lat, "lon": lon}).to_csv(RAW / "osm_buildings.csv", index=False)

n = 300
lat, lon = pts(n)
dist = np.hypot(lat - CENTER[0], (lon - CENTER[1]) / 1.4)
reviews = np.maximum(1, rng.lognormal(5 - dist * 25, 0.7)).round()
pd.DataFrame({"name": [f"Заведение {i}" for i in range(n)],
              "category": rng.choice(["cafe", "pharmacy", "barber"], n),
              "address": "", "lat": lat, "lon": lon, "reviews": reviews,
              "rating": rng.uniform(3.5, 5, n).round(1), "source": "fake"}
             ).to_csv(RAW / "venues.csv", index=False)

m = 150
lat, lon = pts(m)
pd.DataFrame({"source": "fake", "url": [f"https://example.kg/{i}" for i in range(m)],
              "title": "Сдаётся помещение",
              "property_type": rng.choice(["cafe", "shop", "office", "salon", "warehouse"], m),
              "district": rng.choice(["Ленинский", "Октябрьский", "Первомайский", "Свердловский"], m),
              "address": [f"ул. Тестовая {i}" for i in range(m)],
              "area_m2": rng.integers(15, 300, m), "price": rng.integers(20, 300, m) * 1000,
              "currency": "KGS", "floor": rng.integers(0, 6, m),
              "description": rng.choice(["первая линия, 20 кВт", "отдельный вход", "с ремонтом", ""], m),
              "lat": lat, "lon": lon}).to_csv(RAW / "listings_raw.csv", index=False)
print("Фейковые данные созданы в data/raw/")
