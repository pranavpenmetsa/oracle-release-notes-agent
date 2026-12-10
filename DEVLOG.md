# Devlog

## S1, Dec 8
- Set up venv, folder structure, Supabase with pgvector 0.8.2
- /health route confirms DB connection
- Learned: uvicorn hosts the FastAPI app; app.api:app points to the app variable
- Stuck on: .env saved as "env"; direct connection is IPv6-only (use Session pooler);
  "@" in the DB password broke URI parsing (use alphanumeric or %40)

## S2, Dec 9
- Surveyed Procurement 24A What's New structure; wrote docs/source-notes.md
- Learned: f##### = feature pages, t##### = topic pages; Feature Summary gives
  delivery/action/impact for free (join on f-ID); sections vary per feature;
  codes follow "Name (CODE)"; new step types (scheduled process, prerequisite)
- Next: DevTools on section vs subheading tags; compare 26A format