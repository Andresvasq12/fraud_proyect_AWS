from sklearn.pipeline import Pipeline
from model.config.core import config
from model.src.features import DateOffsetTransformer, TopOutgoingAccountCalculator

def build_pipeline() -> Pipeline:
    """Construye un Pipeline de sklearn que aplica transformaciones a los datos de entrada."""
    return Pipeline(
        [
            (
                "date_converter",
                DateOffsetTransformer(
                    variables=config.model_configuration.time_features_to_generate,
                    base_date=config.model_configuration.start_date,
                    unit="D",
                ),
            ),
            (
                "top_outgoing_account",
                TopOutgoingAccountCalculator(
                    account_col=config.model_configuration.target,
                    top_n=config.model_configuration.top_n,
                ),
            ),
        ]
    )


pipe = build_pipeline()