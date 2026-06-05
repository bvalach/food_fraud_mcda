from __future__ import annotations

import pandas as pd

from src.criteria import CRITERION_CODES
from src.data_generation import DISCLAIMER


ACTION_BY_CRITERION = {
    "C1": "Review market reference prices and substitution assumptions for recent lots.",
    "C2": "Monitor price volatility and refresh reference-price checks before new purchases.",
    "C3": "Review dependency concentration and available alternative synthetic suppliers.",
    "C4": "Check origin declarations and batch traceability records for recent lots.",
    "C5": "Reconcile certificates, invoices and supplier declarations for consistency.",
    "C6": "Prioritize identity, purity or origin verification testing for upcoming lots.",
    "C7": "Review audit findings and open corrective actions with the synthetic supplier file.",
    "C8": "Compare declared and received quantities to identify volume or yield anomalies.",
}


def build_vulnerability_cards(
    criteria_scores: pd.DataFrame,
    dematel_results: pd.DataFrame,
    topsis_results: pd.DataFrame,
) -> list[dict]:
    criteria_by_pair = criteria_scores.set_index("supplier_ingredient_id")
    dematel_by_code = dematel_results.set_index("criterion_code")
    weights = dematel_by_code["weight"].to_dict()
    names = dematel_by_code["criterion_name"].to_dict()
    roles = dematel_by_code["causal_role"].to_dict()

    cards = []
    for ranked in topsis_results.itertuples(index=False):
        row = criteria_by_pair.loc[ranked.supplier_ingredient_id]
        criteria = {
            code: {
                "criterion_name": names[code],
                "score": float(row[code]),
                "weight": float(weights[code]),
                "dematel_role": roles[code],
                "driver_contribution": float(row[code] * weights[code]),
            }
            for code in CRITERION_CODES
        }
        drivers = sorted(criteria.items(), key=lambda item: item[1]["driver_contribution"], reverse=True)[:3]
        top_drivers = [
            {
                "criterion_code": code,
                "criterion": values["criterion_name"],
                "score": values["score"],
                "weight": values["weight"],
                "dematel_role": values["dematel_role"],
                "driver_contribution": values["driver_contribution"],
            }
            for code, values in drivers
        ]
        cards.append(
            {
                "supplier_ingredient_id": ranked.supplier_ingredient_id,
                "supplier_name": ranked.supplier_name,
                "ingredient_name": ranked.ingredient_name,
                "commodity_group": ranked.commodity_group,
                "ranking_position": int(ranked.rank),
                "ranking_scope": "supplier-ingredient pairs",
                "food_fraud_vulnerability_index": float(ranked.food_fraud_vulnerability_index),
                "confidence_score": float(ranked.confidence_score),
                "confidence_level": ranked.confidence_level,
                "criteria_scores": criteria,
                "top_vulnerability_drivers": top_drivers,
                "dematel_causal_interpretation": _causal_interpretation(top_drivers),
                "recommended_verification_actions": _recommended_actions(top_drivers),
                "disclaimer": DISCLAIMER,
            }
        )
    return cards


def _causal_interpretation(top_drivers: list[dict]) -> str:
    causes = [driver["criterion"] for driver in top_drivers if driver["dematel_role"] == "cause"]
    effects = [driver["criterion"] for driver in top_drivers if driver["dematel_role"] == "effect"]
    parts = []
    if causes:
        parts.append(f"Causal drivers in the DEMATEL network: {', '.join(causes)}.")
    if effects:
        parts.append(f"Observed effect signals in the DEMATEL network: {', '.join(effects)}.")
    return " ".join(parts) if parts else "The top drivers are neutral in the DEMATEL network."


def _recommended_actions(top_drivers: list[dict]) -> list[str]:
    actions = []
    for driver in top_drivers:
        action = ACTION_BY_CRITERION[driver["criterion_code"]]
        if action not in actions:
            actions.append(action)
    actions.append("Document that this is a synthetic decision-support result, not evidence of fraud.")
    return actions
