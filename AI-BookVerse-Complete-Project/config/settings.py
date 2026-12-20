import streamlit as st

def configure_page():
    st.set_page_config(
        page_title="AI BookVerse",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="expanded"
    )

def secret(name: str, default=None):
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default
