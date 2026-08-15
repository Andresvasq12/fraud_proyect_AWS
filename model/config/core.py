from pathlib import Path

from typing import List

from pydantic import BaseModel
from strictyaml import YAML, load
import model

PACKAGE_ROOT = Path(model.__file__).resolve().parent

ROOT = PACKAGE_ROOT.parent
CONFIG_FILE_PATH = ROOT / "config.yml"
DATASET_DIR = PACKAGE_ROOT / "data"
TRAINED_MODEL_DIR = PACKAGE_ROOT / "trained_models"

class AppConfig(BaseModel):
    """Application-level config."""

    
    dataset_file: str
    pipeline_save_file: str

class ModelConfig(BaseModel):
    """All configuration relevant to model training and feature engineering."""

    target: str
    features: List[str]
    test_size: float
    random_state: int
    start_date: str
    time_features_to_generate:str
    top_n: int


class Config(BaseModel):
    """Master config object."""

    app_config: AppConfig
    model_configuration: ModelConfig


def fetch_config_from_yaml(cfg_path: Path = CONFIG_FILE_PATH) -> YAML:
    """Load config from yaml file."""
    if not cfg_path.is_file():
        raise FileNotFoundError(f"Config file not found at: {cfg_path}")
    with open(cfg_path, "r", encoding="utf-8") as conf_file:
        parsed_config = load(conf_file.read())
        return parsed_config


def create_and_validate_config(parsed_config: YAML) -> Config:
    """Validate yaml config values and return a strongly-typed Config object."""
    config_dict = parsed_config.data
    return Config.model_validate(config_dict)


parsed_config = fetch_config_from_yaml()
config = create_and_validate_config(parsed_config)

