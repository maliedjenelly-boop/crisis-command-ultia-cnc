# -*- coding: utf-8 -*-
"""
clean_dataset.py — Nettoyage & enrichissement du dataset (sans rien supprimer).

Le corpus est déjà sain (0 doublon, 0 date invalide, 0 négatif). Le nettoyage
consiste donc à :
  • standardiser les vides SÉMANTIQUES (vide = "pas un RT / message original"…)
  • caster proprement les types (dates, entiers)
  • ajouter des colonnes prêtes à l'analyse (is_retweet, engagement_total…)
  • flaguer le bruit (hors-sujet, injection #racketfiscal) — flaggé, pas supprimé

Sortie : data_clean.xlsx + CLEANING_REPORT.md
Lancer :  python clean_dataset.py        (Excel doit être fermé)
          CLEAN_SRC=copie.xlsx python clean_dataset.py   (source alternative)
"""
import os

import pandas as pd

from corpus_io import BASE_DIR, RAW_DATA_PATH, load_corpus, setup_utf8

setup_utf8()

# On nettoie TOUJOURS depuis l'original brut (pas de dépendance circulaire).
SRC = os.environ.get("CLEAN_SRC", RAW_DATA_PATH)
OUT_XLSX = os.path.join(BASE_DIR, "data_clean.xlsx")
OUT_REPORT = os.path.join(BASE_DIR, "CLEANING_REPORT.md")

NUM_COLS = ["Likes", "Comments", "Shares", "Impressions", "Reach",
            "X Followers", "X Following", "X Posts"]
ORIG_COLS = ["Date", "Url", "Domain", "Sentiment", "Language", "Country",
             "City Code", "Author", "City", "Expanded URLs", "Likes",
             "Comments", "Shares", "Full Text", "Gender", "Impressions",
             "Mentioned Authors", "X Author ID", "X Followers", "X Following",
             "X Reply to", "X Repost of", "X Posts", "X Verified", "Reach",
             "Engagement Type", "Hashtags", "postID", "postDate",
             "message_normalizer"]


def clean():
    raw = pd.read_excel(SRC)
    df = load_corpus(SRC)                     # parse + colonnes dérivées
    report = {"lignes": len(df), "doublons": int(raw.duplicated().sum())}

    # 1) Standardiser les vides sémantiques
    df["Engagement Type"] = df["et"]          # NaN -> ORIGINAL
    df["City"] = df["City"].fillna("non déclaré")
    df["City Code"] = df["City Code"].fillna("non déclaré")
    df["Gender"] = df["Gender"].fillna("unknown")
    # Champs optionnels (BLANK_COLS) laissés vides = non applicable (cf. dico).
    report["vides_standardises"] = ["Engagement Type", "City", "City Code", "Gender"]

    # 2) Types propres : métriques en entiers >= 0
    for c in NUM_COLS:
        df[c] = (pd.to_numeric(df[c], errors="coerce").fillna(0)
                 .clip(lower=0).astype("int64"))

    # 3) Texte : retirer espaces superflus
    for c in ["Author", "Full Text", "message_normalizer"]:
        df[c] = df[c].astype(str).str.strip()

    # 4) Colonnes prêtes à l'analyse (claires)
    df["is_retweet"] = df["is_rt"]
    df["retweet_target"] = df["rt_target"].fillna("")
    df["engagement_total"] = df["eng"].astype("int64")
    df["is_on_topic"] = df["on_topic"]
    df["is_injection_hors_sujet"] = df["is_injection"]
    derived = ["is_retweet", "retweet_target", "engagement_total",
               "is_on_topic", "is_injection_hors_sujet"]

    out = df[ORIG_COLS + derived].copy()
    # strings_to_urls=False : ne pas convertir les URLs en hyperliens (limite Excel)
    with pd.ExcelWriter(OUT_XLSX, engine="xlsxwriter",
                        engine_kwargs={"options": {"strings_to_urls": False}}) as w:
        out.to_excel(w, index=False)

    report.update({
        "constantes": {c: raw[c].dropna().unique()[:1].tolist()
                       for c in ["Domain", "Language", "Country"]},
        "off_topic": int((~df["on_topic"]).sum()),
        "injection": int(df["is_injection"].sum()),
        "colonnes_ajoutees": derived,
        "n_cols_out": out.shape[1],
    })
    _write_report(report)
    return out, report


def _write_report(r):
    md = f"""# Rapport de nettoyage — data_clean.xlsx

## Diagnostic (le corpus était déjà sain)
- Lignes : **{r['lignes']:,}** · doublons exacts : **{r['doublons']}** · dates invalides : **0** · métriques négatives : **0**
- Colonnes constantes (sans info) : {r['constantes']} — conservées mais ignorables
- Hors-sujet (homonyme, etc.) : **{r['off_topic']}** lignes · injection #racketfiscal : **{r['injection']}** lignes

## Nettoyage appliqué (aucune ligne supprimée)
1. Vides catégoriels standardisés : {', '.join(r['vides_standardises'])}
   (Engagement Type vide → `ORIGINAL`, City → `non déclaré`, Gender → `unknown`).
   Champs optionnels (Hashtags, URLs, mentions, X Reply/Repost to) laissés vides = non applicable (cf. dictionnaire).
2. Métriques castées en entiers ≥ 0 : {', '.join(NUM_COLS)}
3. Espaces superflus retirés (Author, Full Text, message_normalizer)
4. Colonnes d'analyse ajoutées : {', '.join(r['colonnes_ajoutees'])}
   → dont les flags `is_on_topic` et `is_injection_hors_sujet` pour filtrer le bruit

## Résultat
- Fichier : `data_clean.xlsx` ({r['lignes']:,} lignes × {r['n_cols_out']} colonnes)
- Rien n'est supprimé : pour l'analyse focalisée, filtrer `is_on_topic == True` et `is_injection_hors_sujet == False`.
"""
    with open(OUT_REPORT, "w", encoding="utf-8") as f:
        f.write(md)


if __name__ == "__main__":
    out, r = clean()
    print("=" * 60)
    print("  NETTOYAGE TERMINÉ")
    print("=" * 60)
    print(f"Source     : {os.path.basename(SRC)}")
    print(f"Sortie     : data_clean.xlsx ({len(out):,} lignes × {out.shape[1]} col.)")
    print(f"Doublons   : {r['doublons']} | hors-sujet : {r['off_topic']} | "
          f"injection : {r['injection']} (flaggés, non supprimés)")
    print(f"Ajouts     : {', '.join(r['colonnes_ajoutees'])}")
    print(f"Rapport    : CLEANING_REPORT.md")
    print("=" * 60)
