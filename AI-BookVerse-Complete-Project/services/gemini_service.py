from google import genai
from config.settings import secret

def ask_gemini(prompt: str, history: list[dict] | None = None) -> str:
    api_key = secret("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Add GEMINI_API_KEY in Streamlit secrets.")
    model = secret("GEMINI_MODEL", "gemini-2.5-flash")
    client = genai.Client(api_key=api_key)
    context = ""
    for message in (history or [])[-10:]:
        role = "User" if message.get("role") == "user" else "Assistant"
        context += f"{role}: {message.get('content','')}\n"
    response = client.models.generate_content(
        model=model,
        contents=f"You are the AI BookVerse study assistant. Be accurate, explain step by step, and say when uncertain.\n{context}\nUser: {prompt}"
    )
    return response.text or "I couldn't generate a response. Please try again."
