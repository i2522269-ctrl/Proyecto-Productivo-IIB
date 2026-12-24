import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


def _obtener_secreto(clave):
    try:
        import streamlit as st
        return st.secrets.get(clave)
    except Exception:
        return None


DB_URL = os.getenv("SUPABASE_DB_URL") or _obtener_secreto("SUPABASE_DB_URL")
APP_TITLE = "SIPREM Medallion"
LIMITE_REGISTROS = 500
BRONZE_TABLES = {
    "dim_lote_raw": "Dimensión de lotes",
    "monitoreo_semanal_raw": "Monitoreo semanal",
}
SILVER_TABLES = {
    "cat_distrito": "Catálogo de distritos",
    "cat_categoria_zootecnica": "Catálogo de categoría zootécnica",
    "cat_raza": "Catálogo de raza",
    "dim_lote": "Dimensión de lotes",
    "fact_monitoreo_semanal": "Hechos de monitoreo semanal",
}
GOLD_VIEWS = {
    "vw_dim_lote_resumen": "Resumen de lotes",
    "vw_siprem_ampliado_v2": "Dataset ampliado v2",
    "vw_siprem_26vars": "Dataset de 26 variables",
    "vw_siprem_entrenamiento": "Dataset de entrenamiento",
}
OBJETOS_PERMITIDOS = {
    "bronze": BRONZE_TABLES,
    "silver": SILVER_TABLES,
    "gold": GOLD_VIEWS,
}
ORDEN_POR = {
    "bronze.dim_lote_raw": "id_ingesta DESC",
    "bronze.monitoreo_semanal_raw": "id_ingesta DESC",
    "silver.cat_distrito": "nombre",
    "silver.cat_categoria_zootecnica": "nombre",
    "silver.cat_raza": "nombre",
    "silver.dim_lote": "id_lote",
    "silver.fact_monitoreo_semanal": "fecha DESC, id_lote",
    "gold.vw_dim_lote_resumen": "id_lote",
    "gold.vw_siprem_ampliado_v2": "fecha DESC, id_lote",
    "gold.vw_siprem_26vars": "fecha DESC, id_lote",
    "gold.vw_siprem_entrenamiento": "fecha DESC, id_lote",
}
FEATURE_VIEW = "vw_siprem_ampliado_v2"
ARCHIVOS = (
    ("dim_lote_siprem.csv", "dim_lote_raw"),
    ("dataset_prediccion_siprem_enriquecido.csv", "monitoreo_semanal_raw"),
)
