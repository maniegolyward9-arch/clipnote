import os
import yt_dlp, json, requests
from faster_whisper import WhisperModel

url = input("Paste a TikTok/YouTube link: ")

# 1. download video (best mp4, includes real audio)
fmt = "bestaudio" if "youtube" in url else "best"
opts = {"format": fmt, "outtmpl": "video.%(ext)s", "quiet": True}
with yt_dlp.YoutubeDL(opts) as ydl:
    info = ydl.extract_info(url, download=True)
    title = info.get("title", "Untitled")
    path = ydl.prepare_filename(info)
print("Downloaded:", title)

# 2. extract audio + transcribe
print("Transcribing...")
os.system(f'ffmpeg -y -i "{path}" audio.wav')
model = WhisperModel("base", device="cpu", compute_type="int8")
segments, info = model.transcribe("audio.wav", vad_filter=False, language="en")
text = "".join(s.text for s in segments)
print("Transcript:", text)

# 3. analyze
print("Analyzing...")
prompt = f"""You are a learning assistant. From this transcript, extract:
1. "summary": a 2-3 sentence overview of what is taught
2. "key_concepts": list of the main ideas/skills explained
3. "steps": step-by-step instructions or method taught (if any)
4. "category": one word/topic
5. "tags": relevant keywords

Return ONLY valid JSON with keys: summary, key_concepts, steps, category, tags.
Transcript: {text[:4000]}"""

resp = requests.post("http://127.0.0.1:11434/api/generate", json={
    "model": "qwen2.5:7b",
    "prompt": prompt,
    "stream": False
})
print("Analysis:", resp.json()["response"])

# 4. cleanup
os.remove(path)
os.remove("audio.wav")