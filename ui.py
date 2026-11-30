import streamlit as st


def apply_style():
    st.markdown(
        """
        <style>
            :root {
                --bg: #171411;
                --sidebar: #201a16;
                --card: #282019;
                --brown: #a8794e;
                --brown-light: #c49a70;
                --text: #f3ede6;
                --muted: #b7aa9c;
                --border: #403329;
            }
            .stApp, [data-testid="stAppViewContainer"] { background: var(--bg); color: var(--text); }
            .block-container { max-width: 1280px; padding-top: 2.5rem; }
            section[data-testid="stSidebar"] { background: var(--sidebar); border-right: 1px solid var(--border); }
            .hero {
                background: linear-gradient(135deg, #302319 0%, #211a15 70%);
                border: 1px solid var(--border);
                border-left: 4px solid var(--brown);
                border-radius: 14px;
                padding: 34px;
                margin-bottom: 28px;
            }
            .hero-label { color: var(--brown-light); font-size: 12px; font-weight: 800; letter-spacing: 2px; }
            .hero h1 { color: var(--text); font-size: clamp(30px, 4vw, 48px); margin: 8px 0 10px; }
            .hero p { color: var(--muted); font-size: 15px; max-width: 760px; margin: 0; }
            .section-title { color: var(--text); font-size: 21px; font-weight: 750; margin: 6px 0 4px; }
            .section-description { color: var(--muted); font-size: 13px; margin-bottom: 20px; }
            .placeholder {
                background: var(--card);
                border: 1px solid var(--border);
                border-radius: 12px;
                padding: 28px;
                min-height: 150px;
            }
            .placeholder h3 { color: var(--text); margin: 0 0 10px; }
            .placeholder p { color: var(--muted); margin: 0; line-height: 1.7; }
            .stButton > button { background: var(--brown); color: #fff; border: 1px solid var(--brown); }
            header[data-testid="stHeader"], #MainMenu, footer { visibility: hidden; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header():
    st.markdown(
        """
        <div class="hero">
            <div class="hero-label">Arquitectura medallion</div>
            <h1>SIPREM Medallion</h1>
            <p>Consulta de capas, carga cruda y preparación de datos para análisis predictivo.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_title(title, description=None):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if description:
        st.markdown(
            f'<div class="section-description">{description}</div>',
            unsafe_allow_html=True,
        )


def placeholder(title, description):
    st.markdown(
        f"""
        <div class="placeholder">
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
