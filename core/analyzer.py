import json, requests
from core.config import LLM_MODEL, OLLAMA_URL

def _call(prompt):
    resp = requests.post(OLLAMA_URL, json={
        "model": LLM_MODEL, "prompt": prompt, "stream": False
    }, timeout=300)
    out = resp.json()["response"]
    try:
        start, end = out.find("{"), out.rfind("}") + 1
        return json.loads(out[start:end])
    except Exception:
        return None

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
    return _call(prompt) or {"summary": "", "key_concepts": [], "steps": [],
                             "insights": "", "apply": "", "category": "misc", "tags": []}

def generate_study(text):
    prompt = f"""You are a learning assistant. Create study materials from this transcript.
Return ONLY valid JSON with keys:
- "flashcards": list of {{"question": "...", "answer": "..."}} (8-12 cards, test key concepts)
- "quiz": list of {{"question": "...", "options": ["A","B","C","D"], "answer": "exact correct option text"}} (5-8 questions)

Transcript: {text[:6000]}"""
    res = _call(prompt) or {}
    return res.get("flashcards", []), res.get("quiz", [])

def map_material_to_skills(title, summary, skills):
    prompt = f"""Given this material and a list of target skills, decide which skills it teaches.
Return ONLY valid JSON: {{"skills": ["..."]}} — only from the provided list.

Material title: {title}
Summary: {summary}
Available skills: {skills}"""
    res = _call(prompt) or {}
    return res.get("skills", [])

def build_curriculum(materials, skills):
    prompt = f"""You are a curriculum designer. Using these learning materials and target skills, build an ordered curriculum.
Return ONLY valid JSON with keys:
- "modules": list of {{"title": "...", "skills": ["..."], "materials": ["material title", ...], "goal": "..."}}
- "gaps": list of skills or subtopics with insufficient/zero materials

Target skills: {skills}
Materials (title + summary):
{materials}"""
    return _call(prompt) or {"modules": [], "gaps": []}
def extract_skills(text):
    prompt = f"""From this transcript, list the 2-4 broad skills or topics a learner would gain.
Return ONLY valid JSON: {{"skills": ["skill1", "skill2"]}}. Keep each skill short (1-3 words).

Transcript: {text[:4000]}"""
    res = _call(prompt) or {}
    return res.get("skills", [])