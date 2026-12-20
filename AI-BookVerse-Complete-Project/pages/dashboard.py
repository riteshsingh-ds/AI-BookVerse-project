import streamlit as st
import pandas as pd
import plotly.express as px
from database.queries import get_profile, upsert_profile, rows

def ensure_profile(sb, user):
    uid = str(user.id)
    profile = get_profile(sb, uid) if sb else None
    if not profile and sb:
        metadata = getattr(user, "user_metadata", {}) or {}
        profile = {
            "id": uid,
            "full_name": metadata.get("full_name") or metadata.get("name") or "",
            "username": (getattr(user, "email", "") or "reader").split("@")[0]
        }
        try:
            upsert_profile(sb, profile)
        except Exception:
            pass
    return profile or {"id": uid, "full_name": "Reader"}

def render(sb, user, profile):
    st.subheader("Your reading overview")
    if sb is None:
        st.error("Database connection unavailable.")
        return
    uid = str(user.id)
    try:
        shelf = rows(sb.table("user_books").select("*").eq("user_id", uid).execute())
        progress = rows(sb.table("reading_progress").select("*").eq("user_id", uid).execute())
        likes = rows(sb.table("likes").select("*").eq("user_id", uid).execute())
        conversations = rows(sb.table("ai_conversations").select("*").eq("user_id", uid).execute())
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Books in library", len(shelf))
        c2.metric("Reading progress records", len(progress))
        c3.metric("Books liked", len(likes))
        c4.metric("AI conversations", len(conversations))
        if shelf:
            st.markdown("### Your reading shelves")
            df = pd.DataFrame(shelf)
            if "status" in df:
                counts = df["status"].value_counts().rename_axis("Status").reset_index(name="Books")
                st.plotly_chart(px.bar(counts, x="Status", y="Books"), use_container_width=True)
        st.info("Start exploring books or ask the AI assistant a question.")
    except Exception as exc:
        st.error(f"Could not load dashboard data: {exc}")
