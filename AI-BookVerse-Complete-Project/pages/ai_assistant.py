import streamlit as st
from services.gemini_service import ask_gemini
from database.queries import rows

def render(sb, user):
    st.title("🧠 AI Learning Assistant")
    uid = str(user.id)
    if "active_conversation" not in st.session_state:
        st.session_state.active_conversation = None
    if st.button("＋ New conversation"):
        result = sb.table("ai_conversations").insert({"user_id": uid, "title": "New conversation"}).execute()
        data = getattr(result, "data", None) or []
        st.session_state.active_conversation = data[0]["id"] if data else None
        st.rerun()
    if not st.session_state.active_conversation:
        convs = rows(sb.table("ai_conversations").select("*").eq("user_id", uid).order("created_at", desc=True).limit(20).execute())
        if convs:
            choice = st.selectbox("Previous conversations", convs, format_func=lambda x: x.get("title","Conversation"))
            st.session_state.active_conversation = choice["id"]
    conversation_id = st.session_state.active_conversation
    if conversation_id:
        messages = rows(sb.table("ai_messages").select("*").eq("conversation_id", conversation_id).order("created_at").execute())
        for msg in messages:
            with st.chat_message(msg["role"] if msg["role"] in ("user","assistant") else "assistant"):
                st.markdown(msg["content"])
    prompt = st.chat_input("Ask a question, explain a concept, or paste a coding problem...")
    if prompt:
        if not conversation_id:
            result = sb.table("ai_conversations").insert({"user_id": uid, "title": prompt[:60]}).execute()
            data = getattr(result, "data", None) or []
            conversation_id = data[0]["id"]
            st.session_state.active_conversation = conversation_id
        sb.table("ai_messages").insert({"conversation_id": conversation_id, "role": "user", "content": prompt}).execute()
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    answer = ask_gemini(prompt)
                    st.markdown(answer)
                    sb.table("ai_messages").insert({"conversation_id": conversation_id, "role": "assistant", "content": answer}).execute()
                except Exception as exc:
                    st.error(str(exc))
        st.rerun()
