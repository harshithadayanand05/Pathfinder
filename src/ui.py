"""PathFinder visual design: plain and editorial.

White page, a pine sidebar, one family of type (Public Sans) with a clear size scale, hairline rules and
square-ish corners. Colour carries meaning only: marigold = your next action or your pick, teal = links
and data, each path's own colour = that path in charts. The 3D contour landscape (src/terrain3d.py) is the
app's signature: on the login page and as the student's match landscape.
"""
import html
import math

import plotly.graph_objects as go
import streamlit as st

PINE, MIST, MARIGOLD, TEAL, SKY = "#14322B", "#F3F6F5", "#F2A541", "#2E7D6B", "#5AA9E6"
INK, GREY, LINE = "#1C2925", "#5E6E69", "#E1E7E4"


CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;500;600;700;800&display=swap');

.stApp {{background: #FFFFFF;}}
.block-container {{padding-top: 2.6rem; max-width: 1080px;}}
.stApp, .stApp p, .stApp li, .stApp label, .stApp input, .stApp textarea, .stApp button,
[data-testid="stMarkdownContainer"] {{font-family: 'Public Sans', system-ui, sans-serif; color: {INK};}}
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5 {{font-family: 'Public Sans', system-ui, sans-serif;
  color: {INK}; letter-spacing: -0.01em; font-weight: 700;}}
.stApp h3 {{font-size: 1.3rem;}} .stApp h4 {{font-size: 1.08rem;}} .stApp h5 {{font-size: 1rem;}}
.stApp p, .stApp li {{line-height: 1.6;}}
a {{color: {TEAL};}}

/* ---------- page header ---------- */
.hero {{border-bottom: 1px solid {LINE}; padding: 0 0 1.1rem; margin-bottom: 1.6rem;}}
.hero h1 {{font-size: 2.2rem; font-weight: 800; line-height: 1.1; margin: 0 0 .45rem; padding: 0; max-width: 24ch;}}
.hero p {{color: {GREY}; font-size: 1.05rem; margin: 0; max-width: 62ch;}}
.hero.big {{border-bottom: none; margin-bottom: 0;}}
.hero.big h1 {{font-size: clamp(2.8rem, 6vw, 4.6rem); letter-spacing: -0.035em; margin-bottom: .7rem;}}
.hero.big p {{font-size: 1.2rem; max-width: 30ch;}}

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] {{background: {PINE};}}
section[data-testid="stSidebar"] * {{color: #D7E3DE;}}
section[data-testid="stSidebar"] h2 {{color: #FFFFFF; font-size: 1.35rem; font-weight: 800;}}
section[data-testid="stSidebar"] [role="radiogroup"] {{gap: .1rem;}}
section[data-testid="stSidebar"] [data-testid="stRadioOption"] {{padding: .38rem .5rem; border-radius: 4px; margin: 0; width: 100%;}}
section[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child {{display: none !important;}}
section[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] {{
  background: rgba(255,255,255,.08); box-shadow: inset 3px 0 0 {MARIGOLD};}}
section[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] p {{color: #FFFFFF; font-weight: 700;}}
section[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover {{background: rgba(255,255,255,.05);}}
section[data-testid="stSidebar"] .stButton button {{background: transparent; border: 1px solid rgba(215,227,222,.35); border-radius: 4px;}}
.side-meta {{font-size: .9rem; opacity: .85;}}
.side-meta b {{color: #FFFFFF; font-weight: 600;}}

/* ---------- buttons ---------- */
.stApp [data-testid="stBaseButton-primary"], .stApp [data-testid="stBaseButton-primaryFormSubmit"] {{
  background: {MARIGOLD}; color: {INK}; border: none; font-weight: 700; border-radius: 4px;}}
.stApp [data-testid="stBaseButton-primary"]:hover, .stApp [data-testid="stBaseButton-primaryFormSubmit"]:hover {{background: #E8952B;}}
.stApp [data-testid="stBaseButton-primary"] p, .stApp [data-testid="stBaseButton-primaryFormSubmit"] p {{color: {INK};}}
.block-container [data-testid="stBaseButton-secondary"], .block-container [data-testid="stBaseLinkButton-secondary"] {{
  background: #FFFFFF; border: 1px solid #C9D3CF; color: {INK}; border-radius: 4px; font-weight: 600;}}
.block-container [data-testid="stBaseButton-secondary"]:hover, .block-container [data-testid="stBaseLinkButton-secondary"]:hover {{
  border-color: {INK}; color: {INK};}}
.stApp button:focus-visible, .stApp a:focus-visible {{outline: 2px solid {TEAL}; outline-offset: 2px;}}

/* ---------- surfaces ---------- */
.card {{background: #FFFFFF; border: 1px solid {LINE}; border-radius: 6px; padding: 1.05rem 1.2rem; margin-bottom: .8rem;}}
.card h3 {{margin: 0 0 .3rem; font-size: 1.1rem; padding: 0;}}
.muted, .card .muted {{color: {GREY}; font-size: .93rem;}}
.stApp [data-testid="stForm"] {{border: 1px solid {LINE}; border-radius: 6px;}}
.stApp [data-testid="stExpander"] details {{border-radius: 6px;}}
.stApp [data-testid="stVerticalBlockBorderWrapper"] {{border-radius: 6px;}}
.stApp [data-baseweb="tab-list"] {{gap: 1.4rem;}}
.stApp [data-baseweb="tab-highlight"] {{background: {INK};}}

/* result cards: rank, path, score */
.match {{display: grid; grid-template-columns: 2.4rem 1fr auto; gap: 1rem; align-items: start;}}
.rank {{font-weight: 800; font-size: 1.6rem; color: #B4C0BC; line-height: 1;}}
.score {{font-weight: 800; font-size: 2.1rem; color: {INK}; line-height: 1; font-variant-numeric: tabular-nums;}}
.score small {{font-size: .95rem; color: {GREY};}}
.match ul {{margin: .35rem 0 .5rem 1rem; padding: 0;}}
.match-bar {{height: 4px; background: {MIST}; margin: .45rem 0 .7rem;}}
.match-bar div {{height: 4px; background: var(--accent);}}
.swatch {{display: inline-block; width: .7rem; height: .7rem; border-radius: 2px; background: var(--accent);
  margin-right: .45rem; vertical-align: .05rem;}}

/* stats */
.stat {{border-top: 2px solid {INK}; padding: .6rem 0 .2rem; margin-bottom: .9rem;}}
.stat .num {{font-weight: 800; font-size: 1.9rem; color: {INK}; line-height: 1.1; font-variant-numeric: tabular-nums;}}
.stat .lbl {{color: {GREY}; font-size: .88rem;}}

/* tags */
.chip {{display: inline-block; padding: .1rem .45rem; border-radius: 3px; margin: .18rem .3rem .1rem 0;
  font-size: .82rem; color: {INK}; background: {MIST};}}

/* achievements */
.badge h3 {{font-size: 1rem;}}
.badge .state {{font-size: .8rem; font-weight: 700; color: {TEAL}; margin-bottom: .3rem;}}
.badge.locked {{background: {MIST}; border-color: {MIST};}}
.badge.locked .state, .badge.locked h3 {{color: #8A9894;}}
.badge .how {{font-size: .85rem; color: {GREY};}}

.stApp [data-testid="stProgress"] > div > div > div > div {{background: {TEAL};}}

/* learning resources */
.res {{border-bottom: 1px solid {LINE}; padding: .7rem 0;}}
.res .kind {{font-size: .78rem; font-weight: 700; color: {GREY};}}
.res a {{font-weight: 700; color: {INK}; text-decoration: none; font-size: 1rem;}}
.res a:hover, .res a:focus {{text-decoration: underline;}}
.res .by {{font-size: .85rem; color: {TEAL}; margin: .1rem 0 .25rem;}}
.res .why {{font-size: .92rem; color: {GREY};}}

/* career ladder */
.ladder {{display: flex; flex-wrap: wrap; align-items: center; gap: .3rem .5rem; margin: .2rem 0 .8rem; font-size: .93rem;}}
.ladder .rung {{color: {INK};}}
.ladder .rung:last-child {{font-weight: 700;}}
.ladder .arrow {{color: #9AA8A3;}}

/* level boards: a plain two-column list */
.tierboard {{border-top: 1px solid {LINE}; margin: .4rem 0 1.2rem;}}
.tierrow {{display: grid; grid-template-columns: minmax(200px, 1fr) 2fr; gap: 1rem; align-items: baseline;
  padding: .85rem 0; border-bottom: 1px solid {LINE};}}
.tierhead b {{display: block; font-size: 1rem; color: {INK};}}
.tierrow.unknown .tierhead b {{color: {GREY};}}
.tmean {{display: block; font-size: .85rem; color: {GREY}; margin-top: .1rem;}}
.tierpaths {{display: flex; flex-wrap: wrap; gap: .35rem .9rem;}}
.pathchip {{font-size: .95rem; color: {INK};}}
.pathchip.picked {{font-weight: 700; box-shadow: inset 0 -3px 0 {MARIGOLD};}}
.tiercard {{border-top: 2px solid {INK}; padding: .7rem 0; height: 100%;}}
.tiercard.unknown {{border-top-color: #B4C0BC;}}
.tiercard .tlabel {{color: {TEAL}; font-weight: 700; margin: .15rem 0;}}
.srclink {{font-size: .8rem; color: {TEAL}; margin-left: .3rem;}}
@media (max-width: 640px) {{ .tierrow {{grid-template-columns: 1fr;}} }}

/* career outlook */
.src-note {{font-size: .82rem; color: {GREY}; margin: -.4rem 0 1rem; line-height: 1.45;}}
.src-note a {{color: {TEAL};}}
.taskcol {{padding: .2rem 0; height: 100%;}}
.taskcol h4 {{margin: 0 0 .4rem; font-size: .95rem;}}
.taskcol li {{margin-bottom: .2rem; font-size: .93rem;}}
.level-tag {{display: inline-block; font-size: .85rem; font-weight: 600; color: {INK}; padding: .1rem .5rem;
  border: 1px solid #C9D3CF; border-radius: 3px; margin-bottom: .6rem;}}

@media (prefers-reduced-motion: reduce) {{ * {{transition: none !important; animation: none !important;}} }}
@media (max-width: 640px) {{ .match {{grid-template-columns: 1.8rem 1fr;}} .match .score {{grid-column: 2;}} }}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(title, subtitle, big=False):
    st.markdown(f'<div class="hero{' big' if big else ''}"><h1>{html.escape(title)}</h1>'
                f'<p>{html.escape(subtitle)}</p></div>', unsafe_allow_html=True)


def chips(items):
    return "".join(f'<span class="chip">{html.escape(i)}</span>' for i in items)


def domain_card(d):
    st.markdown(
        f'<div class="card" style="--accent:{d["color"]}"><h3><span class="swatch"></span>{html.escape(d["name"])}</h3>'
        f'<div class="muted">{html.escape(d["about"])}</div>'
        f'<div style="margin-top:.45rem">{chips(d["skills"])}</div></div>',
        unsafe_allow_html=True)


def match_card(rank, d, score, reasons):
    reasons_html = "".join(f"<li>{html.escape(r)}</li>" for r in reasons) or "<li>Balanced match across quiz and tasks.</li>"
    st.markdown(
        f'<div class="card" style="--accent:{d["color"]}"><div class="match">'
        f'<div class="rank">{rank}</div>'
        f'<div><h3>{html.escape(d["name"])}</h3>'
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
    col.markdown(f'<div class="{cls}"><div class="state">{"Earned" if b["earned"] else "Not yet"}</div>'
                 f'<h3>{html.escape(b["name"])}</h3><div class="how">{html.escape(b["how"])}</div></div>',
                 unsafe_allow_html=True)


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
        col.markdown(f'<div class="card"><h3>{level}</h3>'
                     f'<ul style="margin:0 0 0 1rem;padding:0">{lis}</ul></div>', unsafe_allow_html=True)
    st.markdown("**Certifications to consider:** " + ", ".join(d["certs"]))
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
    fig.update_yaxes(tickvals=list(range(len(order))), ticktext=[l["label"] for l in order],
                     range=[-0.6, len(order) - 0.4], gridcolor=LINE, zeroline=False)
    return _base_layout(fig, 460, margin=dict(l=10, r=30, t=30, b=50))


def source_note(text):
    st.markdown(f'<div class="src-note">{text}</div>', unsafe_allow_html=True)


def resource_list(items, kind):
    """Cards for hand-picked learning resources: title (link), who made it, why it's good."""
    label = "Video" if kind == "youtube" else "Course"
    for r in items:
        st.markdown(
            f'<div class="res"><div class="kind">{label}</div><a href="{html.escape(r["url"])}" target="_blank" '
            f'rel="noopener">{html.escape(r["title"])}</a><div class="by">{html.escape(r["by"])}, free</div>'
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
            f'<span class="pathchip{' picked' if d in highlight else ''}">'
            f'{html.escape(domains[d].get("short", domains[d]["name"]))}</span>' for d in ids)
        rows.append(f'<div class="tierrow {t["id"]}"><div class="tierhead">'
                    f'<b>{t["label"]}</b><span class="tmean">{html.escape(t["meaning"])}</span></div>'
                    f'<div class="tierpaths">{chips_html}</div></div>')
    st.markdown('<div class="tierboard">' + "".join(rows) + "</div>", unsafe_allow_html=True)
