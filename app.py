import pandas as pd
import streamlit as st

from src.config.settings import (
    APP_TITLE,
    BRONZE_TABLES,
    FEATURE_VIEW,
    GOLD_VIEWS,
    LIMITE_REGISTROS,
    SILVER_TABLES,
)
from src.data.supabase_client import contar_registros, listar_fuentes, listar_registros
from ui import apply_style, page_header, section_title

st.set_page_config(page_title=APP_TITLE, page_icon="S", layout="wide")
apply_style()
page_header()

if st.button("Actualizar datos", key="refrescar_datos"):
    st.cache_data.clear()
    st.rerun()

tabs = st.tabs(["Bronze", "Silver", "Gold", "Predicciones"])


@st.cache_data(ttl=30)
def obtener_fuentes(tabla):
    return listar_fuentes(tabla)


@st.cache_data(ttl=30)
def obtener_registros(esquema, tabla, fuente=None, limite=LIMITE_REGISTROS):
    return listar_registros(tabla, fuente=fuente, limite=limite, esquema=esquema)


@st.cache_data(ttl=30)
def obtener_total(esquema, tabla):
    return contar_registros(tabla, esquema=esquema)


def aplicar_filtros(df, prefijo):
    if df.empty:
        return df
    if "id_lote" in df.columns:
        lotes = ["Todos"] + sorted(df["id_lote"].dropna().astype(str).unique().tolist())
        lote = st.selectbox("Lote", lotes, key=f"{prefijo}_lote")
        if lote != "Todos":
            df = df[df["id_lote"].astype(str) == lote]
    if "fecha" in df.columns:
        df["fecha"] = pd.to_datetime(df["fecha"]).dt.date
        fechas = ["Todas"] + [str(valor) for valor in sorted(df["fecha"].dropna().unique())]
        fecha = st.selectbox("Fecha", fechas, key=f"{prefijo}_fecha")
        if fecha != "Todas":
            df = df[df["fecha"].astype(str) == fecha]
    return df


def mostrar_tabla(df, total, nombre_archivo):
    if df.empty:
        st.info("No hay registros para este filtro.")
        return
    st.dataframe(df, width="stretch", hide_index=True)
    st.caption(f"Mostrando {len(df)} de {total} registros")
    st.download_button(
        "Descargar vista CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=f"{nombre_archivo}.csv",
        mime="text/csv",
    )


def render_explorador(esquema, objetos, prefijo):
    tabla = st.selectbox(
        "Objeto",
        options=list(objetos.keys()),
        format_func=lambda clave: objetos[clave],
        key=f"{prefijo}_objeto",
    )
    try:
        total = obtener_total(esquema, tabla)
        st.metric("Registros disponibles", total)
        df = obtener_registros(esquema, tabla, None, LIMITE_REGISTROS)
        df = aplicar_filtros(df, prefijo)
        mostrar_tabla(df, total, f"{esquema}_{tabla}")
    except RuntimeError as error:
        st.warning(str(error))
        st.info("Configura SUPABASE_DB_URL en .env local o en Secrets de Streamlit Cloud.")
    except ValueError as error:
        st.error(str(error))
    except Exception as error:
        st.error(f"No se pudo consultar {esquema}: {type(error).__name__}")


def calcular_riesgo(df):
    resultado = df.copy()
    casos = pd.to_numeric(
        resultado["casos_por_100_animales"], errors="coerce"
    ).fillna(0).clip(lower=0)
    deficit = pd.to_numeric(resultado["deficit_cc"], errors="coerce").fillna(0).clip(lower=0)
    delta = pd.to_numeric(resultado["delta_cc_vs_mm4s"], errors="coerce").fillna(0)
    thi = pd.to_numeric(resultado["thi"], errors="coerce").fillna(0)
    humedad = pd.to_numeric(
        resultado["humedad_relativa_pct"], errors="coerce"
    ).fillna(0)
    resultado["indice_riesgo"] = (
        casos * 2
        + deficit * 10
        + (-delta).clip(lower=0) * 10
        + (thi - 75).clip(lower=0) * 0.5
        + (humedad - 80).clip(lower=0) * 0.5
    ).clip(upper=100).round(1)
    resultado["nivel_riesgo"] = pd.cut(
        resultado["indice_riesgo"],
        bins=[-0.1, 25, 50, 100],
        labels=["Bajo", "Medio", "Alto"],
    )
    return resultado.sort_values("indice_riesgo", ascending=False)


with tabs[0]:
    section_title(
        "Capa Bronze",
        "Datos crudos tal como llegan desde Supabase. Sin normalizar ni filtrar.",
    )
    tabla = st.selectbox(
        "Tabla",
        options=list(BRONZE_TABLES.keys()),
        format_func=lambda nombre: BRONZE_TABLES[nombre],
    )
    try:
        fuentes = obtener_fuentes(tabla)
        fuente = st.selectbox("Archivo origen", options=["Todos"] + fuentes)
        total = obtener_total("bronze", tabla)
        st.metric("Registros en Bronze", total)
        df = obtener_registros(
            "bronze",
            tabla,
            None if fuente == "Todos" else fuente,
            LIMITE_REGISTROS,
        )
        mostrar_tabla(df, total, f"bronze_{tabla}")
    except RuntimeError as error:
        st.warning(str(error))
        st.info("Configura SUPABASE_DB_URL en .env local o en Secrets de Streamlit Cloud.")
    except Exception as error:
        st.error(f"No se pudo consultar Bronze: {type(error).__name__}")

with tabs[1]:
    section_title("Capa Silver", "Modelo normalizado en 3FN y reglas de integridad.")
    render_explorador("silver", SILVER_TABLES, "silver")

with tabs[2]:
    section_title("Capa Gold", "Vistas analíticas y feature store para modelos.")
    render_explorador("gold", GOLD_VIEWS, "gold")

with tabs[3]:
    section_title(
        "Predicciones",
        "Índice de riesgo heurístico y objetivo real de riesgo alto a 4 semanas.",
    )
    try:
        total = obtener_total("gold", FEATURE_VIEW)
        st.metric("Registros analizados", total)
        df = obtener_registros("gold", FEATURE_VIEW, None, LIMITE_REGISTROS)
        df = aplicar_filtros(df, "riesgo")
        if df.empty:
            st.info("No hay registros para este filtro.")
        else:
            df = calcular_riesgo(df)
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Riesgo promedio", f"{df['indice_riesgo'].mean():.1f}")
            col2.metric("Casos en riesgo alto", int((df["nivel_riesgo"] == "Alto").sum()))
            col3.metric("Riesgo máximo", f"{df['indice_riesgo'].max():.1f}")
            if "target_riesgo_alto_4sem" in df.columns:
                objetivo = pd.to_numeric(df["target_riesgo_alto_4sem"], errors="coerce")
                etiquetados = int(objetivo.notna().sum())
                positivos = int((objetivo == 1).sum())
                col4.metric("Objetivo real 4s", f"{positivos}/{etiquetados}" if etiquetados else "N/D")
            else:
                col4.metric("Objetivo real 4s", "N/D")
            columnas = [
                "id_lote",
                "fecha",
                "casos_por_100_animales",
                "deficit_cc",
                "delta_cc_vs_mm4s",
                "thi",
                "humedad_relativa_pct",
                "indice_riesgo",
                "nivel_riesgo",
                "muertes_semana",
                "animales_graves_semana",
                "episodio_riesgo_alto_sem",
                "target_riesgo_alto_4sem",
            ]
            columnas = [columna for columna in columnas if columna in df.columns]
            st.dataframe(df[columnas], width="stretch", hide_index=True)
            top = df.head(10).copy()
            top["lote_fecha"] = top["id_lote"].astype(str) + " " + top["fecha"].astype(str)
            st.bar_chart(top.set_index("lote_fecha")["indice_riesgo"])
            st.download_button(
                "Descargar riesgo CSV",
                data=df[columnas].to_csv(index=False).encode("utf-8"),
                file_name="riesgo_siprem.csv",
                mime="text/csv",
            )
    except RuntimeError as error:
        st.warning(str(error))
        st.info("Configura SUPABASE_DB_URL en .env local o en Secrets de Streamlit Cloud.")
    except Exception as error:
        st.error(f"No se pudo calcular el riesgo: {type(error).__name__}")
