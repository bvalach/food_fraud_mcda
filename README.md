# Food Fraud Vulnerability Radar — DEMATEL–TOPSIS

Prototipo de demo para priorizar combinaciones proveedor-ingrediente según su
vulnerabilidad sintética al fraude alimentario mediante DEMATEL–TOPSIS.

DEMATEL, Decision-Making Trial and Evaluation Laboratory, modela relaciones
causales entre criterios de vulnerabilidad y deriva pesos sistémicos.

TOPSIS, Technique for Order Preference by Similarity to Ideal Solution, rankea
pares `supplier_ingredient_id` según su cercanía a un perfil de alta
vulnerabilidad.

El modelo de lenguaje no calcula scores, pesos ni rankings: solo redacta briefs
ejecutivos a partir de tarjetas estructuradas ya calculadas.

## Aviso importante

Todos los datos son ficticios, reproducibles y generados para una demo pública
con temática Sailor Moon/magical girl. No representan proveedores, compras,
auditorías, precios, ensayos ni incidentes reales.

La salida del sistema es una evaluación sintética de vulnerabilidad. No es
evidencia de fraude, no acusa a proveedores y no debe usarse como sistema
probatorio.

## Requisitos

- Python 3.11 o superior, en una version de mantenimiento actualizada.
- `pip`.
- Opcional: Ollama local o una clave de OpenRouter para generar briefs con un
  modelo de lenguaje externo.

## Instalación

Desde la raíz del proyecto:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install "pip @ https://files.pythonhosted.org/packages/3f/06/3e4420302363fbb71be3c7f35ce042f54bfca330e3e66b3a2e3c4cca579f/pip-26.2.2-py3-none-any.whl#sha256=fd7f4dfa8190e014013b9f08f3e973f4e4c26ffd179a204895533a7254813a70"
pip install -r requirements.txt
```

Si ya existe `.venv`, comprueba que usa Python 3.11 o superior y pip 26.2.2 o
superior antes de instalar dependencias. No reutilices un entorno de Python 3.9.
La migracion local de octubre de 2026 se documenta en [MIGRATION.md](MIGRATION.md).

Para activar un entorno actualizado:

```bash
source .venv/bin/activate
```

## Configuración de entorno

Copia el ejemplo de entorno:

```bash
cp .env.example .env
```

La app puede funcionar sin claves externas. Si el proveedor LLM no está
disponible, el prototipo usa un brief determinista controlado para mantener la
demo operativa.

Opciones principales:

```bash
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=gemma4:12b-mlx
LLM_TIMEOUT_SECONDS=120
```

O bien:

```bash
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=...
OPENROUTER_MODEL=google/gemma-4-31b-it:free
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
LLM_TIMEOUT_SECONDS=120
```

El modelo `google/gemma-4-31b-it:free` es un identificador de OpenRouter. Para
Ollama local debe usarse un nombre instalado en Ollama, por ejemplo
`gemma4:12b-mlx`.

## Ejecutar la app

```bash
streamlit run app.py
```

Si usas el entorno virtual directamente:

```bash
.venv/bin/streamlit run app.py
```

Streamlit abrirá una URL local, normalmente:

```text
http://localhost:8501
```

La interfaz incluye cinco vistas:

1. `Synthetic Scenario`
2. `DEMATEL Cause Map`
3. `TOPSIS Ranking`
4. `Vulnerability Card`
5. `Methodology & Limitations`

## Ejecutar solo el pipeline

Para comprobar el cálculo sin interfaz:

```bash
python -m src.pipeline
```

Con el entorno virtual explícito:

```bash
.venv/bin/python -m src.pipeline
```

El comando genera datos sintéticos con `seed=42`, calcula features, criterios
C1-C8, DEMATEL, TOPSIS y muestra un ranking resumido.

## Ejecutar tests

```bash
python -m unittest discover -s tests
```

O bien:

```bash
.venv/bin/python -m unittest discover -s tests
```

Los tests actuales cubren ejemplos pequeños y verificables de DEMATEL y TOPSIS.

## Validación rápida del prototipo

Comprobación manual recomendada antes de enseñar la demo:

```bash
.venv/bin/python -m unittest discover -s tests
.venv/bin/python -m src.pipeline
.venv/bin/streamlit run app.py
```

Resultados esperados:

- Los tests terminan con `OK`.
- El pipeline imprime un ranking de pares proveedor-ingrediente.
- La app muestra las cinco pestañas.
- Todas las salidas indican que los datos son sintéticos.

## Estructura del proyecto

```text
app.py                         # Interfaz Streamlit
requirements.txt               # Dependencias Python
config/
  criteria_config.yaml          # Mapeo features -> criterios C1-C8
  dematel_matrix.yaml           # Matriz directa DEMATEL
docs/
  ARCHITECTURE.md               # Especificación principal
  DATA_STRUCTURE.md             # Contrato de tablas sintéticas
  DEMATEL-TOPSIS.md             # Explicación multicriterio
  DEMATEL_LOGIC.md              # Criterios y roles esperados
  FRONTEND.md                   # Vistas de la app
  KPIs.md                       # Features intermedias
  PIPELINE.md                   # Flujo analítico
src/
  data_generation.py            # Datos sintéticos Sailor Moon/magical girl
  features.py                   # Features por supplier_ingredient_id
  criteria.py                   # Normalización y criterios C1-C8
  dematel.py                    # Cálculo DEMATEL puro
  topsis.py                     # Cálculo TOPSIS puro
  cards.py                      # Tarjetas explicables
  llm_briefs.py                 # Briefs controlados
  pipeline.py                   # Orquestación
tests/
  test_decision_methods.py      # Tests unitarios matemáticos
```

## Configuración analítica

Los criterios C1-C8 se construyen desde `config/criteria_config.yaml`.

Reglas clave:

- Todos los criterios se orientan como vulnerabilidad:
  `0 = menor vulnerabilidad`, `1 = mayor vulnerabilidad`.
- La normalización por defecto es min-max.
- Si una columna es constante, se usa `0.5`.
- Los pesos internos de cada criterio deben sumar `1.0`.
- La confianza mide cobertura de datos sintéticos, no probabilidad de fraude.

La matriz DEMATEL está en `config/dematel_matrix.yaml`:

- Debe ser `8 x 8`.
- La diagonal debe ser cero.
- Los valores usan escala `0..4`.
- Filas y columnas siguen el orden `C1, C2, C3, C4, C5, C6, C7, C8`.

## Flujo de cálculo

```text
Synthetic Data
  -> Feature Engineering
  -> Criteria Normalization
  -> DEMATEL weights and causal roles
  -> TOPSIS ranking
  -> Vulnerability Cards
  -> Controlled LLM Briefs
  -> Streamlit UI
```

La unidad de análisis es siempre `supplier_ingredient_id`, no el proveedor
agregado. Esto es importante porque un proveedor puede tener baja vulnerabilidad
en una categoría y alta vulnerabilidad en otra.

## Uso del modelo de lenguaje

El LLM recibe solo una tarjeta estructurada de vulnerabilidad. No recibe datos
crudos, secretos, matrices sin procesar ni instrucciones para inferir fraude.

El brief debe:

- Indicar que los datos son sintéticos.
- Explicar el ranking TOPSIS.
- Explicar drivers causales DEMATEL cuando existan.
- Diferenciar vulnerabilidad de evidencia.
- Recomendar verificaciones, no sanciones.
- No acusar a ningún proveedor de fraude.

## Solución de problemas

Si `streamlit` no existe:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

Si el puerto 8501 está ocupado:

```bash
streamlit run app.py --server.port 8502
```

Si Ollama no está levantado o el modelo no existe, la app seguirá funcionando
con el brief determinista. Para usar Ollama de verdad, asegúrate de tener el
servicio activo y el modelo configurado en `.env`.

## Documentación de referencia

La especificación completa de arquitectura, requisitos y fórmulas matemáticas
está en `docs/ARCHITECTURE.md`.
