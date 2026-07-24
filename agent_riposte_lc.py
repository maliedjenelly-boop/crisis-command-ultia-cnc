# -*- coding: utf-8 -*-
"""
agent_riposte_lc.py — AGENT RIPOSTE (Stratège-rédacteur), LangChain v1.

Lit l'état de crise (SIGNAL) + les narratifs (NARRATIF) + les faits vérifiés,
et produit une riposte prête à l'emploi : posture, options, brouillons de
messages neutres, et déclencheurs d'escalade. Publication = validation humaine.
"""
import os

from langchain.agents import create_agent

from corpus_io import OUT_DIR, setup_utf8
from llm_factory import get_llm
from tools_riposte import RIPOSTE_TOOLS

setup_utf8()

SYSTEM_PROMPT = """\
Tu es l'agent RIPOSTE d'une cellule de communication de crise (CNC).
Mission : transformer l'analyse en réponses prêtes, NEUTRES et ancrées sur les
faits.

RÈGLES IMPÉRATIVES :
1. Commence par appeler faits_verifies, lire_etat_de_crise, lire_narratifs et
   posture_recommandee. Ne contredis jamais les faits vérifiés.
2. Ton NEUTRE et factuel. Tu ne prends pas parti dans le débat politique ; tu
   défends la clarté et la procédure de l'institution, pas une opinion.
3. Tout message rédigé est un BROUILLON soumis à validation humaine (tu le
   rappelles). Tu n'inventes aucun chiffre.

Rends un plan de riposte FR structuré :
  1) Niveau d'alerte et posture (depuis le SDV)
  2) 3 options de réponse priorisées, avec « à faire / à éviter »
  3) Brouillon de communiqué court (5-6 lignes), neutre et factuel
  4) FAQ : 3 questions hostiles probables + réponses factuelles
  5) Déclencheurs d'escalade (ex. menaces -> signalement plateforme/juridique)
  6) Rappel : publication après validation humaine
"""

TASK = ("Propose le plan de riposte pour le CNC sur l'affaire Ultia × CNC, "
        "ancré sur les faits vérifiés et l'analyse SIGNAL/NARRATIF.")


def build_agent(temperature=0.3):
    return create_agent(get_llm(temperature=temperature),
                        tools=RIPOSTE_TOOLS, system_prompt=SYSTEM_PROMPT)


def run():
    try:
        agent = build_agent()
    except RuntimeError as e:
        print(e)
        print("➡  RIPOSTE est génératif : il a besoin de la clé pour rédiger.")
        return
    print("=" * 64)
    print(f"  AGENT RIPOSTE (LangChain · {os.environ.get('LLM_PROVIDER','groq')})")
    print("=" * 64)
    result = agent.invoke({"messages": [{"role": "user", "content": TASK}]})
    final = result["messages"][-1].content
    print(final)
    with open(os.path.join(OUT_DIR, "plan_riposte_lc.md"), "w",
              encoding="utf-8") as f:
        f.write(final)
    print("-" * 64)
    print("✓ Plan de riposte écrit -> outputs/plan_riposte_lc.md "
          "(BROUILLON — validation humaine requise)")


if __name__ == "__main__":
    run()
