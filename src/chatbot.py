"""AI features using the Google Gemini API (free key from https://aistudio.google.com/apikey):
career mentor chat, mock interview practice and resume review."""
import os

DEFAULT_MODEL = "gemini-3.8-flash"
_detected_model = None
SKIP_WORDS = ("tts", "image", "embed", "live", "audio", "vision", "aqa", "learnlm", "gemma")


def get_settings(secrets=None):
    """Reads the API key and model from Streamlit secrets or environment variables."""
    secrets = secrets or {}
    key = secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")
    model = secrets.get("GEMINI_MODEL") or os.environ.get("GEMINI_MODEL") or DEFAULT_MODEL
    return key, model


# ---------------- model handling ----------------
def pick_model(client):
    """Ask Google which models this key can use, and pick the best 'flash' text model."""
    usable = []
    for m in client.models.list():
        name = (m.name or "").removeprefix("models/")
        actions = getattr(m, "supported_actions", None) or []
        if actions and "generateContent" not in actions:
            continue
        if not name.startswith("gemini") or any(w in name for w in SKIP_WORDS):
            continue
        usable.append(name)
    if not usable:
        raise RuntimeError("No Gemini text model is available for this API key.")

    def rank(name):
        # prefer: flash (not lite) > flash-lite > others; stable > preview; newest version first
        tier = 0 if "flash" in name and "lite" not in name else 1 if "flash" in name else 2
        unstable = 1 if ("preview" in name or "exp" in name) else 0
        return (tier, unstable, [-ord(c) for c in name])

    return sorted(usable, key=rank)[0]


def _is_not_found(err):
    text = str(err)
    return "NOT_FOUND" in text or "404" in text or "not found" in text.lower()


def generate(api_key, model, system_prompt, messages, temperature=0.7):
    """messages: list of {"role": "user"|"assistant", "content": str}. Returns reply text.
    If the configured model isn't available, finds one that is and remembers it."""
    global _detected_model
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    contents = [types.Content(role="user" if m["role"] == "user" else "model",
                              parts=[types.Part(text=m["content"])]) for m in messages]
    config = types.GenerateContentConfig(system_instruction=system_prompt, temperature=temperature)
    try:
        response = client.models.generate_content(model=_detected_model or model, contents=contents, config=config)
    except Exception as err:
        if not _is_not_found(err):
            raise
        _detected_model = pick_model(client)
        response = client.models.generate_content(model=_detected_model, contents=contents, config=config)
    return response.text or "Sorry, I couldn't produce an answer. Please try again."


# ---------------- 1. career mentor ----------------
def build_system_prompt(display_name, stream, top_domains):
    matches = ", ".join(f"{name} ({score:.0f}%)" for name, score in top_domains) or "not taken the test yet"
    return (
        "You are PathFinder Mentor, a friendly career guide for Indian college students. "
        f"The student's name is {display_name}; their stream is {stream or 'not given'}. "
        f"Their top matching domains from the PathFinder test are: {matches}. "
        "Give practical, encouraging, honest advice in simple English. Keep answers short "
        "(under 150 words) with bullet points where useful. Suggest free resources and small "
        "projects. If asked about salaries or company hiring, say figures vary and suggest "
        "checking current sources like LinkedIn or Glassdoor. Stay on careers, skills, "
        "learning and placements; politely steer back if asked about other topics."
    )


def ask(api_key, model, system_prompt, history, question):
    messages = history[-10:] + [{"role": "user", "content": question}]
    return generate(api_key, model, system_prompt, messages)


# ---------------- 2. mock interview ----------------
INTERVIEWER = ("You are a friendly but honest interviewer for entry-level / campus placement roles in India. "
               "Use simple English.")


def interview_question(api_key, model, domain_name, level, asked):
    prompt = (f"Ask ONE {level.lower()} interview question for a fresher role in {domain_name}. "
              f"Do not repeat these: {asked or 'none'}. Reply with only the question, no preamble.")
    return generate(api_key, model, INTERVIEWER, [{"role": "user", "content": prompt}], temperature=0.9).strip()


def grade_answer(api_key, model, domain_name, question, answer):
    prompt = (f"Domain: {domain_name}\nQuestion: {question}\nCandidate's answer: {answer}\n\n"
              "Evaluate the answer. Reply in markdown with exactly these parts:\n"
              "**Score:** X/10\n**What was good:** (1-2 bullets)\n**What to improve:** (1-3 bullets)\n"
              "**Model answer:** (a short, strong answer, under 80 words)")
    return generate(api_key, model, INTERVIEWER, [{"role": "user", "content": prompt}], temperature=0.3)


# ---------------- 3. resume review ----------------
def review_resume(api_key, model, domain_name, resume_text):
    system = ("You are a placement-cell resume reviewer for Indian college students. Be specific, kind and honest. "
              "Base everything only on the resume text given; do not invent experience.")
    prompt = (f"Target domain: {domain_name}\n\nResume text:\n\"\"\"\n{resume_text[:12000]}\n\"\"\"\n\n"
              "Reply in markdown with these sections:\n"
              "**Fit score:** X/100 for this domain\n"
              "### ✅ Strengths\n### ❗ Missing skills or keywords for this domain\n"
              "### ✍️ Improve these lines (quote the line, then a better version)\n"
              "### 🛠️ One project to add\nKeep it under 300 words.")
    return generate(api_key, model, system, [{"role": "user", "content": prompt}], temperature=0.3)
