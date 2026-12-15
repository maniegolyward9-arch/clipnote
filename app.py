#database setup + imports

import streamlit as st
import sqlite3, os, json, requests, yt_dlp
from faster_whisper import WhisperModel

DB = "clipnote.db"
MODEL = "qwen2.5:7b"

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
        created TEXT DEFAULT CURRENT_TIMESTAMP
    )""")
    conn.commit()
    return conn

init_db()

#download + transcribe + analyze functions 

def download(url):
    fmt = "bestaudio/best" if "youtube" in url else "best"
    opts = {"format": fmt, "outtmpl": "video.%(ext)s", "quiet": True}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
        title = info.get("title", "Untitled")
        path = ydl.prepare_filename(info)
    return title, path

def transcribe(path):
    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(path, vad_filter=False, language="en", beam_size=1)
    return "".join(s.text for s in segments)

def analyze(text):
    prompt = f"""You are a learning assistant. From this transcript, extract:
1. "summary": 2-3 sentence overview of what is taught
2. "key_concepts": list of main ideas/skills explained
3. "steps": step-by-step instructions or method taught (if any)
4. "insights": explain WHY each concept matters, add background context, and give a simple example for each
5. "apply": how the learner can apply this immediately
6. "category": one word/topic
7. "tags": relevant keywords

Return ONLY valid JSON with keys: summary, key_concepts, steps, insights, apply, category, tags.
Transcript: {text[:6000]}"""
    resp = requests.post("http://127.0.0.1:11434/api/generate", json={
        "model": MODEL, "prompt": prompt, "stream": False
    }, timeout=300)
    out = resp.json()["response"]
    try:
        start = out.find("{")
        end = out.rfind("}") + 1
        return json.loads(out[start:end])
    except:
        return {"summary": out, "key_concepts": [], "steps": [], "insights": "", "apply": "", "category": "misc", "tags": []}

#process function + Streamlit UI

def process(url):
    title, path = download(url)
    text = transcribe(path)
    meta = analyze(text)

    conn = init_db()
    conn.execute("""INSERT INTO materials
        (url, title, transcript, summary, key_concepts, steps, insights, apply, category, tags)
        VALUES (?,?,?,?,?,?,?,?,?,?)""", (
        url, title, text,
        meta.get("summary", ""),
        json.dumps(meta.get("key_concepts", [])),
        json.dumps(meta.get("steps", [])),
        "\n".join(map(str, meta["insights"])) if isinstance(meta.get("insights"), list) else meta.get("insights", ""),
        "\n".join(map(str, meta["apply"])) if isinstance(meta.get("apply"), list) else meta.get("apply", ""),
        meta.get("category", "misc"),
        json.dumps(meta.get("tags", []))
    ))
    conn.commit()
    conn.close()

    os.remove(path)
    return title, meta


st.title("🎓 Clipnote")
url = st.text_input("Paste TikTok / YouTube link")

if st.button("Process") and url:
    with st.spinner("Downloading, transcribing, analyzing..."):
        title, meta = process(url)
    st.success(f"Done: {title}")
    st.json(meta)

st.divider()
st.subheader("Saved Materials")

conn = sqlite3.connect(DB)
rows = conn.execute("""SELECT title, category, tags, summary, key_concepts, steps, insights, apply, url, transcript
    FROM materials ORDER BY id DESC""").fetchall()

for r in rows:
    with st.expander(f"[{r[1]}] {r[0]}"):
        st.write(r[3])  # summary
        st.write("**Key Concepts:**", json.loads(r[4]))
        st.write("**Steps:**", json.loads(r[5]))
        st.write("**Insights:**", r[6])
        st.write("**How to Apply:**", r[7])
        st.write("**Tags:**", json.loads(r[2]))
        st.write("**URL:**", r[8])
        with st.popover("Transcript"):
            st.write(r[9])