# -*- coding: utf-8 -*-
"""
analytics_text.py — Analyse des discours & du ton (axes Narratifs + Sémantique).

Approche DÉTERMINISTE et transparente : classification des 3 camps par lexiques
(règles explicites, vérifiables), part de voix, termes montants, citations
représentatives. Le LLM (agent NARRATIF) ne fait qu'interpréter/nuancer ces
sorties — il n'invente pas la répartition.

Le texte de `message_normalizer` est déjà en minuscules et sans accents :
les lexiques sont donc écrits sans accents.
"""
import re
from collections import Counter

import pandas as pd

# --- Les 3 camps du brief, décrits par leur vocabulaire (neutre, descriptif) ---
CAMPS = {
    "censure_liberte": [
        "censure", "censurer", "liberte d expression", "liberte dexpression",
        "baillonner", "baillon", "pensee unique", "delit d opinion",
        "chasse aux sorcieres", "cancel", "muselle", "museler", "totalitaire",
        "dictature", "epuration", "liste noire", "blackliste", "exclure",
    ],
    "copinage_argent_public": [
        "copinage", "copain", "favoritisme", "favoriser", "conflit d interet",
        "juge et partie", "argent public", "contribuable", "subvention",
        "fonds public", "nepotisme", "entre soi", "clientelisme", "passe droit",
        "transparence", "gabegie", "millions", "clan",
    ],
    "cyberharcelement_defense": [
        "harcelement", "cyberharcelement", "harceler", "meute", "raid",
        "lynchage", "lyncher", "menace", "intimidation", "soutien", "soutenir",
        "courage", "victime", "sexisme", "misogynie", "haine", "deferlement",
        "signaler",
    ],
}

_STOP = set("""le la les un une des de du d et a au aux en pour par sur que qui ne
pas plus se sa son ses ce cette c est il elle on nous vous ils elles je tu me te
y dans avec sans mais ou donc or ni car ça ca cela tout tous toute toutes leur
leurs mon ma mes ton ta tes notre votre vos rt via fr the to of and is it pas ne
plus tres bien fait faire dit dire vont ont est sont etre cnc""".split())


def _narrative_base(df):
    """Messages on-topic hors injection fiscale (campagne #racketfiscal exclue)."""
    return df[df["on_topic"] & ~df.get("is_injection", False)]


def classify_camps(df):
    """Tague chaque message on-topic à un ou plusieurs camps (présence lexicale)."""
    sub = _narrative_base(df).copy()
    txt = sub["message_normalizer"].astype(str)
    for camp, words in CAMPS.items():
        pat = "|".join(re.escape(w) for w in words)
        sub[camp] = txt.str.contains(pat, na=False)
    return sub


def share_of_voice(df):
    """Part de voix de chaque camp (un message peut compter dans plusieurs)."""
    sub = classify_camps(df)
    n = len(sub)
    res = {}
    for camp in CAMPS:
        c = int(sub[camp].sum())
        res[camp] = {"messages": c, "part": round(c / n, 3) if n else 0.0}
    aucun = int((~sub[list(CAMPS)].any(axis=1)).sum())
    res["hors_cadre"] = {"messages": aucun,
                         "part": round(aucun / n, 3) if n else 0.0}
    res["_base_on_topic"] = n
    return res


def top_terms(df, n=15):
    """Termes les plus fréquents (hors mots-vides) dans les messages on-topic."""
    sub = _narrative_base(df)
    cnt = Counter()
    for t in sub["message_normalizer"].astype(str):
        for w in re.findall(r"[a-z]{3,}", t):
            if w not in _STOP:
                cnt[w] += 1
    return cnt.most_common(n)


def representative_tweets(df, camp, n=3):
    """Messages les plus engageants d'un camp (originaux/quote) = citations."""
    sub = classify_camps(df)
    sel = sub[sub[camp] & sub["et"].isin(["ORIGINAL", "QUOTE"])]
    sel = sel.sort_values("eng", ascending=False).head(n)
    return [{"auteur": r["Author"], "engagement": int(r["eng"]),
             "extrait": str(r["Full Text"])[:160]} for _, r in sel.iterrows()]


def sentiment_timeline(df):
    """Répartition du sentiment par jour (pour la courbe d'agressivité)."""
    g = df.groupby("day")["Sentiment"]
    out = pd.DataFrame({
        "pct_neg": g.apply(lambda s: (s == "negative").mean()),
        "pct_pos": g.apply(lambda s: (s == "positive").mean()),
        "n": g.size(),
    }).reset_index()
    return out
