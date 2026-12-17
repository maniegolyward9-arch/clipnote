# Clipnote

Turn TikTok / YouTube links into categorized learning materials — transcripts, summaries, insights, flashcards, and quizzes — powered by local AI.

## Features

- Download audio from TikTok (video format) and YouTube (audio-only)
- Transcribe with faster-whisper (local, free)
- Analyze with Ollama / Qwen (local, free): summary, key concepts, steps, insights, how to apply, category, tags
- Save to SQLite
- Generate flashcards + quiz per video
- Streamlit web UI

## Requirements

- Python 3.10–3.12
- FFmpeg (on PATH)
- Ollama + a model: `ollama pull qwen2.5:7b`
- Deno (for YouTube JS challenges)

## Setup

```bash
pip install -r requirements.txt
ollama pull qwen2.5:7b

## Run
streamlit run app.py
Open http://localhost:8501, paste a link, click Process.

## Project Structure
text
clipnote/
├── app.py              # Streamlit UI
├── core/
│   ├── config.py       # constants
│   ├── database.py     # SQLite
│   ├── downloader.py   # yt-dlp
│   ├── transcriber.py  # faster-whisper
│   └── analyzer.py     # Ollama prompts
├── requirements.txt
└── README.md
## Notes
TikTok audio-only format returns background music — use video format (best).

YouTube works without cookies for most videos; some trigger a bot check.

Whisper runs on CPU (AMD GPU not supported natively).