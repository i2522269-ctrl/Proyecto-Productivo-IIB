import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

DB_URL = os.getenv("SUPABASE_DB_URL")
APP_TITLE = "SIPREM Medallion"
LIMITE_REGISTROS = 500
BRONZE_TABLES = {
    "dim_lote_raw": "Dimensión de lotes",
    "monitoreo_semanal_raw": "Monitoreo semanal",
}
ARCHIVOS = (
    ("dim_lote_siprem.csv", "dim_lote_raw"),
    ("dataset_prediccion_siprem_ampliado_v2.csv", "monitoreo_semanal_raw"),
)
