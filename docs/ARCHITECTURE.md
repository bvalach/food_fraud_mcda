# Arquitectura y requisitos de implementación

Este documento es la especificación de referencia para desarrollar el
**Synthetic Food Fraud Vulnerability Radar**. Debe leerse junto con:

- `AGENTS.md`: objetivo, alcance y normas de implementación.
- `docs/DATA_STRUCTURE.md`: tablas sintéticas de entrada.
- `docs/KPIs.md`: indicadores y criterios.
- `docs/DEMATEL_LOGIC.md`: criterios C1-C8 y rol esperado.
- `docs/DEMATEL-TOPSIS.md`: lógica multicriterio.
- `docs/PIPELINE.md`: flujo analítico completo.
- `docs/FRONTEND.md`: vistas de la aplicación.

## 1. Alcance

El sistema debe evaluar vulnerabilidad sintética al fraude alimentario mediante
un pipeline multicriterio reproducible:

1. Generar datos sintéticos.
2. Construir indicadores por combinación proveedor-producto.
3. Normalizar indicadores en criterios de vulnerabilidad C1-C8.
4. Calcular pesos e interpretación causal con DEMATEL.
5. Rankear combinaciones proveedor-producto con TOPSIS.
6. Construir tarjetas de vulnerabilidad.
7. Redactar briefs ejecutivos controlados con un modelo de lenguaje.
8. Presentar resultados en una interfaz Streamlit.

El sistema no debe detectar fraude real, acusar proveedores, inferir hechos no
presentes en los datos ni usar el modelo de lenguaje para calcular métricas.

## 2. Supuestos obligatorios

- Todos los datos son sintéticos, ficticios y generados para demostración.
- La unidad de análisis del ranking es `supplier_ingredient_id`, no el proveedor
  aislado.
- Un proveedor puede tener baja vulnerabilidad para un producto y alta
  vulnerabilidad para otro.
- Todos los criterios finales C1-C8 están orientados como vulnerabilidad:
  `0 = menor vulnerabilidad`, `1 = mayor vulnerabilidad`.
- DEMATEL trabaja sobre criterios, no sobre proveedores ni productos.
- TOPSIS trabaja sobre la matriz `supplier_ingredient_id x criterios`.
- El modelo de lenguaje solo recibe tarjetas estructuradas ya calculadas.
- La temática visual y nominal del dataset debe ser ficticia e inspirada en
  Sailor Moon/magical girl, sin usar datos reales, logos oficiales, imágenes
  oficiales ni afirmar afiliación con ninguna marca.

## 3. Temática sintética Sailor Moon

La generación de datos debe dejar claro que el escenario es de fantasía. Los
nombres de proveedores, regiones, productos y lotes pueden usar una estética
Sailor Moon/magical girl, por ejemplo:

- Proveedores ficticios: `Moon Kingdom Trading`, `Crystal Star Foods`,
  `Silver Millennium Supply`, `Lunar Prism Ingredients`.
- Regiones ficticias: `Mare Serenitatis`, `Crystal Tokyo District`,
  `Jupiter Orchard Belt`, `Venus Coastal Route`.
- Productos ficticios o genéricos: `lunar olive oil`, `starlight honey`,
  `crystal saffron`, `moon rice syrup`, `rose tea extract`.

Requisitos:

- No usar nombres de empresas reales.
- No usar datos reales de proveedores, auditorías, precios, compras o ensayos.
- No mezclar datos sintéticos con datos reales.
- Incluir en salidas, dashboard y briefs una advertencia explícita:
  `Synthetic vulnerability assessment. This is not evidence of food fraud.`

## 4. Capas de arquitectura

```text
Synthetic Data Layer
  -> Feature Engineering Layer
  -> Criteria Normalization Layer
  -> DEMATEL Layer
  -> TOPSIS Layer
  -> Explanation Layer
  -> LLM Brief Layer
  -> Presentation Layer
```

Cada capa debe tener entradas y salidas explícitas. No debe haber lógica de
cálculo multicriterio dentro de la interfaz ni dentro de la capa de modelo de
lenguaje.

## 5. Contrato de datos sintéticos

La capa de datos debe generar, como mínimo, las tablas descritas en
`docs/DATA_STRUCTURE.md`:

- `suppliers`
- `ingredients`
- `supplier_ingredients`
- `purchase_lots`
- `documentation_records`
- `testing_records`
- `audit_records`

La tabla nuclear es `supplier_ingredients`. Todo resultado operativo de ranking
debe poder trazarse a un `supplier_ingredient_id`.

Columnas mínimas obligatorias para el ranking final:

- `supplier_ingredient_id`
- `supplier_id`
- `supplier_name`
- `ingredient_id`
- `ingredient_name`
- `commodity_group`
- `supplier_tier`

La generación debe ser reproducible con `random_seed`. Con la misma semilla y
los mismos parámetros, el pipeline debe devolver los mismos rankings.

## 6. Feature engineering

La capa de features debe producir una fila por `supplier_ingredient_id` y las
features enumeradas en `docs/KPIs.md`:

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

Las features son indicadores intermedios, no criterios finales. No deben usarse
directamente como pesos ni como ranking final.

## 7. Criterios de vulnerabilidad C1-C8

Los criterios finales son:

| Código | Criterio |
| ------ | -------- |
| C1 | Economic adulteration incentive |
| C2 | Market volatility risk |
| C3 | Supply chain opacity risk |
| C4 | Traceability gap risk |
| C5 | Documentation inconsistency risk |
| C6 | Testing coverage risk |
| C7 | Supplier control maturity risk |
| C8 | Volume or yield anomaly risk |

El mapeo de features a criterios debe seguir `config/criteria_config.yaml`.

Para cada indicador:

1. Normalizar el valor bruto a `[0, 1]`.
2. Aplicar orientación:
   - `direct`: `oriented_value = normalized_value`
   - `inverse`: `oriented_value = 1 - normalized_value`
3. Calcular cada criterio como media ponderada:

```text
C_j(i) = sum_k internal_weight_jk * oriented_indicator_ik
```

Donde:

- `i` es el `supplier_ingredient_id`.
- `j` es el criterio C1-C8.
- Los pesos internos de cada criterio deben sumar `1.0`.
- El resultado final de cada `C_j(i)` debe estar en `[0, 1]`.

Si se imputan valores faltantes, la imputación debe reducir la cobertura de
datos usada para calcular `confidence_level`.

Normalización min-max:

```text
normalized_value_i = (raw_value_i - min(raw_value)) /
                     (max(raw_value) - min(raw_value))
```

Si `max(raw_value) == min(raw_value)`, usar `normalized_value_i = 0.5` para no
crear diferencias artificiales.

Codificaciones categóricas obligatorias antes de aplicar orientación:

```text
supplier_tier:
  Tier 1 -> 0.0
  Tier 2 -> 0.5
  Tier 3 -> 1.0

traceability_maturity:
  Low    -> 0.0
  Medium -> 0.5
  High   -> 1.0
```

Estas codificaciones representan valores base antes de aplicar `direct` o
`inverse`. Por ejemplo, `traceability_maturity = High` se codifica como `1.0`,
pero en C4 se usa `direction: inverse`, así que contribuye como menor
vulnerabilidad.

## 8. DEMATEL

DEMATEL, Decision-Making Trial and Evaluation Laboratory, se usa para explicar
relaciones causales entre criterios y derivar pesos sistémicos para TOPSIS.

### 8.1 Entrada

Entrada obligatoria:

- Matriz directa de influencia `A` de tamaño `8 x 8`.
- Filas y columnas en el mismo orden: `C1, C2, C3, C4, C5, C6, C7, C8`.
- Diagonal igual a cero.
- Valores enteros en escala `0..4`:
  - `0 = sin influencia`
  - `1 = influencia baja`
  - `2 = influencia media`
  - `3 = influencia alta`
  - `4 = influencia muy alta`

La matriz debe estar en `config/dematel_matrix.yaml`.

### 8.2 Cálculo

Normalizar la matriz directa:

```text
s = max(max_i sum_j A_ij, max_j sum_i A_ij)
X = A / s
```

Calcular la matriz total de relaciones:

```text
T = X * (I - X)^(-1)
```

Donde `I` es la matriz identidad.

Calcular para cada criterio `j`:

```text
D_j = sum_k T_jk      # influencia emitida por el criterio j
R_j = sum_k T_kj      # influencia recibida por el criterio j
prominence_j = D_j + R_j
relation_j = D_j - R_j
```

Rol causal:

```text
if relation_j > 0: causal_role = "cause"
if relation_j < 0: causal_role = "effect"
if relation_j == 0: causal_role = "neutral"
```

Pesos para TOPSIS:

```text
weight_j = prominence_j / sum_j prominence_j
```

Validaciones:

- `sum_j weight_j` debe ser `1.0` dentro de una tolerancia numérica razonable.
- Ningún `weight_j` debe ser negativo.
- El rol esperado de `docs/DEMATEL_LOGIC.md` es un sanity check, no una entrada
  manual del cálculo.

### 8.3 Salida

El módulo DEMATEL debe devolver una tabla con:

- `criterion_code`
- `criterion_name`
- `D`
- `R`
- `D_plus_R`
- `D_minus_R`
- `causal_role`
- `weight`

## 9. TOPSIS

TOPSIS, Technique for Order Preference by Similarity to Ideal Solution, se usa
para priorizar combinaciones proveedor-producto según cercanía a un perfil de
alta vulnerabilidad.

### 9.1 Entrada

Entrada obligatoria:

- Matriz de decisión `M` con filas `supplier_ingredient_id` y columnas C1-C8.
- Pesos DEMATEL `w_j`.
- Todos los criterios orientados como vulnerabilidad.

### 9.2 Cálculo

Normalización vectorial por columna:

```text
r_ij = M_ij / sqrt(sum_i M_ij^2)
```

Matriz ponderada:

```text
v_ij = w_j * r_ij
```

Como todos los criterios son de vulnerabilidad:

```text
A_plus_j  = max_i v_ij    # ideal de alta vulnerabilidad
A_minus_j = min_i v_ij    # ideal de baja vulnerabilidad
```

Distancias euclídeas:

```text
S_plus_i  = sqrt(sum_j (v_ij - A_plus_j)^2)
S_minus_i = sqrt(sum_j (v_ij - A_minus_j)^2)
```

Índice TOPSIS de vulnerabilidad:

```text
food_fraud_vulnerability_index_i =
    S_minus_i / (S_plus_i + S_minus_i)
```

Interpretación:

- Valor cercano a `1`: perfil más próximo a alta vulnerabilidad.
- Valor cercano a `0`: perfil más próximo a baja vulnerabilidad.

Ranking:

```text
rank = orden descendente por food_fraud_vulnerability_index
```

Empates:

1. Mayor `food_fraud_vulnerability_index`.
2. Mayor media simple de C1-C8.
3. Orden alfabético por `supplier_ingredient_id`.

### 9.3 Salida

La salida TOPSIS debe incluir:

- `supplier_ingredient_id`
- `food_fraud_vulnerability_index`
- `rank`
- `distance_to_high_vulnerability_ideal`
- `distance_to_low_vulnerability_ideal`
- `confidence_score`
- `confidence_level`

## 10. Confidence score

`confidence_score` mide cobertura de datos sintéticos, no probabilidad de fraude
ni certeza estadística.

Debe calcularse como:

```text
confidence_score = non_imputed_indicator_count / expected_indicator_count
```

Clasificación:

- `High`: `confidence_score >= 0.85`
- `Medium`: `0.60 <= confidence_score < 0.85`
- `Low`: `confidence_score < 0.60`

Estos umbrales deben coincidir con `config/criteria_config.yaml`.

## 11. Tarjeta de vulnerabilidad

Cada tarjeta debe representar una única combinación proveedor-producto. Campos
mínimos:

- `supplier_ingredient_id`
- `supplier_name`
- `ingredient_name`
- `commodity_group`
- `ranking_position`
- `ranking_scope = "supplier-ingredient pairs"`
- `food_fraud_vulnerability_index`
- `confidence_level`
- `criteria_scores`
- `top_vulnerability_drivers`
- `dematel_causal_interpretation`
- `recommended_verification_actions`
- `disclaimer`

Los `top_vulnerability_drivers` deben seleccionarse por contribución ponderada:

```text
driver_contribution_ij = C_j(i) * weight_j
```

Ordenar de mayor a menor y tomar los tres primeros.

Las acciones recomendadas deben ser acciones de verificación, no sanciones ni
acusaciones.

## 12. Capa LLM

El modelo de lenguaje es una capa de redacción, no una capa analítica.

Entrada permitida:

- Solo la tarjeta estructurada de vulnerabilidad.

Entrada prohibida:

- Datos crudos.
- Matrices sin procesar.
- Secretos, claves, `.env`.
- Información real de proveedores.
- Instrucciones que pidan inferir fraude no calculado.

Reglas obligatorias del prompt:

- Indicar que los datos son sintéticos.
- No acusar a ningún proveedor de fraude.
- No inferir hechos externos.
- Explicar el ranking TOPSIS.
- Explicar drivers causales DEMATEL cuando existan.
- Diferenciar vulnerabilidad de evidencia.
- Recomendar verificaciones, no acciones punitivas.
- Mantener el brief por debajo de 180 palabras.

El proveedor LLM se configura por entorno según `.env.example`:

- `ollama`: opción por defecto para demo local reproducible.
- `openrouter`: opción remota configurable por el usuario.

## 13. Presentación

La interfaz Streamlit debe implementar las cinco vistas descritas en
`docs/FRONTEND.md`:

1. `Synthetic Scenario`
2. `DEMATEL Cause Map`
3. `TOPSIS Ranking`
4. `Vulnerability Card`
5. `Methodology & Limitations`

La interfaz no debe recalcular lógica de dominio por su cuenta. Debe llamar a
funciones del pipeline y mostrar resultados.

La vista de metodología debe mostrar, como mínimo:

- El dataset es sintético.
- La temática Sailor Moon/magical girl es ficticia y demostrativa.
- La matriz DEMATEL representa supuestos expertos sintéticos.
- TOPSIS prioriza vulnerabilidad, no culpabilidad ni fraude confirmado.
- El modelo de lenguaje no calcula scores.
- La herramienta es apoyo a la decisión, no sistema probatorio.

## 14. Requisitos funcionales

RF1. Generar un escenario sintético reproducible con semilla.

RF2. Generar datos con temática ficticia Sailor Moon/magical girl y advertencia
explícita de sinteticidad.

RF3. Calcular features por `supplier_ingredient_id`.

RF4. Transformar features en criterios C1-C8 normalizados a `[0, 1]`.

RF5. Calcular DEMATEL a partir de una matriz directa editable.

RF6. Derivar pesos TOPSIS desde `D + R`, no desde valores escritos a mano.

RF7. Calcular ranking TOPSIS descendente por vulnerabilidad.

RF8. Generar tarjetas de vulnerabilidad explicables.

RF9. Generar briefs con modelo de lenguaje solo desde tarjetas estructuradas.

RF10. Mostrar escenario, mapa causal, ranking, tarjeta y metodología en
Streamlit.

## 15. Requisitos no funcionales

RNF1. Simplicidad: no introducir frameworks, servicios ni abstracciones no
necesarias para el pipeline.

RNF2. Reproducibilidad: misma semilla y configuración deben producir los mismos
resultados.

RNF3. Trazabilidad: cada score del ranking debe poder rastrearse hasta
features, criterios, pesos y fórmula.

RNF4. Separación de responsabilidades: datos, features, criterios, DEMATEL,
TOPSIS, explicación, LLM e interfaz deben estar desacoplados.

RNF5. Seguridad conceptual: ninguna salida debe presentar vulnerabilidad como
evidencia de fraude.

RNF6. Configuración mínima: usar `.env` solo para proveedor LLM y parámetros de
generación textual; usar YAML para criterios y matriz DEMATEL.

RNF7. Testabilidad: las funciones matemáticas deben poder probarse sin
Streamlit ni LLM.

## 16. Estructura de módulos recomendada

La estructura exacta puede variar, pero debe respetar esta separación:

```text
src/
  data_generation.py        # datos sintéticos Sailor Moon/magical girl
  features.py               # features por supplier_ingredient_id
  criteria.py               # normalización y C1-C8
  dematel.py                # cálculo DEMATEL puro
  topsis.py                 # cálculo TOPSIS puro
  cards.py                  # tarjetas y drivers explicables
  llm_briefs.py             # redacción controlada
  pipeline.py               # orquestación
app.py                      # Streamlit
config/
  criteria_config.yaml
  dematel_matrix.yaml
```

No crear clases si funciones puras bastan. No añadir base de datos salvo que se
solicite explícitamente.

## 17. Criterios de aceptación

Una implementación se considera correcta si cumple estas comprobaciones:

- Ejecutar el pipeline con `seed=42` produce tablas, criterios, DEMATEL, TOPSIS,
  tarjetas y briefs sin errores.
- Todas las tablas generadas contienen solo datos sintéticos y nombres ficticios.
- La matriz de criterios tiene exactamente ocho columnas C1-C8 y valores en
  `[0, 1]`.
- Los pesos DEMATEL suman `1.0` con tolerancia numérica.
- El ranking TOPSIS está ordenado de mayor a menor vulnerabilidad.
- Cada tarjeta incluye disclaimer sintético.
- El brief no acusa de fraude ni introduce información no presente en la tarjeta.
- La interfaz muestra las cinco vistas definidas.
- Las funciones DEMATEL y TOPSIS tienen pruebas unitarias con ejemplos pequeños
  y resultados esperados.

## 18. Errores que deben evitarse

- Rankear proveedores agregados en lugar de `supplier_ingredient_id`.
- Tratar criterios de beneficio y coste mezclados dentro de TOPSIS. Aquí todos
  los criterios deben estar ya orientados como vulnerabilidad.
- Usar el modelo de lenguaje para calcular scores, pesos o rankings.
- Interpretar `confidence_level` como probabilidad de fraude.
- Presentar el índice TOPSIS como evidencia.
- Usar nombres de proveedores reales o datos reales.
- Ocultar que el escenario es sintético.
- Añadir complejidad especulativa antes de tener el pipeline mínimo completo.
