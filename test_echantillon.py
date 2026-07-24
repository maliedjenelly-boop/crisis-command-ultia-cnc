# -*- coding: utf-8 -*-
"""
test_echantillon.py — JOUR 2 : agents testés sur un ÉCHANTILLON + itération.

Réutilise sample_agents.classer_et_evaluer (même code que le dashboard) :
classe un échantillon reproductible, l'évalue vs la baseline lexicale, puis
résume le jour de pic.
Sorties : outputs/echantillon_classification.md · resume_pic.md

Lancer :  python test_echantillon.py
"""
import json
import os

import analytics as A
import sample_agents as S
from corpus_io import OUT_DIR, load_corpus, setup_utf8

setup_utf8()


def run():
    df = load_corpus()
    print("=" * 70)
    print("  JOUR 2 — AGENTS TESTÉS SUR UN ÉCHANTILLON")
    print("=" * 70)

    try:
        res = S.classer_et_evaluer(df)
    except Exception as e:
        print(f"❌ Agent indisponible ({type(e).__name__}: {e}).")
        print("➡  Vérifie ta clé Mistral (python llm_factory.py).")
        return

    print(f"Échantillon : {res['n']} tweets (seed=42, reproductible)\n")
    print("--- Classification des narratifs (agent vs lexique) ---")
    for r in res["rows"]:
        print(f" {r['accord']} [{r['agent']:24s}|{r['lexique']:24s}] {r['tweet'][:68]}")

    print("\n📊 ÉVALUATION (itération) :")
    print(f"   • Accord global agent/lexique      : {res['taux']:.0%} "
          f"({round(res['taux'] * res['n'])}/{res['n']})")
    print(f"   • Accord quand le lexique tranche  : {res['accord_conf']:.0%} "
          f"({res['n_conf']} tweets)  → cohérent quand la baseline est sûre")
    print(f"   • Tweets récupérés par l'agent     : {res['recup']} "
          f"(lexique='hors_cadre' mais agent trouve un camp)")
    print("   → Enseignement : le LLM capte le contexte que les mots-clés ratent ;")
    print("     les camps se recouvrent → mono-label lossy, itérer en multi-label.")

    tl = A.timeline_daily(df)
    jour = str(tl.loc[tl["volume"].idxmax(), "day"])
    print(f"\n--- Résumé du pic ({jour}) ---")
    resume, n_tw = S.resumer_pic(df, jour)
    print(resume)

    # --- Sauvegardes ---------------------------------------------------------
    md = [f"# Test échantillon — classification ({res['n']} tweets, seed 42)",
          f"\n- Accord global agent/lexique : **{res['taux']:.0%}**",
          f"- Accord quand le lexique tranche : **{res['accord_conf']:.0%}** "
          f"({res['n_conf']} tweets)",
          f"- Tweets récupérés par l'agent : **{res['recup']}**",
          "\n*Le lexique est une baseline keyword, pas la vérité terrain : la "
          "divergence sert à repérer les cas ambigus et à itérer.*\n",
          "| accord | agent | lexique | tweet | justif |",
          "|---|---|---|---|---|"]
    for r in res["rows"]:
        md.append(f"| {r['accord']} | {r['agent']} | {r['lexique']} | "
                  f"{r['tweet']} | {r['justif']} |")
    with open(os.path.join(OUT_DIR, "echantillon_classification.md"), "w",
              encoding="utf-8") as f:
        f.write("\n".join(md))
    with open(os.path.join(OUT_DIR, "resume_pic.md"), "w", encoding="utf-8") as f:
        f.write(f"# Résumé du pic {jour} ({n_tw} tweets)\n\n{resume}\n")
    with open(os.path.join(OUT_DIR, "echantillon_classification.json"), "w",
              encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 70)
    print("✓ Sorties : outputs/echantillon_classification.md · resume_pic.md")
    print("=" * 70)


if __name__ == "__main__":
    run()
