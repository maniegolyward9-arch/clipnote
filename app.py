import streamlit as st
import json, os
from core.database import init_db, save_material, get_materials, save_flashcards, get_skills, link_skill, add_skill
from core.downloader import download
from core.transcriber import transcribe
from core.analyzer import analyze, generate_study, build_curriculum, extract_skills

init_db()

def process(url):
    title, path = download(url)
    text = transcribe(path)
    meta = analyze(text)
    save_material(url, title, text, meta)

    skills_found = extract_skills(text)
    for name in skills_found:
        add_skill(name)
    conn = init_db()
    mid = conn.execute("SELECT id FROM materials ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.close()
    all_skills = get_skills()
    for name in skills_found:
        sid = next((s[0] for s in all_skills if s[1] == name), None)
        if sid:
            link_skill(mid, sid)

    os.remove(path)
    return title, meta

st.title("🎓 Clipnote")
url = st.text_input("Paste TikTok / YouTube link")

if st.button("Process") and url:
    with st.spinner("Downloading, transcribing, analyzing..."):
        title, meta = process(url)
    st.success(f"Done: {title}")
    st.json(meta)

with st.sidebar:
    st.header("🎯 Curriculum")
    skills = get_skills()
    skill_names = [s[1] for s in skills]
    chosen = st.multiselect("Select skills to learn", skill_names)

    if st.button("Build Curriculum") and chosen:
        mats = "\n".join(f"- {r[1]}: {r[4]}" for r in get_materials())
        with st.spinner("Building..."):
            st.session_state["curriculum"] = build_curriculum(mats, chosen)

    if "curriculum" in st.session_state:
        st.json(st.session_state["curriculum"])

st.divider()
st.subheader("Saved Materials")

for r in get_materials():
    mid, title, category, tags, summary, kc, steps, insights, apply, url, transcript, fc, quiz = r
    with st.expander(f"[{category}] {title}"):
        st.write(summary)
        st.write("**Key Concepts:**", json.loads(kc))
        st.write("**Steps:**", json.loads(steps))
        st.write("**Insights:**", insights)
        st.write("**How to Apply:**", apply)
        st.write("**Tags:**", json.loads(tags))
        st.write("**URL:**", url)
        with st.popover("Transcript"):
            st.write(transcript)

        if st.button("Generate Flashcards & Quiz", key=f"gen_{mid}"):
            with st.spinner("Generating..."):
                flashcards, quiz_data = generate_study(transcript)
                save_flashcards(mid, flashcards, quiz_data)
            st.rerun()

        if fc:
            st.markdown("### 🃏 Flashcards")
            for card in json.loads(fc):
                with st.expander(card["question"]):
                    st.write(card["answer"])
        if quiz:
            st.markdown("### ❓ Quiz")
            for i, q in enumerate(json.loads(quiz)):
                ans = st.radio(q["question"], q["options"], key=f"q_{mid}_{i}")
                if st.button("Check", key=f"chk_{mid}_{i}"):
                    st.success("Correct!") if ans == q["answer"] else st.error(f"Correct: {q['answer']}")