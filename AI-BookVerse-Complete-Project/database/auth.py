import streamlit as st

def sign_out():
    sb = st.session_state.get("supabase_client")
    try:
        if sb:
            sb.auth.sign_out()
    except Exception:
        pass
    for key in ("user", "session", "supabase", "supabase_client", "active_conversation"):
        st.session_state.pop(key, None)

def sync_auth(supabase):
    """Restore the authenticated user from this browser session."""
    if not supabase:
        return None

    existing = st.session_state.get("user")
    if existing:
        return existing

    try:
        session = supabase.auth.get_session()
        if session:
            st.session_state["session"] = session
            st.session_state["user"] = session.user
            return session.user
    except Exception:
        pass

    return None
