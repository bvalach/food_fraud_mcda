from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import yaml


def run_dematel(
    influence_matrix: str | Path = "config/dematel_matrix.yaml",
    criterion_names: dict[str, str] | None = None,
) -> pd.DataFrame:
    with Path(influence_matrix).open("r", encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    return calculate_dematel(
        matrix=np.array(config["matrix"], dtype=float),
        criteria_order=config["criteria_order"],
        criterion_names=criterion_names,
    )


def calculate_dematel(
    matrix: np.ndarray,
    criteria_order: list[str],
    criterion_names: dict[str, str] | None = None,
) -> pd.DataFrame:
    matrix = np.array(matrix, dtype=float)
    _validate_matrix(matrix, criteria_order)

    scale = max(matrix.sum(axis=1).max(), matrix.sum(axis=0).max())
    if scale == 0:
        raise ValueError("DEMATEL influence matrix cannot be all zeros.")

    normalized = matrix / scale
    identity = np.eye(matrix.shape[0])
    total_relation = normalized @ np.linalg.inv(identity - normalized)

    D = total_relation.sum(axis=1)
    R = total_relation.sum(axis=0)
    prominence = D + R
    relation = D - R
    weights = prominence / prominence.sum()

    names = criterion_names or {}
    result = pd.DataFrame(
        {
            "criterion_code": criteria_order,
            "criterion_name": [names.get(code, code) for code in criteria_order],
            "D": D,
            "R": R,
            "D_plus_R": prominence,
            "D_minus_R": relation,
            "causal_role": [_causal_role(value) for value in relation],
            "weight": weights,
        }
    )
    return result


def _validate_matrix(matrix: np.ndarray, criteria_order: list[str]) -> None:
    if matrix.shape != (len(criteria_order), len(criteria_order)):
        raise ValueError("DEMATEL matrix shape must match criteria_order.")
    if not np.allclose(np.diag(matrix), 0):
        raise ValueError("DEMATEL matrix diagonal must be zero.")
    if np.any(matrix < 0) or np.any(matrix > 4):
        raise ValueError("DEMATEL matrix values must be in the 0..4 scale.")


def _causal_role(value: float) -> str:
    if value > 1e-12:
        return "cause"
    if value < -1e-12:
        return "effect"
    return "neutral"
