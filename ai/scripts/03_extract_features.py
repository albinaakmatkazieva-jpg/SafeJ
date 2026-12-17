"""Extract premises features (entrance, ventilation, power, ...) from listing text.

Each flag is True / False / NaN (not mentioned). No synthetic values.

Output: data/processed/listings_final.csv, features_coverage.csv
"""
import re

import numpy as np
import pandas as pd

from config import PROCESSED

FLAGS = {
    "separate_entrance": (r"отдельн\w*\s+вход\w*|свой вход|вход с улицы|отдельно стоящ",
                          r"(без|нет)\s+отдельн\w*\s+вход"),
    "first_line": (r"перв\w*\s+линии?|1[\s-]?(я|ая)?\s*линии?|красн\w* линии",
                   r"не\s+первая линия|вторая линия|2[\s-]?(я|ая)?\s*линия"),
    "ventilation": (r"вытяжк|вентиляц|приточн",
                    r"(без|нет)\s+(вытяжк|вентиляц)"),
    "bathroom": (r"санузел|сан\.?\s?узел|с/у|туалет|wc\b",
                 r"(без|нет)\s+(санузл|туалет)"),
    "water_sewage": (r"водопровод|водоснабжен|канализац|горяч\w* вод|холодн\w* вод|вода есть|есть вода",
                     r"(без|нет)\s+(вод[ыа]|канализац)"),
    "gas": (r"\bгаз\b|газов|газифиц",
            r"(без|нет)\s+газа"),
    "three_phase": (r"3[\s-]?(х\s*)?фаз|тр[её]хфаз|380\s*в|380v",
                    r"(без|нет)\s+(3[\s-]?фаз|тр[её]хфаз)"),
    "parking": (r"парковк|парковоч|паркинг|стоянк",
                r"(без|нет)\s+парковк"),
    "air_conditioning": (r"кондиционер|сплит",
                         r"(без|нет)\s+кондиционер"),
    "renovated": (r"с ремонтом|евроремонт|свеж\w* ремонт|дизайнерск\w* ремонт|после ремонта|хорош\w* ремонт",
                  r"без ремонта|под самоотделк|\bпсо\b|черновая|требует ремонт"),
    "basement": (r"цокол|подвал|полуподвал", r"не\s+подвал|не\s+цокол"),
}

POWER_RE = re.compile(r"(\d{1,4}(?:[.,]\d)?)\s*(?:квт|кв\.?\s?т|kw)\b", re.IGNORECASE)


def detect(text: str, pos: str, neg: str):
    t = text.lower()
    # Explicit negation wins: "без вытяжки" -> False
    if re.search(neg, t):
        return False
    if re.search(pos, t):
        return True
    return np.nan


def power_kw(text: str):
    m = POWER_RE.search(text)
    if not m:
        return np.nan
    v = float(m.group(1).replace(",", "."))
    return v if 1 <= v <= 2000 else np.nan


def main():
    df = pd.read_csv(PROCESSED / "listings_clean.csv")
    text = (df["title"].fillna("") + " " + df["description"].fillna("")).astype(str)

    for name, (pos, neg) in FLAGS.items():
        df[name] = text.apply(lambda t: detect(t, pos, neg)).astype(object)

    df["power_kw"] = text.apply(power_kw)

    cond = df["condition"].fillna("").astype(str).str.lower()
    df.loc[cond.str.contains("евро|хорош|дизайн"), "renovated"] = True
    df.loc[cond.str.contains("пso|псо|самоотдел|черн"), "renovated"] = False
    df.loc[df["floor"] == 0, "basement"] = True
    first_floor = df["floor"] == 1
    df["first_floor"] = np.where(df["floor"].notna(), first_floor, np.nan)

    purpose_map = {"cafe": "общепит", "shop": "торговля", "salon": "услуги",
                   "office": "офис", "warehouse": "склад/производство",
                   "medical": "медицина", "other": "свободное"}
    df["purpose"] = df["property_type"].map(purpose_map).fillna("свободное")

    df.to_csv(PROCESSED / "listings_final.csv", index=False)

    params = list(FLAGS) + ["power_kw", "first_floor"]
    rows = []
    for p in params:
        col = df[p]
        known = col.notna().mean()
        yes = (col > 0).mean() if p == "power_kw" else (col == True).mean()
        rows.append({"параметр": p, "указано_%": round(known * 100, 1),
                     "есть_%": round(yes * 100, 1)})
    cov = pd.DataFrame(rows).sort_values("указано_%", ascending=False)
    cov.to_csv(PROCESSED / "features_coverage.csv", index=False)

    print(f"Объявлений: {len(df)}")
    print("Сколько объявлений упоминают параметр (указано_%) и сколько говорят 'есть' (есть_%):")
    print(cov.to_string(index=False))
    print("→ data/processed/listings_final.csv")


if __name__ == "__main__":
    main()
