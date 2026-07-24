# -*- coding: utf-8 -*-
"""
agent_signal_lc.py — AGENT SIGNAL, version LangChain (create_agent, v1).

Architecture (les 4 briques du brief) :
  • Modèle      : LLM via llm_factory (Groq/Mistral/… provider-agnostic)
  • Outils      : SIGNAL_TOOLS (pandas déterministe, vérifiable sur la base)
  • Instructions: SYSTEM_PROMPT ci-dessous (rôle + règle de neutralité)
  • Mémoire     : le corpus chargé dans les tools

Garde-fou anti-hallucination : l'agent DOIT passer par les outils pour chaque
chiffre ; il ne calcule rien lui-même.

Lancer :  python agent_signal_lc.py
"""
import os

from langchain.agents import create_agent

from corpus_io import OUT_DIR, setup_utf8
from llm_factory import get_llm
from tools_signal import SIGNAL_TOOLS

setup_utf8()

SYSTEM_PROMPT = """\
Tu es l'agent SIGNAL d'une cellule de communication de crise mandatée par le CNC.
Mission : analyser la DYNAMIQUE virale (qui amplifie, à quelle vitesse, est-ce
coordonné ?) à partir des données X.

RÈGLES IMPÉRATIVES :
1. Tu n'inventes JAMAIS un chiffre. Pour toute donnée, tu APPELLES l'outil
   correspondant et tu cites la valeur exacte renvoyée.
2. Tu restes strictement NEUTRE : tu décris la dynamique, tu ne prends pas parti
   politiquement. Tu distingues le fait, le narratif et la dynamique.
3. Sur la coordination, tu es DESCRIPTIF, pas accusatoire (« signaux compatibles
   avec… », jamais « ce sont des bots »).

Commence toujours par apercu_corpus, puis appelle les outils utiles.
Rends un brief en français, structuré et synthétique (bullet points) :
  1) Synthèse en 3 lignes
  2) Propagation & pics
  3) Acteurs / amplificateurs
  4) Patient zéro (étincelle)
  5) Coordination (descriptif, neutre)
  6) Score de Danger Viral + alerte précoce
  7) 3 recommandations concrètes pour la cellule de crise
"""

TASK = ("Produis le brief de crise SIGNAL pour la cellule de communication "
        "du CNC sur l'affaire Ultia × CNC. Utilise les outils pour chaque chiffre.")


def build_agent(temperature=0.0):
    """Construit l'agent (modèle + outils + instructions)."""
    return create_agent(get_llm(temperature=temperature),
                        tools=SIGNAL_TOOLS, system_prompt=SYSTEM_PROMPT)


def run():
    try:
        agent = build_agent()
    except RuntimeError as e:           # clé absente -> message clair, pas un crash
        print(e)
        print("➡  En attendant, l'agent déterministe marche sans clé : "
              "python agent_signal.py")
        return

    print("=" * 64)
    print(f"  AGENT SIGNAL (LangChain · provider={os.environ.get('LLM_PROVIDER','groq')})")
    print("=" * 64)
    result = agent.invoke({"messages": [{"role": "user", "content": TASK}]})
    msgs = result["messages"]

    # Trace de la boucle agentique (tools réellement appelés)
    called = [c["name"] for m in msgs for c in getattr(m, "tool_calls", []) or []]
    print("Outils appelés :", called or "(aucun)")
    print("-" * 64)

    final = msgs[-1].content
    print(final)

    path = os.path.join(OUT_DIR, "brief_signal_lc.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(final)
    print("-" * 64)
    print(f"✓ Brief écrit -> {path}")


if __name__ == "__main__":
    run()
