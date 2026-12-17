"""Scrape commercial rental listings in Bishkek from house.kg.

Listing data is read from the schema.org JSON-LD block, characteristics from <dl>.
Resumable. Phone numbers and owner names are not stored.

Usage: python scripts/00_scrape_housekg.py [--max-pages N]
Output: data/raw/listings_housekg.csv
"""
import argparse
import csv
import json
import random
import re
import time

import requests
from bs4 import BeautifulSoup

from common import property_type
from config import RAW

BASE = "https://www.house.kg"
CATALOG = BASE + "/snyat-kommercheskaia-nedvijimost?town=2&page={page}"
OUT = RAW / "listings_housekg.csv"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept-Language": "ru-RU,ru;q=0.9",
}
FIELDS = ["source", "url", "house_id", "title", "property_type", "object_type_raw", "district",
          "address", "area_m2", "price", "currency", "floor", "floors_total", "condition",
          "heating", "rent_period", "owner_type", "date_posted", "n_photos", "photo_urls",
          "description", "lat", "lon"]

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


def parse_listing(html: str, url: str) -> dict | None:
    soup = BeautifulSoup(html, "html.parser")

    ld = None
    for s in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(s.string or "", strict=False)
        except (json.JSONDecodeError, TypeError):
            continue
        if isinstance(data, dict) and data.get("@type") == "RealEstateListing":
            ld = data
            break
    if ld is None:
        return None
    about = ld.get("about") or {}
    offer = ld.get("offers") or {}
    geo = about.get("geo") or {}
    addr = about.get("address") or {}
    images = ld.get("image") or []

    chars = {}
    for dt in soup.find_all("dt"):
        dd = dt.find_next_sibling("dd")
        if dd:
            chars[dt.get_text(" ", strip=True)] = dd.get_text(" ", strip=True)

    text = soup.get_text("\n", strip=True)
    m_id = re.search(r"ID:\s*(\d+)", text)
    owner = "собственник" if re.search(r"\bСобственник\b", text) else \
        ("агентство" if re.search(r"Агентство|Риелтор|Компания", text) else "")

    obj_type = chars.get("Тип объекта", "")
    return {
        "source": "house.kg",
        "url": url,
        "house_id": m_id.group(1) if m_id else "",
        "title": ld.get("name", ""),
        "property_type": property_type(obj_type, ld.get("name", "")),
        "object_type_raw": obj_type,
        "district": chars.get("Район", ""),
        "address": addr.get("streetAddress", ""),
        "area_m2": (about.get("floorSize") or {}).get("value", ""),
        "price": offer.get("price", ""),
        "currency": offer.get("priceCurrency", ""),
        "floor": chars.get("Этаж", ""),
        "floors_total": chars.get("Этажность", ""),
        "condition": chars.get("Состояние", ""),
        "heating": chars.get("Отопление", ""),
        "rent_period": chars.get("Период аренды", ""),
        "owner_type": owner,
        "date_posted": ld.get("datePosted", ""),
        "n_photos": len(images),
        "photo_urls": " ".join(images[:5]),
        "description": (ld.get("description") or "").replace("\n", " ").strip(),
        "lat": geo.get("latitude", ""),
        "lon": geo.get("longitude", ""),
    }


def collect_links(max_pages: int) -> list[str]:
    links, page = [], 1
    while page <= max_pages:
        print(f"Каталог, страница {page}...")
        html = polite_get(CATALOG.format(page=page))
        if not html:
            break
        soup = BeautifulSoup(html, "html.parser")
        found = {a["href"].split("?")[0] for a in soup.select('a[href*="/details/"]')}
        new = [BASE + h if h.startswith("/") else h for h in found]
        new = [u for u in new if u not in links]
        if not new:
            print("  новых объявлений нет — каталог закончился")
            break
        links.extend(new)
        print(f"  +{len(new)}, всего ссылок {len(links)}")
        page += 1
    return links


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-pages", type=int, default=100)
    args = ap.parse_args()

    done = set()
    if OUT.exists():
        with open(OUT, encoding="utf-8") as f:
            done = {row["url"] for row in csv.DictReader(f)}
        print(f"Уже собрано раньше: {len(done)} — их пропускаю")

    links = [u for u in collect_links(args.max_pages) if u not in done]
    print(f"Нужно скачать объявлений: {len(links)}")

    new_file = not OUT.exists()
    with open(OUT, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            w.writeheader()
        for i, url in enumerate(links, 1):
            html = polite_get(url)
            row = parse_listing(html, url) if html else None
            if row is None:
                print(f"[{i}/{len(links)}] не удалось разобрать {url}")
                continue
            w.writerow(row)
            f.flush()
            print(f"[{i}/{len(links)}] {row['title'][:45]} | {row['price']} {row['currency']}")
    print(f"Готово → {OUT}")


if __name__ == "__main__":
    main()
