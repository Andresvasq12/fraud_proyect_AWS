from dataclasses import dataclass, field
from typing import List, Union
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
import numpy as np

@dataclass
class DateOffsetTransformer(BaseEstimator, TransformerMixin):
    """
    Transformador de scikit-learn compatible con los patrones del curso de Soledad Galli.
    Convierte columnas de desfasajes numéricos en días a objetos datetime normalizados.
    """
    variables: Union[str, List[str]]
    base_date: str = "2026-01-01"
    unit: str = "D"
    
    # Campo privado para garantizar que siempre operemos sobre una lista
    _variables: List[str] = field(init=False, repr=False)

    def __post_init__(self):
        # Normalizamos la entrada 'variables' para asegurar compatibilidad si nos pasan un solo string
        if isinstance(self.variables, str):
            self._variables = [self.variables]
        else:
            self._variables = list(self.variables)

    def fit(self, X: pd.DataFrame, y: pd.Series = None) -> "DateOffsetTransformer":
        # Se requiere seguir el patrón de sklearn retornando self
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        # Copia explícita para evitar mutated states o el warning SettingWithCopyWarning
        X = X.copy()
        base_timestamp = pd.Timestamp(self.base_date)

        for feature in self._variables:
            X[feature] = (
                base_timestamp + pd.to_timedelta(X[feature], unit=self.unit)
            ).dt.normalize()

        return X



@dataclass
class TopOutgoingAccountsCalculator(BaseEstimator):
    """
    Calcula y memoriza las 10 cuentas con mayor volumen de transacciones.
    No se usa para predecir, sino como un extractor de estado en el Pipeline.
    """
    account_col: str
    top_n: int = 10
    
    # Atributo aprendido. El guion bajo indica que se aprendió de los datos.
    top_accounts_: List[str] = field(init=False, repr=False)

    def fit(self, X: pd.DataFrame, y: pd.Series = None) -> "TopOutgoingAccountCalculator":
        """
        El cálculo 'pesado' sobre toda la historia de datos ocurre aquí.
        """
        # Calculamos y memorizamos las top N cuentas
        if not X.empty:
            self.top_accounts_ = X[self.account_col].value_counts().head(self.top_n).index.tolist()
        else:
            self.top_accounts_ = []
            
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        """
        Si lo pones en un Pipeline intermedio, transform no debe romper el flujo.
        Simplemente deja pasar los datos tal cual.
        """
        return X

    def get_top_accounts(self) -> List[str]:
        """
        Método de conveniencia para extraer la lista de top cuentas una vez ajustado.
        """
        if not hasattr(self, "top_accounts_"):
            raise ValueError("Debes llamar a fit() primero.")
        return self.top_accounts_