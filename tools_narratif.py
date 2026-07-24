# -*- coding: utf-8 -*-
"""
tools_narratif.py — Tools LangChain de l'agent NARRATIF (Discours & ton).

Mêmes garde-fous que SIGNAL : classification par lexiques explicites,
sorties vérifiables ; le LLM interprète, il n'invente pas la répartition.
"""
import json

from langchain_core.tools import tool

import analytics_text as T
from analytics_text import CAMPS
from corpus_io import load_corpus

_DF = load_corpus()


def _j(o):
    return json.dumps(o, ensure_ascii=False, default=str)


@tool
def part_de_voix_narratifs() -> str:
    """Part de voix des 3 camps (censure_liberte, copinage_argent_public,
    cyberharcelement_defense) + part hors-cadre, sur les messages on-topic
    (injection fiscale #racketfiscal exclue). À appeler en premier."""
    return _j(T.share_of_voice(_DF))


@tool
def termes_montants(n: int = 15) -> str:
    """Les n termes les plus fréquents (hors mots-vides) du débat on-topic,
    pour repérer le vocabulaire dominant et ses glissements."""
    return _j(T.top_terms(_DF, n))


@tool
def citations_camp(camp: str) -> str:
    """Citations représentatives (messages les plus engageants) d'un camp.
    camp doit valoir : 'censure_liberte', 'copinage_argent_public' ou
    'cyberharcelement_defense'."""
    if camp not in CAMPS:
        return _j({"erreur": f"camp inconnu. Valeurs: {list(CAMPS)}"})
    return _j(T.representative_tweets(_DF, camp, 3))


@tool
def evolution_sentiment() -> str:
    """Évolution du ton : jour le plus négatif, pic de négativité, et tendance
    (sert à décrire la montée d'agressivité)."""
    st = T.sentiment_timeline(_DF)
    imax = st["pct_neg"].idxmax()
    return _j({
        "jour_plus_negatif": str(st.loc[imax, "day"]),
        "pic_pct_negatif": round(float(st.loc[imax, "pct_neg"]), 3),
        "pct_negatif_moyen": round(float((st["pct_neg"] * st["n"]).sum()
                                          / st["n"].sum()), 3),
    })


NARRATIF_TOOLS = [part_de_voix_narratifs, termes_montants,
                  citations_camp, evolution_sentiment]


if __name__ == "__main__":
    import io
    import sys
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    print("Tools NARRATIF :", [t.name for t in NARRATIF_TOOLS])
    print(part_de_voix_narratifs.invoke({}))
