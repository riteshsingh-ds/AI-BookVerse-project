import requests

OPEN_LIBRARY = "https://openlibrary.org/search.json"
GOOGLE_BOOKS = "https://www.googleapis.com/books/v1/volumes"

def search_books(query: str, limit: int = 20) -> list[dict]:
    if not query.strip():
        return []
    found = []
    try:
        response = requests.get(
            OPEN_LIBRARY,
            params={"q": query, "limit": limit},
            timeout=15
        )
        response.raise_for_status()
        for item in response.json().get("docs", []):
            key = item.get("key", "")
            cover = item.get("cover_i")
            found.append({
                "title": item.get("title") or "Untitled",
                "author": ", ".join(item.get("author_name", [])[:3]) or "Unknown author",
                "year": item.get("first_publish_year"),
                "cover_url": f"https://covers.openlibrary.org/b/id/{cover}-M.jpg" if cover else None,
                "external_id": key,
                "source_provider": "openlibrary",
                "read_url": f"https://openlibrary.org{key}" if key else None,
                "availability": "external_link",
                "description": ""
            })
    except requests.RequestException:
        pass

    if not found:
        try:
            response = requests.get(
                GOOGLE_BOOKS,
                params={"q": query, "maxResults": min(limit, 40)},
                timeout=15
            )
            response.raise_for_status()
            for item in response.json().get("items", []):
                info = item.get("volumeInfo", {})
                found.append({
                    "title": info.get("title", "Untitled"),
                    "author": ", ".join(info.get("authors", [])[:3]) or "Unknown author",
                    "year": info.get("publishedDate", "")[:4],
                    "cover_url": info.get("imageLinks", {}).get("thumbnail"),
                    "external_id": item.get("id"),
                    "source_provider": "googlebooks",
                    "read_url": info.get("infoLink"),
                    "availability": "preview" if info.get("previewLink") else "external_link",
                    "description": info.get("description", "")
                })
        except requests.RequestException:
            pass
    return found

def persist_book(sb, book: dict):
    """Insert/update external metadata and return the database book row."""
    payload = {
        "title": book["title"],
        "description": book.get("description"),
        "first_publish_year": int(book["year"]) if str(book.get("year", "")).isdigit() else None,
        "cover_url": book.get("cover_url"),
        "read_url": book.get("read_url"),
        "source_provider": book.get("source_provider", "manual"),
        "external_id": book.get("external_id"),
        "availability": book.get("availability", "metadata_only")
    }
    result = sb.table("books").upsert(
        payload, on_conflict="source_provider,external_id"
    ).execute()
    data = getattr(result, "data", None) or []
    return data[0] if data else None
