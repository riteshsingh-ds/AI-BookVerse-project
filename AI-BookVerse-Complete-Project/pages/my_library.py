import streamlit as st
from database.queries import rows

def render(sb, user):
    st.title("📖 My Library")
    try:
        items = rows(
            sb.table("user_books").select("id,status,added_at,books(*)")
            .eq("user_id", str(user.id)).order("added_at", desc=True).execute()
        )
        if not items:
            st.info("Your library is empty. Discover a book and add it to your shelf.")
            return
        for item in items:
            book = item.get("books") or {}
            with st.container(border=True):
                st.markdown(f"**{book.get('title','Book')}**")
                st.caption(f"Status: {item.get('status','').replace('_',' ').title()}")
                options = ["want_to_read", "currently_reading", "completed", "paused", "dropped"]
                selected = st.selectbox(
                    "Reading status", options,
                    index=options.index(item["status"]) if item.get("status") in options else 0,
                    key=f"status_{item['id']}"
                )
                if st.button("Update status", key=f"update_{item['id']}"):
                    sb.table("user_books").update({"status": selected}).eq("id", item["id"]).eq("user_id", str(user.id)).execute()
                    st.success("Status updated.")
                    st.rerun()
    except Exception as exc:
        st.error(f"Could not load library: {exc}")
