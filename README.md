# fraud_proyect

Paquete de Machine Learning para **detección de fraude** en transacciones financieras. Identifica la cuenta con mayor volumen de transacciones salientes (cuenta "alerta") a partir de un dataset de transacciones, y se despliega como **AWS Lambda** (imagen de contenedor) que procesa CSV desde S3.

## Arquitectura

```
┌──────────────────────────────────────────────────────────────────┐
│  S3 (buckets de entrada)                                         │
│  └─ CSV de transacciones ──► Lambda (main.py handler)            │
│                                 │                                │
│                                 ▼                                │
│                        model.src.find_alert_account              │
│                                 │                                │
│                                 ▼                                │
│                       Pipeline (sklearn)                         │
│            ┌─────────────────────────────┐                       │
│            │ DateOffsetTransformer       │  normaliza fechas     │
│            │ TopOutgoingAccountCalculator│  top-N cuentas salient.│
│            └─────────────────────────────┘                       │
│                                 │                                │
│                                 ▼                                │
│  S3 (bucket de salida) ──► alert_accounts/{archivo}.json         │
└──────────────────────────────────────────────────────────────────┘
```

### Flujo de ejecución

1. **Evento S3** dispara el handler `main.handler` (imagen Lambda `public.ecr.aws/lambda/python:3.12`).
2. El handler descarga el CSV del bucket de entrada y llama a `find_alert_account()`.
3. `find_alert_account()` valida las columnas requeridas desde `config.yml` y arma el `Pipeline` de sklearn:
   - `DateOffsetTransformer`: convierte offsets numéricos de `TIMESTAMP` en fechas normalizadas.
   - `TopOutgoingAccountCalculator`: memoriza las top-N cuentas por volumen de transacciones salientes.
4. El resultado (top 10 cuentas alerta) se sube como JSON a `alert_accounts/` en el bucket de salida.

### Estructura del código

```
main.py                  # Handler Lambda: S3 → find_alert_account → S3
model/
  config/core.py         # Carga y valida config.yml (pydantic + strictyaml)
  src/features.py        # Transformadores sklearn
  src/pipeline.py        # build_pipeline()
  src/find_alert_account.py  # Lógica principal de inferencia
  data/TRX.csv           # Dataset de transacciones
config.yml               # Configuración del pipeline
Dockerfile               # Imagen de contenedor para Lambda
tox.ini                  # Envs de CI local (tests + checks)
```

### Configuración

Toda la configuración vive en `config.yml` y se accede vía `config` (`from model.config.core import config`): columnas de features, target, fechas, `top_n`, etc. No se codifican valores en el código.

## CI/CD

- **CI (GitHub Actions):** pytest en Python 3.10 y 3.13, más flake8 + black + mypy (`tox -e checks`) en cada push/PR.
- **CD (futuro/plan):** build + push de la imagen a ECR y `aws lambda update-function-code` al hacer push a `main`.

## Instalación y tests

```powershell
pip install -r requirements.txt

pytest test
tox -e checks
```