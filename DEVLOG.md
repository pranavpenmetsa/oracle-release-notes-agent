# Devlog

## S1, Dec 8
- Set up venv, folder structure, Supabase with pgvector 0.8.2
- /health route confirms DB connection
- Learned: uvicorn hosts the FastAPI app; app.api:app points to the app variable
- Stuck on: .env saved as "env"; direct connection is IPv6-only (use Session pooler);
  "@" in the DB password broke URI parsing (use alphanumeric or %40)