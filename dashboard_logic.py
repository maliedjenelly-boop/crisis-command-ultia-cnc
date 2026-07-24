# -*- coding: utf-8 -*-
"""
dashboard_logic.py — Couche logique du dashboard (pure, sans Streamlit).

Toutes les données et figures du tableau de bord sont produites ici, ce qui
rend la logique testable indépendamment de l'UI (cf. selftest()).
app.py ne fait que l'affichage.
"""
import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Circle, Wedge

import analytics as A
import analytics_text as T
from corpus_io import AMBER, CORAL, GRAY, NEG, OUT_DIR, PURPLE, TEAL, load_corpus


def load():
    return load_corpus()


# --- Données agrégées (tout picklable -> cache Streamlit friendly) ------------
def compute_all(df):
    tl = A.sdv_daily(df)
    tl["day"] = pd.to_datetime(tl["day"])
    imax = tl["SDV"].idxmax()
    early = tl.sort_values("day")
    alert = early[early["early_neg_signal"] >= 35]

    sov = T.share_of_voice(df)
    camps = {k: v for k, v in sov.items()
             if isinstance(v, dict) and k != "hors_cadre"}
    dominant = max(camps, key=lambda k: camps[k]["messages"])

    amp = A.top_amplifiers(df, 10)
    coord = A.coordination_report(df)
    sent = T.sentiment_timeline(df)
    sent["day"] = pd.to_datetime(sent["day"])

    return {
        "kpis": {
            "n_messages": int(len(df)),
            "pct_rt": float(df["is_rt"].mean()),
            "pct_nonverif": float((~df["X Verified"].fillna(False)).mean()),
            "sdv": float(tl.loc[imax, "SDV"]),
            "palier": A.sdv_level(tl.loc[imax, "SDV"]),
            "sdv_day": str(tl.loc[imax, "day"].date()),
            "jour_pic": str(tl.loc[tl["volume"].idxmax(), "day"].date()),
            "volume_pic": int(tl["volume"].max()),
            "camp_dominant": dominant.replace("_", " "),
            "camp_part": float(camps[dominant]["part"]),
            "top_amp": (amp.index[0], int(amp.iloc[0])) if len(amp) else ("-", 0),
            "alerte_jour": None if alert.empty else str(alert.iloc[0]["day"].date()),
            "n_injection": int(df["is_injection"].sum()),
        },
        "sdv": tl[["day", "SDV", "volume"]].set_index("day"),
        "sentiment": (sent.assign(**{"% négatif": (sent["pct_neg"] * 100).round(1)})
                      .set_index("day")[["% négatif"]]),
        "amplifiers": pd.DataFrame({"retweets reçus": amp.values},
                                   index=["@" + a for a in amp.index]),
        "sov": pd.DataFrame({"part (%)": [round(camps[c]["part"] * 100, 1)
                                          for c in camps]
                             + [round(sov["hors_cadre"]["part"] * 100, 1)]},
                            index=[c.replace("_", " ") for c in camps] + ["hors cadre"]),
        "coordination": coord,
        "top_terms": T.top_terms(df, 12),
    }


# --- Jauge SDV (demi-cercle) --------------------------------------------------
def gauge_fig(score, palier):
    fig, ax = plt.subplots(figsize=(4, 2.5))
    col = {"VERT": TEAL, "ORANGE": AMBER, "ROUGE": NEG}.get(palier, GRAY)
    for lo, hi, c in [(0, 33, TEAL), (33, 66, AMBER), (66, 100, NEG)]:
        ax.add_patch(Wedge((0, 0), 1.0, 180 - hi * 1.8, 180 - lo * 1.8,
                           width=0.35, facecolor=c, alpha=0.85))
    ang = math.radians(180 - score * 1.8)
    ax.plot([0, 0.85 * math.cos(ang)], [0, 0.85 * math.sin(ang)],
            color=GRAY, lw=3, zorder=5)
    ax.add_patch(Circle((0, 0), 0.06, color=GRAY, zorder=6))
    ax.text(0, -0.22, f"{score:.0f}", ha="center", fontsize=30,
            fontweight="bold", color=col)
    ax.text(0, -0.48, f"SDV — {palier}", ha="center", fontsize=12, color=col)
    ax.set_xlim(-1.15, 1.15)
    ax.set_ylim(-0.55, 1.15)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    return fig


# --- Artefacts pour l'agent RIPOSTE -------------------------------------------
def ensure_pipeline_json(df):
    """Garantit etat_de_crise.json + narratifs.json (lus par RIPOSTE)."""
    import agent_signal
    from agent_narratif_lc import dump_narratifs_json
    if not os.path.exists(os.path.join(OUT_DIR, "etat_de_crise.json")):
        agent_signal.run(df)
    if not os.path.exists(os.path.join(OUT_DIR, "narratifs.json")):
        dump_narratifs_json(df)


def ensure_pngs(df):
    """Génère les PNG annotés (timeline + réseau) s'ils manquent."""
    import make_charts
    tl = A.sdv_daily(df)
    paths = {}
    p = os.path.join(OUT_DIR, "01_timeline_volume.png")
    if not os.path.exists(p):
        make_charts.chart_timeline(df, tl)
    paths["timeline"] = p
    p = os.path.join(OUT_DIR, "05_reseau_amplification.png")
    if not os.path.exists(p):
        make_charts.chart_network(df)
    paths["reseau"] = p
    return paths


def generate_riposte(df):
    """Lance l'agent RIPOSTE (Mistral). Renvoie (ok, texte)."""
    ensure_pipeline_json(df)
    try:
        from agent_riposte_lc import build_agent, TASK
        agent = build_agent()
        res = agent.invoke({"messages": [{"role": "user", "content": TASK}]})
        text = res["messages"][-1].content
        with open(os.path.join(OUT_DIR, "plan_riposte.md"), "w",
                  encoding="utf-8") as f:
            f.write(text)
        return True, text
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


# --- Pipeline orchestré (étapes pour le dashboard) ----------------------------
def run_signal(df):
    """Étape 1 : SIGNAL (déterministe) -> etat_de_crise.json + dict."""
    import agent_signal
    return agent_signal.run(df)


def run_narratif(df):
    """Étape 2 : NARRATIF (déterministe) -> narratifs.json + dict."""
    from agent_narratif_lc import dump_narratifs_json
    _, payload = dump_narratifs_json(df)
    return payload


def copilot_ask(question, history=None):
    """Crisis Copilot : renvoie (réponse, [outils]). history = liste (role, texte)."""
    import agent_copilot
    hist = [{"role": r, "content": c} for r, c in (history or [])]
    return agent_copilot.ask(question, hist)


# --- Agents Jour 2 (prototypage sur échantillon) ------------------------------
def jours_de_pic(df, k=6):
    tl = A.timeline_daily(df)
    top = tl.sort_values("volume", ascending=False)["day"].head(k)
    return [str(d) for d in top]


def classification_echantillon(df, n=12, seed=42):
    import sample_agents as S
    return S.classer_et_evaluer(df, n=n, seed=seed)


def resume_pic(df, jour):
    import sample_agents as S
    return S.resumer_pic(df, jour)


# --- Test hors-Streamlit ------------------------------------------------------
def selftest():
    df = load()
    data = compute_all(df)
    assert data["kpis"]["n_messages"] > 0
    assert not data["sdv"].empty and not data["sov"].empty
    fig = gauge_fig(data["kpis"]["sdv"], data["kpis"]["palier"])
    fig.savefig(os.path.join(OUT_DIR, "_gauge_test.png"), bbox_inches="tight")
    print("✓ selftest OK")
    print("  KPIs:", {k: data["kpis"][k] for k in
                      ("n_messages", "sdv", "palier", "camp_dominant", "top_amp")})
    print("  frames:", {k: data[k].shape for k in
                        ("sdv", "sentiment", "amplifiers", "sov")})


if __name__ == "__main__":
    selftest()
