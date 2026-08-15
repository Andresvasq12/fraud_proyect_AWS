import sys
from pathlib import Path
from typing import List, Optional

from pydantic import BaseModel
from strictyaml import YAML, load

# -----------------------------------------------------------------------------
# 1. RESOLUCIÓN DINÁMICA DE RUTAS (Proyectos no empaquetados)
# -----------------------------------------------------------------------------
# Ubicación actual: .../mi_proyecto/config/core.py
# PACKAGE_ROOT: .../mi_proyecto (Raíz del proyecto)
PACKAGE_ROOT = Path(__file__).resolve().parent.parent

# Inyección en sys.path para asegurar importaciones limpias
if str(PACKAGE_ROOT) not in sys.path:
    sys.path.append(str(PACKAGE_ROOT))

CONFIG_FILE_PATH = PACKAGE_ROOT / "config.yml"
DATASET_DIR = PACKAGE_ROOT / "data"
TRAINED_MODEL_DIR = PACKAGE_ROOT / "trained_models"


# -----------------------------------------------------------------------------
# 2. ESQUEMAS DE VALIDACIÓN (Pydantic v2)
# -----------------------------------------------------------------------------
class AppConfig(BaseModel):
    """Configuración a nivel de aplicación e infraestructura."""

    dataset_file: str
    pipeline_save_file: str


class ModelConfig(BaseModel):
    """Configuración del modelo de Machine Learning y Feature Engineering."""

    target: str
    features: List[str]
    time_features_to_generate: List[str]
    start_date: str
    test_size: float
    random_state: int
    stratify: Optional[str] = None  # Valor por defecto para evitar 'ValidationError'


class Config(BaseModel):
    """Objeto maestro de configuración."""

    app_config: AppConfig
    model_configuration: ModelConfig


# -----------------------------------------------------------------------------
# 3. FUNCIONES DE CARGA Y VALIDACIÓN
# -----------------------------------------------------------------------------
def fetch_config_from_yaml(cfg_path: Path = CONFIG_FILE_PATH) -> YAML:
    """Carga y parsea de forma segura el archivo YAML utilizando StrictYAML."""
    if not cfg_path.exists():
        raise FileNotFoundError(f"Archivo de configuración no encontrado en: {cfg_path}")

    with open(cfg_path, "r", encoding="utf-8") as conf_file:
        parsed_config = load(conf_file.read())
        return parsed_config


def create_and_validate_config(parsed_config: Optional[YAML] = None) -> Config:
    """Convierte el objeto StrictYAML a dict nativo y valida contra Pydantic."""
    if parsed_config is None:
        parsed_config = fetch_config_from_yaml()

    # StrictYAML retorna un objeto custom. .data extrae el diccionario nativo de Python
    config_dict = parsed_config.data
    
    # Validar con Pydantic v2
    return Config.model_validate(config_dict)


# Instancia singleton expuesta para consumo directo en el pipeline y scripts
config = create_and_validate_config()


# -----------------------------------------------------------------------------
# 4. VERIFICACIÓN EN EJECUCIÓN DIRECTA
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print(f"PACKAGE_ROOT: {PACKAGE_ROOT}")
    print(f"Cargando configuración desde: {CONFIG_FILE_PATH}")
    print("-" * 60)
    print(f"Dataset File: {config.app_config.dataset_file}")
    print(f"Ruta completa dataset: {DATASET_DIR / config.app_config.dataset_file}")
    print(f"Target del modelo: {config.model_configuration.target}")
    print(f"Features ({len(config.model_configuration.features)}): {config.model_configuration.features}")
    print("=" * 60)