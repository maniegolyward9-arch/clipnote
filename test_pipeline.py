import yt_dlp, whisper, ollama, json

url = input("Paste a TikTok/YouTube link: ")

# 1. download audio
opts = {"format": "bestaudio/best", "outtmpl": "audio.%(ext)s", "quiet": True}
with yt_dlp.YoutubeDL(opts) as ydl:
    info = ydl.extract_info(url, download=True)
    title = info.get("title", "Untitled")
    path = ydl.prepare_filename(info)
print("Downloaded:", title)

# 2. transcribe
print("Transcribing...")
text = whisper.load_model("base").transcribe(path)["text"]
print("Transcript:", text[:300])

# 3. analyze
print("Analyzing...")
import requests, json
resp = requests.post("http://127.0.0.1:11434/api/generate", json={
    "model": "llama3.2:3b",
    "prompt": f"Summarize and categorize this transcript. Return JSON with summary, category, tags. Transcript: {text[:4000]}",
    "stream": False
})
print("Analysis:", resp.json()["response"])