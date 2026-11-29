import os

import streamlit as st

from src.config.settings import ENCODERS_PATH, MODEL_PATH, THRESHOLD_PATH
from src.data.prediccion import realizar_prediccion
from ui import apply_style, page_header, sidebar_nav

st.set_page_config(page_title="SIPREM-BOVINO | Predicción", page_icon="S", layout="wide")
apply_style()
sidebar_nav()
page_header(
    "Predicción",
    "Ejecuta el modelo de riesgo alto a cuatro semanas y guarda los resultados en la tabla operativa.",
)

archivos = {
    "Modelo": MODEL_PATH,
    "Encoders": ENCODERS_PATH,
    "Umbral": THRESHOLD_PATH,
}
faltantes = [f"{nombre}: {ruta}" for nombre, ruta in archivos.items() if not os.path.exists(ruta)]

if faltantes:
    st.warning("Faltan archivos locales del modelo. Colócalos en la carpeta models antes de ejecutar.")
    st.code("\n".join(faltantes))
    st.stop()

st.info("La ejecución requiere las variables de entorno de Supabase configuradas en .env.")

if st.button("Ejecutar predicción", type="primary"):
    try:
        with st.spinner("Generando predicciones..."):
            resultado = realizar_prediccion()
        st.success("Predicción finalizada y guardada correctamente.")
        st.dataframe(resultado, hide_index=True, use_container_width=True)
        csv = resultado.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "Descargar predicciones",
            data=csv,
            file_name="predicciones_siprem_bovino.csv",
            mime="text/csv",
        )
    except Exception as exc:
        st.error("No se pudo completar la predicción.")
        st.exception(exc)
