"""AI features using the Google Gemini API (free key from https://aistudio.google.com/apikey):
career mentor chat, mock interview practice and resume review."""
import os
import time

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
class AIBusyError(RuntimeError):
    """Every model we tried was busy or unavailable."""


def usable_models(client):
    """Ask Google which text models this key can use, best 'flash' models first."""
    usable = []
    for m in client.models.list():
        name = (m.name or "").removeprefix("models/")
        actions = getattr(m, "supported_actions", None) or []
        if actions and "generateContent" not in actions:
            continue
        if not name.startswith("gemini") or any(w in name for w in SKIP_WORDS):
            continue
        usable.append(name)

    def rank(name):
        # prefer: flash (not lite) > flash-lite > others; stable > preview; newest version first
        tier = 0 if "flash" in name and "lite" not in name else 1 if "flash" in name else 2
        unstable = 1 if ("preview" in name or "exp" in name) else 0
        return (tier, unstable, [-ord(c) for c in name])

    return sorted(usable, key=rank)


def pick_model(client):
    models = usable_models(client)
    if not models:
        raise RuntimeError("No Gemini text model is available for this API key.")
    return models[0]


def _is_not_found(err):
    text = str(err)
    return "NOT_FOUND" in text or "404" in text or "not found" in text.lower()


def _is_busy(err):
    """Temporary problems worth retrying: overloaded (503), rate limit (429), timeouts."""
    text = str(err).upper()
    return any(k in text for k in ("503", "UNAVAILABLE", "OVERLOADED", "429", "RESOURCE_EXHAUSTED",
                                   "500", "INTERNAL", "DEADLINE", "TIMEOUT", "TIMED OUT"))


def friendly_error(err):
    """A short message students can act on, instead of a raw API error."""
    if isinstance(err, AIBusyError) or _is_busy(err):
        return "The AI is very busy right now. Wait about a minute and try again."
    text = str(err)
    if "API_KEY" in text.upper() or "PERMISSION" in text.upper() or "401" in text or "403" in text:
        return "The Gemini API key was not accepted. Check GEMINI_API_KEY in .streamlit/secrets.toml."
    return f"Something went wrong with the AI: {text[:200]}"


def generate(api_key, model, system_prompt, messages, temperature=0.7, retries=2, wait=1.5):
    """messages: list of {"role": "user"|"assistant", "content": str}. Returns reply text.
    Retries busy models a couple of times, then falls back to other available models,
    and remembers whichever model worked."""
    global _detected_model
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    contents = [types.Content(role="user" if m["role"] == "user" else "model",
                              parts=[types.Part(text=m["content"])]) for m in messages]
    config = types.GenerateContentConfig(system_instruction=system_prompt, temperature=temperature)

    tried, queue, listed = [], [_detected_model or model], False
    last_err = None
    while queue:
        name = queue.pop(0)
        if name in tried:
            continue
        tried.append(name)
        for attempt in range(retries + 1):
            try:
                response = client.models.generate_content(model=name, contents=contents, config=config)
                _detected_model = name
                return response.text or "Sorry, I couldn't produce an answer. Please try again."
            except Exception as err:
                last_err = err
                if _is_busy(err) and attempt < retries:
                    time.sleep(wait * (attempt + 1))
                    continue
                if not (_is_busy(err) or _is_not_found(err)):
                    raise
                break
        if not listed:  # this model is busy or missing: try other models this key can use
            listed = True
            queue += [m for m in usable_models(client) if m not in tried][:3]
    if last_err is not None and _is_not_found(last_err) and len(tried) == 1:
        raise last_err
    raise AIBusyError(f"All models busy: {', '.join(tried)}") from last_err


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
