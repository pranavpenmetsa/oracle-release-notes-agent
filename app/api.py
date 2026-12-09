import os

import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()
app = FastAPI(title="Oracle Release Notes Agent")


@app.get("/health")
def health():
    try:
        with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=5) as conn:
            row = conn.execute(
                "select extversion from pg_extension where extname = 'vector'"
            ).fetchone()
        return {"status": "ok", "db": "connected", "pgvector": row[0] if row else "missing"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}