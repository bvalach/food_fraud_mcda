# Estructura de datos sintéticos

La estructura de datos debe parecer realista en su forma, pero todos los
ficheros son sintéticos. Los nombres deben seguir una temática Sailor
Moon/magical girl y no deben representar proveedores, regiones, compras,
auditorías, precios ni ensayos reales.

## `suppliers.csv`

- `supplier_id`
- `supplier_name`
- `country_region`
- `supplier_tier`
- `years_active`
- `audit_score`
- `certification_status`
- `traceability_maturity`

Ejemplo:

```text
SUP-014, Moon Kingdom Trading, Mare Serenitatis, Tier 1, 6, 72, Partial, Medium
```

## `ingredients.csv`

- `ingredient_id`
- `ingredient_name`
- `commodity_group`
- `economic_value_index`
- `substitution_difficulty`
- `adulteration_attractiveness`
- `testing_complexity`

Ejemplo:

```text
ING-003, Lunar olive oil, Oils, 0.88, 0.64, 0.81, 0.72
```

## `supplier_ingredients.csv`

- `supplier_ingredient_id`
- `supplier_id`
- `ingredient_id`
- `annual_spend`
- `annual_volume`
- `dependency_share`
- `alternative_supplier_count`

Esta es la tabla nuclear para el ranking TOPSIS.

## `purchase_lots.csv`

- `lot_id`
- `supplier_ingredient_id`
- `purchase_date`
- `declared_origin`
- `declared_quantity`
- `received_quantity`
- `unit_price`
- `market_reference_price`
- `lead_time_days`

## `documentation_records.csv`

- `record_id`
- `lot_id`
- `document_type`
- `is_present`
- `is_consistent`
- `days_to_receive_document`

Tipos de documento sintéticos:

- `certificate_of_analysis` (certificado de análisis)
- `origin_declaration`
- `batch_traceability_record`
- `supplier_declaration`
- `invoice`

## `testing_records.csv`

- `test_id`
- `lot_id`
- `test_type`
- `test_performed`
- `test_result`
- `nonconformity_severity`

Ejemplos de test sintético:

- `identity_check`
- `purity_check`
- `origin_verification`
- `contaminant_screening`

## `audit_records.csv`

- `audit_id`
- `supplier_id`
- `audit_date`
- `audit_score`
- `major_findings`
- `minor_findings`
- `corrective_actions_open`

> Nota: `audit_score` aparece en `suppliers.csv` (último valor vigente, denormalizado para consulta rápida) y en `audit_records.csv` (histórico por auditoría). La fuente de verdad es `audit_records.csv`.
