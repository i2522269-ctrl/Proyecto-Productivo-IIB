import pandas as pd
import streamlit as st

from ui import apply_style, page_header, sidebar_nav
from utils.database import get_connection

st.set_page_config(page_title="SIPREM-BOVINO | Gráficos", page_icon="S", layout="wide")
apply_style()
sidebar_nav()
page_header(
    "Gráficos",
    "Visualiza la evolución de la probabilidad, el umbral y los resultados registrados por lote.",
)


@st.cache_data(ttl=60)
def cargar_predicciones():
    conn = get_connection()
    try:
        return pd.read_sql_query(
            "SELECT * FROM gold_ml.predicciones ORDER BY id_lote, fecha",
            conn,
        )
    finally:
        conn.close()


try:
    df = cargar_predicciones()
except Exception as exc:
    st.error("No se pudieron leer las predicciones.")
    st.exception(exc)
    st.stop()

if df.empty:
    st.info("Todavía no hay predicciones registradas.")
    st.stop()

df["id_lote"] = df["id_lote"].astype(str)
df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
df = df.dropna(subset=["fecha"])

lotes = sorted(df["id_lote"].unique().tolist())
fecha_min = df["fecha"].min().date()
fecha_max = df["fecha"].max().date()

col1, col2 = st.columns([1, 2])
with col1:
    lotes_seleccionados = st.multiselect("Lotes", lotes, default=lotes[: min(5, len(lotes))])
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

filtrado = df[
    df["id_lote"].isin(lotes_seleccionados)
    & df["fecha"].dt.date.between(inicio, fin)
].copy()

st.subheader("Evolución por lote")
st.caption("Cada línea representa un lote. Selecciona una variable numérica para comparar.")

variables = [
    "probabilidad_riesgo_predicha",
    "umbral_utilizado",
    "target_riesgo_alto_4sem_real",
]
disponibles = [
    variable
    for variable in variables
    if variable in filtrado.columns
    and pd.to_numeric(filtrado[variable], errors="coerce").notna().any()
]

if not disponibles or filtrado.empty:
    st.info("No hay datos numéricos disponibles para graficar.")
    st.stop()

variable = st.selectbox("Variable", disponibles)

serie = filtrado[["fecha", "id_lote", variable]].copy()
serie[variable] = pd.to_numeric(serie[variable], errors="coerce")
serie = serie.pivot_table(index="fecha", columns="id_lote", values=variable, aggfunc="last").sort_index()

if serie.dropna(how="all").empty:
    st.info("No hay valores disponibles en el periodo seleccionado.")
else:
    st.line_chart(serie)

    csv = filtrado.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Descargar datos graficados",
        data=csv,
        file_name="graficos_siprem_bovino.csv",
        mime="text/csv",
    )
