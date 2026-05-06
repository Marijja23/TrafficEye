from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from datetime import datetime
import sqlite3

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

DB_NAME = "trafficeye.db"


class Report(BaseModel):
    type: str
    lat: float
    lng: float


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            lat REAL NOT NULL,
            lng REAL NOT NULL,
            remove_votes INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


init_db()


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.get("/reports")
def get_reports():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM reports ORDER BY id DESC")
    rows = cursor.fetchall()

    conn.close()

    return [dict(row) for row in rows]


@app.post("/reports")
def add_report(report: Report):
    conn = get_db()
    cursor = conn.cursor()

    created_at = datetime.now().isoformat()

    cursor.execute("""
        INSERT INTO reports (type, lat, lng, remove_votes, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        report.type,
        report.lat,
        report.lng,
        0,
        created_at
    ))

    conn.commit()

    new_id = cursor.lastrowid

    conn.close()

    return {
        "id": new_id,
        "type": report.type,
        "lat": report.lat,
        "lng": report.lng,
        "remove_votes": 0,
        "created_at": created_at
    }


@app.delete("/reports/{report_id}")
def delete_report(report_id: int):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM reports WHERE id = ?", (report_id,))

    conn.commit()
    conn.close()

    return {
        "message": "Prijavata e izbrishana",
        "id": report_id
    }