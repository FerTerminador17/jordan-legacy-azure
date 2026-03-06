import streamlit as st
import base64
import os
import pymssql 
import uuid
from azure.storage.blob import BlobServiceClient

# ==========================================================
# 🚩 CONFIGURAÇÃO DE UI (DESIGN TELA CHEIA)
# ==========================================================
st.set_page_config(page_title="Jordan Legacy", page_icon="🏀", layout="wide")

def get_base64(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

# Caminho da imagem (ajustado para sua pasta img)
path_img = os.path.join(os.getcwd(), "img", "air-jordan-1-high-lost-and-found-dz5485-612-5-7iaf3vketm.webp")

try:
    bin_str = get_base64(path_img)
    css_customizado = f"""
    <style>
        .stApp {{
            background-image: linear-gradient(rgba(14, 17, 23, 0.8), rgba(14, 17, 23, 0.8)), 
                              url("data:image/webp;base64,{bin_str}");
            background-size: cover; /* ✅ Ajustado para tela cheia */
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        /* Remove fundos brancos de containers para manter a transparência */
        .stElementContainer, .stVerticalBlock {{
            background-color: transparent !important;
        }}
    </style>
    """
    st.markdown(css_customizado, unsafe_allow_html=True)
except Exception as e:
    st.sidebar.error(f"Erro imagem fundo: {e}")

# ==========================================================
# 🚩 CONFIGURAÇÕES TÉCNICAS (CONFERIR NO PORTAL AZURE)
# ==========================================================
AZURE_STORAGE_ACCOUNT = "dbsrvdeveastuslab00123" 
AZURE_STORAGE_CONNECTION_STRING = os.getenv("AZURE_STORAGE_KEY")
AZURE_CONTAINER = "fotos"

SQL_SERVER = "dbsrvdeveastuslab0012.database.windows.net"
SQL_DB = "dbsrvJordanrosadoaysaadmin2903" 
SQL_USER = "fernandorosadoaysaadmin2903@dbsrvdeveastuslab0012"
SQL_PASS = "Password@2026$$2903@#"

# ==========================================================
# 🛠️ FUNÇÕES DE INFRAESTRUTURA
# ==========================================================

def upload_blob(arquivo):
    try:
        blob_service_client = BlobServiceClient.from_connection_string(AZURE_CONN_STR)
        extensao = arquivo.name.split('.')[-1]
        nome_unico = f"{uuid.uuid4()}.{extensao}"
        blob_client = blob_service_client.get_blob_client(container=AZURE_CONTAINER, blob=nome_unico)
        
        blob_client.upload_blob(arquivo, overwrite=True)
        # URL Pública Direta
        return f"https://{AZURE_STORAGE_ACCOUNT}.blob.core.windows.net/{AZURE_CONTAINER}/{nome_unico}"
    except Exception as e:
        st.error(f"Falha no Blob: {e}")
        return None

def db_query(query, params=None, is_select=False):
    try:
        conn = pymssql.connect(server=SQL_SERVER, user=SQL_USER, password=SQL_PASS, database=SQL_DB)
        cursor = conn.cursor()
        cursor.execute(query, params)
        res = cursor.fetchall() if is_select else None
        conn.commit()
        conn.close()
        return res
    except Exception as e:
        st.error(f"Erro SQL: {e}")
        return []

# ==========================================================
# 🖥️ INTERFACE
# ==========================================================
st.set_page_config(page_title="Jordan Legacy", layout="wide")
st.title("🏀 Michael Jordan: The Azure Legacy")

# Admin Login na Sidebar
st.sidebar.title("🔐 Admin")
senha = st.sidebar.text_input("Senha", type="password")
eh_admin = (senha == "nando123")

# --- FORMULÁRIO ---
with st.expander("➕ Novo Registro", expanded=True):
    col_a, col_b = st.columns(2)
    with col_a:
        t = st.text_input("Título")
        a = st.number_input("Ano", 1980, 2026, 1991)
    with col_b:
        f = st.file_uploader("Foto", type=["jpg", "png", "jpeg", "webp"])
    
    d = st.text_area("Descrição")

    if st.button("🚀 Gravar na Nuvem"):
        if t and f:
            url = upload_blob(f)
            if url:
                db_query("INSERT INTO momentos_jordan (titulo, ano, descricao, imagem_url) VALUES (%s, %s, %s, %s)", (t, a, d, url))
                st.success("Gravado com sucesso!")
                st.rerun()

# --- GALERIA ---
st.markdown("---")
if st.button("🔄 Atualizar Galeria", key="refresh"):
    st.session_state.dados = db_query("SELECT titulo, ano, descricao, imagem_url FROM momentos_jordan ORDER BY ano DESC", is_select=True)

if 'dados' in st.session_state and st.session_state.dados:
    for m in st.session_state.dados:
        with st.container(border=True):
            c1, c2 = st.columns([1, 2])
            with c1:
                url_img = m[3]
                if url_img and "http" in str(url_img):
                    st.image(url_img, use_container_width=True)
                else:
                    st.warning("Imagem pendente ou inválida.")
            with c2:
                st.subheader(f"{m[0]} ({m[1]})")
                st.write(m[2])
                if eh_admin:
                    if st.button(f"🗑️ Deletar {m[0]}", key=f"del_{m[0]}"):
                        db_query("DELETE FROM momentos_jordan WHERE titulo = %s", (m[0],))
                        st.rerun()