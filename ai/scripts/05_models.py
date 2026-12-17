"""Models, all validated with spatial (district-grouped) cross-validation.

A. Location potential: expected vs actual number of businesses per H3 cell.
B. Fair price per m2 for each listing.
C. Renter interest from Lalafo engagement (contacts per 1,000 impressions).

Output: data/processed/hex_scores.csv, listings_scored.csv, model_report.txt
"""
import h3
import lightgbm as lgb
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.model_selection import GroupKFold

from config import CATEGORIES, H3_RES, PROCESSED

PARAMS = dict(n_estimators=400, learning_rate=0.04, num_leaves=15, min_child_samples=10,
              subsample=0.8, subsample_freq=1, colsample_bytree=0.8, verbose=-1, random_state=42)
FLAG_COLS = ["separate_entrance", "first_line", "ventilation", "bathroom", "water_sewage", "gas",
             "three_phase", "parking", "air_conditioning", "renovated", "basement", "first_floor"]
report = []


def log(line=""):
    print(line)
    report.append(line)


def region_groups(cells) -> list:
    return [h3.cell_to_parent(c, 7) for c in cells]


# Out-of-fold: each row is predicted by a model that has not seen its district
def oof_predict(X, y, groups, objective="regression"):
    pred = np.zeros(len(y))
    n = min(5, len(set(groups)))
    for tr, te in GroupKFold(n_splits=n).split(X, y, groups):
        m = lgb.LGBMRegressor(objective=objective, **PARAMS).fit(X.iloc[tr], y.iloc[tr])
        pred[te] = m.predict(X.iloc[te])
    return pred


def to_score(values) -> pd.Series:
    return (pd.Series(values).rank(pct=True) * 10).round(1)


def location_potential(hexf: pd.DataFrame) -> pd.DataFrame:
    log("=== A. Потенциал локации (рыночные пробелы) ===")
    groups = region_groups(hexf["h3"])
    out = []
    for cat in CATEGORIES:
        target = f"{cat}_k1"
        if target not in hexf.columns:
            log(f"{cat}: нет таких объектов в OSM — пропускаю")
            continue
        feats = [c for c in hexf.columns
                 if c not in ("h3", "lat", "lon") and not c.startswith(f"{cat}_")]
        X, y = hexf[feats], hexf[target]
        expected = np.clip(oof_predict(X, y, groups, objective="poisson"), 0, None)
        rho = spearmanr(expected, y).statistic
        rho_base = spearmanr(hexf["res_area_k2"], y).statistic
        log(f"{cat:10s} объектов в городе: {int(hexf[f'{cat}_k1'].sum() / 7):5d} | "
            f"Spearman модели {rho:.2f} vs правило 'больше жилья' {rho_base:.2f}")
        gap = expected - y
        # High demand and few competitors -> high potential
        potential = to_score(gap + 0.5 * expected)
        out.append(pd.DataFrame({"h3": hexf["h3"], "lat": hexf["lat"], "lon": hexf["lon"],
                                 "category": cat, "expected": expected.round(2),
                                 "actual": y.values, "potential": potential.values}))
    log()
    return pd.concat(out, ignore_index=True)


def listing_matrix(ls: pd.DataFrame, hexf: pd.DataFrame) -> pd.DataFrame:
    hf = hexf.set_index("h3").drop(columns=["lat", "lon"])
    X = hf.reindex(ls["h3"]).reset_index(drop=True)
    X["log_area"] = np.log1p(pd.to_numeric(ls["area_m2"], errors="coerce")).values
    X["floor"] = pd.to_numeric(ls["floor"], errors="coerce").values
    X["from_lalafo"] = (ls["source"] == "lalafo").astype(int).values
    X["coords_landmark"] = (ls["coords_precision"] == "landmark").astype(int).values
    for f in FLAG_COLS:
        if f in ls.columns:
            X[f] = ls[f].map({True: 1, False: 0, "True": 1, "False": 0}).values
    for t in sorted(ls["property_type"].dropna().unique()):
        X[f"type_{t}"] = (ls["property_type"] == t).astype(int).values
    return X


def fair_price(ls: pd.DataFrame, X: pd.DataFrame) -> pd.Series:
    log("=== B. Справедливая цена за м² ===")
    y = np.log(ls["price_per_m2"].astype(float))
    groups = region_groups(ls["h3"])
    pred = np.exp(oof_predict(X, y.reset_index(drop=True), groups, objective="huber"))
    actual = ls["price_per_m2"].values
    err_model = np.median(np.abs(pred - actual) / actual)
    base = ls.groupby("property_type")["price_per_m2"].transform("median").values
    err_base = np.median(np.abs(base - actual) / actual)
    log(f"Объявлений: {len(ls)}")
    log(f"Типичная ошибка модели: {err_model:.0%} | правило 'медиана по типу помещения': {err_base:.0%}")
    log()
    return pd.Series(pred, index=ls.index)

def renter_interest(ls: pd.DataFrame, X: pd.DataFrame) -> pd.Series | None:
    log("=== C. Интерес арендаторов (сигналы Lalafo) ===")
    imp = pd.to_numeric(ls.get("impressions"), errors="coerce")
    contacts = sum(pd.to_numeric(ls.get(c), errors="coerce").fillna(0)
                   for c in ["callers_count", "writers_count", "favorite_count"])
    # Contact rate is less affected by paid promotion than raw counts
    mask = (ls["source"] == "lalafo") & (imp >= 300)
    if mask.sum() < 100:
        log(f"Мало объявлений Lalafo с показами ({int(mask.sum())}) — модель пропущена")
        log()
        return None
    y = np.log1p(contacts[mask] / imp[mask] * 1000).reset_index(drop=True)
    Xm = X[mask.values].reset_index(drop=True).copy()
    Xm["log_price_m2"] = np.log(ls.loc[mask, "price_per_m2"].astype(float)).values
    groups = region_groups(ls.loc[mask, "h3"])
    pred = oof_predict(Xm, y, groups)
    rho = spearmanr(pred, y).statistic
    log(f"Объявлений Lalafo с показами: {int(mask.sum())}")
    log(f"Spearman модели (на незнакомых районах): {rho:.2f}  (0 = случайно, 1 = идеально)")
    model = lgb.LGBMRegressor(**PARAMS).fit(Xm, y)
    imp_s = pd.Series(model.feature_importances_, index=Xm.columns).sort_values(ascending=False)
    log("Что сильнее всего влияет на интерес: " + ", ".join(imp_s.head(6).index))
    log()
    Xall = X.copy()
    Xall["log_price_m2"] = np.log(ls["price_per_m2"].astype(float)).values
    return pd.Series(model.predict(Xall[Xm.columns]), index=ls.index)


def main():
    hexf = pd.read_csv(PROCESSED / "hex_features.csv")
    hex_scores = location_potential(hexf)
    hex_scores.to_csv(PROCESSED / "hex_scores.csv", index=False)

    ls_all = pd.read_csv(PROCESSED / "listings_final.csv")
    ls = ls_all[ls_all["coords_ok"].astype(str) == "True"].copy()
    ls["h3"] = [h3.latlng_to_cell(a, b, H3_RES) for a, b in zip(ls["lat"], ls["lon"])]
    ls = ls[ls["h3"].isin(set(hexf["h3"]))].reset_index(drop=True)
    X = listing_matrix(ls, hexf)

    ls["fair_price_per_m2"] = fair_price(ls, X).round(0)
    ls["price_vs_market_pct"] = ((ls["price_per_m2"] / ls["fair_price_per_m2"] - 1) * 100).round(0)
    interest = renter_interest(ls, X)
    if interest is not None:
        ls["interest_score"] = to_score(interest.values).values

    wide = hex_scores.pivot(index="h3", columns="category", values="potential").add_prefix("potential_")
    ls = ls.merge(wide, left_on="h3", right_index=True, how="left")
    ls.to_csv(PROCESSED / "listings_scored.csv", index=False)

    (PROCESSED / "model_report.txt").write_text("\n".join(report), encoding="utf-8")
    log(f"→ data/processed/hex_scores.csv ({len(hex_scores)} строк)")
    log(f"→ data/processed/listings_scored.csv ({len(ls)} объявлений с координатами)")
    log("→ data/processed/model_report.txt")


if __name__ == "__main__":
    main()
