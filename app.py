import streamlit as st
import json, os
from core.database import init_db, save_material, get_materials, save_flashcards
from core.downloader import download
from core.transcriber import transcribe
from core.analyzer import analyze, generate_study

init_db()

def process(url):
    title, path = download(url)
    text = transcribe(path)
    meta = analyze(text)
    save_material(url, title, text, meta)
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