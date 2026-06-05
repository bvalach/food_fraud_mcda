from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import yaml


CRITERION_CODES = [f"C{idx}" for idx in range(1, 9)]


def load_criteria_config(path: str | Path = "config/criteria_config.yaml") -> dict:
    with Path(path).open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def normalize_vulnerability_criteria(
    features: pd.DataFrame,
    config_path: str | Path = "config/criteria_config.yaml",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    config = load_criteria_config(config_path)
    criteria_config = config["criteria"]
    constant_value = float(config["normalization"].get("constant_column_value", 0.5))
    categorical_encoding = config.get("categorical_encoding", {})

    source_cache: dict[str, pd.Series] = {}
    source_observed: dict[str, pd.Series] = {}
    for criterion in criteria_config.values():
        for indicator in criterion["indicators"]:
            source = indicator["source"]
            if source not in source_cache:
                source_cache[source], source_observed[source] = _prepare_source(
                    features,
                    source,
                    categorical_encoding,
                    constant_value,
                )

    criteria_scores = features[
        [
            "supplier_ingredient_id",
            "supplier_id",
            "supplier_name",
            "ingredient_id",
            "ingredient_name",
            "commodity_group",
            "supplier_tier",
        ]
    ].copy()

    for code, criterion in criteria_config.items():
        total = pd.Series(0.0, index=features.index)
        for indicator in criterion["indicators"]:
            values = source_cache[indicator["source"]]
            oriented = values if indicator["direction"] == "direct" else 1 - values
            total = total + float(indicator["weight"]) * oriented
        criteria_scores[code] = total.clip(0, 1)

    expected_indicator_count = len(source_cache)
    observed_count = pd.DataFrame(source_observed).sum(axis=1)
    criteria_scores["confidence_score"] = (observed_count / expected_indicator_count).astype(float)
    criteria_scores["confidence_level"] = criteria_scores["confidence_score"].apply(
        lambda value: confidence_level(value, config)
    )

    source_quality = pd.DataFrame(source_observed)
    source_quality.insert(0, "supplier_ingredient_id", features["supplier_ingredient_id"])
    return criteria_scores, source_quality


def confidence_level(score: float, config: dict) -> str:
    thresholds = config["confidence"]["thresholds"]
    if score >= float(thresholds["High"]):
        return "High"
    if score >= float(thresholds["Medium"]):
        return "Medium"
    return "Low"


def criterion_names(config_path: str | Path = "config/criteria_config.yaml") -> dict[str, str]:
    config = load_criteria_config(config_path)
    return {code: item["name"] for code, item in config["criteria"].items()}


def _prepare_source(
    features: pd.DataFrame,
    source: str,
    categorical_encoding: dict,
    constant_value: float,
) -> tuple[pd.Series, pd.Series]:
    column = source.split(".")[-1]
    if column not in features:
        raw = pd.Series(np.nan, index=features.index)
    elif source in categorical_encoding:
        raw = features[column].map(categorical_encoding[source])
    else:
        raw = pd.to_numeric(features[column], errors="coerce")

    observed = raw.notna()
    filled = raw.copy()
    if filled.isna().any():
        median = filled.median() if filled.notna().any() else np.nan
        filled = filled.fillna(constant_value if pd.isna(median) else median)

    if source in categorical_encoding:
        normalized = filled.astype(float)
    else:
        minimum = float(filled.min())
        maximum = float(filled.max())
        if np.isclose(maximum, minimum):
            normalized = pd.Series(constant_value, index=features.index, dtype=float)
        else:
            normalized = (filled - minimum) / (maximum - minimum)

    return normalized.clip(0, 1).astype(float), observed
