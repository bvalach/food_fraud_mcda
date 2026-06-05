from __future__ import annotations

import numpy as np
import pandas as pd

from src.criteria import CRITERION_CODES


def run_topsis(criteria_scores: pd.DataFrame, dematel_results: pd.DataFrame) -> pd.DataFrame:
    weights = dematel_results.set_index("criterion_code").loc[CRITERION_CODES, "weight"].to_numpy(dtype=float)
    decision = criteria_scores[CRITERION_CODES].to_numpy(dtype=float)
    closeness, distance_high, distance_low = calculate_topsis(decision, weights)

    result = criteria_scores[
        [
            "supplier_ingredient_id",
            "supplier_id",
            "supplier_name",
            "ingredient_id",
            "ingredient_name",
            "commodity_group",
            "supplier_tier",
            "confidence_score",
            "confidence_level",
        ]
    ].copy()
    result["food_fraud_vulnerability_index"] = closeness
    result["distance_to_high_vulnerability_ideal"] = distance_high
    result["distance_to_low_vulnerability_ideal"] = distance_low
    result["_criteria_mean"] = criteria_scores[CRITERION_CODES].mean(axis=1)
    result = result.sort_values(
        by=["food_fraud_vulnerability_index", "_criteria_mean", "supplier_ingredient_id"],
        ascending=[False, False, True],
        kind="mergesort",
    ).reset_index(drop=True)
    result["rank"] = np.arange(1, len(result) + 1)
    return result.drop(columns=["_criteria_mean"])


def calculate_topsis(decision_matrix: np.ndarray, weights: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    decision = np.array(decision_matrix, dtype=float)
    weights = np.array(weights, dtype=float)
    if decision.ndim != 2:
        raise ValueError("TOPSIS decision matrix must be two-dimensional.")
    if decision.shape[1] != len(weights):
        raise ValueError("TOPSIS weights length must match decision matrix columns.")
    if np.any(weights < 0) or not np.isclose(weights.sum(), 1.0):
        raise ValueError("TOPSIS weights must be non-negative and sum to 1.")

    denominators = np.sqrt((decision**2).sum(axis=0))
    normalized = np.divide(decision, denominators, out=np.zeros_like(decision), where=denominators != 0)
    weighted = normalized * weights
    high_ideal = weighted.max(axis=0)
    low_ideal = weighted.min(axis=0)
    distance_high = np.sqrt(((weighted - high_ideal) ** 2).sum(axis=1))
    distance_low = np.sqrt(((weighted - low_ideal) ** 2).sum(axis=1))
    total_distance = distance_high + distance_low
    closeness = np.divide(distance_low, total_distance, out=np.full(len(decision), 0.5), where=total_distance != 0)
    return closeness, distance_high, distance_low
