def recommend_by_genre(book_rows: list[dict], genre: str, limit: int = 8):
    if not genre:
        return book_rows[:limit]
    return [
        b for b in book_rows
        if genre.lower() in str(b.get("genre", "")).lower()
    ][:limit]
