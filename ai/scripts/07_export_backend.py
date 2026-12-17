"""Export the catalog table for the backend (PostgreSQL / Spring Boot entity Property).

Output: data/processed/properties.csv  (columns match docs/properties.sql)
"""
import pandas as pd

from config import PROCESSED

FEATURES = ["separate_entrance", "first_line", "ventilation", "bathroom", "water_sewage", "gas",
            "three_phase", "parking", "air_conditioning", "renovated"]
TYPE_RU = {"cafe": "Кафе, общепит", "shop": "Магазин, торговля", "salon": "Салон, услуги",
           "office": "Офис", "warehouse": "Склад, производство", "medical": "Медицина",
           "other": "Свободное назначение"}


def to_bool(v):
    return {"True": "true", "False": "false", True: "true", False: "false"}.get(v, "")


def main():
    ls = pd.read_csv(PROCESSED / "listings_scored.csv")
    photos = ls["photo_urls"].fillna("").astype(str).str.split()
    out = pd.DataFrame({
        "id": ls["listing_id"],
        "title": ls["title"],
        "description": ls["description"],
        "property_type": ls["property_type"],
        "property_type_ru": ls["property_type"].map(TYPE_RU),
        "district": ls["district"].fillna("").where(ls["district"].fillna("") != "", ls["address"]),
        "address": ls["address"],
        "lat": ls["lat"].round(6),
        "lon": ls["lon"].round(6),
        "area_m2": ls["area_m2"].round(1),
        "price_kgs": ls["price_kgs"].round(0).astype("Int64"),
        "price_per_m2": ls["price_per_m2"].round(0).astype("Int64"),
        "floor": ls["floor"].astype("Int64"),
        "floors_total": ls["floors_total"].astype("Int64"),
        "owner_type": ls["owner_type"].fillna(""),
        "main_photo": photos.str[0].fillna(""),
        "photos": photos.str.join(" "),
        "power_kw": ls["power_kw"],
        **{f: ls[f].map(to_bool) for f in FEATURES},
        "source": ls["source"],
        "source_url": ls["url"],
        "date_posted": pd.to_datetime(ls["date_posted"], errors="coerce").dt.date,
    })
    out.to_csv(PROCESSED / "properties.csv", index=False)
    print(f"{len(out)} помещений, {len(out.columns)} полей → data/processed/properties.csv")


if __name__ == "__main__":
    main()
