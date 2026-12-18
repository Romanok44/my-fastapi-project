import os
import sqlite3
import secrets
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

DB_PATH = '/app/data/shorturl.db'
os.makedirs('/app/data', exist_ok=True)

app = FastAPI(title="Short URL Service")


class URLCreate(BaseModel):
    url: str


def init_db():
    """Создаёт таблицу urls, если её ещё нет."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS urls (
            short_id TEXT PRIMARY KEY,
            full_url TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()


init_db()


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.post("/shorten")
def shorten_url(data: URLCreate):
    """POST /shorten — принимает полный URL, возвращает короткую ссылку"""
    short_id = secrets.token_urlsafe(8)  # Генерируем уникальный ID
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO urls (short_id, full_url) VALUES (?, ?)",
        (short_id, data.url)
    )
    conn.commit()
    conn.close()
    return {
        "short_id": short_id,
        "short_url": f"/{short_id}",
        "full_url": data.url
    }


@app.get("/{short_id}")
def redirect_to_url(short_id: str):
    """GET /{short_id} — перенаправляет на полный URL"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT full_url FROM urls WHERE short_id = ?", (short_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Short URL not found")

    return RedirectResponse(url=row['full_url'])


@app.get("/stats/{short_id}")
def get_stats(short_id: str):
    """GET /stats/{short_id} — возвращает JSON с информацией о ссылке"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM urls WHERE short_id = ?", (short_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Short URL not found")

    return dict(row)