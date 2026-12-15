"""Merge and clean listings from all sources into one schema.

Fixes per-m2 prices, parses floors, drops non-premises, reposts and cross-site
duplicates, replaces placeholder coordinates with geocoded landmarks.

Output: data/processed/listings_clean.csv, listings_rejected.csv, listings_no_price.csv
"""
import json
import re
import time

import numpy as np
import pandas as pd
import requests

from common import area_from_text
from config import BBOX, PROCESSED, RAW, USD_RATE

S, W, N, E = BBOX
GEOCODE_CACHE = RAW / "geocode_cache.json"

COLUMNS = [
    "listing_id", "source", "source_id", "url", "title", "property_type", "object_type_raw",
    "district", "address", "lat", "lon", "coords_ok", "coords_precision",
    "area_m2", "price_kgs", "price_per_m2", "price_was_per_m2", "is_negotiable",
    "floor", "floors_total", "condition", "heating", "owner_type", "date_posted",
    "n_photos", "photo_urls", "views", "impressions", "favorite_count", "callers_count",
    "writers_count", "description",
]

NOT_PREMISES = re.compile(
    r"кушетк|парикмахерск\w* кресл|кресло для|маникюрн\w* стол|педикюрн|кронштейн|полок|"
    r"рабоч\w* мест|место для мастера|ваканси|посуточно|на час|на ночь|гостиница на",
    re.IGNORECASE)


PHONE_RE = re.compile(r"(?<![\d\w])(?:\+?996|0)(?:[\s\-()]{0,3}\d){9}(?!\d)")
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def mask_contacts(text: str) -> str:
    text = PHONE_RE.sub("[телефон скрыт]", text)
    return EMAIL_RE.sub("[e-mail скрыт]", text)


def first_number(x):
    m = re.search(r"-?\d+", str(x))
    return float(m.group()) if m else np.nan


def floors_total_from(x):
    m = re.search(r"из\s*(\d+)", str(x))
    return float(m.group(1)) if m else np.nan


def clean_text(x) -> str:
    return " ".join(str(x).split()) if pd.notna(x) else ""


def landmark_variants(text: str) -> list[str]:
    t = str(text).strip()
    if not t:
        return []
    base = t.split("(")[0].strip()
    out = [t, base]
    exp = (base.replace(" мкр", "").replace(" ж/м", "").replace(" ТЦ", "").replace(" ТРЦ", "")
           .replace(" с.", "").replace("пл.", "площадь").strip())
    if "мкр" in base:
        out.append(f"микрорайон {exp}")
    if "ж/м" in base:
        out.append(f"жилмассив {exp}")
    if "ТЦ" in base or "ТРЦ" in base:
        out.append(f"ТЦ {exp}")
    if "/" in base:
        out.append(base.split("/")[0].replace("ул.", "").replace("пр.", "").strip())
    out.append(exp)
    seen, res = set(), []
    for v in out:
        if v and v not in seen:
            seen.add(v)
            res.append(v)
    return res


def geocode_landmark(text: str, cache: dict):
    if text in cache:
        return cache[text]
    result = (None, None)
    for q in landmark_variants(text):
        try:
            r = requests.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": f"{q}, Бишкек", "format": "json", "limit": 1,
                        "viewbox": f"{W},{N},{E},{S}", "bounded": 1},
                headers={"User-Agent": "SafeJStudentProject/1.0 (contact: ndiva.std@gmail.com)"},
                timeout=30)
            res = r.json() if r.status_code == 200 else []
        except Exception:
            res = []
        time.sleep(1.1)
        if res:
            result = (float(res[0]["lat"]), float(res[0]["lon"]))
            break
    cache[text] = result
    return result


def main():
    files = sorted(RAW.glob("listings_*.csv"))
    if not files:
        raise SystemExit("Нет файлов data/raw/listings_*.csv. Сначала запусти сборщики 00_scrape_*.py")
    parts = []
    for f in files:
        part = pd.read_csv(f)
        print(f"  {f.name}: {len(part)} строк")
        parts.append(part)
    df = pd.concat(parts, ignore_index=True)
    n0 = len(df)

    df["source_id"] = df.get("house_id", pd.Series(dtype=object)).fillna(
        df.get("lalafo_id", pd.Series(dtype=object)))
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = np.nan

    for col in ["title", "description", "address", "district", "object_type_raw"]:
        df[col] = df[col].apply(clean_text)
    # Sellers often put their phone number into the text: never keep it
    for col in ["title", "description"]:
        df[col] = df[col].apply(mask_contacts)

    raw_floor = df["floor"].copy()
    df["floor"] = raw_floor.apply(first_number)
    df["floors_total"] = pd.to_numeric(df["floors_total"], errors="coerce").fillna(
        raw_floor.apply(floors_total_from))

    df["area_m2"] = pd.to_numeric(df["area_m2"], errors="coerce")
    miss = df["area_m2"].isna()
    df.loc[miss, "area_m2"] = pd.to_numeric(
        (df.loc[miss, "title"] + " " + df.loc[miss, "description"]).apply(area_from_text), errors="coerce")

    price = pd.to_numeric(df["price"], errors="coerce")
    cur = df["currency"].fillna("KGS").astype(str).str.upper()
    df["price_kgs"] = np.where(cur == "USD", price * USD_RATE, price)

    # Prices below ~3,500 KGS (or $100) per month are per-m2 rates
    per_m2 = (df["price_kgs"].between(100, 3500) | ((cur == "USD") & price.between(3, 100))) \
        & df["area_m2"].notna()
    df["price_was_per_m2"] = per_m2
    df.loc[per_m2, "price_kgs"] = df.loc[per_m2, "price_kgs"] * df.loc[per_m2, "area_m2"]
    df["price_kgs"] = df["price_kgs"].round(0)
    df["price_per_m2"] = (df["price_kgs"] / df["area_m2"]).round(0)

    df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
    df["lon"] = pd.to_numeric(df["lon"], errors="coerce")
    key = df["lat"].round(5).astype(str) + "_" + df["lon"].round(5).astype(str)
    # Lalafo puts a default point on listings without a map pin
    placeholder = key.map(key.value_counts()) >= 5
    outside = ~(df["lat"].between(S, N) & df["lon"].between(W, E))
    df["coords_ok"] = ~(placeholder | outside | df["lat"].isna())
    df.loc[~df["coords_ok"], ["lat", "lon"]] = np.nan
    df["coords_precision"] = np.where(df["coords_ok"], "exact", "")

    cache = {k: tuple(v) for k, v in json.loads(GEOCODE_CACHE.read_text(encoding="utf-8")).items()} \
        if GEOCODE_CACHE.exists() else {}
    # Fall back to the landmark name (district field) via Nominatim
    need = ~df["coords_ok"] & (df["district"] != "")
    todo = sorted(set(df.loc[need, "district"]) - set(cache))
    if todo:
        print(f"Ищу координаты {len(todo)} ориентиров (≈{len(todo) * 2 // 60 + 1} мин, дальше из кэша)...")
    for n, name in enumerate(todo, 1):
        geocode_landmark(name, cache)
        if n % 20 == 0:
            GEOCODE_CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"  {n}/{len(todo)}")
    GEOCODE_CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
    found = df.loc[need, "district"].map(lambda d: cache.get(d, (None, None)))
    ok = found.map(lambda x: x[0] is not None)
    idx = found[ok].index
    df.loc[idx, "lat"] = [x[0] for x in found[ok]]
    df.loc[idx, "lon"] = [x[1] for x in found[ok]]
    df.loc[idx, "coords_ok"] = True
    df.loc[idx, "coords_precision"] = "landmark"
    if len(todo) or need.any():
        print(f"  координаты по ориентиру найдены для {len(idx)} из {int(need.sum())} объявлений")

    reason = pd.Series("", index=df.index)
    reason[(df["title"] + " " + df["object_type_raw"]).str.contains(NOT_PREMISES)] = "не помещение"
    reason[(reason == "") & df["price_kgs"].isna()] = "нет цены"
    reason[(reason == "") & df["area_m2"].isna()] = "нет площади"
    reason[(reason == "") & ~df["area_m2"].between(8, 20000)] = "странная площадь"
    reason[(reason == "") & ~df["price_per_m2"].between(150, 15000)] = "странная цена за м²"

    df = df.sort_values("date_posted", ascending=False)
    # Reposted listings: keep the most recent
    dup_id = df.duplicated(["source", "source_id"]) & df["source_id"].notna()
    reason[dup_id & (reason == "")] = "повтор объявления"
    geo = df["lat"].round(3).astype(str) + df["lon"].round(3).astype(str)
    sig = geo + "_" + df["area_m2"].round(0).astype(str) + "_" + (df["price_kgs"] / 5000).round(0).astype(str)
    # Same premises on two sites: same spot, area and price
    exact = df["coords_precision"] == "exact"
    cross = exact & df.assign(sig=sig).where(exact).duplicated("sig") & sig.notna()
    reason[cross & (reason == "")] = "дубль на другом сайте"

    rejected = df[reason.loc[df.index] != ""].assign(reason=reason)
    df = df[reason.loc[df.index] == ""].copy()
    df["listing_id"] = range(1, len(df) + 1)

    df[COLUMNS].to_csv(PROCESSED / "listings_clean.csv", index=False)
    rejected.to_csv(PROCESSED / "listings_rejected.csv", index=False)
    no_price = rejected[rejected["reason"] == "нет цены"].copy()
    no_price.reindex(columns=COLUMNS).to_csv(PROCESSED / "listings_no_price.csv", index=False)

    print(f"\nБыло: {n0}, осталось: {len(df)}")
    print("Выкинуто по причинам:\n" + rejected["reason"].value_counts().to_string())
    print(f"Цена была за м² и пересчитана: {int(df['price_was_per_m2'].sum())}")
    print(f"Координаты: точные {int((df['coords_precision'] == 'exact').sum())}, "
          f"по ориентиру {int((df['coords_precision'] == 'landmark').sum())}, "
          f"нет {int((~df['coords_ok'].astype(bool)).sum())}")
    print(f"Без цены (для каталога): {len(no_price)} → data/processed/listings_no_price.csv")
    print("По источникам:\n" + df["source"].value_counts().to_string())
    print("→ data/processed/listings_clean.csv")


if __name__ == "__main__":
    main()
