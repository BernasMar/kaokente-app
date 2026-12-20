import base64
from pathlib import Path

import streamlit as st

logo = Path(__file__).with_name("logo.png")
st.set_page_config(page_title="Kão Kente", page_icon=str(logo), layout="centered")
image = base64.b64encode(logo.read_bytes()).decode("ascii")

st.markdown(
    f"""
    <style>
      .stApp, header[data-testid="stHeader"] {{ background: #fff9ef; }}
      .mudanca {{ text-align: center; color: #49321e; padding: 3vh 0; }}
      .mudanca img {{ width: min(42vw, 170px); height: auto; }}
      .mudanca h1 {{ color: inherit; font-size: clamp(1.7rem, 5vw, 2.4rem); }}
      .mudanca p {{ font-size: 1.1rem; margin-bottom: 1.6rem; }}
      .mudanca a {{
        display: block; max-width: 420px; margin: auto; padding: 1.25rem 1rem;
        background: #f88726; color: #301b09; border-radius: 16px;
        font-size: 1.3rem; font-weight: 800; text-decoration: none;
      }}
      .mudanca a:hover {{ background: #ff9f48; }}
      .mudanca a:focus-visible {{ outline: 4px solid #14713b; outline-offset: 5px; }}
    </style>
    <div class="mudanca">
      <img src="data:image/png;base64,{image}" alt="Kão Kente">
      <h1>Mudámos de site!</h1>
      <p>Consulta os teus pontos, faz pedidos e reserva mesa no novo site.</p>
      <a href="https://www.kaokente.com/" target="_blank" rel="noopener noreferrer">Ir para o novo site ↗</a>
      <p style="margin-top: 1rem">www.kaokente.com</p>
    </div>
    """,
    unsafe_allow_html=True,
)
