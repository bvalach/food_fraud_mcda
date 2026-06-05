from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np
import pandas as pd


DISCLAIMER = "Synthetic vulnerability assessment. This is not evidence of food fraud."


@dataclass(frozen=True)
class ScenarioSettings:
    number_of_suppliers: int = 12
    number_of_ingredients: int = 8
    number_of_lots: int = 240
    market_volatility_level: float = 0.45
    documentation_quality_level: float = 0.78
    testing_coverage_level: float = 0.65
    random_seed: int = 42


SUPPLIER_NAMES = [
    "Moon Kingdom Trading",
    "Crystal Star Foods",
    "Silver Millennium Supply",
    "Lunar Prism Ingredients",
    "Serenity Supply Works",
    "Jupiter Orchard Cooperative",
    "Venus Coastal Route",
    "Mercury Aqua Ingredients",
    "Mars Ember Provisions",
    "Saturn Silence Foods",
    "Neptune Tide Merchants",
    "Uranus Sky Harvest",
    "Chibi Moon Pantry",
    "Tuxedo Rose Logistics",
    "Starlight Promise Supply",
]

REGIONS = [
    "Mare Serenitatis",
    "Crystal Tokyo District",
    "Jupiter Orchard Belt",
    "Venus Coastal Route",
    "Mercury Canal Zone",
    "Mars Lantern Valley",
    "Neptune Tide Arc",
    "Uranus Sky Plain",
]

INGREDIENTS = [
    ("Lunar olive oil", "Oils"),
    ("Starlight honey", "Sweeteners"),
    ("Crystal saffron", "Spices"),
    ("Moon rice syrup", "Sweeteners"),
    ("Rose tea extract", "Botanicals"),
    ("Silver sesame paste", "Seeds"),
    ("Jupiter apple concentrate", "Fruit preparations"),
    ("Mercury blue algae powder", "Specialty powders"),
    ("Mars paprika dust", "Spices"),
    ("Neptune vanilla infusion", "Flavours"),
]

DOC_TYPES = [
    "certificate_of_analysis",
    "origin_declaration",
    "batch_traceability_record",
    "supplier_declaration",
    "invoice",
]

TEST_TYPES = [
    "identity_check",
    "purity_check",
    "origin_verification",
    "contaminant_screening",
]


def generate_synthetic_food_fraud_data(
    seed: int = 42,
    number_of_suppliers: int = 12,
    number_of_ingredients: int = 8,
    number_of_lots: int = 240,
    market_volatility_level: float = 0.45,
    documentation_quality_level: float = 0.78,
    testing_coverage_level: float = 0.65,
) -> dict[str, pd.DataFrame]:
    settings = ScenarioSettings(
        number_of_suppliers=number_of_suppliers,
        number_of_ingredients=number_of_ingredients,
        number_of_lots=number_of_lots,
        market_volatility_level=float(np.clip(market_volatility_level, 0.0, 1.0)),
        documentation_quality_level=float(np.clip(documentation_quality_level, 0.0, 1.0)),
        testing_coverage_level=float(np.clip(testing_coverage_level, 0.0, 1.0)),
        random_seed=seed,
    )
    rng = np.random.default_rng(settings.random_seed)

    suppliers = _build_suppliers(rng, settings.number_of_suppliers)
    ingredients = _build_ingredients(rng, settings.number_of_ingredients)
    supplier_ingredients = _build_supplier_ingredients(rng, suppliers, ingredients)
    purchase_lots = _build_purchase_lots(rng, supplier_ingredients, ingredients, settings)
    documentation_records = _build_documentation_records(rng, purchase_lots, suppliers, supplier_ingredients, settings)
    testing_records = _build_testing_records(rng, purchase_lots, ingredients, supplier_ingredients, settings)
    audit_records = _build_audit_records(rng, suppliers)

    return {
        "suppliers": suppliers,
        "ingredients": ingredients,
        "supplier_ingredients": supplier_ingredients,
        "purchase_lots": purchase_lots,
        "documentation_records": documentation_records,
        "testing_records": testing_records,
        "audit_records": audit_records,
    }


def _build_suppliers(rng: np.random.Generator, count: int) -> pd.DataFrame:
    rows = []
    tiers = np.array(["Tier 1", "Tier 2", "Tier 3"])
    maturity = np.array(["Low", "Medium", "High"])
    for idx in range(count):
        tier = rng.choice(tiers, p=[0.34, 0.42, 0.24])
        tier_penalty = {"Tier 1": 0, "Tier 2": 7, "Tier 3": 15}[tier]
        audit_score = int(np.clip(rng.normal(84 - tier_penalty, 8), 45, 98))
        rows.append(
            {
                "supplier_id": f"SUP-{idx + 1:03d}",
                "supplier_name": SUPPLIER_NAMES[idx % len(SUPPLIER_NAMES)],
                "country_region": REGIONS[idx % len(REGIONS)],
                "supplier_tier": tier,
                "years_active": int(rng.integers(1, 16)),
                "audit_score": audit_score,
                "certification_status": rng.choice(["Full", "Partial", "Pending"], p=[0.55, 0.35, 0.10]),
                "traceability_maturity": rng.choice(maturity, p=[0.22, 0.48, 0.30]),
            }
        )
    return pd.DataFrame(rows)


def _build_ingredients(rng: np.random.Generator, count: int) -> pd.DataFrame:
    rows = []
    for idx in range(count):
        name, group = INGREDIENTS[idx % len(INGREDIENTS)]
        value = float(rng.uniform(0.35, 0.95))
        substitution = float(rng.uniform(0.20, 0.90))
        attractiveness = float(np.clip(0.55 * value + 0.45 * (1 - substitution) + rng.normal(0, 0.08), 0, 1))
        rows.append(
            {
                "ingredient_id": f"ING-{idx + 1:03d}",
                "ingredient_name": name,
                "commodity_group": group,
                "economic_value_index": value,
                "substitution_difficulty": substitution,
                "adulteration_attractiveness": attractiveness,
                "testing_complexity": float(rng.uniform(0.25, 0.90)),
                "base_market_price": float(rng.uniform(2.0, 38.0)),
            }
        )
    return pd.DataFrame(rows)


def _build_supplier_ingredients(
    rng: np.random.Generator,
    suppliers: pd.DataFrame,
    ingredients: pd.DataFrame,
) -> pd.DataFrame:
    rows = []
    supplier_ids = suppliers["supplier_id"].tolist()
    for ingredient_id in ingredients["ingredient_id"]:
        active_suppliers = rng.choice(
            supplier_ids,
            size=int(rng.integers(max(2, len(supplier_ids) // 2), len(supplier_ids) + 1)),
            replace=False,
        )
        dependency_raw = rng.dirichlet(np.ones(len(active_suppliers)) * 1.2)
        for supplier_id, share in zip(active_suppliers, dependency_raw):
            annual_volume = float(rng.uniform(4_000, 85_000))
            rows.append(
                {
                    "supplier_ingredient_id": f"{supplier_id}_{ingredient_id}",
                    "supplier_id": supplier_id,
                    "ingredient_id": ingredient_id,
                    "annual_spend": float(annual_volume * rng.uniform(2.0, 28.0)),
                    "annual_volume": annual_volume,
                    "dependency_share": float(share),
                    "alternative_supplier_count": int(len(active_suppliers) - 1),
                }
            )
    return pd.DataFrame(rows)


def _build_purchase_lots(
    rng: np.random.Generator,
    supplier_ingredients: pd.DataFrame,
    ingredients: pd.DataFrame,
    settings: ScenarioSettings,
) -> pd.DataFrame:
    ingredient_price = ingredients.set_index("ingredient_id")["base_market_price"].to_dict()
    rows = []
    pair_ids = supplier_ingredients["supplier_ingredient_id"].tolist()
    chosen_pairs = rng.choice(pair_ids, size=settings.number_of_lots, replace=True)
    today = date.today()

    for idx, pair_id in enumerate(chosen_pairs):
        pair = supplier_ingredients.loc[supplier_ingredients["supplier_ingredient_id"] == pair_id].iloc[0]
        base_price = ingredient_price[pair["ingredient_id"]]
        market_noise = rng.normal(0, 0.03 + settings.market_volatility_level * 0.14)
        unit_noise = rng.normal(0, 0.04 + settings.market_volatility_level * 0.18)
        market_reference = max(0.1, base_price * (1 + market_noise))
        declared_quantity = float(rng.uniform(150, 4_500))
        received_quantity = max(0, declared_quantity * (1 + rng.normal(0, 0.025 + settings.market_volatility_level * 0.025)))
        rows.append(
            {
                "lot_id": f"LOT-{idx + 1:05d}",
                "supplier_ingredient_id": pair_id,
                "purchase_date": today - timedelta(days=int(rng.integers(1, 366))),
                "declared_origin": REGIONS[int(rng.integers(0, len(REGIONS)))],
                "declared_quantity": declared_quantity,
                "received_quantity": received_quantity,
                "unit_price": max(0.1, market_reference * (1 + unit_noise)),
                "market_reference_price": market_reference,
                "lead_time_days": int(rng.integers(4, 45)),
            }
        )
    return pd.DataFrame(rows)


def _build_documentation_records(
    rng: np.random.Generator,
    purchase_lots: pd.DataFrame,
    suppliers: pd.DataFrame,
    supplier_ingredients: pd.DataFrame,
    settings: ScenarioSettings,
) -> pd.DataFrame:
    pair_supplier = supplier_ingredients.set_index("supplier_ingredient_id")["supplier_id"].to_dict()
    supplier_tier = suppliers.set_index("supplier_id")["supplier_tier"].to_dict()
    rows = []
    record_id = 1
    for lot in purchase_lots.itertuples(index=False):
        tier = supplier_tier[pair_supplier[lot.supplier_ingredient_id]]
        tier_adjustment = {"Tier 1": 0.09, "Tier 2": 0.00, "Tier 3": -0.12}[tier]
        present_prob = float(np.clip(settings.documentation_quality_level + tier_adjustment, 0.15, 0.98))
        for doc_type in DOC_TYPES:
            is_present = bool(rng.random() < present_prob)
            consistency_prob = float(np.clip(0.88 - (1 - settings.documentation_quality_level) * 0.35 + tier_adjustment, 0.25, 0.98))
            rows.append(
                {
                    "record_id": f"DOC-{record_id:06d}",
                    "lot_id": lot.lot_id,
                    "document_type": doc_type,
                    "is_present": is_present,
                    "is_consistent": bool(is_present and rng.random() < consistency_prob),
                    "days_to_receive_document": int(rng.integers(1, 21)),
                }
            )
            record_id += 1
    return pd.DataFrame(rows)


def _build_testing_records(
    rng: np.random.Generator,
    purchase_lots: pd.DataFrame,
    ingredients: pd.DataFrame,
    supplier_ingredients: pd.DataFrame,
    settings: ScenarioSettings,
) -> pd.DataFrame:
    pair_ingredient = supplier_ingredients.set_index("supplier_ingredient_id")["ingredient_id"].to_dict()
    ingredient_complexity = ingredients.set_index("ingredient_id")["testing_complexity"].to_dict()
    rows = []
    for idx, lot in enumerate(purchase_lots.itertuples(index=False), start=1):
        complexity = ingredient_complexity[pair_ingredient[lot.supplier_ingredient_id]]
        performed_prob = float(np.clip(settings.testing_coverage_level - complexity * 0.12, 0.05, 0.98))
        performed = bool(rng.random() < performed_prob)
        nonconformity_prob = float(np.clip(0.04 + settings.market_volatility_level * 0.06 + complexity * 0.04, 0.01, 0.25))
        nonconforming = bool(performed and rng.random() < nonconformity_prob)
        rows.append(
            {
                "test_id": f"TEST-{idx:05d}",
                "lot_id": lot.lot_id,
                "test_type": TEST_TYPES[int(rng.integers(0, len(TEST_TYPES)))],
                "test_performed": performed,
                "test_result": "nonconforming" if nonconforming else ("pass" if performed else "not_tested"),
                "nonconformity_severity": int(rng.integers(1, 4)) if nonconforming else 0,
            }
        )
    return pd.DataFrame(rows)


def _build_audit_records(rng: np.random.Generator, suppliers: pd.DataFrame) -> pd.DataFrame:
    rows = []
    today = date.today()
    for supplier in suppliers.itertuples(index=False):
        for audit_number in range(2):
            score = int(np.clip(supplier.audit_score + rng.normal(0, 4), 40, 100))
            rows.append(
                {
                    "audit_id": f"AUD-{supplier.supplier_id[-3:]}-{audit_number + 1}",
                    "supplier_id": supplier.supplier_id,
                    "audit_date": today - timedelta(days=180 * audit_number + int(rng.integers(0, 60))),
                    "audit_score": score,
                    "major_findings": int(max(0, rng.poisson(max(0.1, (85 - score) / 25)))),
                    "minor_findings": int(max(0, rng.poisson(max(0.1, (92 - score) / 18)))),
                    "corrective_actions_open": int(max(0, rng.poisson(max(0.1, (88 - score) / 20)))),
                }
            )
    return pd.DataFrame(rows)
