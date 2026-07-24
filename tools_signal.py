# -*- coding: utf-8 -*-
"""
tools_signal.py — Les analyses déterministes exposées comme TOOLS LangChain.

Principe anti-hallucination : l'agent LLM ne calcule JAMAIS un chiffre lui-même,
il appelle ces outils (pandas) dont les sorties sont vérifiables sur la base.
Réutilisable : ces mêmes tools serviront aux agents NARRATIF et RIPOSTE.
"""
import json

from langchain_core.tools import tool

import analytics as A
from corpus_io import load_corpus

# Corpus chargé une seule fois et partagé par tous les tools (brique "mémoire")
_DF = load_corpus()


def _j(obj):
    return json.dumps(obj, ensure_ascii=False, default=str)


@tool
def apercu_corpus() -> str:
    """Vue d'ensemble du corpus : volume total, période, part de retweets,
    part de comptes non vérifiés, répartition du sentiment. À appeler en premier."""
    df = _DF
    return _j({
        "n_messages": int(len(df)),
        "periode": [str(df["Date"].min()), str(df["Date"].max())],
        "pct_retweets": round(float(df["is_rt"].mean()), 3),
        "pct_non_verifies": round(float((~df["X Verified"].fillna(False)).mean()), 3),
        "sentiment": df["Sentiment"].value_counts(normalize=True).round(3).to_dict(),
    })


@tool
def propagation_et_pics() -> str:
    """Dynamique de propagation : jour de pic de volume, valeur du pic,
    liste des jours de pic (au-dessus du seuil moyenne+2σ)."""
    tl = A.timeline_daily(_DF)
    peaks, thr = A.detect_peaks(tl)
    return _j({
        "jour_pic": str(tl.loc[tl["volume"].idxmax(), "day"]),
        "volume_pic": int(tl["volume"].max()),
        "seuil_pic": round(float(thr), 1),
        "jours_de_pic": [{"jour": str(r["day"]), "volume": int(r["volume"])}
                         for _, r in peaks.iterrows()],
    })


@tool
def top_amplificateurs(n: int = 10) -> str:
    """Comptes les plus retweetés (têtes de pont de l'amplification),
    avec leur nombre de retweets reçus. n = nombre de comptes à renvoyer."""
    amp = A.top_amplifiers(_DF, n)
    return _j({f"@{k}": int(v) for k, v in amp.items()})


@tool
def patient_zero() -> str:
    """Étincelle(s) de la crise : premiers messages originaux/quote on-topic
    à fort engagement (auteur, date, type, followers, engagement, extrait)."""
    pz = A.patient_zero(_DF, n=3)
    return _j([{"date": str(r["Date"]), "auteur": r["Author"], "type": r["et"],
                "followers": int(r["X Followers"] or 0),
                "engagement": int(r["eng"]), "extrait": str(r["Full Text"])[:120]}
               for _, r in pz.iterrows()])


@tool
def signaux_coordination() -> str:
    """Faisceau de signaux de coordination (DESCRIPTIF, non accusatoire) :
    part de retweets, ratio relais/émetteurs, concentration Gini des relais,
    part de comptes à faible historique, copier-coller exacts, hashtags
    hors-sujet injectés."""
    return _j(A.coordination_report(_DF))


@tool
def score_danger_viral() -> str:
    """Score de Danger Viral (SDV, 0-100) : valeur max, jour du max, palier
    (VERT/ORANGE/ROUGE) et signal d'alerte précoce (sentiment négatif qui
    monte AVANT le pic de volume)."""
    tl = A.sdv_daily(_DF)
    imax = tl["SDV"].idxmax()
    early = tl.sort_values("day")
    a = early[early["early_neg_signal"] >= 35]
    return _j({
        "SDV_max": float(tl.loc[imax, "SDV"]),
        "jour_SDV_max": str(tl.loc[imax, "day"]),
        "palier": A.sdv_level(tl.loc[imax, "SDV"]),
        "alerte_precoce": None if a.empty else {
            "jour": str(a.iloc[0]["day"]),
            "signal_sentiment_sur_100": float(a.iloc[0]["early_neg_signal"]),
            "volume_ce_jour": int(a.iloc[0]["volume"]),
        },
    })


# Liste exportée pour l'agent
SIGNAL_TOOLS = [apercu_corpus, propagation_et_pics, top_amplificateurs,
                patient_zero, signaux_coordination, score_danger_viral]


if __name__ == "__main__":
    import io
    import sys
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    print("Tools SIGNAL disponibles :", [t.name for t in SIGNAL_TOOLS])
    print("\nTest direct (sans LLM) — score_danger_viral :")
    print(score_danger_viral.invoke({}))
