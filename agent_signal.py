# -*- coding: utf-8 -*-
"""
agent_signal.py — AGENT SIGNAL (Dynamique & coordination).

Rôle : répondre à "qui amplifie, à quelle vitesse, est-ce coordonné ?"
Sortie : outputs/etat_de_crise.json (objet structuré consommé par les agents
NARRATIF et RIPOSTE) + un résumé console pour la cellule de crise.

Lancer :  python agent_signal.py
"""
import json
import os

import pandas as pd

import analytics as A
from corpus_io import OUT_DIR, load_corpus, setup_utf8

setup_utf8()


def _json_default(o):
    if isinstance(o, (pd.Timestamp,)):
        return o.isoformat()
    if hasattr(o, "item"):
        return o.item()
    return str(o)


def run(df=None):
    df = load_corpus() if df is None else df

    tl = A.sdv_daily(df)
    peaks, thr = A.detect_peaks(tl)
    pz = A.patient_zero(df)
    amp = A.top_amplifiers(df)
    emit = A.top_emitters(df)
    coord = A.coordination_report(df)

    peak_day = tl.loc[tl["SDV"].idxmax()]
    early = tl.sort_values("day")
    early_alert = early[early["early_neg_signal"] >= 35].iloc[0] \
        if (early["early_neg_signal"] >= 35).any() else None

    etat = {
        "meta": {
            "n_messages": int(len(df)),
            "periode": [str(df["Date"].min()), str(df["Date"].max())],
            "pct_retweets": round(float(df["is_rt"].mean()), 3),
            "pct_non_verifies": round(float((~df["X Verified"].fillna(False)).mean()), 3),
        },
        "propagation": {
            "jour_pic_volume": str(tl.loc[tl["volume"].idxmax(), "day"]),
            "volume_pic": int(tl["volume"].max()),
            "jours_de_pic": peaks.assign(day=peaks["day"].astype(str))
                                  .to_dict("records"),
            "seuil_pic": round(float(thr), 1),
        },
        "danger_viral": {
            "SDV_max": float(peak_day["SDV"]),
            "jour_SDV_max": str(peak_day["day"]),
            "palier": A.sdv_level(peak_day["SDV"]),
            "alerte_precoce": None if early_alert is None else {
                "jour": str(early_alert["day"]),
                "signal_sentiment": float(early_alert["early_neg_signal"]),
                "volume_ce_jour": int(early_alert["volume"]),
            },
            "courbe": [
                {"jour": str(r["day"]), "SDV": float(r["SDV"]),
                 "volume": int(r["volume"]), "pct_neg": round(float(r["pct_neg"]), 3)}
                for _, r in tl.iterrows()
            ],
        },
        "acteurs": {
            "top_amplifies": {k: int(v) for k, v in amp.items()},
            "top_emetteurs": {k: int(v) for k, v in emit.items()},
        },
        "patient_zero": [
            {"date": str(r["Date"]), "auteur": r["Author"], "type": r["et"],
             "followers": int(r["X Followers"] or 0), "engagement": int(r["eng"]),
             "extrait": str(r["Full Text"])[:120]}
            for _, r in pz.iterrows()
        ],
        "coordination": coord,
    }

    path = os.path.join(OUT_DIR, "etat_de_crise.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(etat, f, ensure_ascii=False, indent=2, default=_json_default)

    _print_summary(etat, path)
    return etat


def _print_summary(e, path):
    p, d, c = e["propagation"], e["danger_viral"], e["coordination"]
    print("=" * 64)
    print("  AGENT SIGNAL — ÉTAT DE CRISE (Ultia × CNC)")
    print("=" * 64)
    print(f"Corpus        : {e['meta']['n_messages']:,} messages | "
          f"RT {e['meta']['pct_retweets']:.0%} | "
          f"non-vérifiés {e['meta']['pct_non_verifies']:.0%}")
    print(f"Pic de volume : {p['jour_pic_volume']} ({p['volume_pic']:,} msgs/j)")
    print(f"SDV max       : {d['SDV_max']:.0f}/100  [{d['palier']}]  "
          f"le {d['jour_SDV_max']}")
    if d["alerte_precoce"]:
        a = d["alerte_precoce"]
        print(f"⚠ Alerte précoce : {a['jour']} — signal sentiment "
              f"{a['signal_sentiment']:.0f}/100 sur seulement "
              f"{a['volume_ce_jour']} msgs (AVANT le pic de volume)")
    print("-" * 64)
    print("Top amplifiés (têtes de pont) :")
    for k, v in list(e["acteurs"]["top_amplifies"].items())[:5]:
        print(f"   {v:4d} RT  @{k}")
    print("Étincelle (patient zéro) :")
    for r in e["patient_zero"][:2]:
        print(f"   {r['date']} | @{r['auteur']} ({r['type']}, "
              f"{r['followers']:,} ab.) — {r['engagement']:,} eng.")
    print("-" * 64)
    print("Coordination (descriptif) :")
    print(f"   amplification (part RT)   : {c['amplification_ratio']:.0%}")
    print(f"   ratio relais/émetteurs    : {c['relay_emitter_ratio']:.1f}x")
    print(f"   concentration relais Gini : {c['repost_concentration_gini']:.2f}")
    print(f"   copier-coller exacts      : {c['exact_copypasta_pairs']} textes "
          f"(quasi-nul = pas de copypasta de masse)")
    print(f"   hashtags hors-sujet inject.: {c['suspicious_hashtag_clusters']}")
    print("=" * 64)
    print(f"✓ État de crise écrit -> {path}")


if __name__ == "__main__":
    run()
