from typing import Any

def rows(response) -> list[dict]:
    return getattr(response, "data", None) or []

def one(response):
    data = rows(response)
    return data[0] if data else None

def get_profile(sb, user_id: str):
    return one(sb.table("profiles").select("*").eq("id", user_id).limit(1).execute())

def upsert_profile(sb, payload: dict):
    return sb.table("profiles").upsert(payload).execute()

def search_catalog(sb, query: str, limit: int = 30):
    q = sb.table("books").select("*").ilike("title", f"%{query}%").limit(limit)
    return rows(q.execute())

def add_to_shelf(sb, user_id: str, book_id: str, status="want_to_read"):
    return sb.table("user_books").upsert(
        {"user_id": user_id, "book_id": book_id, "status": status},
        on_conflict="user_id,book_id"
    ).execute()
