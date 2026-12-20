import streamlit as st
from supabase import create_client, Client
from config.settings import secret

def get_supabase() -> Client | None:
    """Create one Supabase client per Streamlit browser session.

    Do not globally cache an authenticated Supabase client: its auth state
    is mutable and must not be shared between different users.
    """
    url = secret("SUPABASE_URL")
    key = secret("SUPABASE_ANON_KEY")
    if not url or not key:
        return None

    if "supabase_client" not in st.session_state:
        st.session_state["supabase_client"] = create_client(url, key)

    return st.session_state["supabase_client"]
