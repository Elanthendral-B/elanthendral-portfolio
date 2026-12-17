import sqlite3
from datetime import datetime
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr, Field

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
DB_PATH = Path(__file__).resolve().parent / "portfolio.db"

app = FastAPI(title="Elanthendral B — Portfolio API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS contact_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                subject TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS subscribers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


init_db()


class ContactRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    subject: str = Field(..., min_length=2, max_length=150)
    message: str = Field(..., min_length=5, max_length=2000)


class SubscribeRequest(BaseModel):
    email: EmailStr


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/contact")
def submit_contact(payload: ContactRequest):
    timestamp = datetime.utcnow().isoformat()
    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                """
                INSERT INTO contact_messages (name, email, subject, message, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    payload.name.strip(),
                    payload.email,
                    payload.subject.strip(),
                    payload.message.strip(),
                    timestamp,
                ),
            )
            conn.commit()
    except sqlite3.Error as exc:
        raise HTTPException(status_code=500, detail="Failed to save message.") from exc

    return {
        "status": "success",
        "message": "Thank you for reaching out. Your message has been received.",
    }


@app.post("/api/subscribe")
def subscribe_newsletter(payload: SubscribeRequest):
    timestamp = datetime.utcnow().isoformat()
    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                "INSERT OR IGNORE INTO subscribers (email, created_at) VALUES (?, ?)",
                (payload.email, timestamp),
            )
            conn.commit()
    except sqlite3.Error as exc:
        raise HTTPException(status_code=500, detail="Failed to subscribe.") from exc

    return {"status": "success", "message": "Subscribed successfully."}


@app.get("/api/messages")
def get_messages():
    """Local admin endpoint to inspect contact form submissions."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT id, name, email, subject, message, created_at FROM contact_messages ORDER BY id DESC"
        ).fetchall()
    return [dict(row) for row in rows]


# Mount frontend assets and serve index.html at root
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/")
def serve_home():
    return FileResponse(FRONTEND_DIR / "index.html")