# -*- coding: utf-8 -*-
"""
ui.py — Système de design du dashboard (CSS global + composants).
Look « Crisis Command Center » : épuré, premium, hiérarchie claire.
"""
import streamlit as st

INK = "#211C4F"; INDIGO = "#5A40C8"; TEAL = "#1D9E75"; CORAL = "#E08A2B"
RED = "#D64550"; MUTED = "#6B6986"; FAINT = "#9A99A6"; BORDER = "#ECEAF4"
BG = "#F7F7FB"
DOT = {"VERT": TEAL, "ORANGE": CORAL, "ROUGE": RED}

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [data-testid="stAppViewContainer"], [data-testid="stSidebar"] {
  font-family:'Inter', -apple-system, sans-serif; }
[data-testid="stAppViewContainer"] { background:#F7F7FB; }
[data-testid="stMainBlockContainer"], .block-container {
  padding-top:1.1rem; padding-bottom:2.2rem; max-width:1320px; }
[data-testid="stHeader"] { background:transparent; }
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {
  visibility:hidden; height:0; }
h1, h2, h3 { color:#211C4F; font-weight:750; letter-spacing:-.015em; }
h3 { font-size:1.18rem !important; }
/* Tabs */
[data-baseweb="tab-list"] { gap:.15rem; border-bottom:1px solid #ECEAF4;
  background:transparent; }
[data-baseweb="tab"] { font-weight:600; color:#6B6986; padding:.55rem .9rem;
  font-size:.92rem; }
[data-baseweb="tab"]:hover { color:#211C4F; }
[data-baseweb="tab"][aria-selected="true"] { color:#5A40C8; }
[data-baseweb="tab-highlight"] { background:#5A40C8; height:3px;
  border-radius:3px; }
/* Metric -> carte */
[data-testid="stMetric"] { background:#fff; border:1px solid #ECEAF4;
  border-radius:14px; padding:14px 16px;
  box-shadow:0 1px 2px rgba(30,26,71,.04); }
[data-testid="stMetricLabel"] p { color:#6B6986; font-weight:600;
  font-size:.8rem; }
[data-testid="stMetricValue"] { color:#211C4F; font-weight:800;
  font-variant-numeric:tabular-nums; }
/* Boutons */
.stButton > button { border-radius:11px; font-weight:600; border:1px solid #ECEAF4;
  padding:.5rem 1.1rem; transition:transform .12s, box-shadow .12s; }
.stButton > button:hover { transform:translateY(-1px);
  box-shadow:0 6px 16px rgba(90,64,200,.16); }
.stButton > button[kind="primary"] { background:#5A40C8; border-color:#5A40C8; }
/* Cartes natives / chat / dataframe */
[data-testid="stChatMessage"] { background:#fff; border:1px solid #ECEAF4;
  border-radius:14px; }
[data-testid="stDataFrame"] { border:1px solid #ECEAF4; border-radius:12px;
  overflow:hidden; }
[data-testid="stVerticalBlockBorderWrapper"] { background:#fff;
  border:1px solid #ECEAF4 !important; border-radius:16px;
  box-shadow:0 1px 3px rgba(30,26,71,.05); }
[data-testid="stSidebar"] { background:#fff; border-right:1px solid #ECEAF4; }
[data-testid="stImage"] img { border-radius:12px; }
[data-testid="stCaptionContainer"] { color:#9A99A6; }
</style>
"""


def inject():
    st.markdown(_CSS, unsafe_allow_html=True)


def hero(title, subtitle, sdv, palier, jour_pic):
    dot = DOT.get(palier, MUTED)
    st.markdown(
        f'<div style="background:linear-gradient(120deg,#211C4F 0%,#3A2F86 100%);'
        f'border-radius:18px;padding:22px 26px;margin-bottom:16px;display:flex;'
        f'align-items:center;justify-content:space-between;flex-wrap:wrap;gap:14px;'
        f'box-shadow:0 10px 30px rgba(33,28,79,.18);">'
        f'<div><div style="color:#B9B2E8;font-size:11px;font-weight:700;'
        f'letter-spacing:.14em;text-transform:uppercase;">Cellule de '
        f'communication de crise</div>'
        f'<div style="color:#fff;font-size:27px;font-weight:800;'
        f'letter-spacing:-.02em;margin-top:5px;">{title}</div>'
        f'<div style="color:#C9C3EC;font-size:13.5px;margin-top:3px;">{subtitle}'
        f'</div></div>'
        f'<div style="background:rgba(255,255,255,.07);'
        f'border:1px solid rgba(255,255,255,.16);border-radius:14px;'
        f'padding:12px 20px;text-align:center;min-width:158px;">'
        f'<div style="color:#C9C3EC;font-size:10.5px;font-weight:700;'
        f'letter-spacing:.12em;text-transform:uppercase;">Danger viral</div>'
        f'<div style="color:#fff;font-size:31px;font-weight:800;line-height:1.1;'
        f'margin:3px 0;font-variant-numeric:tabular-nums;">{sdv:.0f}'
        f'<span style="font-size:15px;color:#9b93cf;">/100</span></div>'
        f'<div style="display:inline-flex;align-items:center;gap:7px;color:#fff;'
        f'font-size:12px;font-weight:700;"><span style="width:9px;height:9px;'
        f'border-radius:50%;background:{dot};box-shadow:0 0 0 3px {dot}40;">'
        f'</span>{palier} · pic {jour_pic}</div></div></div>',
        unsafe_allow_html=True)


def kpi(col, value, label, color, sub=""):
    col.markdown(
        f'<div style="background:#fff;border:1px solid #ECEAF4;border-radius:14px;'
        f'padding:14px 16px;box-shadow:0 1px 2px rgba(30,26,71,.04);'
        f'min-height:96px;">'
        f'<div style="color:#6B6986;font-size:11.5px;font-weight:600;'
        f'text-transform:uppercase;letter-spacing:.05em;">{label}</div>'
        f'<div style="color:{color};font-size:25px;font-weight:800;margin-top:7px;'
        f'font-variant-numeric:tabular-nums;line-height:1.1;">{value}</div>'
        f'<div style="color:#9A99A6;font-size:12px;margin-top:3px;">{sub}</div>'
        f'</div>', unsafe_allow_html=True)


def section(title, sub=""):
    extra = (f'<span style="color:#9A99A6;font-size:13px;font-weight:500;'
             f'margin-left:8px;">{sub}</span>') if sub else ""
    st.markdown(
        f'<div style="display:flex;align-items:baseline;margin:.2rem 0 .6rem;">'
        f'<span style="width:8px;height:8px;border-radius:50%;background:#5A40C8;'
        f'margin-right:10px;"></span>'
        f'<span style="font-size:1.05rem;font-weight:700;color:#211C4F;">{title}'
        f'</span>{extra}</div>', unsafe_allow_html=True)
