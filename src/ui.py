"""PathFinder visual design: a trail-map look (topographic contours, dashed trail, marigold markers).

Palette
  PINE     #14322B  ink, sidebar, headings
  MIST     #EEF3F1  page background
  MARIGOLD #F2A541  trail markers, primary buttons
  TEAL     #2E7D6B  progress, links, charts
  SKY      #5AA9E6  secondary highlight
Type: Bricolage Grotesque (headings) + Figtree (body)
"""
import base64
import html
import math

import plotly.graph_objects as go
import streamlit as st

PINE, MIST, MARIGOLD, TEAL, SKY = "#14322B", "#EEF3F1", "#F2A541", "#2E7D6B", "#5AA9E6"
LINE = "#D3DFDA"


def _topo_svg():
    """Topographic contour lines with a dashed trail ending at a marker (used as the header background)."""
    rings = []
    for cx, cy, n, rot in [(820, 70, 9, -18), (180, 250, 7, 12), (520, 300, 5, 0)]:
        for i in range(1, n + 1):
            rx, ry = 34 * i + (i % 3) * 6, 20 * i + (i % 2) * 5
            rings.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" transform="rotate({rot} {cx} {cy})"/>')
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 260" preserveAspectRatio="xMidYMid slice">'
        f'<g fill="none" stroke="#FFFFFF" stroke-opacity="0.09" stroke-width="1.4">{"".join(rings)}</g>'
        f'<path d="M 560 275 C 640 250, 700 215, 760 190 S 840 150, 870 110 S 905 70, 930 62" fill="none" '
        f'stroke="{MARIGOLD}" stroke-width="3" stroke-dasharray="2 12" stroke-linecap="round" stroke-opacity="0.9"/>'
        f'<circle cx="930" cy="62" r="11" fill="{MARIGOLD}"/><circle cx="930" cy="62" r="4.5" fill="{PINE}"/>'
        f'<circle cx="930" cy="62" r="20" fill="none" stroke="{MARIGOLD}" stroke-opacity="0.45" stroke-width="2"/>'
        '</svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Figtree:wght@400;500;600;700&display=swap');

.stApp {{background: {MIST};}}
.block-container {{padding-top: 3.4rem; max-width: 1120px;}}
.stApp, .stApp p, .stApp li, .stApp label, .stApp input, .stApp textarea, .stApp button,
[data-testid="stMarkdownContainer"] {{font-family: 'Figtree', system-ui, sans-serif;}}
.stApp h1, .stApp h2, .stApp h3, .stApp h4 {{font-family: 'Bricolage Grotesque', 'Figtree', sans-serif;
  color: {PINE}; letter-spacing: -0.015em;}}
.stApp p, .stApp li {{line-height: 1.55;}}
a {{color: {TEAL};}}

/* ---------- header: the topographic trail map ---------- */
.hero {{
  position: relative; overflow: hidden; border-radius: 22px; margin-bottom: 1.6rem;
  background: {PINE} url("{_topo_svg()}") center / cover no-repeat;
  padding: 2.4rem 2.4rem 2.2rem 2.4rem; min-height: 170px;
}}
.hero h1 {{color: #FFFFFF !important; font-size: clamp(2rem, 4vw, 2.9rem); font-weight: 800;
  line-height: 1.05; margin: 0 0 .7rem 0; max-width: 22ch; padding: 0;}}
.hero.big {{min-height: 260px; padding-top: 3.4rem;}}
.hero.big h1 {{font-size: clamp(2.6rem, 6vw, 4.2rem);}}
.hero p {{color: #CFE0DA; font-size: 1.08rem; margin: 0; max-width: 56ch;}}

/* ---------- sidebar: a list of trail stops ---------- */
section[data-testid="stSidebar"] {{background: {PINE};}}
section[data-testid="stSidebar"] * {{color: #DCE8E3;}}
section[data-testid="stSidebar"] h2 {{color: #FFFFFF; font-size: 1.5rem;}}
section[data-testid="stSidebar"] [role="radiogroup"] {{position: relative; gap: .15rem;}}
section[data-testid="stSidebar"] [role="radiogroup"]::before {{
  content: ""; position: absolute; left: 7px; top: 14px; bottom: 14px;
  border-left: 2px dashed rgba(242,165,65,.45);
}}
section[data-testid="stSidebar"] [data-testid="stRadioOption"] {{
  padding: .42rem .6rem .42rem 0; border-radius: 10px; margin: 0; width: 100%;
}}
section[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child {{
  width: 16px !important; height: 16px !important; min-width: 16px; background: {PINE} !important;
  border: 2px solid rgba(220,232,227,.55) !important; box-shadow: none !important; position: relative; z-index: 1;
  margin-right: .7rem; border-radius: 50% !important;
}}
section[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child > div {{display: none !important;}}
section[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] > div > div:first-child {{
  background: {MARIGOLD} !important; border-color: {MARIGOLD} !important;
}}
section[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] {{background: rgba(255,255,255,.07);}}
section[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] p {{color: #FFFFFF; font-weight: 700;}}
section[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover {{background: rgba(255,255,255,.05);}}
section[data-testid="stSidebar"] .stButton button {{background: transparent; border: 1px solid rgba(220,232,227,.35);}}
.side-meta {{font-size: .92rem; opacity: .85;}}
.side-meta b {{color: {MARIGOLD};}}

/* ---------- buttons ---------- */
.stApp [data-testid="stBaseButton-primary"], .stApp [data-testid="stBaseButton-primaryFormSubmit"] {{
  background: {MARIGOLD}; color: {PINE}; border: none; font-weight: 700; border-radius: 12px;
}}
.stApp [data-testid="stBaseButton-primary"]:hover, .stApp [data-testid="stBaseButton-primaryFormSubmit"]:hover {{
  background: #E8952B; color: {PINE};
}}
.stApp [data-testid="stBaseButton-primary"] p, .stApp [data-testid="stBaseButton-primaryFormSubmit"] p {{color: {PINE};}}
.block-container [data-testid="stBaseButton-secondary"], .block-container [data-testid="stBaseLinkButton-secondary"] {{
  background: #FFFFFF; border: 1.5px solid {LINE}; color: {PINE}; border-radius: 12px; font-weight: 600;
}}
.block-container [data-testid="stBaseButton-secondary"]:hover, .block-container [data-testid="stBaseLinkButton-secondary"]:hover {{
  border-color: {TEAL}; color: {TEAL};
}}
.stApp button:focus-visible, .stApp a:focus-visible {{outline: 3px solid {SKY}; outline-offset: 2px;}}

/* ---------- surfaces ---------- */
.card {{background: #FFFFFF; border: 1px solid {LINE}; border-radius: 16px; padding: 1.15rem 1.3rem; margin-bottom: .9rem;}}
.card h3 {{margin: 0 0 .35rem 0; font-size: 1.14rem; padding: 0;}}
.card .muted {{color: #4E6A62; font-size: .93rem;}}
.stApp [data-testid="stForm"] {{background: #FFFFFF; border: 1px solid {LINE}; border-radius: 16px;}}
.stApp [data-testid="stExpander"] details {{background: #FFFFFF; border-radius: 14px;}}

/* result cards: a trail marker with the rank */
.match {{display: grid; grid-template-columns: 54px 1fr auto; gap: 1rem; align-items: start;}}
.marker {{width: 46px; height: 46px; border-radius: 50% 50% 50% 6px; transform: rotate(-45deg);
  display: grid; place-items: center; background: var(--accent);}}
.marker span {{transform: rotate(45deg); color: #FFFFFF; font-weight: 800; font-family: 'Bricolage Grotesque', 'Figtree', system-ui, sans-serif; font-size: 1.2rem;}}
.score {{font-family: 'Bricolage Grotesque', 'Figtree', system-ui, sans-serif; font-weight: 800; font-size: 2.3rem; color: var(--accent); line-height: 1;}}
.score small {{font-size: 1rem;}}
.match ul {{margin: .35rem 0 .5rem 1rem; padding: 0;}}
.match-bar {{height: 6px; border-radius: 6px; background: {MIST}; margin: .5rem 0 .7rem 0;}}
.match-bar div {{height: 6px; border-radius: 6px; background: var(--accent);}}

/* stats */
.stat {{background: #FFFFFF; border: 1px solid {LINE}; border-radius: 16px; padding: .9rem 1.1rem; margin-bottom: .9rem;}}
.stat .num {{font-family: 'Bricolage Grotesque', 'Figtree', system-ui, sans-serif; font-weight: 800; font-size: 1.9rem; color: {PINE}; line-height: 1.1;}}
.stat .lbl {{color: {TEAL}; font-size: .9rem; font-weight: 600;}}

/* domain list */
.domain {{display: flex; gap: .9rem; align-items: flex-start;}}
.domain .icon {{font-size: 1.5rem; width: 46px; height: 46px; border-radius: 12px; display: grid; place-items: center;
  background: color-mix(in srgb, var(--accent) 14%, white); flex-shrink: 0;}}
.chip {{display: inline-block; padding: .16rem .62rem; border-radius: 999px; margin: .18rem .28rem .1rem 0;
  font-size: .8rem; font-weight: 600; color: {PINE}; background: {MIST}; border: 1px solid {LINE};}}

/* badges: earned = marked trail, locked = unmarked */
.badge {{text-align: center; padding: 1.1rem .6rem;}}
.badge .ring {{width: 64px; height: 64px; margin: 0 auto .5rem; border-radius: 50%; display: grid; place-items: center;
  font-size: 1.9rem; border: 3px solid {MARIGOLD}; background: #FFF7EA;}}
.badge.locked .ring {{border: 3px dashed #B9C9C3; background: {MIST}; filter: grayscale(1); opacity: .5;}}
.badge.locked b {{color: #7C928B;}}
.badge .how {{font-size: .8rem; color: #4E6A62;}}

/* progress bars */
.stApp [data-testid="stProgress"] > div > div > div > div {{background: {TEAL};}}

@media (prefers-reduced-motion: reduce) {{ * {{transition: none !important; animation: none !important;}} }}
@media (max-width: 640px) {{ .hero {{padding: 1.6rem 1.3rem;}} .match {{grid-template-columns: 44px 1fr;}} .match .score {{grid-column: 2;}} }}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def _strip_icon(title):
    """Page titles in app.py start with an emoji for the menu; the map header looks cleaner without it."""
    first, _, rest = title.partition(" ")
    return rest if rest and not any(ch.isalnum() for ch in first) else title


def hero(title, subtitle, big=False):
    st.markdown(f'<div class="hero{' big' if big else ''}"><h1>{html.escape(_strip_icon(title))}</h1>'
                f'<p>{html.escape(subtitle)}</p></div>', unsafe_allow_html=True)


def chips(items):
    return "".join(f'<span class="chip">{html.escape(i)}</span>' for i in items)


def domain_card(d):
    st.markdown(
        f'<div class="card domain" style="--accent:{d["color"]}"><div class="icon">{d["icon"]}</div><div>'
        f'<h3>{html.escape(d["name"])}</h3><div class="muted">{html.escape(d["about"])}</div>'
        f'<div style="margin-top:.45rem">{chips(d["skills"])}</div></div></div>',
        unsafe_allow_html=True)


def match_card(rank, d, score, reasons):
    reasons_html = "".join(f"<li>{html.escape(r)}</li>" for r in reasons) or "<li>Balanced match across quiz and tasks.</li>"
    st.markdown(
        f'<div class="card" style="--accent:{d["color"]}"><div class="match">'
        f'<div class="marker"><span>{rank}</span></div>'
        f'<div><h3>{d["icon"]} {html.escape(d["name"])}</h3>'
        f'<div class="match-bar"><div style="width:{max(3, min(score, 100)):.0f}%"></div></div>'
        f'<ul>{reasons_html}</ul>'
        f'<div class="muted"><b>A day in this job:</b> {html.escape(d["day_in_life"])}</div></div>'
        f'<div class="score">{score:.0f}<small>%</small></div></div></div>',
        unsafe_allow_html=True)


def stat(col, num, label):
    col.markdown(f'<div class="stat"><div class="num">{num}</div><div class="lbl">{html.escape(label)}</div></div>',
                 unsafe_allow_html=True)


def badge_tile(col, b):
    cls = "badge card" + ("" if b["earned"] else " locked")
    col.markdown(f'<div class="{cls}"><div class="ring">{b["icon"]}</div><b>{html.escape(b["name"])}</b>'
                 f'<div class="how">{html.escape(b["how"])}</div></div>', unsafe_allow_html=True)


# ---------------- charts ----------------
FONT = dict(family="Figtree, sans-serif", color=PINE, size=13)


def radar_chart(domains, results):
    ids = list(domains)
    names = [domains[d].get("short", domains[d]["name"]) for d in ids]
    scores = [results.get(d, {}).get("score", 0) for d in ids]
    fig = go.Figure(go.Scatterpolar(
        r=scores + scores[:1], theta=names + names[:1], fill="toself", mode="lines+markers",
        line=dict(color=TEAL, width=2.5), marker=dict(color=MARIGOLD, size=8, line=dict(color=PINE, width=1)),
        fillcolor="rgba(46,125,107,0.18)", name="Match %",
        hovertemplate="%{theta}: %{r:.0f}%<extra></extra>"))
    fig.update_layout(
        polar=dict(bgcolor="rgba(0,0,0,0)",
                   radialaxis=dict(visible=True, range=[0, 100], ticksuffix="%", gridcolor=LINE,
                                   linecolor=LINE, tickfont=dict(size=10, color="#6B847C")),
                   angularaxis=dict(gridcolor=LINE, linecolor=LINE)),
        showlegend=False, margin=dict(l=70, r=70, t=30, b=30), height=430,
        paper_bgcolor="rgba(0,0,0,0)", font=FONT)
    return fig


def compare_chart(domains, ids):
    """Grouped bar chart comparing what each domain needs (1-5)."""
    labels = ["Coding", "Math", "Creativity", "People skills"]
    keys = ["coding", "math", "creativity", "people"]
    fig = go.Figure()
    for d in ids:
        fig.add_bar(name=domains[d].get("short", domains[d]["name"]), x=labels,
                    y=[domains[d]["levels"][k] for k in keys], marker_color=domains[d]["color"],
                    marker_line_width=0, hovertemplate="%{x}: %{y}/5<extra>" + domains[d].get("short", "") + "</extra>")
    fig.update_layout(barmode="group", bargap=.28, bargroupgap=.08, height=340, font=FONT,
                      yaxis=dict(range=[0, 5], dtick=1, title="How much it needs (1-5)", gridcolor=LINE),
                      xaxis=dict(showgrid=False), plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=40, r=20, t=20, b=40), paper_bgcolor="rgba(0,0,0,0)",
                      legend=dict(orientation="h", y=1.14))
    return fig


def projects_and_certs(d):
    cols = st.columns(3)
    for col, (level, items) in zip(cols, d["projects"].items()):
        lis = "".join(f"<li>{html.escape(p)}</li>" for p in items)
        col.markdown(f'<div class="card"><h3>{"🌱🌿🌳"[list(d["projects"]).index(level)]} {level}</h3>'
                     f'<ul style="margin:0 0 0 1rem;padding:0">{lis}</ul></div>', unsafe_allow_html=True)
    st.markdown("**🎓 Certifications to consider:** " + ", ".join(d["certs"]))
    st.caption("Check each certification's official site for current fees and exam details.")


def ring_progress(pct, color=TEAL):
    """Small circular progress ring as inline SVG."""
    r, c = 26, 2 * math.pi * 26
    return (f'<svg width="64" height="64" viewBox="0 0 64 64"><circle cx="32" cy="32" r="{r}" fill="none" stroke="{LINE}" stroke-width="7"/>'
            f'<circle cx="32" cy="32" r="{r}" fill="none" stroke="{color}" stroke-width="7" stroke-linecap="round" '
            f'stroke-dasharray="{c * pct:.1f} {c:.1f}" transform="rotate(-90 32 32)"/>'
            f'<text x="32" y="37" text-anchor="middle" font-family="Figtree" font-weight="700" font-size="14" fill="{PINE}">{pct:.0%}</text></svg>')
