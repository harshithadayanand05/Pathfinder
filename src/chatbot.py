"""AI career mentor using the Google Gemini API (free key from https://aistudio.google.com/apikey)."""
import os

DEFAULT_MODEL = "gemini-flash-latest"


def get_settings(secrets=None):
    """Reads the API key and model from Streamlit secrets or environment variables."""
    secrets = secrets or {}
    key = secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")
    model = secrets.get("GEMINI_MODEL") or os.environ.get("GEMINI_MODEL") or DEFAULT_MODEL
    return key, model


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


_detected_model = None
SKIP_WORDS = ("tts", "image", "embed", "live", "audio", "vision", "aqa", "learnlm", "gemma")


def pick_model(client):
    """Ask Google which models this key can use, and pick the best 'flash' text model."""
    usable = []
    for m in client.models.list():
        name = (m.name or "").removeprefix("models/")
        actions = getattr(m, "supported_actions", None) or []
        if "generateContent" not in actions or not name.startswith("gemini"):
            continue
        if any(w in name for w in SKIP_WORDS):
            continue
        usable.append(name)
    if not usable:
        raise RuntimeError("No Gemini text model is available for this API key.")

    def rank(name):
        # prefer: flash (not lite) > flash-lite > others; stable > preview/exp; newest version first
        tier = 0 if "flash" in name and "lite" not in name else 1 if "flash" in name else 2
        unstable = 1 if ("preview" in name or "exp" in name) else 0
        return (tier, unstable, [-ord(c) for c in name])

    return sorted(usable, key=rank)[0]


def _is_not_found(err):
    text = str(err)
    return "NOT_FOUND" in text or "404" in text or "not found" in text.lower()


def ask(api_key, model, system_prompt, history, question):
    """history: list of {"role": "user"|"assistant", "content": str}. Returns the reply text.
    If the configured model isn't available, it finds one that is and remembers it."""
    global _detected_model
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    model = _detected_model or model
    contents = [
        types.Content(role="user" if m["role"] == "user" else "model",
                      parts=[types.Part(text=m["content"])])
        for m in history[-10:]  # last few turns are enough context
    ]
    contents.append(types.Content(role="user", parts=[types.Part(text=question)]))
    config = types.GenerateContentConfig(system_instruction=system_prompt, temperature=0.7)
    try:
        response = client.models.generate_content(model=model, contents=contents, config=config)
    except Exception as err:
        if not _is_not_found(err):
            raise
        _detected_model = pick_model(client)
        response = client.models.generate_content(model=_detected_model, contents=contents, config=config)
    return response.text or "Sorry, I couldn't think of an answer. Try asking in another way."
