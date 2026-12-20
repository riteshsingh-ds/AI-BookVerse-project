import streamlit as st

def inject_css():
    st.markdown("""
    <style>
    .block-container {max-width: 1450px; padding-top: 1.3rem;}
    [data-testid="stSidebar"] {background:#101a2d;}
    .hero {padding:25px 28px;border:1px solid #34445f;border-radius:20px;
      background:linear-gradient(115deg,#172b49,#10192b);margin-bottom:20px;}
    .muted {color:#a8b5c9;}
    div.stButton > button {border-radius:10px;font-weight:600;}
    </style>
    """, unsafe_allow_html=True)

def render_header(profile):
    name = profile.get("full_name") or profile.get("username") or "Reader"
    st.markdown(
        f'<div class="hero"><h1>📚 AI BookVerse</h1>'
        f'<p class="muted">Discover · Read · Learn · Connect</p>'
        f'<h3>Welcome back, {name} 👋</h3></div>',
        unsafe_allow_html=True
    )

def render_sidebar(profile):
    with st.sidebar:
        st.markdown("## 📚 BookVerse")
        st.caption(profile.get("username") or "Your personal library")
        return st.radio(
            "Navigate",
            ["Dashboard", "Discover", "My Library", "AI Assistant",
             "Community", "My Profile", "Admin"],
            label_visibility="collapsed"
        )
