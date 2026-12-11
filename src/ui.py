"""Styling and small HTML building blocks for a cleaner look."""
import html

import plotly.graph_objects as go
import streamlit as st

CSS = """
<style>
.block-container {padding-top: 2rem; max-width: 1100px;}
.hero {
  background: linear-gradient(135deg, #6C63FF 0%, #A855F7 55%, #EC4899 100%);
  color: white; padding: 2.2rem 2rem; border-radius: 20px; margin-bottom: 1.5rem;
}
.hero h1 {color: white; margin: 0 0 .4rem 0; font-size: 2.3rem;}
.hero p {color: rgba(255,255,255,.92); font-size: 1.1rem; margin: 0;}
.card {
  border: 1px solid rgba(128,128,128,.25); border-radius: 16px; padding: 1.1rem 1.2rem;
  margin-bottom: .9rem; background: rgba(128,128,128,.06);
}
.card h3 {margin: 0 0 .3rem 0; font-size: 1.15rem;}
.card .muted {opacity: .75; font-size: .92rem;}
.match-card {border-left: 6px solid var(--accent); }
.big-score {font-size: 2rem; font-weight: 800; color: var(--accent);}
.chip {
  display: inline-block; padding: .18rem .65rem; border-radius: 999px; margin: .15rem .25rem .15rem 0;
  font-size: .82rem; background: rgba(108,99,255,.15); border: 1px solid rgba(108,99,255,.35);
}
.badge {text-align: center; padding: 1rem .5rem;}
.badge .icon {font-size: 2.2rem;}
.badge.locked {opacity: .35; filter: grayscale(1);}
.stat {text-align: center;}
.stat .num {font-size: 1.9rem; font-weight: 800;}
.stat .lbl {opacity: .75; font-size: .9rem;}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(title, subtitle):
    st.markdown(f'<div class="hero"><h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p></div>',
                unsafe_allow_html=True)


def chips(items):
    return "".join(f'<span class="chip">{html.escape(i)}</span>' for i in items)


def domain_card(d):
    st.markdown(
        f'<div class="card"><h3>{d["icon"]} {html.escape(d["name"])}</h3>'
        f'<div class="muted">{html.escape(d["about"])}</div>'
        f'<div style="margin-top:.5rem">{chips(d["skills"])}</div></div>',
        unsafe_allow_html=True)


def match_card(rank, d, score, reasons):
    reasons_html = "".join(f"<li>{html.escape(r)}</li>" for r in reasons) or "<li>Balanced match across quiz and tasks.</li>"
    st.markdown(
        f'<div class="card match-card" style="--accent:{d["color"]}">'
        f'<div style="display:flex;justify-content:space-between;align-items:center">'
        f'<h3>#{rank} &nbsp;{d["icon"]} {html.escape(d["name"])}</h3>'
        f'<span class="big-score">{score:.0f}%</span></div>'
        f'<ul style="margin:.3rem 0 .4rem 0">{reasons_html}</ul>'
        f'<div class="muted"><b>A day in this job:</b> {html.escape(d["day_in_life"])}</div></div>',
        unsafe_allow_html=True)


def stat(col, num, label):
    col.markdown(f'<div class="card stat"><div class="num">{num}</div><div class="lbl">{html.escape(label)}</div></div>',
                 unsafe_allow_html=True)


def badge_tile(col, b):
    cls = "badge card" + ("" if b["earned"] else " locked")
    col.markdown(f'<div class="{cls}"><div class="icon">{b["icon"]}</div><b>{html.escape(b["name"])}</b>'
                 f'<div class="muted" style="font-size:.8rem">{html.escape(b["how"])}</div></div>',
                 unsafe_allow_html=True)


def radar_chart(domains, results):
    ids = list(domains)
    names = [domains[d].get("short", domains[d]["name"]) for d in ids]
    scores = [results.get(d, {}).get("score", 0) for d in ids]
    fig = go.Figure(go.Scatterpolar(
        r=scores + scores[:1], theta=names + names[:1], fill="toself",
        line_color="#6C63FF", fillcolor="rgba(108,99,255,0.3)", name="Match %"))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100], ticksuffix="%")),
        showlegend=False, margin=dict(l=70, r=70, t=40, b=40), height=430,
        paper_bgcolor="rgba(0,0,0,0)")
    return fig
