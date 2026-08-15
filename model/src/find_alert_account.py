from __future__ import annotations

from typing import List, Optional

import pandas as pd

from model.config.core import DATASET_DIR, config
from model.src.pipeline import build_pipeline


def _prepare_data(df: pd.DataFrame) -> pd.DataFrame:
	selected_columns = list(
		dict.fromkeys(config.model_configuration.features + [config.model_configuration.target])
	)
	missing_columns = [column for column in selected_columns if column not in df.columns]
	if missing_columns:
		raise ValueError(
			f"Faltan columnas requeridas para el pipeline: {missing_columns}"
		)
	return df[selected_columns].copy()


def find_alert_account(data: Optional[pd.DataFrame] = None) -> List[str]:
	"""
	Obtiene las 10 cuentas con más transacciones salientes usando el pipeline del proyecto.

	Si `data` no se proporciona, carga el dataset configurado en config.yml.
	"""
	if data is None:
		dataset_path = DATASET_DIR / config.app_config.dataset_file
		source_data = pd.read_csv(dataset_path)
	else:
		source_data = data

	model_data = _prepare_data(source_data)
	pipeline = build_pipeline()
	pipeline.fit(model_data)

	top_account_step = pipeline.named_steps["top_outgoing_account"]
	return top_account_step.get_top_accounts()
