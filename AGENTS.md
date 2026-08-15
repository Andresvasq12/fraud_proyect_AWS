# AGENTS.md

Guía para agentes que trabajen en este repositorio.

## Descripción del proyecto

Paquete ejecutable de Machine Learning para **detección de fraude** en transacciones financieras. A partir de un dataset de transacciones (`TRX.csv`), un pipeline de `scikit-learn` transforma los datos e identifica la cuenta con mayor volumen de transacciones salientes (cuenta "alerta"), señal de posible fraude.

## Estructura

```
model/
  __init__.py
  config/
    core.py          # Carga y valida config.yml (pydantic + strictyaml)
  src/
    features.py      # Transformadores sklearn (DateOffsetTransformer, TopOutgoingAccountCalculator)
    pipeline.py      # build_pipeline(): arma el Pipeline de sklearn
    find_alert_account.py  # find_alert_account(): función principal de inferencia
  data/
    TRX.csv          # Dataset de transacciones
test/
  configtest.py
  preprocessing_test.py
  find_alert_test.py
config.yml           # Configuración del pipeline (columnas, target, fechas)
setup.py             # Empaquetado del paquete
tox.ini              # Entornos de CI (test, preprocess, checks)
requirements.txt     # Dependencias del proyecto
```

## Convenciones

- **Idioma:** código, comentarios y nombres del proyecto en español (aunque el código Python es estándar).
- **Python:** se requiere `>=3.10` (desarrollado con 3.10 y 3.13).
- **Import path:** el paquete se importa como `model` (ej. `from model.config.core import config`, `from model.src.pipeline import build_pipeline`), aunque `setup.py` use el nombre de distribución `fraud_model`.
- **Configuración:** toda la config vive en `config.yml` y se accede vía `config` (objeto pydantic tipado desde `model.config.core`). No codificar valores de config en el código.
- **Transformadores:** implementar con `sklearn.base.BaseEstimator`/`TransformerMixin` y patrón `fit`/`transform`. Atributos aprendidos con sufijo `_` (ej. `top_accounts_`). Incluir `fit` que retorne `self`.
- **Pipeline:** encadenar pasos en `build_pipeline()` (model/src/pipeline.py) con `named_steps` descriptivos.
- **Nombres de archivo:** el archivo de dependencias se llama `requirements.txt`.

## Comandos

```powershell
# Instalar dependencias
pip install -r requirements.txt

# Correr tests (pytest)
pytest test/configtest.py
pytest test/preprocessing_test.py test/find_alert_test.py
pytest test

# Entorno CI completo (tox)
tox -e test_package      # solo configtest
tox -e preprocess_test   # preprocessing + find_alert
tox -e preprocess        # ejecuta python -m model.src.preprocessing
tox -e checks            # flake8 + black --check + mypy sobre model/test
```

## Notas

- El archivo `model/src/preprocessing.py` se referencia en `tox.ini` pero no existe actualmente en el repo; si se añade, debe ser ejecutable con `python -m model.src.preprocessing`.
- `setup.py` referencia `requirements_test.txt` que no existe (el real es `test_requirements.txt`). Al empaquetar, ajustar si hace falta.
- No hay lint/typecheck configurado como comando directo; se ejecuta vía `tox -e checks`.
