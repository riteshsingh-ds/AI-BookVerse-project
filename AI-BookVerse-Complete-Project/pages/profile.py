import streamlit as st

def render(sb, user, profile):
    st.title("👤 My Profile")
    with st.form("profile_form"):
        full_name = st.text_input("Full name", value=profile.get("full_name") or "")
        username = st.text_input("Username", value=profile.get("username") or "")
        bio = st.text_area("Bio", value=profile.get("bio") or "")
        is_public = st.checkbox("Public profile", value=profile.get("is_public", True))
        submitted = st.form_submit_button("Save profile", type="primary")
    if submitted:
        if not username.strip():
            st.error("Username cannot be empty.")
        else:
            try:
                sb.table("profiles").update({
                    "full_name": full_name.strip(),
                    "username": username.strip().lstrip("@"),
                    "bio": bio,
                    "is_public": is_public
                }).eq("id", str(user.id)).execute()
                st.success("Profile updated.")
                st.rerun()
            except Exception as exc:
                st.error(f"Update failed. Username may already be taken. Details: {exc}")
