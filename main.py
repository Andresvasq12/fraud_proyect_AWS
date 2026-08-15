import json
import logging
import os
from pathlib import Path
from typing import Any, Dict

import boto3
import pandas as pd

from model.src.find_alert_account import find_alert_account

logger = logging.getLogger()
logger.setLevel(logging.INFO)

OUTPUT_BUCKET = os.environ.get("OUTPUT_BUCKET")
TMP_DIR = Path("/tmp")


def _download_csv(bucket: str, key: str) -> pd.DataFrame:
    local_path = TMP_DIR / Path(key).name
    boto3.client("s3").download_file(bucket, key, str(local_path))
    return pd.read_csv(local_path)


def _upload_alert_accounts(bucket: str, key: str, payload: Dict[str, Any]) -> None:
    output_key = f"alert_accounts/{Path(key).name.replace('.csv', '.json')}"
    boto3.client("s3").put_object(
        Bucket=bucket,
        Key=output_key,
        Body=json.dumps(payload, indent=2),
        ContentType="application/json",
    )
    logger.info("Resultado guardado en s3://%s/%s", bucket, output_key)


def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Procesa las trx de un objeto S3 y guarda las cuentas alerta en otro bucket."""
    try:
        if not OUTPUT_BUCKET:
            raise ValueError("Variable de entorno OUTPUT_BUCKET no configurada")

        record = event["Records"][0]
        bucket = record["s3"]["bucket"]["name"]
        key = record["s3"]["object"]["key"]
        logger.info("Procesando s3://%s/%s", bucket, key)

        data = _download_csv(bucket, key)
        alert_accounts = find_alert_account(data)

        payload = {"source_key": key, "alert_accounts": alert_accounts}
        _upload_alert_accounts(OUTPUT_BUCKET, key, payload)

        return {"statusCode": 200, "body": json.dumps(payload)}
    except Exception as exc:
        logger.exception("Error procesando el evento S3")
        return {"statusCode": 500, "body": json.dumps({"error": str(exc)})}
