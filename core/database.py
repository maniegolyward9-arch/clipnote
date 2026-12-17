import sqlite3
from core.config import DB

def init_db():
    conn = sqlite3.connect(DB)
    conn.execute("""CREATE TABLE IF NOT EXISTS materials (
        id INTEGER PRIMARY KEY,
        url TEXT,
        title TEXT,
        transcript TEXT,
        summary TEXT,
        key_concepts TEXT,
        steps TEXT,
        insights TEXT,
        apply TEXT,
        category TEXT,
        tags TEXT,
        flashcards TEXT,
        quiz TEXT,
        created TEXT DEFAULT CURRENT_TIMESTAMP
    )""")
    conn.commit()
    return conn

def save_material(url, title, transcript, meta):
    conn = init_db()
    insights = meta.get("insights", "")
    if isinstance(insights, list):
        insights = "\n".join(map(str, insights))
    apply = meta.get("apply", "")
    if isinstance(apply, list):
        apply = "\n".join(map(str, apply))
    conn.execute("""INSERT INTO materials
        (url, title, transcript, summary, key_concepts, steps, insights, apply, category, tags)
        VALUES (?,?,?,?,?,?,?,?,?,?)""", (
        url, title, transcript,
        meta.get("summary", ""),
        __import__("json").dumps(meta.get("key_concepts", [])),
        __import__("json").dumps(meta.get("steps", [])),
        insights, apply,
        meta.get("category", "misc"),
        __import__("json").dumps(meta.get("tags", []))
    ))
    conn.commit()
    conn.close()

def get_materials():
    conn = init_db()
    rows = conn.execute("""SELECT id, title, category, tags, summary, key_concepts,
        steps, insights, apply, url, transcript, flashcards, quiz
        FROM materials ORDER BY id DESC""").fetchall()
    conn.close()
    return rows

def save_flashcards(material_id, flashcards, quiz):
    import json
    conn = init_db()
    conn.execute("UPDATE materials SET flashcards=?, quiz=? WHERE id=?",
                 (json.dumps(flashcards), json.dumps(quiz), material_id))
    conn.commit()
    conn.close()