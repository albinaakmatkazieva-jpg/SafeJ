"""Render an HTML map of location potential and listings for a business category.

Usage: python scripts/06_preview_map.py [--category cafe]
Output: data/processed/map_preview.html
"""
import argparse

import folium
import h3
import pandas as pd

from config import CATEGORIES, CENTER, PROCESSED

NAMES = {"cafe": "Кафе", "restaurant": "Рестораны", "pharmacy": "Аптеки",
         "barber": "Салоны и барбершопы", "grocery": "Продуктовые", "clinic": "Клиники"}
SCALE = ["#FDF0E6", "#FBD2B0", "#F8A96E", "#F26B1D", "#B8470C"]


def color(score: float) -> str:
    return SCALE[min(int(score // 2), 4)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--category", default="cafe", choices=CATEGORIES)
    cat = ap.parse_args().category

    hs = pd.read_csv(PROCESSED / "hex_scores.csv")
    hs = hs[hs["category"] == cat]
    ls = pd.read_csv(PROCESSED / "listings_scored.csv")

    m = folium.Map(location=CENTER, zoom_start=13, tiles="OpenStreetMap")

    layer = folium.FeatureGroup(name=f"Потенциал: {NAMES.get(cat, cat)}")
    for _, r in hs.iterrows():
        boundary = [list(p) for p in h3.cell_to_boundary(r["h3"])]
        folium.Polygon(
            boundary, color=None, weight=0, fill=True, fill_color=color(r["potential"]),
            fill_opacity=0.55,
            tooltip=(f"Потенциал {r['potential']}/10<br>"
                     f"ожидается заведений: {r['expected']:.1f}, есть: {int(r['actual'])}"),
        ).add_to(layer)
    layer.add_to(m)

    col = f"potential_{cat}"
    pts = folium.FeatureGroup(name="Помещения в аренду")
    for _, r in ls.iterrows():
        price = f"{int(r['price_kgs']):,}".replace(",", " ")
        diff = r.get("price_vs_market_pct")
        diff_txt = f"<br>к рынку: {int(diff):+d}%" if pd.notna(diff) else ""
        pot = r.get(col)
        pot_txt = f"<br>потенциал для категории: {pot}/10" if pd.notna(pot) else ""
        folium.CircleMarker(
            [r["lat"], r["lon"]], radius=4, color="#13294B", weight=1,
            fill=True, fill_color="#13294B", fill_opacity=0.85,
            popup=folium.Popup(
                f"<b>{str(r['title'])[:70]}</b><br>{r['area_m2']:.0f} м² · {price} сом/мес"
                f"{diff_txt}{pot_txt}<br><a href='{r['url']}' target='_blank'>объявление</a>",
                max_width=280),
        ).add_to(pts)
    pts.add_to(m)

    folium.LayerControl(collapsed=False).add_to(m)
    out = PROCESSED / "map_preview.html"
    m.save(str(out))
    print(f"Карта для категории '{NAMES.get(cat, cat)}': {len(hs)} участков, {len(ls)} помещений")
    print(f"→ {out}  (открой двойным щелчком)")


if __name__ == "__main__":
    main()
