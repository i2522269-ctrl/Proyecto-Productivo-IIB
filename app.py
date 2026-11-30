import streamlit as st

from src.config.settings import APP_TITLE, BRONZE_TABLES, LIMITE_REGISTROS
from src.data.supabase_client import contar_registros, listar_fuentes, listar_registros
from ui import apply_style, page_header, placeholder, section_title

st.set_page_config(page_title=APP_TITLE, page_icon="S", layout="wide")
apply_style()
page_header()

tabs = st.tabs(["Bronze", "Silver", "Gold", "Predicciones"])


@st.cache_data(ttl=30)
def obtener_fuentes(tabla):
    return listar_fuentes(tabla)


@st.cache_data(ttl=30)
def obtener_registros(tabla, fuente, limite):
    return listar_registros(tabla, fuente, limite)


@st.cache_data(ttl=30)
def obtener_total(tabla):
    return contar_registros(tabla)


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
        total = obtener_total(tabla)
        st.metric("Registros en Bronze", total)
        df = obtener_registros(
            tabla,
            None if fuente == "Todos" else fuente,
            LIMITE_REGISTROS,
        )
        if df.empty:
            st.info("No hay registros para este filtro.")
        else:
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.caption(f"Mostrando {len(df)} de {total} registros")
            st.download_button(
                "Descargar vista CSV",
                data=df.to_csv(index=False).encode("utf-8"),
                file_name=f"{tabla}.csv",
                mime="text/csv",
            )
    except RuntimeError as error:
        st.warning(str(error))
        st.info("Configura SUPABASE_DB_URL en el archivo .env local.")
    except Exception as error:
        st.error(f"No se pudo consultar Bronze: {type(error).__name__}")

with tabs[1]:
    section_title("Capa Silver", "Modelo normalizado en 3FN y reglas de integridad.")
    placeholder(
        "Silver en preparación",
        "Catálogos, dimensión de lote y tabla de hechos ya definidos en el SQL. Su exploración se habilitará en la siguiente entrega.",
    )

with tabs[2]:
    section_title("Capa Gold", "Vistas analíticas y feature store para modelos.")
    placeholder(
        "Gold en preparación",
        "Las vistas ampliada y de 26 variables están definidas en el SQL. Streamlit las consumirá desde SUPABASE_DB_URL.",
    )

with tabs[3]:
    section_title("Predicciones", "Consumo de features y riesgo predictivo.")
    placeholder(
        "Predicciones en preparación",
        "Esta pestaña quedó reservada para el modelo predictivo de SIPREM.",
    )
