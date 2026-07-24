# -*- coding: utf-8 -*-
"""
orchestrator_langgraph.py — ORCHESTRATEUR (chef de crise IA) en LangGraph.

Enchaîne les 3 agents avec un état partagé et une validation humaine :

   SIGNAL ──► NARRATIF ──► [VALIDATION humaine] ──► RIPOSTE ──► END
     │            │                                    │
  etat_de_     narratifs.json                    plan_riposte
  crise.json                                     (brouillon)

Robuste : SIGNAL et NARRATIF sont déterministes (tournent sans clé) ; RIPOSTE
rédige avec le LLM si une clé est dispo, sinon produit un gabarit hors-ligne.
Lancer :  python orchestrator_langgraph.py
"""
import os
import sys
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

import agent_signal                      # cœur déterministe SIGNAL
from agent_narratif_lc import dump_narratifs_json
from corpus_io import OUT_DIR, setup_utf8
from tools_riposte import FAITS_VERIFIES, _read

setup_utf8()


class CrisisState(TypedDict, total=False):
    etat: dict
    narratifs: dict
    validated: bool
    riposte: str


# --- Nœuds de l'orchestration -------------------------------------------------
def node_signal(state: CrisisState) -> CrisisState:
    print("\n▶ [1/4] AGENT SIGNAL — dynamique & coordination")
    etat = agent_signal.run()
    return {"etat": etat}


def node_narratif(state: CrisisState) -> CrisisState:
    print("\n▶ [2/4] AGENT NARRATIF — discours & ton")
    path, payload = dump_narratifs_json()
    print(f"   camp dominant : {payload['camp_dominant']} -> {path}")
    return {"narratifs": payload}


def node_validation(state: CrisisState) -> CrisisState:
    print("\n▶ [3/4] VALIDATION HUMAINE (point de contrôle avant riposte)")
    sdv = state["etat"]["danger_viral"]
    print(f"   SDV {sdv['SDV_max']:.0f}/100 [{sdv['palier']}] — "
          f"camp dominant : {state['narratifs']['camp_dominant']}")
    # Auto-validation si non-interactif (script/démo) ; sinon on demande.
    if os.environ.get("AUTO_VALIDATE") or not sys.stdin.isatty():
        print("   (mode non-interactif : validation auto)")
        return {"validated": True}
    try:
        ok = input("   Autoriser la génération de la riposte ? [O/n] ").strip().lower()
        validated = ok in ("", "o", "oui", "y")
    except EOFError:
        print("   (entrée indisponible : validation auto)")
        validated = True
    return {"validated": validated}


def _riposte_gabarit(state: CrisisState) -> str:
    """Riposte déterministe (sans LLM) : posture + faits + cadrage."""
    e, n = state["etat"], state["narratifs"]
    faits = "\n".join(f"- {f['date']} : {f['fait']}" for f in FAITS_VERIFIES)
    return (
        f"# Plan de riposte (GABARIT déterministe — sans LLM)\n\n"
        f"**Posture** : palier {e['danger_viral']['palier']} "
        f"(SDV {e['danger_viral']['SDV_max']:.0f}/100). Narratif à traiter en "
        f"priorité : **{n['camp_dominant']}**.\n\n"
        f"**Faits vérifiés (ancrage, à ne pas contredire)**\n{faits}\n\n"
        f"**Recommandation** : communiqué de cadrage factuel sur la procédure de "
        f"nomination/retrait, FAQ transparence, signalement des menaces. "
        f"➡ Brancher une clé LLM pour la rédaction complète des messages.\n\n"
        f"_BROUILLON — validation humaine requise avant publication._\n")


def node_riposte(state: CrisisState) -> CrisisState:
    print("\n▶ [4/4] AGENT RIPOSTE — stratégie & rédaction")
    if not state.get("validated"):
        return {"riposte": "Riposte non générée : validation humaine refusée."}
    try:
        from agent_riposte_lc import build_agent, TASK
        agent = build_agent()
        result = agent.invoke({"messages": [{"role": "user", "content": TASK}]})
        text = result["messages"][-1].content
        print("   (rédigé par le LLM)")
    except RuntimeError:
        text = _riposte_gabarit(state)
        print("   (pas de clé -> gabarit déterministe)")
    with open(os.path.join(OUT_DIR, "plan_riposte.md"), "w", encoding="utf-8") as f:
        f.write(text)
    return {"riposte": text}


def build_orchestrator():
    g = StateGraph(CrisisState)
    g.add_node("signal", node_signal)
    g.add_node("narratif", node_narratif)
    g.add_node("validation", node_validation)
    g.add_node("riposte", node_riposte)
    g.add_edge(START, "signal")
    g.add_edge("signal", "narratif")
    g.add_edge("narratif", "validation")
    g.add_edge("validation", "riposte")
    g.add_edge("riposte", END)
    return g.compile()


def run():
    print("=" * 64)
    print("  ORCHESTRATEUR DE CRISE (LangGraph) — Ultia × CNC")
    print("=" * 64)
    app = build_orchestrator()
    final = app.invoke({})
    print("\n" + "=" * 64)
    print("✓ Pipeline terminé. Sorties dans outputs/ :")
    print("   etat_de_crise.json · narratifs.json · plan_riposte.md")
    print("=" * 64)
    return final


if __name__ == "__main__":
    run()
