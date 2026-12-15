"""
Шаг 5. Модель потенциала локации (первая версия — математик потом улучшит).

Идея: число отзывов заведения в 2ГИС ≈ сколько людей туда ходит.
Модель учится по окружению (признаки из шага 4) предсказывать, сколько
отзывов наберёт кафе/аптека/барбершоп в данной точке. Чем больше прогноз,
тем выше потенциал места.

Вход:   templates → data/raw/venues.csv (заведения из 2ГИС, собираете вручную)
        data/processed/hex_features.csv
        data/processed/listings_final.csv (необязательно)
Выход:  data/processed/hex_scores.csv        — потенциал 0–10 для каждого шестиугольника и категории
        data/processed/listings_scored.csv   — объявления + потенциал локации по категориям
        data/processed/model_report.txt      — метрики качества (для питча)

Качество проверяем честно: "пространственная кросс-валидация" — модель
учится на одних районах, а проверяется на других, которых не видела.
Сравниваем с простым правилом "где больше жилья рядом — там лучше".

Запуск:  python scripts/05_location_model.py
"""
import h3
import lightgbm as lgb
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.model_selection import GroupKFold

from config import CATEGORIES, H3_RES, PROCESSED, RAW


def own_competitors(df: pd.DataFrame, cats: pd.Series) -> pd.DataFrame:
    """Добавляет столбцы own_k1/own_k3 — сколько конкурентов той же категории рядом."""
    out = df.copy()
    out["own_k1"] = [row.get(f"{c}_k1", 0) for (_, row), c in zip(df.iterrows(), cats)]
    out["own_k3"] = [row.get(f"{c}_k3", 0) for (_, row), c in zip(df.iterrows(), cats)]
    for c in CATEGORIES:
        out[f"is_{c}"] = (cats.values == c).astype(int)
    return out


def main():
    hexf = pd.read_csv(PROCESSED / "hex_features.csv").set_index("h3")
    feat_cols = [c for c in hexf.columns if c not in ("lat", "lon")]

    venues = pd.read_csv(RAW / "venues.csv")
    venues = venues[venues["category"].isin(CATEGORIES)].dropna(subset=["lat", "lon", "reviews"])
    venues["h3"] = [h3.latlng_to_cell(a, b, H3_RES) for a, b in zip(venues["lat"], venues["lon"])]
    venues = venues[venues["h3"].isin(hexf.index)].reset_index(drop=True)
    print(f"Заведений для обучения: {len(venues)}")
    print(venues["category"].value_counts().to_string())
    if len(venues) < 40:
        print("ВНИМАНИЕ: данных мало (нужно хотя бы 100+). Модель будет неточной.")

    X = own_competitors(hexf.loc[venues["h3"], feat_cols].reset_index(drop=True), venues["category"])
    # Заведение само себя считает конкурентом — вычитаем его
    X["own_k1"] = (X["own_k1"] - 1).clip(lower=0)
    X["own_k3"] = (X["own_k3"] - 1).clip(lower=0)
    y = np.log1p(venues["reviews"].astype(float))  # логарифм: отзывов бывает 3, а бывает 3000

    # Группы = крупные районы (H3 уровня 7, ~5 км²): проверяем на "чужих" районах
    groups = [h3.cell_to_parent(c, 7) for c in venues["h3"]]
    n_splits = min(5, len(set(groups)))
    params = dict(n_estimators=300, learning_rate=0.05, num_leaves=15,
                  min_child_samples=5, subsample=0.8, subsample_freq=1,
                  colsample_bytree=0.8, verbose=-1, random_state=42)

    pred = np.zeros(len(y))
    for tr, te in GroupKFold(n_splits=n_splits).split(X, y, groups):
        m = lgb.LGBMRegressor(**params).fit(X.iloc[tr], y.iloc[tr])
        pred[te] = m.predict(X.iloc[te])

    rho_model = spearmanr(pred, y).statistic
    rho_base = spearmanr(X["res_area_k2"], y).statistic
    report = (
        f"Заведений: {len(venues)}, фолдов пространственной CV: {n_splits}\n"
        f"Spearman модели (на незнакомых районах): {rho_model:.3f}\n"
        f"Spearman простого правила 'больше жилья рядом': {rho_base:.3f}\n"
        f"Spearman: 1 = идеально упорядочивает места, 0 = случайно.\n"
    )
    print(report)
    (PROCESSED / "model_report.txt").write_text(report, encoding="utf-8")

    # Финальная модель на всех данных + важность признаков
    model = lgb.LGBMRegressor(**params).fit(X, y)
    imp = pd.Series(model.feature_importances_, index=X.columns).sort_values(ascending=False)
    print("Самые важные признаки:\n" + imp.head(8).to_string())

    # Потенциал каждого шестиугольника для каждой категории
    allhex = hexf[feat_cols].reset_index()
    scores = []
    for c in CATEGORIES:
        Xc = own_competitors(allhex[feat_cols], pd.Series([c] * len(allhex)))
        p = model.predict(Xc[X.columns])
        # Перевод в шкалу 0–10 по рангу (10 = лучшие места города)
        score = pd.Series(p).rank(pct=True) * 10
        scores.append(pd.DataFrame({"h3": allhex["h3"], "category": c,
                                    "pred_log_reviews": np.round(p, 3),
                                    "potential": score.round(1)}))
    hs = pd.concat(scores, ignore_index=True)
    hs.to_csv(PROCESSED / "hex_scores.csv", index=False)
    print(f"→ data/processed/hex_scores.csv ({len(hs)} строк)")

    # Потенциал локации для каждого объявления
    lf = PROCESSED / "listings_final.csv"
    if lf.exists():
        ls = pd.read_csv(lf).dropna(subset=["lat", "lon"])
        ls["h3"] = [h3.latlng_to_cell(a, b, H3_RES) for a, b in zip(ls["lat"], ls["lon"])]
        wide = hs.pivot(index="h3", columns="category", values="potential").add_prefix("potential_")
        ls = ls.merge(wide, left_on="h3", right_index=True, how="left")
        ls.to_csv(PROCESSED / "listings_scored.csv", index=False)
        print(f"→ data/processed/listings_scored.csv ({len(ls)} объявлений)")


if __name__ == "__main__":
    main()
