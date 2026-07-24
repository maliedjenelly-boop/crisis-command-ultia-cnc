# -*- coding: utf-8 -*-
"""
tools_riposte.py — Tools LangChain de l'agent RIPOSTE (Stratège-rédacteur).

RIPOSTE ne ré-analyse rien : il LIT les sorties de SIGNAL (etat_de_crise.json)
et NARRATIF (narratifs.json), et s'ancre sur des FAITS VÉRIFIÉS (anti-
hallucination) pour proposer une riposte neutre et factuelle.
"""
import json
import os

from langchain_core.tools import tool

from corpus_io import OUT_DIR

# --- Faits vérifiés et datés (ancrage RAG ; source : brief de crise) ----------
FAITS_VERIFIES = [
    {"date": "2026-03-26", "fait": "Propos polémiques d'Ultia en live (membre "
     "d'une commission du fonds d'aide du CNC) : favoriser ses proches, écarter "
     "des projets qualifiés « d'extrême droite »."},
    {"date": "2026-03-26", "fait": "Communiqué du CNC sur X mettant fin à ses "
     "fonctions de jurée avec effet immédiat."},
    {"date": "2026-03-26→30", "fait": "Emballement viral : quote tweets en "
     "cascade, reprise médias, accusations croisées de copinage et de "
     "cyberharcèlement."},
    {"date": "avril 2026", "fait": "Sous la pression et face à des menaces, le "
     "CNC suspend l'ensemble du fonds d'aide concerné (3 M€)."},
]


def _read(name):
    path = os.path.join(OUT_DIR, name)
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _j(o):
    return json.dumps(o, ensure_ascii=False, default=str)


@tool
def faits_verifies() -> str:
    """Faits établis, datés et vérifiables de l'affaire (à ne jamais contredire).
    À appeler avant toute rédaction pour ancrer la réponse sur le réel."""
    return _j(FAITS_VERIFIES)


@tool
def lire_etat_de_crise() -> str:
    """Lit la sortie de l'agent SIGNAL (dynamique, pics, amplificateurs, SDV,
    coordination). Renvoie un résumé. Lance d'abord agent_signal.py si absent."""
    e = _read("etat_de_crise.json")
    if e is None:
        return _j({"erreur": "etat_de_crise.json absent — lancer agent_signal.py"})
    return _j({
        "SDV": e["danger_viral"]["SDV_max"],
        "palier": e["danger_viral"]["palier"],
        "jour_pic": e["propagation"]["jour_pic_volume"],
        "volume_pic": e["propagation"]["volume_pic"],
        "top_amplifies": list(e["acteurs"]["top_amplifies"].items())[:5],
        "coordination": {k: e["coordination"][k] for k in
                         ("amplification_ratio", "repost_concentration_gini",
                          "suspicious_hashtag_clusters")},
    })


@tool
def lire_narratifs() -> str:
    """Lit la sortie de l'agent NARRATIF (camp dominant, part de voix, termes).
    Lance d'abord agent_narratif_lc.py si absent."""
    n = _read("narratifs.json")
    if n is None:
        return _j({"erreur": "narratifs.json absent — lancer agent_narratif_lc.py"})
    return _j({"camp_dominant": n["camp_dominant"],
               "part_de_voix": {k: v["part"] for k, v in n["part_de_voix"].items()
                                if isinstance(v, dict)},
               "termes": [w for w, _ in n["termes_montants"][:10]]})


@tool
def posture_recommandee() -> str:
    """Mappe le palier SDV (de SIGNAL) sur une posture de communication."""
    e = _read("etat_de_crise.json")
    palier = e["danger_viral"]["palier"] if e else "INCONNU"
    table = {
        "VERT": "Veille active : surveiller, ne pas sur-réagir, préparer des éléments.",
        "ORANGE": "Préparer : communiqué de cadrage + FAQ prêts, points de contact, "
                  "monitoring renforcé.",
        "ROUGE": "Agir : communiqué validé, réponses factuelles, signalement des "
                 "menaces (plateforme/juridique), ligne de défense unifiée.",
    }
    return _j({"palier": palier, "posture": table.get(palier, "à évaluer")})


RIPOSTE_TOOLS = [faits_verifies, lire_etat_de_crise, lire_narratifs,
                 posture_recommandee]


if __name__ == "__main__":
    import io
    import sys
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    print("Tools RIPOSTE :", [t.name for t in RIPOSTE_TOOLS])
    print("etat:", lire_etat_de_crise.invoke({})[:200])
    print("narratifs:", lire_narratifs.invoke({})[:200])
    print("posture:", posture_recommandee.invoke({}))
