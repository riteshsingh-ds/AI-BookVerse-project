import streamlit as st
from services.book_service import search_books, persist_book
from database.queries import add_to_shelf

def render(sb, user):
    st.title("🌍 Discover books")
    query = st.text_input("Search by title, author, topic or ISBN", placeholder="e.g. data science, Harry Potter...")
    if st.button("Search books", type="primary") and query.strip():
        with st.spinner("Searching global book catalogs..."):
            st.session_state.book_results = search_books(query)
    results = st.session_state.get("book_results", [])
    if not results:
        st.caption("Search to discover books from Open Library and Google Books.")
    for i, book in enumerate(results):
        with st.container(border=True):
            cols = st.columns([1,4,1])
            with cols[0]:
                if book.get("cover_url"):
                    st.image(book["cover_url"], use_container_width=True)
                else:
                    st.write("📕")
            with cols[1]:
                st.markdown(f"**{book['title']}**")
                st.caption(f"{book['author']} · {book.get('year') or 'Year unknown'}")
                st.caption(f"Availability: {book.get('availability','metadata_only').replace('_',' ').title()}")
                if book.get("read_url"):
                    st.link_button("Open book source", book["read_url"])
            with cols[2]:
                if st.button("＋ Add", key=f"add_{i}"):
                    try:
                        stored = persist_book(sb, book)
                        if stored:
                            add_to_shelf(sb, str(user.id), stored["id"])
                            st.success("Added to your library.")
                        else:
                            st.warning("Could not save book metadata.")
                    except Exception as exc:
                        st.error(f"Save failed: {exc}")
