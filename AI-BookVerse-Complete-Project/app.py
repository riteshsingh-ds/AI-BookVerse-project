import streamlit as st
from config.settings import configure_page
from database.supabase_client import get_supabase
from database.auth import sync_auth, sign_out
from components.ui import inject_css, render_header, render_sidebar
from pages import auth_page, dashboard, discover, my_library, ai_assistant, community, profile, admin

configure_page()
inject_css()

supabase = get_supabase()
user = sync_auth(supabase)

if not user:
    auth_page.render(supabase)
else:
    profile_data = dashboard.ensure_profile(supabase, user)
    render_header(profile_data)
    page = render_sidebar(profile_data)

    if page == "Dashboard":
        dashboard.render(supabase, user, profile_data)
    elif page == "Discover":
        discover.render(supabase, user)
    elif page == "My Library":
        my_library.render(supabase, user)
    elif page == "AI Assistant":
        ai_assistant.render(supabase, user)
    elif page == "Community":
        community.render(supabase, user)
    elif page == "My Profile":
        profile.render(supabase, user, profile_data)
    elif page == "Admin":
        admin.render(supabase, user, profile_data)
    with st.sidebar:
        st.divider()
        if st.button("Log out", use_container_width=True):
            sign_out()
            st.rerun()
