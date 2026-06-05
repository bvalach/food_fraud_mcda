from __future__ import annotations

from dataclasses import asdict

import pandas as pd

from src.cards import build_vulnerability_cards
from src.criteria import criterion_names, normalize_vulnerability_criteria
from src.data_generation import ScenarioSettings, generate_synthetic_food_fraud_data
from src.dematel import run_dematel
from src.features import build_supplier_ingredient_features
from src.llm_briefs import generate_ai_brief
from src.topsis import run_topsis


def run_pipeline(
    seed: int = 42,
    number_of_suppliers: int = 12,
    number_of_ingredients: int = 8,
    number_of_lots: int = 240,
    market_volatility_level: float = 0.45,
    documentation_quality_level: float = 0.78,
    testing_coverage_level: float = 0.65,
    generate_briefs: bool = True,
) -> dict:
    settings = ScenarioSettings(
        number_of_suppliers=number_of_suppliers,
        number_of_ingredients=number_of_ingredients,
        number_of_lots=number_of_lots,
        market_volatility_level=market_volatility_level,
        documentation_quality_level=documentation_quality_level,
        testing_coverage_level=testing_coverage_level,
        random_seed=seed,
    )
    raw_data = generate_synthetic_food_fraud_data(
        seed=settings.random_seed,
        number_of_suppliers=settings.number_of_suppliers,
        number_of_ingredients=settings.number_of_ingredients,
        number_of_lots=settings.number_of_lots,
        market_volatility_level=settings.market_volatility_level,
        documentation_quality_level=settings.documentation_quality_level,
        testing_coverage_level=settings.testing_coverage_level,
    )
    features = build_supplier_ingredient_features(raw_data)
    criteria_scores, source_quality = normalize_vulnerability_criteria(features)
    dematel_results = run_dematel(criterion_names=criterion_names())
    topsis_results = run_topsis(criteria_scores, dematel_results)
    cards = build_vulnerability_cards(criteria_scores, dematel_results, topsis_results)
    briefs = [generate_ai_brief(card) for card in cards] if generate_briefs else []

    return {
        "settings": asdict(settings),
        "raw_data": raw_data,
        "features": features,
        "criteria_scores": criteria_scores,
        "source_quality": source_quality,
        "dematel_results": dematel_results,
        "topsis_results": topsis_results,
        "vulnerability_cards": cards,
        "briefs": briefs,
    }


def ranking_preview(result: dict, limit: int = 10) -> pd.DataFrame:
    cards = {card["supplier_ingredient_id"]: card for card in result["vulnerability_cards"]}
    ranking = result["topsis_results"].head(limit).copy()
    for index in range(3):
        ranking[f"top_driver_{index + 1}"] = ranking["supplier_ingredient_id"].map(
            lambda pair_id: cards[pair_id]["top_vulnerability_drivers"][index]["criterion"]
        )
    return ranking[
        [
            "rank",
            "supplier_name",
            "ingredient_name",
            "food_fraud_vulnerability_index",
            "confidence_level",
            "top_driver_1",
            "top_driver_2",
            "top_driver_3",
        ]
    ]


if __name__ == "__main__":
    pipeline_result = run_pipeline(seed=42, generate_briefs=False)
    print(ranking_preview(pipeline_result, limit=10).to_string(index=False))
