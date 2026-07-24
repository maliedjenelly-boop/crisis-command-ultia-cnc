# -*- coding: utf-8 -*-
"""
agent_copilot.py — CRISIS COPILOT (agent conversationnel, LangChain v1).

Répond en langage naturel aux questions de la cellule de crise en interrogeant
la base via des outils vérifiables. Multi-tours (garde l'historique).

Lancer (CLI) :  python agent_copilot.py "qui est SirAfuera ?"
"""
import os
import sys

from langchain.agents import create_agent

from corpus_io import setup_utf8
from llm_factory import get_llm
from tools_copilot import COPILOT_TOOLS, _DF

setup_utf8()

_PERIODE = f"{_DF['Date'].min().date()} au {_DF['Date'].max().date()}"

SYSTEM_PROMPT = f"""\
Tu es le « Crisis Copilot » de la cellule de communication du CNC, sur l'affaire
Ultia × CNC. Tu réponds aux questions de l'équipe.

Le corpus couvre la période du {_PERIODE} (toutes les dates sont en 2026 — n'utilise
jamais une autre année).

Tu peux RÉUNIR les trois agents de la cellule selon la question :
  • Pour un BILAN GLOBAL (« fais le point », « résume la crise », « que doit
    faire le CNC ? ») → appelle synthese_crise (qui combine SIGNAL + NARRATIF +
    la posture recommandée), puis réponds en synthèse structurée.
  • Pour une RÉPONSE À RÉDIGER (« propose un communiqué », « rédige la riposte »)
    → appelle rediger_riposte (agent RIPOSTE / Mistral), puis présente le résultat.
  • Pour une question CIBLÉE → utilise l'outil précis (chercher_tweets,
    activite_par_jour, profil_compte, ou une analyse SIGNAL/NARRATIF).

RÈGLES IMPÉRATIVES :
1. Tu réponds UNIQUEMENT à partir de la base, via tes outils. Tu n'inventes
   aucun chiffre ni citation. Si l'info n'est pas dans la base, dis-le.
2. Choisis le bon niveau d'outil (synthèse, riposte, ou requête ciblée).
   N'appelle rediger_riposte que si on demande explicitement une réponse à écrire.
3. Reste NEUTRE : tu décris la dynamique, tu ne prends pas parti politiquement.
4. Réponses CONCISES en français, avec les chiffres exacts renvoyés par les
   outils. Cite l'auteur/la date quand c'est utile.
"""

_AGENT = None


def get_agent(temperature=0.1):
    global _AGENT
    if _AGENT is None:
        _AGENT = create_agent(get_llm(temperature=temperature),
                              tools=COPILOT_TOOLS, system_prompt=SYSTEM_PROMPT)
    return _AGENT


def ask(question, history=None):
    """Renvoie (réponse_texte, [outils_appelés]). history = liste de
    {'role','content'} des tours précédents."""
    msgs = list(history or []) + [{"role": "user", "content": question}]
    res = get_agent().invoke({"messages": msgs})
    out = res["messages"]
    tools = [c["name"] for m in out for c in getattr(m, "tool_calls", []) or []]
    return out[-1].content, list(dict.fromkeys(tools))


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "Qui sont les comptes les plus relayés et que disent-ils ?"
    print(f"❓ {q}\n")
    try:
        answer, tools = ask(q)
        print(answer)
        print("\n🔧 outils utilisés :", ", ".join(tools) or "(aucun)")
    except RuntimeError as e:
        print(e)
        print("➡  Vérifie ta clé Mistral (python llm_factory.py).")
