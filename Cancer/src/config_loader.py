"""Carga la configuración de variables y reglas cruzadas desde el Excel."""
import pandas as pd
from pathlib import Path

_EXCEL_PATH = Path(__file__).parent.parent / "config" / "variables_cac_2026.xlsx"


def cargar_variables() -> pd.DataFrame:
    """Retorna DataFrame con la definición de cada variable."""
    df = pd.read_excel(_EXCEL_PATH, sheet_name="variables", dtype=str)
    df = df.fillna("")
    return df


def cargar_reglas() -> pd.DataFrame:
    """Retorna DataFrame con las reglas cruzadas."""
    df = pd.read_excel(_EXCEL_PATH, sheet_name="reglas_cruzadas", dtype=str)
    df = df.fillna("")
    return df


def get_var_map(df_vars: pd.DataFrame) -> dict:
    """Convierte el DataFrame de variables a un dict indexado por var_id (str)."""
    return {str(row["var_id"]): row.to_dict() for _, row in df_vars.iterrows()}
