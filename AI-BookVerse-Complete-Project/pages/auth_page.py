import streamlit as st

def render(sb):
    st.title("📚 Welcome to AI BookVerse")
    st.write("Sign in to save your library, reading progress and AI conversations.")
    if sb is None:
        st.error("Supabase is not configured. Add SUPABASE_URL and SUPABASE_ANON_KEY to Streamlit secrets.")
        st.code('SUPABASE_URL = "https://YOUR_PROJECT.supabase.co"\nSUPABASE_ANON_KEY = "YOUR_ANON_KEY"')
        return

    tab_login, tab_signup = st.tabs(["Login", "Create account"])
    with tab_login:
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")
        if st.button("Login", type="primary"):
            try:
                result = sb.auth.sign_in_with_password({"email": email, "password": password})
                st.session_state.user = result.user
                st.session_state.session = result.session
                st.rerun()
            except Exception as exc:
                st.error(f"Login failed: {exc}")
    with tab_signup:
        name = st.text_input("Full name", key="signup_name")
        email2 = st.text_input("Email", key="signup_email")
        password2 = st.text_input("Password (minimum 8 characters)", type="password", key="signup_password")
        if st.button("Create account", type="primary"):
            if len(password2) < 8:
                st.warning("Use at least 8 characters.")
            else:
                try:
                    result = sb.auth.sign_up({
                        "email": email2,
                        "password": password2,
                        "options": {"data": {"full_name": name}}
                    })
                    if result.session:
                        st.session_state.user = result.user
                        st.session_state.session = result.session
                        st.rerun()
                    st.success("Account created. Check your email if confirmation is enabled.")
                except Exception as exc:
                    st.error(f"Signup failed: {exc}")

    st.divider()
    st.subheader("Continue with Google")
    if st.button("Sign in with Google", use_container_width=True):
        try:
            result = sb.auth.sign_in_with_oauth({
                "provider": "google",
                "options": {"redirect_to": st.context.url}
            })
            if result.url:
                st.link_button("Continue to Google", result.url, use_container_width=True)
        except Exception as exc:
            st.error(f"Google login setup error: {exc}")
    st.caption("Google OAuth must first be enabled in your Supabase and Google Cloud settings.")
