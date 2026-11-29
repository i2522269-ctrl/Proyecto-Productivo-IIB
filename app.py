import streamlit as st
from ui import apply_style, page_header, sidebar_nav

st.set_page_config(page_title="SIPREM-BOVINO", page_icon="S", layout="wide")
apply_style()
sidebar_nav()
page_header(
    "Panel de herramientas",
    "Selecciona una herramienta para consultar datos, ejecutar predicciones o revisar gráficos del riesgo de mortalidad bovina.",
    "SIPREM / BOVINO",
)

st.subheader("Herramientas disponibles")

col1, col2, col3 = st.columns(3)

with col1:
    with st.container(border=True):
        st.markdown("### Datos")
        st.caption("Historial de lotes, variables y descargas en CSV.")
        st.markdown('<a class="tool-link" href="/1_Datos">Abrir datos</a>', unsafe_allow_html=True)

with col2:
    with st.container(border=True):
        st.markdown("### Predicción")
        st.caption("Genera riesgo alto o bajo por lote y fecha.")
        st.markdown('<a class="tool-link" href="/2_Prediccion">Abrir predicción</a>', unsafe_allow_html=True)

with col3:
    with st.container(border=True):
        st.markdown("### Gráficos")
        st.caption("Evolución de variables y resultados por lote.")
        st.markdown('<a class="tool-link" href="/3_Graficos">Abrir gráficos</a>', unsafe_allow_html=True)

st.divider()
st.caption("SIPREM-BOVINO · Sistema Predictivo de Riesgo de Mortalidad Bovina")
