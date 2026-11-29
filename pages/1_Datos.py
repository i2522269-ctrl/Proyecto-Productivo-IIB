import pandas as pd
import streamlit as st

from ui import apply_style, page_header, sidebar_nav
from utils.database import get_connection

st.set_page_config(page_title="SIPREM-BOVINO | Datos", page_icon="S", layout="wide")
apply_style()
sidebar_nav()
page_header(
    "Datos",
    "Consulta el historial de lotes, revisa las predicciones registradas y descarga la información en CSV.",
)


@st.cache_data(ttl=60)
def cargar_tablas():
    conn = get_connection()
    try:
        historico = pd.read_sql_query(
            "SELECT * FROM gold_ml.dataset_features ORDER BY id_lote, fecha",
            conn,
        )
        predicciones = pd.read_sql_query(
            "SELECT * FROM gold_ml.predicciones ORDER BY id_lote, fecha",
            conn,
        )
        return historico, predicciones
    finally:
        conn.close()


try:
    historico, predicciones = cargar_tablas()
except Exception as exc:
    st.error("No se pudieron leer las tablas de datos.")
    st.exception(exc)
    st.stop()

for df in (historico, predicciones):
    if "id_lote" in df.columns:
        df["id_lote"] = df["id_lote"].astype(str)
    if "fecha" in df.columns:
        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")

datos = pd.concat([historico, predicciones], ignore_index=True, sort=False)
if "fecha" in datos.columns:
    datos = datos.dropna(subset=["fecha"])

if datos.empty:
    st.info("Todavía no hay registros para mostrar.")
    st.stop()

lotes = sorted(datos["id_lote"].dropna().unique().tolist())
fecha_min = datos["fecha"].min().date()
fecha_max = datos["fecha"].max().date()

c1, c2, c3 = st.columns(3)
c1.metric("Registros", len(datos))
c2.metric("Lotes", len(lotes))
c3.metric("Predicciones", len(predicciones))

st.divider()
st.subheader("Filtros")

col1, col2 = st.columns([1, 2])
with col1:
    lote = st.selectbox("Lote", ["Todos"] + lotes)
with col2:
    rango = st.date_input(
        "Periodo",
        value=(fecha_min, fecha_max),
        min_value=fecha_min,
        max_value=fecha_max,
    )

if isinstance(rango, (tuple, list)) and len(rango) == 2:
    inicio, fin = rango
else:
    inicio, fin = fecha_min, fecha_max

filtrado = datos[
    datos["fecha"].dt.date.between(inicio, fin)
].copy()

if lote != "Todos":
    filtrado = filtrado[filtrado["id_lote"] == lote]

st.caption(f"Registros filtrados: {len(filtrado)}")

if filtrado.empty:
    st.info("No hay registros para los filtros seleccionados.")
else:
    columnas_preferidas = [
        "id_lote",
        "fecha",
        "distrito",
        "probabilidad_riesgo_predicha",
        "riesgo_alto_predicho",
        "target_riesgo_alto_4sem",
        "verificado",
        "modelo_utilizado",
    ]
    columnas = [c for c in columnas_preferidas if c in filtrado.columns]
    st.dataframe(filtrado[columnas], hide_index=True, use_container_width=True)

    csv = filtrado.drop(columns=["_prioridad"], errors="ignore").to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Descargar datos filtrados",
        data=csv,
        file_name="datos_siprem_bovino.csv",
        mime="text/csv",
    )
