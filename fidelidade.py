from google.oauth2.service_account import Credentials
from google.auth.transport.requests import AuthorizedSession
import requests

def read_sheet(key):
    creds = Credentials.from_service_account_info(key, scopes=['https://www.googleapis.com/auth/spreadsheets.readonly'])
    with AuthorizedSession(creds) as session:
        response = session.get('https://sheets.googleapis.com/v4/spreadsheets/1g1g0mEUK0Jyrc1ojmgzeQj7oMLC9iiTYltgDTRALAyA/values/Sheet1!A:L', timeout=30)
        response.raise_for_status()
        header, *rows = response.json()['values']
        return [dict(zip(header, row)) for row in rows if any(row)]

import base64
import hashlib
import json
import secrets
import time
from google.auth.crypt import RSASigner

def transfer(key, action):
    destination = 'https://www.kaokente.com/api/cutover'
    data = {'action': action, 'time': int(time.time()), 'rows': []}
    if action != 'status':
        for index, row in enumerate(read_sheet(key), 2):
            salt = secrets.token_hex(16)
            password = row['Password']
            if not password or not row['Pontos'].strip().isdigit():
                raise ValueError('Verificar linha ' + str(index))
            digest = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
            data['rows'].append(dict(
                row=index, name=(row['Nome'].strip() + ' ' + row.get('Apelido','').strip()).strip(),
                email=row['Email'].strip().lower(), phone=row['Telemovel'].strip().lstrip("'").strip(),
                points=int(row['Pontos']), birth=row['Nascimento'], school=row['Tipo'].strip() == 'Estudante',
                history=row.get('Historico',''), locality=row.get('Localidade',''),
                extra={field: row.get(field,'') for field in ('Nome','Apelido','Tipo','Idade','ComidaFavorita')},
                salt=salt, digest=digest.hex()))
    body = json.dumps(data, ensure_ascii=False).encode()
    signature = RSASigner.from_service_account_info(key).sign(body)
    result = requests.post(destination, data=body, timeout=60, allow_redirects=False,
                           headers={'Content-Type':'application/json','X-KK-Signature':base64.b64encode(signature).decode()})
    return result.json()


from pathlib import Path

import streamlit as st

logo = Path(__file__).with_name("logo.png")
st.set_page_config(page_title="Kão Kente", page_icon=str(logo), layout="centered")
@st.cache_resource(show_spinner=False)
def finish_transition():
    key = dict(st.secrets["connections"]["gsheets"])
    status = transfer(key, 'status')
    if status.get('complete') is False:
        status = transfer(key, 'commit')
    if status.get('complete') is not True:
        raise RuntimeError('A transferência não foi confirmada.')
    return True

try:
    with st.spinner('A preparar o acesso ao novo site…'):
        finish_transition()
except Exception:
    st.error('Estamos a atualizar as contas. Por favor, tenta novamente dentro de momentos.')
    if st.button('Tentar novamente'):
        st.rerun()
    st.stop()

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
