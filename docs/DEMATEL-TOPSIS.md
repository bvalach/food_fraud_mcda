# DEMATEL: mapa causal

DEMATEL debería trabajar sobre los criterios, no sobre los proveedores.

Input:

C1 Economic adulteration incentive
C2 Market volatility risk
C3 Supply chain opacity risk
C4 Traceability gap risk
C5 Documentation inconsistency risk
C6 Testing coverage risk
C7 Supplier control maturity risk
C8 Volume or yield anomaly risk

La matriz directa de influencia podría tener esta lógica (se listan solo las **influencias principales** de cada criterio; la matriz numérica de abajo es la fuente de verdad):

C1 influye sobre todo en C2, C5 y C8.
C2 influye sobre todo en C1, C5 y C8.
C3 influye sobre todo en C4, C5, C6 y C8.
C7 influye sobre todo en C3, C4, C5 y C6.
C4 influye sobre todo en C5 y C6.
C5 influye sobre todo en C6 y C8.
C8 actúa sobre todo como señal observada, no como causa estructural.

Una matriz sintética posible (fuente de verdad; el resumen anterior es ilustrativo):

      C1 C2 C3 C4 C5 C6 C7 C8
C1     0  2  0  0  2  1  0  3
C2     2  0  1  0  2  1  0  3
C3     1  1  0  4  3  2  1  2
C4     0  0  1  0  3  2  0  1
C5     0  0  0  1  0  2  0  2
C6     0  0  0  1  1  0  1  1
C7     1  1  2  3  3  3  0  2
C8     0  0  0  0  1  1  0  0

Escala:

0 = sin influencia
1 = influencia baja
2 = influencia media
3 = influencia alta
4 = influencia muy alta

Esta matriz debe estar en un archivo editable, e.g., config/dematel_matrix.yaml

## Salidas de DEMATEL

El módulo dematel_engine.py debería devolver:

criterion_code
criterion_name
D
R
D_plus_R
D_minus_R
causal_role
weight

Interpretación:

D = influencia que el criterio ejerce sobre otros.
R = influencia que el criterio recibe de otros.
D + R = prominencia sistémica.
D - R = rol causal.

Si D - R es positivo:

El criterio funciona como driver causal.

Si D - R es negativo:

El criterio funciona como efecto, síntoma o variable receptora.

Para los pesos:

weight_j = (D_j + R_j) / sum(D + R)

Esto usa la prominencia sistémica para ponderar el ranking TOPSIS.

Matiz metodológico importante: yo separaría dos cosas.

Los pesos DEMATEL sirven para TOPSIS.
El rol causal DEMATEL sirve para explicar el porqué. Causalidad e importancia (centralidad) no son exactamente lo mismo

# TOPSIS: ranking de vulnerabilidad

TOPSIS se aplicaría sobre la matriz:

supplier_ingredient_id × criterios

Ejemplo:

              C1    C2    C3    C4    C5    C6    C7    C8
SUP014_ING03  0.81  0.76  0.69  0.55  0.61  0.42  0.70  0.66
SUP022_ING05  0.44  0.52  0.30  0.20  0.18  0.35  0.25  0.29
SUP031_ING01  0.72  0.83  0.77  0.71  0.68  0.64  0.74  0.80

Todos los criterios están orientados como vulnerabilidad:

más alto = más vulnerable
más bajo = menos vulnerable

Entonces defines:

A+ = ideal de alta vulnerabilidad
A- = ideal de baja vulnerabilidad

Para cada combinación proveedor-ingrediente calculas:

distancia a A+
distancia a A-
coeficiente de cercanía a A+

El índice TOPSIS sería:

food_fraud_vulnerability_index = distance_to_low_vulnerability_ideal /
                                 (distance_to_high_vulnerability_ideal + distance_to_low_vulnerability_ideal)

Interpretación:

índice cercano a 1 = más cercano al perfil de alta vulnerabilidad
índice cercano a 0 = más cercano al perfil de baja vulnerabilidad

Ranking:

Orden descendente por food_fraud_vulnerability_index.

> TOPSIS no está seleccionando “el mejor proveedor”, sino priorizando la mayor vulnerabilidad sintética