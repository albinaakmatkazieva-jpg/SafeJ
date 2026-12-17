"""Download points of interest and residential buildings for Bishkek from OpenStreetMap.

Uses the Overpass API with fallback mirrors. Buildings are fetched in 16 tiles
and cached, so a rerun only downloads missing tiles.

Output: data/raw/osm_pois.csv, data/raw/osm_buildings.csv
"""
import json
import time

import pandas as pd
import requests
from pyproj import Transformer
from shapely.geometry import Polygon
from shapely.ops import transform

from config import BBOX, RAW

OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]
TILES_DIR = RAW / "osm_building_tiles"
S, W, N, E = BBOX
BB = f"({S},{W},{N},{E})"
# Overpass asks clients to identify themselves
HEADERS = {
    "User-Agent": "SafeJStudentProject/1.0 (contact: ndiva.std@gmail.com)",
    "Accept": "application/json",
}

POI_QUERIES = {
    "заведения (amenity)": f'[out:json][timeout:180];(node["amenity"]{BB};way["amenity"]{BB};);out center tags;',
    "магазины (shop)": f'[out:json][timeout:180];(node["shop"]{BB};way["shop"]{BB};);out center tags;',
    "офисы (office)": f'[out:json][timeout:180];(node["office"]{BB};way["office"]{BB};);out center tags;',
    "остановки": f'[out:json][timeout:180];(node["highway"="bus_stop"]{BB};'
                 f'node["public_transport"="platform"]{BB};);out center tags;',
}

def building_query(s, w, n, e):
    bb = f"({s},{w},{n},{e})"
    return f"""
[out:json][timeout:180];
(
  way["building"~"^(apartments|residential|dormitory)$"]{bb};
  way["building"]["building:levels"~"^([3-9]|[1-9][0-9])$"]{bb};
);
out geom tags;
"""


def overpass(query: str, fatal: bool = True) -> dict | None:
    for url in OVERPASS_URLS:
        for attempt in range(3):
            try:
                print(f"  {url.split('/')[2]} (попытка {attempt + 1})...")
                r = requests.post(url, data={"data": query}, headers=HEADERS, timeout=300)
                if r.status_code == 200:
                    try:
                        data = r.json()
                    except ValueError:
                        data = {}
                    if "elements" in data:
                        return data
                    print(f"  сервер вернул ошибку: {str(data.get('remark', 'страница вместо данных'))[:150]}")
                else:
                    print(f"  ответ {r.status_code}, ждём и пробуем снова")
            except requests.RequestException as e:
                print(f"  ошибка соединения: {e}")
            time.sleep(15)
    if not fatal:
        return None
    raise SystemExit("Overpass не ответил. Подожди 10–15 минут и запусти снова.")


def poi_category(tags: dict) -> str | None:
    a, s, o = tags.get("amenity"), tags.get("shop"), tags.get("office")
    if a == "cafe":
        return "cafe"
    if a in ("restaurant", "fast_food", "food_court"):
        return "restaurant"
    if a == "pharmacy" or s == "chemist":
        return "pharmacy"
    if s in ("hairdresser", "beauty", "barber"):
        return "barber"
    if a in ("university", "college"):
        return "university"
    if a in ("school", "kindergarten"):
        return "school"
    if a in ("bank", "atm"):
        return "bank"
    if a in ("hospital", "clinic", "doctors", "dentist"):
        return "clinic"
    if s == "mall":
        return "mall"
    if s in ("supermarket", "convenience"):
        return "grocery"
    if o is not None:
        return "office"
    if tags.get("highway") == "bus_stop" or tags.get("public_transport") == "platform":
        return "bus_stop"
    if s is not None:
        return "shop_other"
    if a is not None:
        return "amenity_other"
    return None


def download_pois() -> None:
    elements = []
    for name, q in POI_QUERIES.items():
        print(f"Скачиваю {name}...")
        elements += overpass(q)["elements"]
        time.sleep(5)
    (RAW / "osm_pois_raw.json").write_text(json.dumps(elements, ensure_ascii=False), encoding="utf-8")
    rows = []
    for el in elements:
        tags = el.get("tags", {})
        cat = poi_category(tags)
        if cat is None:
            continue
        lat = el.get("lat") or el.get("center", {}).get("lat")
        lon = el.get("lon") or el.get("center", {}).get("lon")
        if lat is None:
            continue
        rows.append({
            "osm_id": f'{el["type"]}/{el["id"]}',
            "category": cat,
            "name": tags.get("name", ""),
            "lat": lat,
            "lon": lon,
        })
    df = pd.DataFrame(rows).drop_duplicates("osm_id")
    df.to_csv(RAW / "osm_pois.csv", index=False)
    print(f"  сохранено {len(df)} точек → data/raw/osm_pois.csv")
    print(df["category"].value_counts().to_string())


def download_buildings() -> None:
    print("Скачиваю жилые дома (16 квадратов)...")
    TILES_DIR.mkdir(exist_ok=True)
    S_, W_, N_, E_ = BBOX
    k = 4
    lats = [S_ + (N_ - S_) * i / k for i in range(k + 1)]
    lons = [W_ + (E_ - W_) * j / k for j in range(k + 1)]
    failed = 0
    for i in range(k):
        for j in range(k):
            tile = TILES_DIR / f"tile_{i}_{j}.json"
            if tile.exists():
                continue
            print(f"Квадрат {i * k + j + 1}/16")
            data = overpass(building_query(lats[i], lons[j], lats[i + 1], lons[j + 1]), fatal=False)
            if data is None:
                failed += 1
                continue
            tile.write_text(json.dumps(data["elements"]), encoding="utf-8")
            time.sleep(5)

    to_m = Transformer.from_crs("EPSG:4326", "EPSG:32643", always_xy=True).transform
    rows = []
    for tile in sorted(TILES_DIR.glob("tile_*.json")):
        for el in json.loads(tile.read_text(encoding="utf-8")):
            geom = el.get("geometry")
            if not geom or len(geom) < 4:
                continue
            poly = Polygon([(p["lon"], p["lat"]) for p in geom])
            if not poly.is_valid:
                continue
            tags = el.get("tags", {})
            try:
                levels = float(str(tags.get("building:levels", "")).replace(",", "."))
            except ValueError:
                levels = None
            c = poly.centroid
            rows.append({
                "osm_id": f'way/{el["id"]}',
                "building": tags.get("building", ""),
                "levels": levels,
                "footprint_m2": round(transform(to_m, poly).area, 1),
                "lat": c.y,
                "lon": c.x,
            })
    df = pd.DataFrame(rows).drop_duplicates("osm_id")
    df.to_csv(RAW / "osm_buildings.csv", index=False)
    done = len(list(TILES_DIR.glob("tile_*.json")))
    print(f"  квадратов скачано: {done}/16, домов: {len(df)} → data/raw/osm_buildings.csv")
    if df.size:
        print(f"  этажность указана у {df['levels'].notna().mean():.0%} домов")
    if failed:
        print(f"  {failed} квадратов не скачались — запусти скрипт ещё раз позже, "
              f"он докачает только их.")


if __name__ == "__main__":
    if (RAW / "osm_pois.csv").exists():
        print("Точки интереса уже скачаны (data/raw/osm_pois.csv) — пропускаю. "
              "Чтобы скачать заново, удали этот файл.")
    else:
        download_pois()
    download_buildings()
    print("Готово.")
