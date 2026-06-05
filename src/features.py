from __future__ import annotations

import numpy as np
import pandas as pd


FEATURE_COLUMNS = [
    "price_gap_to_market",
    "price_volatility_12m",
    "dependency_share",
    "alternative_supplier_count",
    "documentation_missing_rate",
    "documentation_inconsistency_rate",
    "testing_coverage_rate",
    "testing_nonconformity_rate",
    "audit_score",
    "open_corrective_action_rate",
    "traceability_gap_rate",
    "volume_anomaly_score",
]


def build_supplier_ingredient_features(raw_data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    suppliers = raw_data["suppliers"].copy()
    ingredients = raw_data["ingredients"].copy()
    pairs = raw_data["supplier_ingredients"].copy()
    lots = raw_data["purchase_lots"].copy()
    docs = raw_data["documentation_records"].copy()
    tests = raw_data["testing_records"].copy()
    audits = raw_data["audit_records"].copy()

    pair_meta = pairs.merge(suppliers, on="supplier_id", how="left").merge(ingredients, on="ingredient_id", how="left")
    lot_features = _lot_features(lots)
    doc_features = _documentation_features(lots, docs)
    test_features = _testing_features(lots, tests)
    audit_features = _audit_features(audits)

    features = (
        pair_meta.merge(lot_features, on="supplier_ingredient_id", how="left")
        .merge(doc_features, on="supplier_ingredient_id", how="left")
        .merge(test_features, on="supplier_ingredient_id", how="left")
        .merge(audit_features, on="supplier_id", how="left")
    )

    for column in FEATURE_COLUMNS:
        if column not in features:
            features[column] = np.nan
    return features


def _lot_features(lots: pd.DataFrame) -> pd.DataFrame:
    work = lots.copy()
    work["price_gap"] = (work["unit_price"] - work["market_reference_price"]).abs() / work["market_reference_price"]
    work["volume_anomaly"] = (work["received_quantity"] - work["declared_quantity"]).abs() / work["declared_quantity"]
    grouped = work.groupby("supplier_ingredient_id")
    return grouped.agg(
        price_gap_to_market=("price_gap", "mean"),
        price_volatility_12m=("unit_price", lambda s: float(0.0 if s.mean() == 0 or len(s) < 2 else s.std(ddof=0) / s.mean())),
        volume_anomaly_score=("volume_anomaly", "mean"),
    ).reset_index()


def _documentation_features(lots: pd.DataFrame, docs: pd.DataFrame) -> pd.DataFrame:
    work = docs.merge(lots[["lot_id", "supplier_ingredient_id"]], on="lot_id", how="left")
    traceability = work[work["document_type"].isin(["batch_traceability_record", "origin_declaration"])].copy()

    base = work.groupby("supplier_ingredient_id").agg(
        documentation_missing_rate=("is_present", lambda s: float(1 - s.mean())),
        documentation_inconsistency_rate=("is_consistent", lambda s: float(1 - s.mean())),
    )
    trace = traceability.groupby("supplier_ingredient_id").agg(
        traceability_gap_rate=("is_consistent", lambda s: float(1 - s.mean()))
    )
    return base.join(trace, how="left").reset_index()


def _testing_features(lots: pd.DataFrame, tests: pd.DataFrame) -> pd.DataFrame:
    work = tests.merge(lots[["lot_id", "supplier_ingredient_id"]], on="lot_id", how="left")
    work["performed_count"] = work["test_performed"].astype(int)
    work["nonconforming_count"] = ((work["test_performed"]) & (work["test_result"] != "pass")).astype(int)

    grouped = work.groupby("supplier_ingredient_id").agg(
        testing_coverage_rate=("test_performed", "mean"),
        performed_count=("performed_count", "sum"),
        nonconforming_count=("nonconforming_count", "sum"),
    )
    grouped["testing_nonconformity_rate"] = np.where(
        grouped["performed_count"] > 0,
        grouped["nonconforming_count"] / grouped["performed_count"],
        np.nan,
    )
    return grouped.drop(columns=["performed_count", "nonconforming_count"]).reset_index()


def _audit_features(audits: pd.DataFrame) -> pd.DataFrame:
    latest = audits.sort_values("audit_date").groupby("supplier_id").tail(1).copy()
    latest["open_corrective_action_rate"] = (latest["corrective_actions_open"] / 5.0).clip(0, 1)
    return latest[["supplier_id", "audit_score", "open_corrective_action_rate"]]
