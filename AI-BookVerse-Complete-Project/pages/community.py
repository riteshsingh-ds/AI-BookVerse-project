import streamlit as st
from database.queries import rows

def render(sb, user):
    st.title("🤝 Community")
    st.write("Discover readers, follow profiles and share your reading interests.")
    query = st.text_input("Find readers by username")
    if query.strip():
        profiles = rows(sb.table("profiles").select("id,username,full_name,avatar_url,bio").ilike("username", f"%{query}%").neq("id", str(user.id)).limit(20).execute())
        for p in profiles:
            with st.container(border=True):
                st.markdown(f"**{p.get('full_name') or p.get('username') or 'Reader'}**")
                st.caption("@" + str(p.get("username") or "reader"))
                if st.button("Follow", key=f"follow_{p['id']}"):
                    try:
                        sb.table("follows").upsert({"follower_id": str(user.id), "following_id": p["id"]}).execute()
                        st.success("Following.")
                    except Exception as exc:
                        st.error(f"Could not follow: {exc}")
    st.caption("Public reader discovery is available when profiles have usernames.")
