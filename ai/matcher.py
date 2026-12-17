"""Match commercial premises to a business request and explain the ranking.

score = weighted sum of: location potential, budget fit, area fit, features
(requested + critical for the business type), price vs similar listings, type match.
Weights are in WEIGHTS.
"""
from dataclasses import dataclass, field
from pathlib import Path

import re

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent / "data" / "processed" / "listings_scored.csv"

WEIGHTS = {
    "location": 0.25,
    "budget": 0.20,
    "area": 0.15,
    "features": 0.20,
    "price": 0.05,
    "type": 0.15,
}


# Features that matter for a business type even if the user did not ask for them
CRITICAL = {
    "cafe": ["ventilation", "water_sewage", "separate_entrance", "first_line"],
    "restaurant": ["ventilation", "water_sewage", "gas", "separate_entrance"],
    "pharmacy": ["first_line", "separate_entrance", "first_floor"],
    "barber": ["water_sewage", "first_floor"],
    "grocery": ["first_line", "separate_entrance", "first_floor"],
    "clinic": ["water_sewage", "bathroom", "separate_entrance"],
    "office": ["renovated", "parking"],
    "shop": ["first_line", "separate_entrance", "first_floor"],
    "warehouse": ["three_phase", "parking"],
}
# Titles that point to a different use of the premises
OFF_PURPOSE = r"учебн|курсы|школ|детск|офисн|кабинет|склад|цех|гараж|автосервис|автомойк"

# business type -> (location potential column, suitable property types, best property type)
BUSINESS = {
    "cafe":       ("potential_cafe",       ["cafe", "shop", "other"],                "cafe"),
    "restaurant": ("potential_restaurant", ["cafe", "other"],                        "cafe"),
    "pharmacy":   ("potential_pharmacy",   ["shop", "medical", "other"],             "shop"),
    "barber":     ("potential_barber",     ["salon", "shop", "office", "other"],     "salon"),
    "grocery":    ("potential_grocery",    ["shop", "other"],                        "shop"),
    "clinic":     ("potential_clinic",     ["medical", "office", "other"],           "medical"),
    "office":     (None,                   ["office", "other"],                      "office"),
    "shop":       ("potential_grocery",    ["shop", "other"],                        "shop"),
    "warehouse":  (None,                   ["warehouse", "other"],                   "warehouse"),
}

FEATURES_RU = {
    "separate_entrance": "отдельный вход", "first_line": "первая линия",
    "ventilation": "вытяжка", "bathroom": "санузел", "water_sewage": "вода и канализация",
    "gas": "газ", "three_phase": "3 фазы", "parking": "парковка",
    "air_conditioning": "кондиционер", "renovated": "ремонт", "first_floor": "первый этаж",
}
BUSINESS_RU = {
    "cafe": "кафе", "restaurant": "ресторана", "pharmacy": "аптеки", "barber": "салона",
    "grocery": "продуктового", "clinic": "клиники", "office": "офиса", "shop": "магазина",
    "warehouse": "склада",
}


@dataclass
class MatchRequest:
    business_type: str
    budget_max: float
    area_min: float = 0
    area_max: float = 100000
    districts: list[str] = field(default_factory=list)
    required_features: list[str] = field(default_factory=list)
    min_power_kw: float | None = None
    limit: int = 10


def _flag(v):
    if isinstance(v, str):
        return {"True": True, "False": False}.get(v)
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return None
    return bool(v)


def _fmt(x) -> str:
    return f"{int(round(x)):,}".replace(",", " ")


class Matcher:
    def __init__(self, path: Path = DATA):
        self.df = pd.read_csv(path)
        self.df["district"] = self.df["district"].fillna("").astype(str)
        self.df["address"] = self.df["address"].fillna("").astype(str)

    def match(self, req: MatchRequest) -> list[dict]:
        if req.business_type not in BUSINESS:
            raise ValueError(f"unknown business_type: {req.business_type}")
        pot_col, types, best_type = BUSINESS[req.business_type]
        d = self.df

        # Hard filters (with a small tolerance on budget and area)
        m = d["property_type"].isin(types)
        m &= d["price_kgs"] <= req.budget_max * 1.10
        m &= d["area_m2"].between(req.area_min * 0.85, req.area_max * 1.15)
        if req.districts:
            text = (d["district"] + " " + d["address"]).str.lower()
            m &= text.apply(lambda t: any(x.lower() in t for x in req.districts))
        for f in req.required_features:
            if f in d.columns:
                m &= d[f].map(_flag) != False  # noqa: E712  explicit "no" excludes
        if req.min_power_kw:
            m &= ~(d["power_kw"] < req.min_power_kw)
        cand = d[m]

        results = []
        for _, r in cand.iterrows():
            scores, reasons, warnings = {}, [], []

            if pot_col and pd.notna(r.get(pot_col)):
                scores["location"] = r[pot_col] / 10
                lvl = "высокий" if r[pot_col] >= 7 else ("средний" if r[pot_col] >= 4 else "низкий")
                reasons.append(f"{lvl} потенциал для {BUSINESS_RU[req.business_type]}: {r[pot_col]:.1f}/10")
            elif pd.notna(r.get("interest_score")):
                scores["location"] = r["interest_score"] / 10
            else:
                scores["location"] = 0.5

            ratio = r["price_kgs"] / req.budget_max
            if ratio <= 1:
                scores["budget"] = 1.0
                reasons.append(f"в бюджете: {_fmt(r['price_kgs'])} из {_fmt(req.budget_max)} сом")
            else:
                scores["budget"] = max(0, 0.7 - (ratio - 1) * 5)
                warnings.append(f"дороже бюджета на {(ratio - 1) * 100:.0f}%")

            a = r["area_m2"]
            if req.area_min <= a <= req.area_max:
                scores["area"] = 1.0
                reasons.append(f"площадь {a:.0f} м² — в нужном диапазоне")
            else:
                edge = req.area_min if a < req.area_min else req.area_max
                scores["area"] = max(0, 1 - abs(a - edge) / max(edge, 1) * 3)
                warnings.append(f"площадь {a:.0f} м² — чуть вне диапазона")

            vals = []
            for f in req.required_features:
                v = _flag(r.get(f))
                name = FEATURES_RU.get(f, f)
                if v is True:
                    vals.append(1.0)
                    reasons.append(f"{name} ✓")
                else:
                    vals.append(0.4)
                    warnings.append(f"{name}: не указано, уточните у владельца")
            for f in CRITICAL.get(req.business_type, []):
                if f in req.required_features:
                    continue
                v = _flag(r.get(f))
                if v is True:
                    vals.append(1.0)
                    reasons.append(f"{FEATURES_RU.get(f, f)} ✓")
                else:
                    vals.append(0.0 if v is False else 0.5)
            scores["features"] = float(np.mean(vals)) if vals else 0.5

            diff = r.get("price_vs_market_pct")
            if pd.notna(diff):
                scores["price"] = float(np.clip(0.5 - diff / 100, 0, 1))
                if diff <= -40:
                    scores["price"] = 0.5
                    warnings.append("цена намного ниже похожих — проверьте объявление")
                elif diff <= -10:
                    reasons.append("цена ниже похожих предложений")
                elif diff >= 20:
                    warnings.append("цена выше похожих предложений")
            else:
                scores["price"] = 0.5

            scores["type"] = 1.0 if r["property_type"] == best_type else 0.7
            if req.business_type in ("cafe", "restaurant", "pharmacy", "grocery", "shop", "barber") \
                    and re.search(OFF_PURPOSE, str(r["title"]).lower()):
                scores["type"] = 0.2
                warnings.append("помещение изначально под другой вид деятельности")

            total = sum(WEIGHTS[k] * scores[k] for k in WEIGHTS)
            results.append({
                "listing_id": int(r["listing_id"]),
                "title": r["title"],
                "url": r["url"],
                "source": r["source"],
                "property_type": r["property_type"],
                "district": r["district"] or r["address"],
                "price_kgs": float(r["price_kgs"]),
                "area_m2": float(a),
                "lat": float(r["lat"]),
                "lon": float(r["lon"]),
                "photo": str(r["photo_urls"]).split(" ")[0] if pd.notna(r.get("photo_urls")) else None,
                "match_score": round(total * 100),
                "scores": {k: round(v, 2) for k, v in scores.items()},
                "reasons": reasons,
                "warnings": warnings,
            })

        results.sort(key=lambda x: x["match_score"], reverse=True)
        return results[: req.limit]


if __name__ == "__main__":
    mt = Matcher()
    req = MatchRequest(business_type="cafe", budget_max=100000, area_min=30, area_max=80,
                       required_features=["separate_entrance"], limit=5)
    found = mt.match(req)
    if not found:
        print("Ничего не найдено — ослабь условия запроса")
    for x in found:
        print(f"{x['match_score']:3d}%  {x['title'][:50]}  | {_fmt(x['price_kgs'])} сом, {x['area_m2']:.0f} м²")
        print("      +", "; ".join(x["reasons"]))
        if x["warnings"]:
            print("      !", "; ".join(x["warnings"]))
