# Pipeline analítico

Todo el pipeline trabaja con datos sintéticos y ficticios. La demo debe usar
nombres con temática Sailor Moon/magical girl y mostrar siempre que la evaluación
no constituye evidencia de fraude.

El pipeline completo sería:
```python
raw_data = generate_synthetic_food_fraud_data(seed=42)

features = build_supplier_ingredient_features(raw_data)

criteria_scores = normalize_vulnerability_criteria(
    features,
    config="config/criteria_config.yaml"
)

dematel_results = run_dematel(
    influence_matrix="config/dematel_matrix.yaml"
)

weights = dematel_results["weights"]

topsis_results = run_topsis(
    decision_matrix=criteria_scores,
    weights=weights,
    ideal="high_vulnerability"
)

risk_cards = build_vulnerability_cards(
    criteria_scores=criteria_scores,
    dematel_results=dematel_results,
    topsis_results=topsis_results
)

briefs = generate_ai_briefs(
    risk_cards=risk_cards,
    mode="controlled"
)
```
La separación es limpia:

features ≠ criteria
criteria ≠ weights
weights ≠ ranking
ranking ≠ explanation

Ese diseño es fácil de mantener y muy defendible.

# Capa de inteligencia artificial

El modelo de lenguaje solo debe recibir un objeto estructurado; e.g.:

```json
{
  "supplier_ingredient_id": "SUP014_ING03",
  "supplier_name": "Moon Kingdom Trading",
  "ingredient_name": "Lunar olive oil",
  "vulnerability_index": 0.82,
  "ranking_position": 3,
  "ranking_scope": "supplier-ingredient pairs",
  "confidence_level": "Medium",
  "top_vulnerability_drivers": [
    {
      "criterion": "Supply chain opacity risk",
      "score": 0.77,
      "weight": 0.16,
      "dematel_role": "cause"
    },
    {
      "criterion": "Economic adulteration incentive",
      "score": 0.81,
      "weight": 0.14,
      "dematel_role": "cause"
    },
    {
      "criterion": "Documentation inconsistency risk",
      "score": 0.68,
      "weight": 0.13,
      "dematel_role": "effect"
    }
  ],
  "recommended_verification_actions": [
    "Review traceability documentation for recent lots",
    "Prioritize identity verification testing",
    "Check consistency between declared origin, lot records and invoices"
  ],
  "disclaimer": "Synthetic vulnerability assessment. This is not evidence of fraud."
}
```
Prompt restrictivo:
```text
You are generating a food fraud vulnerability brief from structured synthetic data.

Rules:
- Do not accuse any supplier of fraud.
- Do not infer facts not present in the input.
- State that the assessment is based on synthetic data.
- Explain the TOPSIS ranking position.
- Explain which drivers are causal according to DEMATEL.
- Distinguish vulnerability signals from evidence of fraud.
- Recommend verification actions, not punitive actions.
- Keep the brief under 180 words.
``` 

## Proveedor LLM

El proveedor es intercambiable y se selecciona en `.env` (ver `.env.example`). El LLM recibe **solo el objeto estructurado** de arriba —nunca los datos crudos ni la matriz de pesos sin procesar—, de modo que el modelo es un detalle reemplazable y la trazabilidad del cálculo no depende de él.

| `LLM_PROVIDER` | Para qué | Requisitos |
| -------------- | -------- | ---------- |
| `ollama` (default) | Demo pública reproducible, sin coste ni API key | Ollama local + `OLLAMA_MODEL` instalado, por ejemplo `gemma4:12b-mlx` |
| `openrouter` | Mayor calidad de redacción; el usuario elige el modelo | `OPENROUTER_API_KEY` + `OPENROUTER_MODEL` |

`generate_ai_briefs(risk_cards, mode="controlled")` lee el proveedor, el modelo y los parámetros de generación (`LLM_TEMPERATURE`, `LLM_MAX_TOKENS`) desde el entorno; ambos proveedores comparten la misma firma y el mismo prompt restrictivo.

> No se usa el Claude Agent SDK: aquí no hay agencia, herramientas ni bucle, solo una llamada de generación con input fijo.

# Risk card final

El output  puede ser así:
```
Supplier-Ingredient: SUP014_ING03
Supplier: Moon Kingdom Trading
Ingredient: Lunar olive oil
TOPSIS vulnerability rank: 3 / 120
Food fraud vulnerability index: 0.82
Confidence level: Medium

Main drivers:
1. Economic adulteration incentive: 0.81
2. Supply chain opacity risk: 0.77
3. Documentation inconsistency risk: 0.68

DEMATEL interpretation:
Economic adulteration incentive and supply chain opacity are causal drivers in the vulnerability network. Documentation inconsistency appears as an observed effect, meaning it may reflect deeper structural issues rather than being the root cause itself.

Recommended verification actions:
- Review traceability records for recent lots.
- Prioritize identity or purity testing.
- Reconcile declared origin, invoices and batch documentation.
- Consider alternative sourcing review if vulnerability remains high.

Important:
This is a synthetic vulnerability assessment and does not constitute evidence of food fraud.
```
Es ranking + causalidad + acciones.
