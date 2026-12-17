"""Build neighbourhood features on an H3 grid (res 9, ~170 m) from OSM data.

Output: data/processed/hex_features.csv
"""
import math

import h3
import numpy as np
import pandas as pd

from config import BBOX, CENTER, H3_RES, PROCESSED, RAW

S, W, N, E = BBOX
DEFAULT_LEVELS = 5


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def ring_sum(values: dict, cell: str, k: int) -> float:
    return sum(values.get(c, 0.0) for c in h3.grid_disk(cell, k))


def main():
    pois = pd.read_csv(RAW / "osm_pois.csv")
    bld = pd.read_csv(RAW / "osm_buildings.csv")

    poly = h3.LatLngPoly([(S, W), (S, E), (N, E), (N, W)])
    cells = sorted(h3.polygon_to_cells(poly, H3_RES))
    print(f"Шестиугольников в сетке: {len(cells)}")

    pois["h3"] = [h3.latlng_to_cell(a, b, H3_RES) for a, b in zip(pois["lat"], pois["lon"])]
    bld["h3"] = [h3.latlng_to_cell(a, b, H3_RES) for a, b in zip(bld["lat"], bld["lon"])]
    bld["floor_area"] = bld["footprint_m2"] * bld["levels"].fillna(DEFAULT_LEVELS)

    res_by_cell = bld.groupby("h3")["floor_area"].sum().to_dict()
    counts = {cat: g.groupby("h3").size().astype(float).to_dict()
              for cat, g in pois.groupby("category")}

    rows = []
    for c in cells:
        lat, lon = h3.cell_to_latlng(c)
        row = {
            "h3": c, "lat": round(lat, 6), "lon": round(lon, 6),
            "res_area_k2": round(ring_sum(res_by_cell, c, 2)),
            "dist_center_km": round(haversine_km(lat, lon, *CENTER), 3),
        }
        for cat, cnt in counts.items():
            row[f"{cat}_k1"] = ring_sum(cnt, c, 1)
            row[f"{cat}_k3"] = ring_sum(cnt, c, 3)
        rows.append(row)

    df = pd.DataFrame(rows).fillna(0)
    obj_cols = [col for col in df.columns if col.endswith("_k3")]
    df = df[(df["res_area_k2"] > 0) | (df[obj_cols].sum(axis=1) > 0)]
    df.to_csv(PROCESSED / "hex_features.csv", index=False)
    print(f"Сохранено {len(df)} шестиугольников с признаками → data/processed/hex_features.csv")
    print(f"Признаков: {len(df.columns) - 3}")


if __name__ == "__main__":
    main()
