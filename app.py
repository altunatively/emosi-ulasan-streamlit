import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import streamlit as st

st.set_page_config(page_title="EmosiUlasan", page_icon="💬", layout="wide")
pg = st.navigation([
    st.Page("views/analisis.py", title="Analisis ulasan", icon=":material/chat:", default=True),
    st.Page("views/unggah.py", title="Unggah CSV", icon=":material/upload_file:"),
    st.Page("views/dasbor.py", title="Dasbor produk", icon=":material/dashboard:"),
    st.Page("views/evaluasi.py", title="Evaluasi model", icon=":material/science:"),
])
with st.sidebar:
    st.markdown('<div style="font-weight:700;font-size:1.25rem;color:#351174;margin:4px 0 0">EmosiUlasan</div>'
                '<div style="color:#5B5470;font-size:.85rem">Emosi ulasan produk Indonesia · PRDECT-ID</div>', unsafe_allow_html=True)
pg.run()
