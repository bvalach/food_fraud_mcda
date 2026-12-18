# Migracion local de Python: 22 de octubre de 2026

## Estado verificado

- `.venv` selecciona `.venv-py311-20261022`, creado con Python 3.11.17.
- pip 26.2.2 y certifi 2026.10.19; ambos paquetes de certificados coinciden con
  el archivo oficial verificado mediante SHA-256.
- Las dependencias existentes se reinstalaron como paquetes precompilados para
  Python 3.11, manteniendo sus versiones. No se copiaron binarios de Python 3.9.
- `pip check`: sin conflictos.
- Las dos pruebas unitarias de DEMATEL y TOPSIS pasaron con datos sinteticos.
- Importaciones de Streamlit y PyArrow y analisis sintactico de los 9 archivos
  de `src`: correctos.

El entorno anterior sigue en `.venv-python39-preserved-20261022`. **No activarlo
ni usar su pip para descargar paquetes.** No se ha borrado. Los entornos nuevos
y conservados estan excluidos de Git.

## Uso

Desde la raiz del proyecto se mantienen los comandos habituales:

```bash
source .venv/bin/activate
python --version
python -m pip --version
python -m unittest discover -s tests
```

La interfaz no se ha arrancado. Tampoco se ejecuto el pipeline, se leyeron
credenciales ni se llamo a proveedores de modelos. Los datos, configuraciones
y documentos originales no se modificaron. Las pruebas no certifican el
comportamiento completo de la interfaz ni la seguridad integral del proyecto.

## Recuperacion

No mover `.venv-py311-20261022`: los ejecutables del entorno incorporan su ruta.
Si fuera necesaria una recuperacion, conservar ambos entornos y revisar primero
la causa. Volver a Python 3.9 reintroduciria el problema de su pip; no es una
reversion segura. No restaurarlo como entorno activo sin otra autorizacion.

Referencia: [aviso oficial de Python](https://discuss.python.org/t/information-for-python-users-regarding-emudhra-emsign-ca-certificate-security-incident/109576).
