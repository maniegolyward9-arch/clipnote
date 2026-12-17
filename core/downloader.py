import yt_dlp

def download(url):
    fmt = "bestaudio/best" if "youtube" in url else "best"
    opts = {"format": fmt, "outtmpl": "video.%(ext)s", "quiet": True}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
        title = info.get("title", "Untitled")
        path = ydl.prepare_filename(info)
    return title, path