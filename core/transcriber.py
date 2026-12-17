from faster_whisper import WhisperModel
from core.config import WHISPER_MODEL, WHISPER_DEVICE, WHISPER_COMPUTE, LANGUAGE

def transcribe(path):
    model = WhisperModel(WHISPER_MODEL, device=WHISPER_DEVICE, compute_type=WHISPER_COMPUTE)
    segments, _ = model.transcribe(path, vad_filter=False, language=LANGUAGE, beam_size=1)
    return "".join(s.text for s in segments)