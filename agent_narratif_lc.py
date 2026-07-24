# -*- coding: utf-8 -*-
"""
agent_narratif_lc.py — AGENT NARRATIF (Discours & ton), LangChain v1.

Cartographie les 3 camps, leur part de voix, le vocabulaire dominant et la
montée d'agressivité. Écrit aussi outputs/narratifs.json (structuré,
déterministe) pour alimenter l'agent RIPOSTE.
"""
import json
import os

from langchain.agents import create_agent

import analytics_text as T
from corpus_io import OUT_DIR, load_corpus, setup_utf8
from llm_factory import get_llm
from tools_narratif import NARRATIF_TOOLS

setup_utf8()

SYSTEM_PROMPT = """\
Tu es l'agent NARRATIF d'une cellule de communication de crise (CNC).
Mission : cartographier les DISCOURS et le TON de la crise Ultia × CNC.

RÈGLES :
1. Tu n'inventes aucun chiffre : tu appelles les outils et cites les valeurs.
2. Tu restes NEUTRE : tu décris les camps sans épouser aucun ; tu rappelles que
   ce sont des cadres concurrents d'interprétation des mêmes faits.
3. Les 3 camps : « censure / liberté d'expression », « copinage / argent
   public », « cyberharcèlement / défense ». Précise lequel domine.

Rends un brief FR structuré (bullet points) :
  1) Camp dominant et part de voix des 3 camps
  2) Vocabulaire dominant (termes montants) et ce qu'il révèle
  3) Une citation représentative par camp
  4) Évolution du ton (montée d'agressivité, jour le plus négatif)
  5) Lecture pour la cellule : quel narratif traiter en priorité
"""

TASK = ("Cartographie les narratifs et le ton de la crise Ultia × CNC. "
        "Appelle les outils pour chaque chiffre.")


def dump_narratifs_json(df=None):
    """Sortie structurée déterministe -> outputs/narratifs.json (pour RIPOSTE)."""
    df = load_corpus() if df is None else df
    sov = T.share_of_voice(df)
    camps = {k: v for k, v in sov.items() if not k.startswith("_") and k != "hors_cadre"}
    dominant = max(camps, key=lambda k: camps[k]["messages"])
    payload = {
        "camp_dominant": dominant,
        "part_de_voix": sov,
        "termes_montants": T.top_terms(df, 15),
        "citations": {c: T.representative_tweets(df, c, 2) for c in camps},
    }
    path = os.path.join(OUT_DIR, "narratifs.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2, default=str)
    return path, payload


def build_agent(temperature=0.2):
    return create_agent(get_llm(temperature=temperature),
                        tools=NARRATIF_TOOLS, system_prompt=SYSTEM_PROMPT)


def run():
    # 1) Toujours produire la sortie structurée (marche sans clé)
    path, payload = dump_narratifs_json()
    print(f"✓ Narratifs structurés -> {path} "
          f"(camp dominant : {payload['camp_dominant']})")

    # 2) Brief rédigé par le LLM (nécessite une clé)
    try:
        agent = build_agent()
    except RuntimeError as e:
        print(e)
        print("➡  Sortie structurée déjà écrite ci-dessus ; ajoute ta clé pour le brief.")
        return
    print("=" * 64)
    print(f"  AGENT NARRATIF (LangChain · {os.environ.get('LLM_PROVIDER','groq')})")
    print("=" * 64)
    result = agent.invoke({"messages": [{"role": "user", "content": TASK}]})
    final = result["messages"][-1].content
    print(final)
    with open(os.path.join(OUT_DIR, "brief_narratif_lc.md"), "w",
              encoding="utf-8") as f:
        f.write(final)
    print("-" * 64)
    print("✓ Brief écrit -> outputs/brief_narratif_lc.md")


if __name__ == "__main__":
    run()
