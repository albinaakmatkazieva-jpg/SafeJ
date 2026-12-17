"""Scrape commercial rental listings in Bishkek from lalafo.kg.

Catalog pages embed all listings in __NEXT_DATA__ (Next.js). With --details,
listing pages are visited only where the area is missing. Resumable.
Phone numbers, e-mails and owner names are not stored.

Usage: python scripts/00_scrape_lalafo.py [--max-pages N] [--details | --details-all]
Output: data/raw/listings_lalafo.csv
"""
import argparse
import json
import random
import time
from datetime import datetime, timezone

import pandas as pd
import requests
from bs4 import BeautifulSoup

from common import area_from_text, property_type
from config import RAW

BASE = "https://lalafo.kg"
CATALOG = BASE + "/bishkek/kommercheskaya-nedvizhimost/arenda?page={page}"
OUT = RAW / "listings_lalafo.csv"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept-Language": "ru-RU,ru;q=0.9",
}
ALL_DETAILS = False
session = requests.Session()
session.headers.update(HEADERS)


def polite_get(url: str) -> str | None:
    for attempt in range(3):
        time.sleep(random.uniform(1.5, 3.0))
        try:
            r = session.get(url, timeout=30)
        except requests.RequestException as e:
            print(f"  сеть: {e}")
            continue
        if r.status_code == 200:
            return r.text
        if r.status_code in (429, 500, 502, 503):
            wait = 30 * (attempt + 1)
            print(f"  ответ {r.status_code}, жду {wait} сек")
            time.sleep(wait)
            continue
        print(f"  ответ {r.status_code} для {url}")
        return None
    return None


def next_data(html: str) -> dict | None:
    tag = BeautifulSoup(html, "html.parser").find("script", id="__NEXT_DATA__")
    if not tag or not tag.string:
        return None
    try:
        return json.loads(tag.string)
    except json.JSONDecodeError:
        return None


def find_query(nd: dict, predicate):
    queries = (nd.get("props", {}).get("pageProps", {})
               .get("dehydratedState", {}).get("queries", []))
    for q in queries:
        data = (q.get("state") or {}).get("data")
        if data is not None and predicate(q, data):
            return data
    return None


def param(params: list, name_part: str) -> str:
    for p in params or []:
        if name_part.lower() in str(p.get("name", "")).lower():
            return str(p.get("value", ""))
    return ""


def item_to_row(it: dict) -> dict:
    params = it.get("params") or []
    labels = " ".join(l.get("name", "") for l in (it.get("card_labels") or []))
    owner = param(params, "Кто предлагает") or labels
    text = f"{it.get('title', '')} {it.get('description', '')}"
    images = [im.get("original_url") for im in (it.get("images") or []) if im.get("original_url")]
    created = it.get("created_time")
    return {
        "source": "lalafo",
        "url": BASE + it.get("url", ""),
        "lalafo_id": it.get("id"),
        "title": (it.get("title") or "").strip(),
        "property_type": property_type(it.get("ad_label", ""), it.get("title", "")),
        "object_type_raw": it.get("ad_label", ""),
        "district": param(params, "Район"),
        "address": param(params, "Район"),
        "area_m2": param(params, "Площадь (м2)") or area_from_text(text) or "",
        "area_from_text": not bool(param(params, "Площадь (м2)")),
        "price": it.get("price") or "",
        "currency": it.get("currency") or "",
        "is_negotiable": it.get("is_negotiable"),
        "floor": param(params, "Этаж"),
        "owner_type": "собственник" if "Собственник" in owner else ("агентство" if owner else ""),
        "date_posted": datetime.fromtimestamp(created, timezone.utc).date().isoformat() if created else "",
        "n_photos": len(images),
        "photo_urls": " ".join(images[:5]),
        "views": it.get("views"),
        "impressions": it.get("impressions"),
        "favorite_count": it.get("favorite_count"),
        "callers_count": it.get("callers_count"),
        "writers_count": it.get("writers_count"),
        "is_vip": it.get("is_vip"),
        "description": " ".join(str(it.get("description") or "").split()),
        "lat": it.get("lat") or "",
        "lon": it.get("lng") or "",
    }


def scrape_catalog(max_pages: int) -> pd.DataFrame:
    rows, page, page_count = {}, 1, max_pages
    while page <= min(max_pages, page_count):
        print(f"Каталог, страница {page}/{page_count}...")
        html = polite_get(CATALOG.format(page=page))
        nd = next_data(html) if html else None
        feed = find_query(nd, lambda q, d: isinstance(d, dict) and "pages" in d) if nd else None
        if not feed:
            print("  не нашёл данные на странице — останавливаюсь")
            break
        p0 = feed["pages"][0]
        page_count = min(max_pages, (p0.get("_meta") or {}).get("pageCount", page_count))
        new = 0
        for it in p0.get("items", []):
            if it.get("id") and it["id"] not in rows:
                rows[it["id"]] = item_to_row(it)
                new += 1
        print(f"  +{new}, всего {len(rows)}")
        page += 1
    return pd.DataFrame(rows.values())


def enrich_details(df: pd.DataFrame) -> pd.DataFrame:
    if "details_done" not in df.columns:
        df["details_done"] = False
    cols = ["area_m2", "area_from_text", "floor", "owner_type", "district", "address"]
    df[cols] = df[cols].astype(object)
    done = df["details_done"].fillna(False).astype(str).isin(["True", "true", "1"])
    no_area = pd.to_numeric(df["area_m2"], errors="coerce").isna()
    # Only listings without area need the detail page
    todo = df.index[~done & (no_area | ALL_DETAILS)]
    print(f"Детали нужно скачать для {len(todo)} объявлений")
    for n, i in enumerate(todo, 1):
        html = polite_get(df.at[i, "url"])
        nd = next_data(html) if html else None
        ad = find_query(nd, lambda q, d: isinstance(d, dict) and d.get("id") == df.at[i, "lalafo_id"]) \
            if nd else None
        if ad:
            full = item_to_row({**ad, "ad_label": df.at[i, "object_type_raw"]})
            for col in cols:
                if full[col] not in ("", None):
                    df.at[i, col] = full[col]
            df.at[i, "details_done"] = True
        if n % 25 == 0:
            df.to_csv(OUT, index=False)
            print(f"  [{n}/{len(todo)}] сохранено")
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-pages", type=int, default=1000)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--details-all", action="store_true", help="детали для всех, а не только без площади")
    args = ap.parse_args()
    global ALL_DETAILS
    ALL_DETAILS = args.details_all
    args.details = args.details or args.details_all

    if OUT.exists() and args.details:
        df = pd.read_csv(OUT)
        print(f"Беру уже собранный каталог: {len(df)} объявлений")
    else:
        df = scrape_catalog(args.max_pages)
        df.to_csv(OUT, index=False)
        print(f"Каталог сохранён: {len(df)} объявлений → {OUT}")

    if args.details:
        df = enrich_details(df)
        df.to_csv(OUT, index=False)

    print(f"Площадь известна у {pd.to_numeric(df['area_m2'], errors='coerce').notna().mean():.0%} объявлений")
    print("Готово.")


if __name__ == "__main__":
    main()
