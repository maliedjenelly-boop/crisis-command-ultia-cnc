# -*- coding: utf-8 -*-
"""
make_charts.py — Visualisations pour la restitution (slides).
Produit 5 PNG dans outputs/ à partir du corpus.

Lancer :  python make_charts.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import analytics as A
from corpus_io import (AMBER, CORAL, GRAY, NEG, OUT_DIR, PURPLE, TEAL,
                       load_corpus, setup_utf8)

setup_utf8()

plt.rcParams.update({"font.size": 11, "axes.titlesize": 13,
                     "axes.titleweight": "bold", "figure.dpi": 130})


def _clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", alpha=0.25, lw=0.6)
    ax.set_axisbelow(True)


def _save(fig, name):
    path = os.path.join(OUT_DIR, name)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print("  ✓", name)
    return path


def chart_timeline(df, tl):
    fig, ax = plt.subplots(figsize=(10, 4.2))
    days = pd.to_datetime(tl["day"])
    ax.bar(days, tl["volume"], color=PURPLE, width=0.85)
    _clean(ax)
    top = max(float(tl["volume"].max()) * 1.35, 10)   # échelle dynamique
    ax.set_ylim(0, top)
    ax.set_title("Propagation — volume de messages par jour", pad=18)
    ax.set_ylabel("messages / jour")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))

    def vol(d):
        m = tl.loc[tl["day"].astype(str) == d, "volume"]
        return float(m.iloc[0]) if len(m) else None   # None si jour absent

    # (jour ciblé, texte, couleur, x-texte, fraction de l'échelle Y)
    notes = [
        ("2026-03-25", "Alerte précoce", AMBER, "2026-03-21", 0.30),
        ("2026-03-26", "Étincelle +\ncommuniqué CNC", CORAL, "2026-03-22", 0.92),
        ("2026-03-27", "Pic de volume", NEG, "2026-03-31", 0.92),
    ]
    for d, txt, col, tx, frac in notes:
        v = vol(d)
        if v is None:                                  # jour absent -> on saute
            continue
        ax.annotate(txt, (pd.to_datetime(d), v),
                    xytext=(pd.to_datetime(tx), top * frac),
                    ha="center", fontsize=9, color=col, fontweight="bold",
                    arrowprops=dict(arrowstyle="->", color=col, lw=1.2))
    return _save(fig, "01_timeline_volume.png")


def chart_sentiment(df, tl):
    win = tl[(tl["day"].astype(str) >= "2026-03-23")
             & (tl["day"].astype(str) <= "2026-04-02")]
    days = pd.to_datetime(win["day"])
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.bar(days, win["volume"], color="#D9D6EE", width=0.8, label="volume")
    _clean(ax)
    ax.set_ylabel("messages / jour", color=GRAY)
    ax.set_title("Sémantique — montée du sentiment négatif vs volume")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))

    ax2 = ax.twinx()
    ax2.plot(days, win["pct_neg"] * 100, color=NEG, marker="o", lw=2.2,
             label="% négatif")
    ax2.set_ylabel("% messages négatifs", color=NEG)
    ax2.set_ylim(0, 60)
    ax2.spines["top"].set_visible(False)
    ax2.tick_params(axis="y", colors=NEG)
    return _save(fig, "02_sentiment_evolution.png")


def chart_amplifiers(df):
    amp = A.top_amplifiers(df, 12).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.barh(["@" + a for a in amp.index], amp.values, color=TEAL)
    _clean(ax)
    ax.grid(axis="x", alpha=0.25, lw=0.6)
    ax.grid(axis="y", visible=False)
    ax.set_title("Acteurs — comptes les plus retweetés (têtes de pont)")
    ax.set_xlabel("nombre de retweets reçus")
    for i, v in enumerate(amp.values):
        ax.text(v + max(amp.values) * 0.01, i, f"{v:,}", va="center", fontsize=9)
    return _save(fig, "03_top_amplificateurs.png")


def chart_sdv(df, tl):
    days = pd.to_datetime(tl["day"])
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.axhspan(0, 33, color=TEAL, alpha=0.08)
    ax.axhspan(33, 66, color=AMBER, alpha=0.10)
    ax.axhspan(66, 100, color=NEG, alpha=0.10)
    ax.plot(days, tl["SDV"], color=PURPLE, lw=2.4, marker="o", ms=3)
    _clean(ax)
    ax.set_ylim(0, 105)
    ax.set_title("Score de Danger Viral (SDV) — jour par jour")
    ax.set_ylabel("SDV (0–100)")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
    for y, t in [(33, "VERT→ORANGE"), (66, "ORANGE→ROUGE")]:
        ax.axhline(y, color=GRAY, ls="--", lw=0.8, alpha=0.5)
        ax.text(days.iloc[1], y + 1, t, fontsize=8, color=GRAY)
    imax = tl["SDV"].idxmax()
    ax.annotate(f"SDV {tl.loc[imax,'SDV']:.0f} — {tl.loc[imax,'day']}",
                (days.iloc[imax], tl.loc[imax, "SDV"]),
                xytext=(days.iloc[imax], 80), ha="center", fontsize=9,
                color=NEG, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=NEG))
    return _save(fig, "04_sdv_curve.png")


def chart_network(df):
    amp = A.top_amplifiers(df, 10)
    fig, ax = plt.subplots(figsize=(7.5, 7.5))
    ax.axis("off")
    ax.set_title("Réseau d'amplification — 10 comptes les plus relayés",
                 fontsize=13, fontweight="bold")
    n = len(amp)
    ang = np.linspace(0, 2 * np.pi, n, endpoint=False)
    R = 1.0
    xs, ys = R * np.cos(ang), R * np.sin(ang)
    smax = amp.values.max()
    for x, y, v in zip(xs, ys, amp.values):
        ax.plot([0, x], [0, y], color="#C9C4E8", lw=0.5 + 3 * v / smax, zorder=1)
    ax.scatter([0], [0], s=2600, color=PURPLE, zorder=3)
    ax.text(0, 0, "Crise\nUltia×CNC", color="white", ha="center", va="center",
            fontsize=10, fontweight="bold", zorder=4)
    sizes = 600 + 2600 * amp.values / smax
    ax.scatter(xs, ys, s=sizes, color=TEAL, zorder=3, edgecolors="white", lw=1.5)
    for x, y, a, v in zip(xs, ys, amp.index, amp.values):
        ax.text(x * 1.32, y * 1.32, f"@{a}\n{v:,} RT", ha="center", va="center",
                fontsize=8.5, fontweight="bold")
    ax.set_xlim(-1.7, 1.7)
    ax.set_ylim(-1.7, 1.7)
    return _save(fig, "05_reseau_amplification.png")


def run():
    df = load_corpus()
    tl = A.sdv_daily(df)
    print("Génération des graphiques ->", OUT_DIR)
    chart_timeline(df, tl)
    chart_sentiment(df, tl)
    chart_amplifiers(df)
    chart_sdv(df, tl)
    chart_network(df)
    print("Terminé.")


if __name__ == "__main__":
    run()
