CSS = """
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
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
  background: var(--bg);
  color: var(--text);
}
.block-container {
  max-width: 1400px;
  padding-top: 2rem;
}
header[data-testid="stHeader"],
header[data-testid="stHeader"] [data-testid="stToolbar"] {
  background: transparent;
  background-image: none;
}
section[data-testid="stSidebar"] {
  background: var(--sidebar);
  border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a,
section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a span,
section[data-testid="stSidebar"] a,
section[data-testid="stSidebar"] a span {
  color: #fff !important;
}
h1, h2, h3, h4, h5, h6 {
  color: #fff !important;
}
p, .stMarkdown, .stCaption, [data-testid="stCaptionContainer"] {
  color: var(--muted);
}
[data-testid="stMetric"] {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 14px;
}
[data-testid="stMetricLabel"],
[data-testid="stMetricDelta"] {
  color: var(--muted) !important;
}
[data-testid="stMetricValue"] {
  color: var(--brown-light) !important;
}
[data-testid="stDataFrame"],
[data-testid="stTable"],
[data-testid="stExpander"] {
  border: 1px solid var(--border);
  border-radius: 10px;
}
[data-testid="stExpander"] {
  background: var(--card);
}
.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {
  background: var(--brown);
  color: #fff;
  border: 1px solid var(--brown);
  border-radius: 8px;
  font-weight: 700;
}
.stButton > button:hover,
.stDownloadButton > button:hover,
.stFormSubmitButton > button:hover {
  background: var(--brown-light);
  border-color: var(--brown-light);
  color: var(--bg);
}
.stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div,
.stDateInput input,
[data-baseweb="input"] > div {
  background: var(--card);
  color: #fff;
  border-color: var(--border);
}
[data-baseweb="popover"],
[data-baseweb="menu"],
[role="listbox"],
[role="option"] {
  background: #000;
  color: #fff;
}
hr {
  border-color: var(--border) !important;
}
.hero {
  background: linear-gradient(135deg, #302319 0%, #211a15 70%);
  border: 1px solid var(--border);
  border-left: 4px solid var(--brown);
  border-radius: 14px;
  padding: 32px;
  margin-bottom: 28px;
}
.hero-label {
  color: var(--brown-light);
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 2px;
  margin-bottom: 12px;
}
.hero h1 {
  font-size: 34px;
  margin: 0 0 10px 0;
}
.hero p {
  font-size: 15px;
  line-height: 1.7;
  margin: 0;
}
.brand {
  color: var(--brown-light);
  font-size: 13px;
  font-weight: 800;
  letter-spacing: 3px;
  margin-bottom: 12px;
}
.brand-sub {
  color: var(--muted);
  font-size: 13px;
  line-height: 1.6;
}
.nav-links {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.nav-links a {
  display: block;
  padding: 8px 10px;
  border-radius: 8px;
  color: #fff !important;
  text-decoration: none;
  font-weight: 650;
}
.nav-links a:hover {
  background: var(--card);
  color: var(--brown-light) !important;
}
.tool-link {
  display: inline-block;
  margin-top: 6px;
  padding: 8px 14px;
  background: var(--brown);
  border-radius: 8px;
  color: #fff !important;
  text-decoration: none;
  font-weight: 700;
}
.tool-link:hover {
  background: var(--brown-light);
  color: var(--bg) !important;
}
@media (max-width: 768px) {
  .block-container { padding: 1.2rem 1rem; }
  .hero { padding: 22px 18px; }
  .hero h1 { font-size: 26px; }
}
</style>
"""

import streamlit as st


def apply_style():
    st.markdown(CSS, unsafe_allow_html=True)


def sidebar_nav():
    with st.sidebar:
        st.markdown('<div class="brand">SIPREM / BOVINO</div>', unsafe_allow_html=True)
        st.markdown('<div class="brand-sub">Monitoreo y prevención ganadera</div>', unsafe_allow_html=True)
        st.divider()
        st.markdown(
            """
            <div class="nav-links">
              <a href="/">Inicio</a>
              <a href="/1_Datos">Datos</a>
              <a href="/2_Prediccion">Predicción</a>
              <a href="/3_Graficos">Gráficos</a>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.divider()
        st.markdown('<div class="brand-sub">Uso local · Sin inicio de sesión</div>', unsafe_allow_html=True)


def page_header(title, description, label="Sistema predictivo"):
    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-label">{label}</div>
            <h1>{title}</h1>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
