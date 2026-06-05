La app debería tener cinco pestañas:

1. Synthetic Scenario
2. DEMATEL Cause Map
3. TOPSIS Ranking
4. Vulnerability Card
5. Methodology & Limitations
1. Synthetic Scenario

Controles:

number_of_suppliers
number_of_ingredients
number_of_lots
market_volatility_level
documentation_quality_level
testing_coverage_level
random_seed

Botón:

Generate synthetic scenario

La vista debe indicar claramente que el escenario es sintético, ficticio y de
temática Sailor Moon/magical girl.
2. DEMATEL Cause Map

Muestra:

criterion
D + R
D - R
causal_role
weight

Idealmente, un gráfico simple:

X axis = D + R
Y axis = D - R

Criterios arriba de cero en D - R:

causal drivers

Criterios debajo de cero:

effects or observed signals
3. TOPSIS Ranking

Tabla:

rank
supplier
ingredient
vulnerability_index
confidence_level
top_driver_1
top_driver_2
top_driver_3

Filtros:

ingredient
commodity_group
supplier_tier
confidence_level
4. Vulnerability Card

Una vista individual con:

ranking position
TOPSIS score
top criteria scores
DEMATEL causal interpretation
recommended verification actions
AI-generated brief
5. Methodology & Limitations

Aquí explicas:

The dataset is synthetic.
The supplier, product and region names are fictional and follow a Sailor Moon/magical girl demo theme.
The DEMATEL matrix represents documented synthetic expert assumptions.
TOPSIS ranks vulnerability, not guilt or confirmed fraud.
The language model does not calculate scores.
The system is intended for decision-support demonstration only.
