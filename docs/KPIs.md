# Features → criterios

Estos son los **indicadores (features)** de la capa de feature engineering, no los criterios finales. Los criterios de vulnerabilidad son C1–C8 (ver `DEMATEL_LOGIC.md`); cada uno se construye normalizando uno o varios de estos indicadores según `config/criteria_config.yaml`.

- `price_gap_to_market`
- `price_volatility_12m`
- `dependency_share`
- `alternative_supplier_count`
- `documentation_missing_rate`
- `documentation_inconsistency_rate`
- `testing_coverage_rate`
- `testing_nonconformity_rate`
- `audit_score`
- `open_corrective_action_rate`
- `traceability_gap_rate`
- `volume_anomaly_score`

Después normalizas todo a criterios de vulnerabilidad de 0 a 1:

- 0 = menor vulnerabilidad
- 1 = mayor vulnerabilidad

> Dirección de normalización (ejemplos):
> - `testing_coverage_rate` alto → C6 *Testing coverage risk* bajo (relación inversa)
> - `audit_score` alto → C7 *Supplier control maturity risk* bajo (relación inversa)
> - `documentation_inconsistency_rate` alto → C5 *Documentation inconsistency risk* alto (relación directa)
> - `price_gap_to_market` alto → señal de anomalía de precio que eleva C1 *Economic adulteration incentive* / C2 *Market volatility risk*