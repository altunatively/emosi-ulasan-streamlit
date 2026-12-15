import streamlit as st
from . import db


@st.cache_resource(show_spinner=False)
def predictor():
    from .model import Predictor
    return Predictor()


def load_predictor():
    with st.spinner("Memuat model IndoBERT-LoRA (pertama kali butuh beberapa detik)…"):
        return predictor()


@st.cache_resource
def boot():
    db.init()
    return True
