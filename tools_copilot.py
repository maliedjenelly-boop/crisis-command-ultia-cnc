# -*- coding: utf-8 -*-
"""
tools_copilot.py — Outils du Crisis Copilot (agent conversationnel).

Le copilot répond aux questions de la cellule en INTERROGEANT la base via ces
outils (+ ceux de SIGNAL et NARRATIF). Anti-hallucination : tout est vérifiable.
"""
import json

from langchain_core.tools import tool

from corpus_io import load_corpus
from tools_narratif import (citations_camp, evolution_sentiment,
                            part_de_voix_narratifs, termes_montants)
from tools_signal import (apercu_corpus, patient_zero, propagation_et_pics,
                          score_danger_viral, signaux_coordination,
                          top_amplificateurs)

_DF = load_corpus()


def _j(o):
    return json.dumps(o, ensure_ascii=False, default=str)


@tool
def chercher_tweets(mot_cle: str, n: int = 5) -> str:
    """Cherche les tweets on-topic contenant un mot-clé (ou @compte) et renvoie
    les n plus engageants : auteur, date, engagement, extrait. Pour répondre à
    'qui dit quoi sur X', 'que dit-on de Y'."""
    m = _DF[_DF["message_normalizer"].str.contains(mot_cle.lower(), na=False)
            & _DF["on_topic"]].sort_values("eng", ascending=False).head(n)
    if m.empty:
        return _j({"resultat": f"aucun tweet on-topic ne contient '{mot_cle}'"})
    return _j([{"date": str(r["Date"]), "auteur": r["Author"],
                "engagement": int(r["eng"]), "extrait": str(r["Full Text"])[:160]}
               for _, r in m.iterrows()])


@tool
def activite_par_jour(jour: str) -> str:
    """Résume l'activité d'un jour (format AAAA-MM-JJ) : volume, % négatif,
    top 3 comptes amplifiés ce jour-là, et le tweet le plus engageant. Pour
    'que s'est-il passé le 8 avril ?'."""
    sub = _DF[_DF["day"].astype(str) == jour]
    if sub.empty:                      # tolérance : matcher mois-jour (toute année)
        sub = _DF[_DF["day"].astype(str).str.endswith(jour[-5:])]
    if sub.empty:
        return _j({"resultat": f"aucun message le {jour}"})
    jour = str(sub["day"].iloc[0])
    top = sub.sort_values("eng", ascending=False).iloc[0]
    return _j({
        "jour": jour, "volume": int(len(sub)),
        "pct_negatif": round(float((sub["Sentiment"] == "negative").mean()), 3),
        "top_comptes_amplifies": {k: int(v) for k, v in
                                  sub["rt_target"].value_counts().head(3).items()},
        "tweet_le_plus_engageant": {"auteur": top["Author"],
                                    "engagement": int(top["eng"]),
                                    "extrait": str(top["Full Text"])[:160]},
    })


@tool
def profil_compte(auteur: str) -> str:
    """Profil d'un compte (pseudo SANS @) : messages émis, abonnés, retweets
    reçus (influence), et rôle estimé (amplificateur / relais). Pour 'qui est
    @X ?', 'quel rôle joue X ?'."""
    auteur = auteur.lstrip("@")
    sub = _DF[_DF["Author"] == auteur]
    rt_recus = int((_DF["rt_target"] == auteur).sum())
    emis = int(len(sub))
    if emis == 0 and rt_recus == 0:
        return _j({"resultat": f"compte '{auteur}' absent du corpus"})
    foll = int(sub["X Followers"].max()) if emis else None
    role = ("tête de pont (très relayé)" if rt_recus >= 200
            else "relais à fort volume" if emis >= 50
            else "participant")
    return _j({"compte": auteur, "messages_emis": emis, "abonnes": foll,
               "retweets_recus": rt_recus, "role_estime": role})


@tool
def synthese_crise() -> str:
    """RÉUNIT les agents SIGNAL et NARRATIF en un point de situation complet :
    Score de Danger Viral + palier, jour de pic, top amplificateurs, coordination,
    camp narratif dominant + part de voix, et la posture recommandée. À appeler
    pour un bilan global : « fais le point », « résume la crise », « que doit
    faire le CNC ? »."""
    import analytics as A
    import analytics_text as T
    tl = A.sdv_daily(_DF)
    sdv = float(tl.loc[tl["SDV"].idxmax(), "SDV"])
    palier = A.sdv_level(sdv)
    sov = T.share_of_voice(_DF)
    camps = {k: v for k, v in sov.items()
             if isinstance(v, dict) and k != "hors_cadre"}
    dom = max(camps, key=lambda k: camps[k]["messages"])
    coord = A.coordination_report(_DF)
    posture = {"VERT": "veille active : surveiller, préparer des éléments",
               "ORANGE": "préparer : communiqué de cadrage + FAQ prêts",
               "ROUGE": "agir : communiqué validé, réponses factuelles, "
                        "signalement des menaces, ligne de défense unifiée"}[palier]
    return _j({
        "SDV": sdv, "palier": palier,
        "jour_pic": str(tl.loc[tl["volume"].idxmax(), "day"]),
        "top_amplificateurs": {f"@{k}": int(v) for k, v in
                               A.top_amplifiers(_DF, 5).items()},
        "coordination": {"part_retweets": coord["amplification_ratio"],
                         "concentration_gini": coord["repost_concentration_gini"]},
        "camp_dominant": dom,
        "part_de_voix": {k: v["part"] for k, v in camps.items()},
        "posture_recommandee": posture,
    })


@tool
def rediger_riposte() -> str:
    """Déclenche l'agent RIPOSTE (Mistral) pour RÉDIGER la riposte complète
    (communiqué neutre, FAQ, plan d'escalade), ancrée sur les faits vérifiés.
    À appeler uniquement quand on demande explicitement de « rédiger / proposer
    une réponse / un communiqué / la riposte »."""
    import dashboard_logic as L
    ok, text = L.generate_riposte(_DF)
    return text if ok else f"Échec de l'agent RIPOSTE : {text}"


COPILOT_TOOLS = [
    synthese_crise, rediger_riposte,                          # réunir les 3 agents
    chercher_tweets, activite_par_jour, profil_compte,        # requêtes ciblées
    apercu_corpus, propagation_et_pics, top_amplificateurs,   # SIGNAL
    patient_zero, signaux_coordination, score_danger_viral,
    part_de_voix_narratifs, termes_montants, citations_camp,  # NARRATIF
    evolution_sentiment,
]


if __name__ == "__main__":
    from corpus_io import setup_utf8
    setup_utf8()
    print("Outils copilot :", [t.name for t in COPILOT_TOOLS])
    print(profil_compte.invoke({"auteur": "SirAfuera"}))
    print(activite_par_jour.invoke({"jour": "2026-04-08"}))
