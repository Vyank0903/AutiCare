import streamlit as st
from app.translations import TRANSLATIONS

def t(key, **kwargs):
    lang = st.session_state.get("lang", "en")
    text = TRANSLATIONS.get(lang, {}).get(key, key)
    return text.format(**kwargs) if kwargs else text
