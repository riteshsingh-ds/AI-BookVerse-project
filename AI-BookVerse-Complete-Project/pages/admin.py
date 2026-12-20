import streamlit as st

def render(sb, user, profile):
    st.title("🛡️ Admin panel")
    if profile.get("role") != "admin":
        st.warning("Admin access only. Your account does not currently have the admin role.")
        return
    try:
        users = sb.table("profiles").select("id", count="exact").execute()
        books = sb.table("books").select("id", count="exact").execute()
        c1,c2 = st.columns(2)
        c1.metric("Registered profiles", getattr(users, "count", 0) or 0)
        c2.metric("Catalog books", getattr(books, "count", 0) or 0)
        st.subheader("Pending reports")
        reports = sb.table("reports").select("*").eq("status", "pending").execute()
        for report in (getattr(reports, "data", None) or []):
            st.write(report)
    except Exception as exc:
        st.error(f"Admin data error: {exc}")
