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

/* learning resources */
.res {{background: #FFFFFF; border: 1px solid {LINE}; border-radius: 14px; padding: .8rem 1rem; margin-bottom: .6rem;}}
.res.youtube {{border-left: 5px solid #D94A3D;}}
.res.course {{border-left: 5px solid {TEAL};}}
.res a {{font-weight: 700; color: {PINE}; text-decoration: none; font-size: 1.02rem;}}
.res a:hover, .res a:focus {{text-decoration: underline;}}
.res .by {{font-size: .82rem; color: {TEAL}; font-weight: 600; margin: .15rem 0 .3rem;}}
.res .why {{font-size: .92rem; color: #3E5A52;}}

/* career ladder */
.ladder {{display: flex; flex-wrap: wrap; align-items: center; gap: .35rem; margin: .2rem 0 .8rem;}}
.ladder .rung {{background: {MIST}; border: 1px solid {LINE}; border-radius: 8px; padding: .3rem .65rem;
  font-size: .9rem; color: {PINE};}}
.ladder .rung:last-child {{background: {PINE}; color: #fff; border-color: {PINE};}}
.ladder .arrow {{color: {TEAL};}}
/* level boards */
.tierboard {{display: grid; gap: .7rem; margin: .4rem 0 1rem;}}
.tierrow {{background: #FFFFFF; border: 1px solid {LINE}; border-radius: 16px; padding: .9rem 1.1rem;
  display: grid; grid-template-columns: minmax(220px, 1fr) 2fr; gap: 1rem; align-items: center;}}
.tierrow.higher {{border-left: 6px solid {PINE};}}
.tierrow.very_high {{border-left: 6px solid {PINE};}}
.tierrow.high, .tierrow.varies {{border-left: 6px solid {TEAL};}}
.tierrow.steady {{border-left: 6px solid {MARIGOLD};}}
.tierrow.unknown {{border-left: 6px dashed #A9BDB6; background: #F7FAF9;}}
.tierhead b {{display: block; font-family: 'Bricolage Grotesque', 'Figtree', sans-serif; font-size: 1.08rem; color: {PINE};}}
.tierhead .ticon {{font-size: 1.1rem;}}
.tmean {{display: block; font-size: .84rem; color: #4E6A62; margin-top: .15rem;}}
.tierpaths {{display: flex; flex-wrap: wrap; gap: .45rem;}}
.pathchip {{padding: .3rem .75rem; border-radius: 999px; background: {MIST}; border: 1px solid {LINE};
  font-size: .9rem; font-weight: 600; color: {PINE};}}
.pathchip.picked {{background: {MARIGOLD}; border-color: {MARIGOLD};}}
.tiercard {{background: #FFFFFF; border: 1px solid {LINE}; border-radius: 16px; padding: 1rem; height: 100%;}}
.tiercard.higher {{border-top: 5px solid {PINE};}}
.tiercard.very_high {{border-top: 5px solid {PINE};}}
.tiercard.high, .tiercard.varies {{border-top: 5px solid {TEAL};}}
.tiercard.steady {{border-top: 5px solid {MARIGOLD};}}
.tiercard.unknown {{border-top: 5px dashed #A9BDB6;}}
.srclink {{font-size: .8rem; color: {TEAL}; margin-left: .3rem;}}
.tiercard .ticon {{font-size: 1.3rem; margin-bottom: .3rem;}}
.tiercard .tlabel {{color: {TEAL}; font-weight: 700; margin: .2rem 0;}}
@media (max-width: 640px) {{ .tierrow {{grid-template-columns: 1fr;}} }}

/* career outlook */
.src-note {{font-size: .82rem; color: #5B756D; margin: -.4rem 0 1rem; line-height: 1.45;}}
.src-note a {{color: {TEAL};}}
.taskcol {{background: #FFFFFF; border: 1px solid {LINE}; border-radius: 14px; padding: .9rem 1.1rem; height: 100%;}}
.taskcol h4 {{margin: 0 0 .5rem; font-size: 1rem;}}
.taskcol.ai {{border-left: 5px solid {SKY};}}
.taskcol.human {{border-left: 5px solid {MARIGOLD};}}
.taskcol li {{margin-bottom: .25rem; font-size: .93rem;}}
.trend {{display: inline-block; padding: .1rem .6rem; border-radius: 999px; font-size: .8rem; font-weight: 700;}}
.trend.growing {{background: #DDF1EA; color: #1F6B57;}}
.trend.mixed {{background: #FFF1D9; color: #8A5A0B;}}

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


# ---------------- career outlook charts ----------------
def _base_layout(fig, height, **kw):
    kw.setdefault("margin", dict(l=10, r=30, t=10, b=40))
    fig.update_layout(height=height, font=FONT, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      showlegend=False, **kw)
    return fig


def _merged(domains, insights, ids):
    """Domains that share one official occupation (SDE and Mobile) are shown as a single mark."""
    groups = {}
    for d in ids:
        groups.setdefault(insights[d]["occupation"], []).append(d)
    return [(" / ".join(domains[d].get("short", d) for d in g), g, insights[g[0]]) for g in groups.values()]


def ai_demand_map(domains, insights, ids, levels, median_score, highlight=()):
    """AI overlap (x) against hiring-demand level in India (y). Each path is labelled directly."""
    order = list(reversed(levels))                       # 'not enough data' at the bottom
    ypos = {l["id"]: i for i, l in enumerate(order)}
    rows = sorted(_merged(domains, insights, ids), key=lambda r: r[2]["ai_score"])
    fig = go.Figure()
    fig.add_vline(x=median_score, line=dict(color="#9DB3AC", dash="dot", width=1.5))
    fig.add_annotation(x=median_score, y=1, yref="paper", text="median of all jobs", showarrow=False,
                       xanchor="left", yanchor="top", xshift=4, font=dict(size=11, color="#6B847C"))
    seen, pos = {}, []
    for r in rows:                                       # alternate labels above/below on crowded rows
        lvl = r[2]["demand_level"]
        seen[lvl] = seen.get(lvl, 0) + 1
        pos.append("top center" if seen[lvl] % 2 else "bottom center")
    fig.add_scatter(
        x=[r[2]["ai_score"] for r in rows], y=[ypos[r[2]["demand_level"]] for r in rows], mode="markers+text",
        marker=dict(size=14, color=[MARIGOLD if set(r[1]) & set(highlight) else TEAL for r in rows],
                    line=dict(color="#FFFFFF", width=2)),
        text=[r[0] for r in rows], textposition=pos, textfont=dict(color=PINE, size=12), cliponaxis=False,
        customdata=[[r[2]["ai_percentile"], next(l["label"] for l in levels if l["id"] == r[2]["demand_level"])]
                    for r in rows],
        hovertemplate="%{text}<br>AI overlap %{x:.2f} (above %{customdata[0]}% of jobs)"
                      "<br>Hiring in India: %{customdata[1]}<extra></extra>")
    fig.update_xaxes(title="AI overlap with the job's tasks (Microsoft Research score) →", gridcolor=LINE, zeroline=False)
    fig.update_yaxes(tickvals=list(range(len(order))), ticktext=[f'{l["icon"]} {l["label"]}' for l in order],
                     range=[-0.6, len(order) - 0.4], gridcolor=LINE, zeroline=False)
    return _base_layout(fig, 460, margin=dict(l=10, r=30, t=30, b=50))


def source_note(text):
    st.markdown(f'<div class="src-note">{text}</div>', unsafe_allow_html=True)


def resource_list(items, kind):
    """Cards for hand-picked learning resources: title (link), who made it, why it's good."""
    icon = "▶️" if kind == "youtube" else "📘"
    for r in items:
        st.markdown(
            f'<div class="res {kind}"><a href="{html.escape(r["url"])}" target="_blank" rel="noopener">'
            f'{icon} {html.escape(r["title"])}</a><div class="by">{html.escape(r["by"])} · Free</div>'
            f'<div class="why">{html.escape(r["why"])}</div></div>', unsafe_allow_html=True)


def ladder(steps):
    """Career steps as a left-to-right trail."""
    return '<div class="ladder">' + '<span class="arrow">→</span>'.join(
        f'<span class="rung">{html.escape(x)}</span>' for x in steps) + "</div>"


def level_board(domains, insights, levels, field, highlight=()):
    """One row per level (e.g. very high demand), listing the paths in it."""
    rows = []
    for t in levels:
        ids = [d for d in domains if insights[d][field] == t["id"]]
        if not ids:
            continue
        chips_html = "".join(
            f'<span class="pathchip{' picked' if d in highlight else ''}">{domains[d]["icon"]} '
            f'{html.escape(domains[d].get("short", domains[d]["name"]))}</span>' for d in ids)
        rows.append(f'<div class="tierrow {t["id"]}"><div class="tierhead"><span class="ticon">{t["icon"]}</span>'
                    f'<b>{t["label"]}</b><span class="tmean">{html.escape(t["meaning"])}</span></div>'
                    f'<div class="tierpaths">{chips_html}</div></div>')
    st.markdown('<div class="tierboard">' + "".join(rows) + "</div>", unsafe_allow_html=True)
