import json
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
    conn.execute("""CREATE TABLE IF NOT EXISTS skills (
        id INTEGER PRIMARY KEY,
        name TEXT UNIQUE
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS material_skills (
        material_id INTEGER,
        skill_id INTEGER,
        PRIMARY KEY (material_id, skill_id)
    )""")
    conn.commit()
    return conn

def save_material(url, title, transcript, meta):
    def _to_str(v):
        if isinstance(v, (dict, list)):
            return json.dumps(v, indent=2)
        return str(v) if v is not None else ""

    insights = _to_str(meta.get("insights", ""))
    apply = _to_str(meta.get("apply", ""))

    conn = init_db()
    conn.execute("""INSERT INTO materials
        (url, title, transcript, summary, key_concepts, steps, insights, apply, category, tags)
        VALUES (?,?,?,?,?,?,?,?,?,?)""", (
        url, title, transcript,
        meta.get("summary", ""),
        json.dumps(meta.get("key_concepts", [])),
        json.dumps(meta.get("steps", [])),
        insights,
        apply,
        meta.get("category", "misc"),
        json.dumps(meta.get("tags", []))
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
    conn = init_db()
    conn.execute("UPDATE materials SET flashcards=?, quiz=? WHERE id=?",
                 (json.dumps(flashcards), json.dumps(quiz), material_id))
    conn.commit()
    conn.close()
def add_skill(name):
    conn = init_db()
    conn.execute("INSERT OR IGNORE INTO skills (name) VALUES (?)", (name,))
    conn.commit(); conn.close()

def get_skills():
    conn = init_db()
    rows = conn.execute("SELECT id, name FROM skills ORDER BY id").fetchall()
    conn.close(); return rows

def link_skill(material_id, skill_id):
    conn = init_db()
    conn.execute("INSERT OR IGNORE INTO material_skills (material_id, skill_id) VALUES (?,?)",
                 (material_id, skill_id))
    conn.commit(); conn.close()

def get_material_skills(material_id):
    conn = init_db()
    rows = conn.execute("""SELECT s.name FROM skills s
        JOIN material_skills ms ON ms.skill_id = s.id
        WHERE ms.material_id = ?""", (material_id,)).fetchall()
    conn.close(); return [r[0] for r in rows]