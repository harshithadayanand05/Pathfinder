"""AI features using the Google Gemini API (free key from https://aistudio.google.com/apikey):
career mentor chat, mock interview practice and resume review.

Speed settings:
- answers are STREAMED, so words appear as soon as the model writes them
- "thinking" is kept low (newer Gemini models think silently before answering, which is slow)
- every request has a time limit, so a busy model can't hang for minutes
- answer length is capped per feature
- busy models are retried once, then a backup model is used
"""
import os
import time

DEFAULT_MODEL = "gemini-3.8-flash"
TIMEOUT_MS = 40_000          # give up on a silent request after 40 seconds
SKIP_WORDS = ("tts", "image", "embed", "live", "audio", "vision", "aqa", "learnlm", "gemma")

_detected_model = None       # the model that last worked, reused next time
_model_list = None           # cached list of models this key can use
_no_thinking_cfg = set()     # models that don't accept the thinking setting
_clients = {}


class AIBusyError(RuntimeError):
    """Every model we tried was busy or unavailable."""


def get_settings(secrets=None):
    """Reads the API key and model from Streamlit secrets or environment variables."""
    secrets = secrets or {}
    key = secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")
    model = secrets.get("GEMINI_MODEL") or os.environ.get("GEMINI_MODEL") or DEFAULT_MODEL
    return key, model


# ---------------- model handling ----------------
def _client(api_key):
    from google import genai
    from google.genai import types
    if api_key not in _clients:  # reuse the connection instead of reconnecting every time
        _clients[api_key] = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=TIMEOUT_MS))
    return _clients[api_key]


def usable_models(client):
    """Ask Google which text models this key can use, best 'flash' models first (cached)."""
    global _model_list
    if _model_list is not None:
        return _model_list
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

    _model_list = sorted(usable, key=rank)
    return _model_list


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


def _thinking_rejected(err):
    text = str(err).upper()
    return "THINKING" in text and ("400" in text or "INVALID" in text)


def friendly_error(err):
    """A short message students can act on, instead of a raw API error."""
    if isinstance(err, AIBusyError) or _is_busy(err):
        return "The AI is very busy right now. Wait about a minute and try again."
    text = str(err)
    if "API_KEY" in text.upper() or "PERMISSION" in text.upper() or "401" in text or "403" in text:
        return "The Gemini API key was not accepted. Check GEMINI_API_KEY in .streamlit/secrets.toml."
    return f"Something went wrong with the AI: {text[:200]}"


def _config(model, system_prompt, temperature, max_tokens, thinking):
    from google.genai import types
    kw = dict(system_instruction=system_prompt, temperature=temperature, max_output_tokens=max_tokens)
    if thinking and model not in _no_thinking_cfg:
        kw["thinking_config"] = types.ThinkingConfig(thinking_level=thinking)
    return types.GenerateContentConfig(**kw)


def stream(api_key, model, system_prompt, messages, temperature=0.7, max_tokens=800, thinking="LOW",
           retries=1, wait=1.0):
    """Yields the answer in small pieces as the model writes it.
    messages: list of {"role": "user"|"assistant", "content": str}."""
    global _detected_model
    from google.genai import types

    client = _client(api_key)
    contents = [types.Content(role="user" if m["role"] == "user" else "model",
                              parts=[types.Part(text=m["content"])]) for m in messages]
    tried, queue, listed, last_err = [], [_detected_model or model], False, None
    while queue:
        name = queue.pop(0)
        if name in tried:
            continue
        tried.append(name)
        attempt = 0
        while attempt <= retries:
            try:
                pieces = client.models.generate_content_stream(
                    model=name, contents=contents,
                    config=_config(name, system_prompt, temperature, max_tokens, thinking))
                first = next(pieces)  # errors (busy, not found...) show up here, before any text
            except StopIteration:
                _detected_model = name
                return
            except Exception as err:
                last_err = err
                if _thinking_rejected(err) and name not in _no_thinking_cfg:
                    _no_thinking_cfg.add(name)  # this model doesn't take the setting: retry without it
                    continue
                if _is_busy(err) and attempt < retries:
                    attempt += 1
                    time.sleep(wait)
                    continue
                if not (_is_busy(err) or _is_not_found(err)):
                    raise
                break
            _detected_model = name
            if first.text:
                yield first.text
            for piece in pieces:
                if piece.text:
                    yield piece.text
            return
        if not listed:  # this model is busy or missing: try up to 2 other models this key can use
            listed = True
            queue += [m for m in usable_models(client) if m not in tried][:2]
    if last_err is not None and _is_not_found(last_err) and len(tried) == 1:
        raise last_err
    raise AIBusyError(f"All models busy: {', '.join(tried)}") from last_err


def generate(api_key, model, system_prompt, messages, temperature=0.7, max_tokens=800, thinking="LOW"):
    """Same as stream(), but returns the whole answer at once."""
    text = "".join(stream(api_key, model, system_prompt, messages, temperature, max_tokens, thinking))
    return text or "Sorry, I couldn't produce an answer. Please try again."


# ---------------- 1. career mentor ----------------
def build_system_prompt(display_name, stream_name, top_domains):
    matches = ", ".join(f"{name} ({score:.0f}%)" for name, score in top_domains) or "not taken the test yet"
    return (
        "You are PathFinder Mentor, a friendly career guide for Indian college students. "
        f"The student's name is {display_name}; their stream is {stream_name or 'not given'}. "
        f"Their top matching domains from the PathFinder test are: {matches}. "
        "Give practical, encouraging, honest advice in simple English. Keep answers short "
        "(under 150 words) with bullet points where useful. Suggest free resources and small "
        "projects. If asked about salaries or company hiring, say figures vary and suggest "
        "checking current sources like LinkedIn or Glassdoor. Stay on careers, skills, "
        "learning and placements; politely steer back if asked about other topics."
    )


def ask_stream(api_key, model, system_prompt, history, question):
    messages = history[-8:] + [{"role": "user", "content": question}]
    return stream(api_key, model, system_prompt, messages, max_tokens=600)


def ask(api_key, model, system_prompt, history, question):
    return "".join(ask_stream(api_key, model, system_prompt, history, question))


# ---------------- 2. mock interview ----------------
INTERVIEWER = ("You are a friendly but honest interviewer for entry-level / campus placement roles in India. "
               "Use simple English.")


def interview_question(api_key, model, domain_name, level, asked):
    prompt = (f"Ask ONE {level.lower()} interview question for a fresher role in {domain_name}. "
              f"Do not repeat these: {asked or 'none'}. Reply with only the question, no preamble.")
    return generate(api_key, model, INTERVIEWER, [{"role": "user", "content": prompt}],
                    temperature=0.9, max_tokens=150, thinking="MINIMAL").strip()


def grade_answer_stream(api_key, model, domain_name, question, answer):
    prompt = (f"Domain: {domain_name}\nQuestion: {question}\nCandidate's answer: {answer[:3000]}\n\n"
              "Evaluate the answer. Reply in markdown with exactly these parts:\n"
              "**Score:** X/10\n**What was good:** (1-2 bullets)\n**What to improve:** (1-3 bullets)\n"
              "**Model answer:** (a short, strong answer, under 80 words)")
    return stream(api_key, model, INTERVIEWER, [{"role": "user", "content": prompt}],
                  temperature=0.3, max_tokens=700)


def grade_answer(api_key, model, domain_name, question, answer):
    return "".join(grade_answer_stream(api_key, model, domain_name, question, answer))


# ---------------- 3. resume review ----------------
def clean_resume_text(text, limit=7000):
    """Remove extra blank lines and spaces from PDF text, and keep it a sensible length."""
    lines = [" ".join(line.split()) for line in text.splitlines()]
    return "\n".join(line for line in lines if line)[:limit]


def review_resume_stream(api_key, model, domain_name, resume_text):
    system = ("You are a placement-cell resume reviewer for Indian college students. Be specific, kind and honest. "
              "Base everything only on the resume text given; do not invent experience.")
    prompt = (f"Target domain: {domain_name}\n\nResume text:\n\"\"\"\n{clean_resume_text(resume_text)}\n\"\"\"\n\n"
              "Reply in markdown with these sections:\n"
              "**Fit score:** X/100 for this domain\n"
              "### ✅ Strengths\n### ❗ Missing skills or keywords for this domain\n"
              "### ✍️ Improve these lines (quote the line, then a better version)\n"
              "### 🛠️ One project to add\nKeep it under 300 words.")
    return stream(api_key, model, system, [{"role": "user", "content": prompt}],
                  temperature=0.3, max_tokens=1200)


def review_resume(api_key, model, domain_name, resume_text):
    return "".join(review_resume_stream(api_key, model, domain_name, resume_text))


# ---------------- 4. career outlook ----------------
OUTLOOK_SYSTEM = (
    "You are PathFinder's career analyst for Indian college students. You are given verified figures with "
    "their sources. Use ONLY those figures; never invent salaries, percentages or statistics. US figures are "
    "US figures: do not convert them to rupees or present them as Indian pay. If something is not in the data, "
    "say it is not known. Explain simply and honestly, without hype or fear."
)


def _fmt_domain_facts(name, f):
    lines = [f"## {name} (closest official occupation: {f['occupation']})",
             f"- US median pay, May 2025 (BLS): ${f['us_median_pay']:,}",
             f"- US job growth projected 2025-35 (BLS): {f['growth_pct']}% ({f['jobs_2025']:,} jobs in 2025)",
             f"- AI applicability score (Microsoft Research): {f['ai_score']} "
             f"(higher than {f['ai_percentile']}% of ~780 occupations)",
             f"- Tasks AI already helps with most: {'; '.join(f['ai_strong'])}",
             f"- Tasks where AI helps least (human edge): {'; '.join(f['human_edge'])}",
             f"- WEF Future of Jobs 2025 skills to grow for this path: {', '.join(f['future_skills'])}"]
    if f.get("wef_note"):
        lines.append(f"- WEF 2025 role trend: {f['wef_note']}")
    if f.get("proxy_note"):
        lines.append(f"- Note: {f['proxy_note']}")
    return "\n".join(lines)


def outlook_analysis_stream(api_key, model, facts, student, caveat):
    """facts: list of (domain name, insight dict). student: short text about the student."""
    data = "\n\n".join(_fmt_domain_facts(n, f) for n, f in facts)
    prompt = (f"Student: {student}\n\nVerified data:\n{data}\n\nCaveat from the researchers: {caveat}\n\n"
              "Write a career outlook in markdown with these sections:\n"
              "### 📈 Long-term growth\n### 🤖 AI and automation: what changes, what stays human\n"
              "### 🧠 Skills to build now to stay in demand\n"
              + ("### ⚖️ Head to head\n(compare the paths directly)\n" if len(facts) > 1 else "")
              + "### 🧭 My advice for you\n(2-3 concrete steps for an Indian student, tied to their profile)\n"
              "Keep it under 350 words.")
    return stream(api_key, model, OUTLOOK_SYSTEM, [{"role": "user", "content": prompt}],
                  temperature=0.4, max_tokens=1400)


def india_salary_search(api_key, model, roles):
    """Searches the web (Google Search grounding) for current fresher and mid-level pay in India.
    Returns (markdown answer, [(title, url), ...]). Figures come only from pages Google finds."""
    prompt = ("Search the web for current annual salaries in India (INR, lakhs per annum) for these roles: "
              + "; ".join(roles) + ". For each role give fresher (0-2 years) and mid-level (4-6 years) pay. "
              "Reply ONLY with a markdown table: | Role | Fresher (LPA) | Mid-level (LPA) | Source |. "
              "Use only figures stated on the pages you found and name the site in Source. "
              "If you can't find a figure, write 'not found'. Do not estimate or average figures yourself. "
              "Below the table add one line saying which year the data is from, if the pages say.")
    return _grounded(api_key, model, prompt, max_tokens=1200)


def _grounded(api_key, model, prompt, max_tokens=1200):
    """Asks Gemini with Google Search turned on. Returns (answer, [(page title, url), ...])."""
    from google.genai import types
    client = _client(api_key)
    config = types.GenerateContentConfig(tools=[types.Tool(google_search=types.GoogleSearch())],
                                         temperature=0.1, max_output_tokens=max_tokens)
    first = _detected_model or model
    names = [first] + [m for m in usable_models(client) if m != first][:2]
    last_err = None
    for name in names:
        for attempt in range(2):
            try:
                resp = client.models.generate_content(model=name, contents=prompt, config=config)
            except Exception as err:
                last_err = err
                if _is_busy(err) and attempt == 0:
                    time.sleep(1.0)
                    continue
                if _is_busy(err) or _is_not_found(err):
                    break
                raise
            sources, seen = [], set()
            for cand in resp.candidates or []:
                meta = getattr(cand, "grounding_metadata", None)
                for chunk in (getattr(meta, "grounding_chunks", None) or []):
                    web = getattr(chunk, "web", None)
                    if web and web.uri and web.uri not in seen:
                        seen.add(web.uri)
                        sources.append((web.title or web.uri, web.uri))
            return (resp.text or "").strip(), sources
    raise AIBusyError("All models busy") from last_err


# ---------------- 5. learning resources ----------------
def find_tutorials(api_key, model, domain_name, topic, language="English"):
    """Searches the web for current free tutorials (YouTube first) for one roadmap step."""
    prompt = (f"Find the best FREE learning resources for a beginner college student in India learning "
              f"'{topic}' for a career in {domain_name}. Prefer {language}-language content. "
              "Search the web. Recommend 3 YouTube tutorials or playlists and 2 free courses or official docs "
              "that you actually found in the search results. Do not invent titles, channels or URLs. "
              "Reply in markdown:\n### ▶️ YouTube\n- **Title**, channel: one line on why it's good\n"
              "### 📘 Free courses and docs\n- **Title**, provider: one line on why\n"
              "Keep it under 180 words.")
    return _grounded(api_key, model, prompt, max_tokens=900)
