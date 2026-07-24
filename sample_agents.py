# -*- coding: utf-8 -*-
"""
sample_agents.py — Agents de prototypage (Jour 2), testables sur un échantillon.

Deux tâches concrètes citées par le brief :
  • classer_narratifs : classe chaque tweet d'un échantillon dans un camp
  • resumer_pic       : résume un pic de volume (jour donné)

Ces agents s'appuient sur le LLM (Mistral) ; on les valide sur un petit
échantillon pour itérer avant de passer à l'échelle (cf. test_echantillon.py).
"""
import json
import re

import analytics_text as T
from llm_factory import get_llm

CAMPS_LIST = list(T.CAMPS.keys()) + ["hors_cadre"]


def _extract_json(text):
    """Parse tolérant : retire les ``` et isole le tableau/objet JSON."""
    text = re.sub(r"```(?:json)?", "", text).strip().strip("`")
    m = re.search(r"\[.*\]", text, re.S)
    return json.loads(m.group(0) if m else text)


def classer_narratifs(tweets, temperature=0.0):
    """Classe chaque tweet dans un camp. Renvoie [{i, camp, justification}]."""
    llm = get_llm(temperature=temperature)
    enum = "\n".join(f"{i + 1}. {str(t)[:240]}" for i, t in enumerate(tweets))
    prompt = (
        "Tu es un analyste NEUTRE de la crise Ultia × CNC. Classe chaque tweet "
        f"dans UN seul camp parmi : {CAMPS_LIST}.\n"
        "- censure_liberte : défense d'Ultia au nom de la liberté d'expression / "
        "accusation de censure\n"
        "- copinage_argent_public : favoritisme, argent public, transparence\n"
        "- cyberharcelement_defense : harcèlement, meute, menaces, soutien\n"
        "- hors_cadre : aucun des trois\n\n"
        "Réponds UNIQUEMENT un JSON : liste d'objets "
        '{"i": <numéro>, "camp": "<camp>", "justification": "<6 mots max>"}.\n\n'
        f"Tweets :\n{enum}")
    return _extract_json(llm.invoke(prompt).content)


def resumer_pic(df, jour, max_tweets=25, temperature=0.2):
    """Résumé NEUTRE d'un pic : tweets les + engageants du jour donné."""
    sub = df[(df["day"].astype(str) == jour) & df["on_topic"]
             & ~df["is_injection"]].sort_values("eng", ascending=False).head(max_tweets)
    lignes = [f"- (@{r['Author']}, {int(r['eng'])} eng) {str(r['Full Text'])[:200]}"
              for _, r in sub.iterrows()]
    prompt = (
        f"Voici les tweets les plus engageants du pic du {jour} (crise Ultia × CNC). "
        "Rédige un résumé NEUTRE en 5 puces : (1) ce qui s'est passé, (2) narratifs "
        "dominants, (3) comptes clés, (4) ton général, (5) point de vigilance pour la "
        "cellule. Décris, ne juge pas ; pas d'opinion politique.\n\n"
        + "\n".join(lignes))
    return get_llm(temperature=temperature).invoke(prompt).content, len(sub)


def tirer_echantillon(df, n=12, seed=42):
    """Échantillon reproductible de tweets on-topic à contenu substantiel."""
    base = df[df["on_topic"] & ~df["is_injection"]
              & df["et"].isin(["ORIGINAL", "QUOTE"])]
    base = base[base["Full Text"].astype(str).str.len() > 40]
    return base.sample(min(n, len(base)), random_state=seed)


def classer_et_evaluer(df, n=12, seed=42):
    """Classe un échantillon et l'évalue vs la baseline lexicale.
    Renvoie {rows, n, taux, accord_conf, n_conf, recup} — réutilisé par le CLI
    et le dashboard."""
    sample = tirer_echantillon(df, n, seed)
    preds = classer_narratifs(sample["Full Text"].astype(str).tolist())
    classed = T.classify_camps(sample)
    rows, accords = [], 0
    for i, (idx, r) in enumerate(sample.iterrows(), start=1):
        pred = next((p for p in preds if int(p.get("i", -1)) == i), {})
        camp = pred.get("camp", "?")
        lex = [c for c in T.CAMPS if classed.loc[idx, c]]
        ok = (camp in lex) if lex else (camp == "hors_cadre")
        accords += ok
        rows.append({"accord": "✓" if ok else "✗", "agent": camp,
                     "lexique": "+".join(lex) or "hors_cadre",
                     "tweet": str(r["Full Text"])[:90].replace("\n", " "),
                     "justif": pred.get("justification", "")})
    conf = [x for x in rows if x["lexique"] != "hors_cadre"]
    recup = [x for x in rows if x["lexique"] == "hors_cadre"
             and x["agent"] != "hors_cadre"]
    return {"rows": rows, "n": len(rows), "taux": accords / len(rows),
            "accord_conf": (sum(x["accord"] == "✓" for x in conf) / len(conf)
                            if conf else 0.0),
            "n_conf": len(conf), "recup": len(recup)}
