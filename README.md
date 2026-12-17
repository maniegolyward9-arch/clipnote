# \# Clipnote

# 

# Turn TikTok / YouTube links into categorized learning materials — transcripts, summaries, insights, flashcards, and quizzes — powered by local AI.

# 

# \## Features

# \- Download audio from TikTok (video format) and YouTube (audio-only)

# \- Transcribe with faster-whisper (local, free)

# \- Analyze with Ollama / Qwen (local, free): summary, key concepts, steps, insights, how to apply, category, tags

# \- Save to SQLite

# \- Generate flashcards + quiz per video

# \- Streamlit web UI

# 

# \## Requirements

# \- Python 3.10–3.12

# \- FFmpeg (on PATH)

# \- Ollama + a model: `ollama pull qwen2.5:7b`

# \- Deno (for YouTube JS challenges)

# 

# \## Setup

# ```bash

# pip install -r requirements.txt

# ollama pull qwen2.5:7b

