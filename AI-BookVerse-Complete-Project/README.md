# AI BookVerse

AI-powered digital library built with Python 3.11, Streamlit, Supabase and Google Gemini.

## Features
- Supabase email/password authentication and Google OAuth button flow
- Persistent profiles, library shelves, reading progress, likes, follows, reviews and AI chat history
- Global book discovery using Open Library and Google Books APIs
- Gemini study assistant
- Personalized dashboard and community pages
- Admin page scaffold with role checks

## 1. Run locally
```bash
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## 2. Supabase setup
1. Create a Supabase project.
2. Open SQL Editor and run `database/schema.sql`.
3. In Authentication > URL Configuration, add your local URL and deployed Streamlit URL.
4. In Authentication > Providers, enable Google and configure your Google OAuth credentials.
5. In Project Settings > API, copy the Project URL and anon/public key.

## 3. Streamlit secrets
Create `.streamlit/secrets.toml` locally (do not commit it):
```toml
SUPABASE_URL = "https://YOUR_PROJECT.supabase.co"
SUPABASE_ANON_KEY = "YOUR_SUPABASE_ANON_KEY"
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
GEMINI_MODEL = "gemini-2.5-flash"
```
For Streamlit Community Cloud, paste the same values in App > Settings > Secrets.

## 4. Google OAuth
In Supabase Authentication > Providers > Google, add the Google Client ID and Secret.
Add the Supabase callback URL shown in the provider settings to Google Cloud Console.
Add your Streamlit app URL to Supabase's allowed redirect URLs.
The app uses Supabase's OAuth redirect flow; complete the provider setup before testing.

## Notes
- This is a runnable full-stack starter with real persistence, not a mock-data demo.
- Full-text copyrighted books are not hosted. Book availability is labeled as metadata, preview or external reading link.
- AI responses require your own Gemini API key.
- Never publish `.streamlit/secrets.toml`, service-role keys or OAuth secrets.
- Set a trusted admin user's `profiles.role` to `admin` manually from Supabase SQL Editor.
