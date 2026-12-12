"""PathFinder visual design: plain and editorial.

White page, a pine sidebar, one family of type (Public Sans) with a clear size scale, hairline rules and
square-ish corners. Colour carries meaning only: marigold = your next action or your pick, teal = links
and data, each path's own colour = that path in charts. The 3D contour landscape (src/terrain3d.py) is the
app's signature: on the login page and as the student's match landscape.
"""
import base64
import html
import math

import plotly.graph_objects as go
import streamlit as st

from src.icons import data_uri, icon

PINE, MIST, MARIGOLD, TEAL, SKY = "#14322B", "#F3F6F5", "#F2A541", "#2E7D6B", "#5AA9E6"
INK, GREY, LINE = "#1C2925", "#5E6E69", "#E1E7E4"

DOMAIN_ICONS = {"sde": "code-xml", "aiml": "brain", "data": "chart-column", "cloud": "cloud", "security": "shield-check",
                "mobile": "smartphone", "design": "palette", "testing": "bug", "business": "briefcase",
                "marketing": "megaphone", "finance": "landmark"}
PAGE_ICONS = {"Dashboard": "layout-dashboard", "Discover": "compass", "My Results": "target",
              "Explore & Compare": "columns-3", "Career Outlook": "trending-up", "Roadmaps": "map",
              "AI Mentor": "message-circle", "Interview Practice": "mic", "Resume Check": "file-text",
              "Achievements": "award", "Leaderboard": "trophy", "College Insights": "building-2"}


def _contours(color, opacity, rings_at, w=1400, h=900):
    """Wobbly closed contour lines around a few hill centres, as an SVG data URI."""
    paths = []
    for cx, cy, n, seed in rings_at:
        for i in range(1, n + 1):
            pts = []
            for k in range(0, 360, 10):
                a = math.radians(k)
                wob = 1 + 0.14 * math.sin(3 * a + seed + i * 0.35) + 0.08 * math.sin(5 * a - seed * 1.7)
                pts.append((cx + 46 * i * wob * math.cos(a), cy + 30 * i * wob * math.sin(a)))
            d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts) + "Z"
            paths.append(f'<path d="{d}"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice">'
           f'<g fill="none" stroke="{color}" stroke-opacity="{opacity}" stroke-width="1.1">{"".join(paths)}</g></svg>')
    return "url(data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode() + ")"


BG_MAIN = _contours(TEAL, 0.11, [(1250, 150, 12, 0.6), (120, 780, 10, 2.1)])
BG_SIDE = _contours("#FFFFFF", 0.07, [(220, 700, 9, 1.2), (60, 120, 5, 3.0)], 300, 900)

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;500;600;700;800&display=swap');

.stApp {{background:
  {BG_MAIN} center / cover fixed no-repeat,
  radial-gradient(900px 520px at 95% -8%, rgba(46,125,107,.17), transparent 65%),
  radial-gradient(760px 520px at -6% 104%, rgba(242,165,65,.14), transparent 62%),
  linear-gradient(180deg, #F6FAF9 0%, #EDF3F1 100%) fixed;}}
.stApp > header {{background: transparent;}}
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
section[data-testid="stSidebar"] {{background: {PINE} {BG_SIDE} bottom / cover no-repeat;}}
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
.stat {{background: rgba(255,255,255,.85); border-top: 2px solid {INK}; padding: .6rem 0 .2rem; margin-bottom: .9rem;}}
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

/* icons */
.ico {{display: inline-block; vertical-align: -0.18em; flex-shrink: 0;}}
h3 .ico, h4 .ico {{margin-right: .4rem; color: {TEAL};}}
.dicon {{display: inline-grid; place-items: center; width: 2rem; height: 2rem; border-radius: 6px; margin-right: .55rem;
  vertical-align: middle; color: var(--accent); background: color-mix(in srgb, var(--accent) 12%, white);}}
.stat .num {{display: flex; align-items: center; gap: .45rem;}}
.stat .num .ico {{color: {TEAL};}}
.stat.hot .num .ico {{color: #E2711D;}}
.side-meta .ico {{vertical-align: -0.2em; margin-right: .2rem;}}
.side-meta .flame {{color: {MARIGOLD};}}
.badge .bicon {{width: 2.6rem; height: 2.6rem; border-radius: 50%; display: grid; place-items: center; margin-bottom: .5rem;
  color: {TEAL}; background: #E3F1EC;}}
.badge.locked .bicon {{color: #9AA8A3; background: #E6EBE9;}}
.res .kind {{display: flex; align-items: center; gap: .3rem;}}

/* streak panel */
.streak {{background: #FFFFFF; display: grid; grid-template-columns: auto 1fr; gap: 1.4rem; align-items: center; border: 1px solid {LINE};
  border-radius: 6px; padding: 1.1rem 1.3rem; margin-bottom: 1rem;}}
.streak .big {{display: flex; align-items: center; gap: .6rem;}}
.streak .flamebox {{width: 3.4rem; height: 3.4rem; border-radius: 50%; display: grid; place-items: center;
  background: #FFF1DF; color: #E2711D;}}
.streak.cold .flamebox {{background: {MIST}; color: #9AA8A3;}}
.streak .n {{font-size: 2.6rem; font-weight: 800; line-height: 1; font-variant-numeric: tabular-nums;}}
.streak .n small {{display: block; font-size: .85rem; font-weight: 600; color: {GREY}; margin-top: .2rem;}}
.streak .msg {{font-weight: 600; margin-bottom: .55rem;}}
.streak .msg.warn {{color: #A4560C;}}
.week {{display: flex; gap: .55rem; margin-bottom: .6rem;}}
.week .day {{text-align: center; font-size: .72rem; color: {GREY};}}
.week .dot {{width: 1.9rem; height: 1.9rem; border-radius: 50%; display: grid; place-items: center; margin-bottom: .2rem;
  border: 1.5px solid {LINE}; color: #fff;}}
.week .dot.on {{background: {TEAL}; border-color: {TEAL};}}
.week .dot.today {{border: 2px solid {MARIGOLD};}}
.week .dot.future {{border-style: dashed; opacity: .55;}}
.milestone {{font-size: .85rem; color: {GREY};}}
.milestone .bar {{height: 5px; background: {MIST}; margin-top: .3rem; max-width: 320px;}}
.milestone .bar div {{height: 5px; background: {MARIGOLD};}}
@media (max-width: 640px) {{ .streak {{grid-template-columns: 1fr;}} }}

/* activity calendar */
.cal {{display: inline-block; max-width: 100%; overflow-x: auto; padding-bottom: .3rem;}}
.cal-grid {{display: grid; grid-auto-flow: column; grid-template-rows: repeat(7, 12px); gap: 3px; width: max-content;}}
.cal i {{display: inline-block; width: 12px; height: 12px; border-radius: 2px; background: #EBEFED;}}
.cal i.l1 {{background: #BFE0D5;}} .cal i.l2 {{background: #7DBFA9;}}
.cal i.l3 {{background: {TEAL};}} .cal i.l4 {{background: {PINE};}}
.cal i.blank {{background: transparent;}}
.cal-months {{display: grid; grid-auto-flow: column; grid-auto-columns: 15px; font-size: .7rem; color: {GREY};
  margin-bottom: 4px; width: max-content; height: 1rem;}}
.cal-months span {{white-space: nowrap; overflow: visible;}}
.cal-foot {{display: flex; justify-content: space-between; font-size: .75rem; color: {GREY}; margin-top: .5rem;
  gap: 1.5rem; flex-wrap: wrap;}}
.cal-foot .legend {{display: flex; align-items: center; gap: 3px;}}
.cal-foot .legend i {{width: 10px; height: 10px;}}

/* =========================== premium layer =========================== */
:root {{ --shadow-s: 0 1px 2px rgba(20,50,43,.06), 0 2px 8px -2px rgba(20,50,43,.08);
         --shadow-m: 0 2px 4px rgba(20,50,43,.05), 0 14px 30px -14px rgba(20,50,43,.28); --r: 16px; }}
.block-container {{max-width: 1120px; padding-top: 4.2rem; padding-bottom: 4rem;}}
.stApp h2 {{font-size: 1.6rem;}}
.stApp h3 {{font-size: 1.28rem; letter-spacing: -0.015em;}}

/* page banner */
.stApp .hero {{position: relative; overflow: hidden; border: none; border-radius: 20px; padding: 1.7rem 2rem 1.8rem;
  margin-bottom: 1.8rem; color: #fff; box-shadow: var(--shadow-m);
  background: {BG_SIDE} right center / cover no-repeat, linear-gradient(120deg, {PINE} 0%, #1D4D41 55%, #2A7766 100%);}}
.stApp .hero h1 {{color: #FFFFFF; font-size: 2rem; margin-bottom: .35rem;}}
.stApp .hero p {{color: #CFE3DC; font-size: 1.02rem;}}
.stApp .hero.big {{background: none; box-shadow: none; padding: 0; overflow: visible; color: inherit; margin-bottom: .6rem;}}
.stApp .hero.big h1 {{font-size: clamp(3rem, 6.5vw, 4.9rem); line-height: 1.02;
  background: linear-gradient(115deg, {PINE} 10%, {TEAL} 90%); -webkit-background-clip: text; background-clip: text;
  color: transparent; -webkit-text-fill-color: transparent;}}
.stApp .hero.big p {{color: {GREY}; font-size: 1.2rem; max-width: 28ch;}}

/* landing highlights */
.feats {{display: grid; grid-template-columns: repeat(3, 1fr); gap: .8rem; margin: 1.2rem 0 .4rem;}}
.feat {{background: rgba(255,255,255,.9); border: 1px solid {LINE}; border-radius: 14px; padding: .85rem .95rem;
  box-shadow: var(--shadow-s);}}
.feat .fi {{width: 2rem; height: 2rem; border-radius: 9px; display: grid; place-items: center; margin-bottom: .5rem;
  color: #fff; background: linear-gradient(135deg, {TEAL}, {PINE});}}
.feat b {{display: block; font-size: .95rem; line-height: 1.25;}}
.feat span {{display: block; margin-top: .2rem; font-size: .82rem; line-height: 1.35; color: {GREY};}}
@media (max-width: 760px) {{ .feats {{grid-template-columns: 1fr;}} }}

/* surfaces */
.card {{border-radius: var(--r); border: 1px solid rgba(20,50,43,.08); box-shadow: var(--shadow-s); padding: 1.15rem 1.3rem;
  transition: box-shadow .2s, transform .2s;}}
.card:hover {{box-shadow: var(--shadow-m);}}
.stApp [data-testid="stForm"], .stApp [data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]) {{
  border-radius: var(--r);}}
.stApp [data-testid="stForm"] {{background: #fff; border: 1px solid rgba(20,50,43,.08); box-shadow: var(--shadow-m); padding: 1.2rem;}}
.stApp [data-testid="stVerticalBlockBorderWrapper"][class*="st-emotion"] {{border-radius: var(--r);}}
.stApp [data-testid="stExpander"] details {{border-radius: 14px; background: #fff; border: 1px solid rgba(20,50,43,.08);
  box-shadow: var(--shadow-s);}}
.stApp [data-testid="stDataFrame"] {{border-radius: 14px; overflow: hidden; box-shadow: var(--shadow-s);
  border: 1px solid rgba(20,50,43,.08);}}
.stApp [data-testid="stPlotlyChart"] {{background: #fff; border-radius: var(--r); padding: .6rem .4rem 0;
  border: 1px solid rgba(20,50,43,.08); box-shadow: var(--shadow-s);}}
.stApp [data-testid="stAlert"] {{border-radius: 14px;}}
.stApp [data-testid="stChatMessage"] {{background: #fff; border-radius: 14px; border: 1px solid rgba(20,50,43,.08);
  box-shadow: var(--shadow-s);}}

/* stats and streak become cards */
.stat {{background: #fff; border: 1px solid rgba(20,50,43,.08); border-top: 1px solid rgba(20,50,43,.08); border-radius: var(--r);
  padding: .95rem 1.1rem .85rem; box-shadow: var(--shadow-s);}}
.stat .num {{font-size: 2rem;}}
.streak {{border-radius: 18px; border: 1px solid rgba(20,50,43,.08); box-shadow: var(--shadow-m); padding: 1.3rem 1.5rem;
  background: linear-gradient(135deg, #fff 55%, #FFF6EA);}}
.match-bar, .match-bar div, .milestone .bar, .milestone .bar div {{border-radius: 999px;}}
.chip {{border-radius: 999px; padding: .12rem .62rem; background: #EAF2EF; color: {PINE}; font-weight: 500;}}
.tierboard, .tierrow {{border-color: rgba(20,50,43,.1);}}
.level-tag {{border-radius: 999px; background: #EAF2EF; border-color: transparent; color: {PINE};}}
.res {{background: #fff; border: 1px solid rgba(20,50,43,.08); border-radius: 14px; padding: .8rem 1rem; margin-bottom: .6rem;
  box-shadow: var(--shadow-s);}}
.badge.locked {{border-style: dashed; border-color: #CBD6D2; background: rgba(255,255,255,.6); box-shadow: none;}}

/* buttons and inputs */
.stApp [data-testid="stBaseButton-primary"], .stApp [data-testid="stBaseButton-primaryFormSubmit"] {{
  border-radius: 12px; background: linear-gradient(135deg, #F7B455, #EE9B2E); box-shadow: 0 6px 16px -6px rgba(238,155,46,.7);
  transition: transform .15s, box-shadow .15s;}}
.stApp [data-testid="stBaseButton-primary"]:hover, .stApp [data-testid="stBaseButton-primaryFormSubmit"]:hover {{
  background: linear-gradient(135deg, #F7B455, #EE9B2E); transform: translateY(-1px); box-shadow: 0 10px 20px -8px rgba(238,155,46,.8);}}
.block-container [data-testid="stBaseButton-secondary"], .block-container [data-testid="stBaseLinkButton-secondary"],
.block-container [data-testid="stDownloadButton"] button {{border-radius: 12px; box-shadow: var(--shadow-s); border-color: rgba(20,50,43,.15);}}
.block-container [data-testid="stBaseButton-secondary"]:hover {{border-color: {TEAL}; color: {PINE}; background: #F4FAF8;}}
.stApp [data-baseweb="input"], .stApp [data-baseweb="base-input"], .stApp [data-baseweb="select"] > div,
.stApp [data-baseweb="textarea"] {{border-radius: 10px;}}
.stApp [data-baseweb="input"]:focus-within, .stApp [data-baseweb="select"] > div:focus-within {{box-shadow: 0 0 0 3px rgba(46,125,107,.22);}}
.stApp [data-baseweb="tab-list"] {{gap: .4rem; border-bottom: 1px solid rgba(20,50,43,.1);}}
.stApp [data-baseweb="tab"] {{border-radius: 10px 10px 0 0; padding: .55rem .9rem; font-weight: 600;}}
.stApp [data-baseweb="tab-highlight"] {{background: {TEAL}; height: 3px; border-radius: 3px;}}

/* sidebar */
section[data-testid="stSidebar"] {{background: {BG_SIDE} bottom / cover no-repeat,
  linear-gradient(190deg, #1B4A3E 0%, {PINE} 45%, #0F2722 100%); box-shadow: 4px 0 24px -12px rgba(20,50,43,.5);}}
section[data-testid="stSidebar"] [data-testid="stRadioOption"] {{border-radius: 10px; padding: .48rem .65rem; transition: background .15s;}}
section[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] {{
  background: linear-gradient(90deg, rgba(255,255,255,.16), rgba(255,255,255,.05)); box-shadow: inset 3px 0 0 {MARIGOLD};}}
section[data-testid="stSidebar"] .stButton button {{border-radius: 10px;}}
.side-meta {{background: rgba(255,255,255,.07); border-radius: 12px; padding: .65rem .8rem; margin-bottom: .8rem;}}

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


def domain_icon(d_id, color, size=18):
    return f'<span class="dicon" style="--accent:{color}">{icon(DOMAIN_ICONS.get(d_id, "compass"), size)}</span>'


def domain_card(d, d_id=None):
    st.markdown(
        f'<div class="card" style="--accent:{d["color"]}"><h3>{domain_icon(d_id, d["color"])}{html.escape(d["name"])}</h3>'
        f'<div class="muted">{html.escape(d["about"])}</div>'
        f'<div style="margin-top:.45rem">{chips(d["skills"])}</div></div>',
        unsafe_allow_html=True)


def match_card(rank, d, score, reasons, d_id=None):
    reasons_html = "".join(f"<li>{html.escape(r)}</li>" for r in reasons) or "<li>Balanced match across quiz and tasks.</li>"
    st.markdown(
        f'<div class="card" style="--accent:{d["color"]}"><div class="match">'
        f'<div class="rank">{rank}</div>'
        f'<div><h3>{domain_icon(d_id, d["color"])}{html.escape(d["name"])}</h3>'
        f'<div class="match-bar"><div style="width:{max(3, min(score, 100)):.0f}%"></div></div>'
        f'<ul>{reasons_html}</ul>'
        f'<div class="muted"><b>A day in this job:</b> {html.escape(d["day_in_life"])}</div></div>'
        f'<div class="score">{score:.0f}<small>%</small></div></div></div>',
        unsafe_allow_html=True)


def stat(col, num, label, ico=None, hot=False):
    i = icon(ico, 22) if ico else ""
    col.markdown(f'<div class="stat{' hot' if hot else ''}"><div class="num">{i}<span>{num}</span></div>'
                 f'<div class="lbl">{html.escape(label)}</div></div>', unsafe_allow_html=True)


def badge_tile(col, b):
    cls = "badge card" + ("" if b["earned"] else " locked")
    ico = icon(b["icon"] if b["earned"] else "lock", 20)
    col.markdown(f'<div class="{cls}"><div class="bicon">{ico}</div><div class="state">{"Earned" if b["earned"] else "Locked"}</div>'
                 f'<h3>{html.escape(b["name"])}</h3><div class="how">{html.escape(b["how"])}</div></div>',
                 unsafe_allow_html=True)


# ---------------- charts ----------------
FONT = dict(family="Public Sans, sans-serif", color=INK, size=13)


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
                      showlegend=False, hoverlabel=dict(bgcolor=PINE, font=dict(color="#FFFFFF", family="Public Sans, sans-serif", size=13),
                                                        bordercolor=PINE), **kw)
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
    label = (icon("play", 14) + "Video") if kind == "youtube" else (icon("book-open", 14) + "Course")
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


def nav_icons(pages):
    """Puts an icon before each sidebar menu item (Streamlit's radio has no HTML of its own to hold one)."""
    rules = []
    for i, name in enumerate(pages, start=1):
        ico = PAGE_ICONS.get(name)
        if not ico:
            continue
        rules.append(f'section[data-testid="stSidebar"] [role="radiogroup"] > :nth-child({i}) p::before '
                     f'{{-webkit-mask-image: {data_uri(ico)}; mask-image: {data_uri(ico)};}}')
    st.markdown("<style>"
                'section[data-testid="stSidebar"] [data-testid="stRadioOption"] p {display: flex; align-items: center; gap: .6rem;}'
                'section[data-testid="stSidebar"] [data-testid="stRadioOption"] p::before {content: ""; width: 17px; height: 17px;'
                ' flex-shrink: 0; background-color: currentColor; -webkit-mask-size: contain; mask-size: contain;'
                ' -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat; opacity: .85;}'
                + "".join(rules) + "</style>", unsafe_allow_html=True)


def streak_panel(st_info):
    """Big flame + number, a message about today, the next milestone and this week as dots."""
    cur, nxt = st_info["current"], st_info["next"]
    if st_info["today_done"]:
        msg, cls = "You've been active today. Your streak is safe.", ""
    elif cur:
        msg, cls = f"Do one thing today to keep your {cur}-day streak going.", " warn"
    else:
        msg, cls = "Do one thing today to start a streak.", ""
    prev = max((m for m in [0] + [3, 7, 14, 30, 50, 100, 200, 365] if m <= cur), default=0)
    pct = 0 if nxt == prev else (cur - prev) / (nxt - prev) * 100
    days = ""
    for d, on in st_info["week"]:
        state = "on" if on else ("future" if d > st_info["today"] else "")
        state += " today" if d == st_info["today"] else ""
        days += (f'<div class="day"><div class="dot {state}">{icon("check", 14, stroke=3) if on else ""}</div>'
                 f'{d.strftime("%a")[:2]}</div>')
    st.markdown(
        f'<div class="streak{"" if cur else " cold"}"><div class="big"><div class="flamebox">{icon("flame", 30)}</div>'
        f'<div class="n">{cur}<small>day streak</small></div></div>'
        f'<div><div class="msg{cls}">{msg}</div><div class="week">{days}</div>'
        f'<div class="milestone">{st_info["to_next"]} more day{"s" if st_info["to_next"] != 1 else ""} to a {nxt}-day streak. '
        f'Best so far: {st_info["best"]} days.<div class="bar"><div style="width:{pct:.0f}%"></div></div></div>'
        f'</div></div>', unsafe_allow_html=True)


def activity_calendar(counts, today, weeks=20):
    """A GitHub-style grid: one square per day, darker = more done that day."""
    from datetime import timedelta
    start = today - timedelta(days=today.weekday()) - timedelta(weeks=weeks - 1)
    cells, months, last_month = [], [], None
    for w in range(weeks):
        monday = start + timedelta(weeks=w)
        # label a month above its first full week, if there's room before the next label
        show = monday.month != last_month and (w == 0 and monday.day <= 7 or w > 0) and w <= weeks - 3
        months.append(f"<span>{monday.strftime('%b') if show else ''}</span>")
        last_month = monday.month
        for k in range(7):
            d = monday + timedelta(days=k)
            if d > today:
                cells.append('<i class="blank"></i>')
                continue
            n = counts.get(d, 0)
            lvl = 0 if n == 0 else 1 if n == 1 else 2 if n <= 3 else 3 if n <= 6 else 4
            tip = f"{n} thing{'s' if n != 1 else ''} done on {d.strftime('%d %b')}"
            cells.append(f'<i class="l{lvl}" title="{tip}"></i>')
    active = sum(1 for d in counts if d >= start)
    legend = "".join(f'<i class="l{i}"></i>' for i in range(5))
    st.markdown(f'<div class="cal"><div class="cal-months">{"".join(months)}</div>'
                f'<div class="cal-grid" role="img" aria-label="Activity over the last {weeks} weeks: active on {active} days">'
                f'{"".join(cells)}</div>'
                f'<div class="cal-foot"><span>Active on {active} days in the last {weeks} weeks</span>'
                f'<span class="legend">Less&nbsp;{legend}&nbsp;More</span></div></div>', unsafe_allow_html=True)


def feature_row(items):
    """Three short highlights under the landing hero: (icon, title, detail)."""
    st.markdown('<div class="feats">' + "".join(
        f'<div class="feat"><div class="fi">{icon(i, 17)}</div><b>{html.escape(t)}</b><span>{html.escape(d)}</span></div>'
        for i, t, d in items) + "</div>", unsafe_allow_html=True)
