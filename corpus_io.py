# -*- coding: utf-8 -*-
"""
corpus_io.py — Chargement & nettoyage du corpus X (affaire Ultia x CNC).
Brique "Mémoire / accès aux tweets" commune à tous les agents.

Réutilisable : pour une autre crise, ne changer que DATA_PATH et les
mots-clés ON_TOPIC.
"""
import os
import re
import sys

import pandas as pd


def setup_utf8():
    """Force la sortie console en UTF-8 (Windows). Idempotent : reconfigure le
    flux existant sans créer de wrapper (évite la fermeture du buffer)."""
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


# --- Chemins -----------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DATA_PATH = os.path.join(BASE_DIR, "Dataset", "Dataset", "data.xlsx")
CLEAN_DATA_PATH = os.path.join(BASE_DIR, "data_clean.xlsx")
SAMPLE_DATA_PATH = os.path.join(BASE_DIR, "sample_data", "data_sample.xlsx")
# Priorité : fichier nettoyé > original brut > échantillon anonymisé (démo/clone).
DATA_PATH = next((p for p in (CLEAN_DATA_PATH, RAW_DATA_PATH, SAMPLE_DATA_PATH)
                  if os.path.exists(p)), CLEAN_DATA_PATH)
OUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

# --- Palette (alignée sur la charte du brief) --------------------------------
PURPLE, TEAL, CORAL = "#5A40C8", "#1D9E75", "#D85A30"
GRAY, NEG, AMBER = "#5F5E5A", "#D9534F", "#EF9F27"

# --- Configuration crise (la seule partie à adapter par crise) ---------------
ON_TOPIC_KW = ["ultia", "cnc"]          # mots-clés du sujet
INSTITUTION = "LeCNC"                    # compte de l'institution ciblée
INJECTION_KW = ["racketfiscal", "vachealait", "carburant", "diesel"]  # campagne greffée

_RT_RE = re.compile(r"twitter\.com/([^/]+)/status", re.I)


def _rt_target(url):
    """Extrait le pseudo de l'auteur retweeté depuis l'URL 'X Repost of'."""
    m = _RT_RE.search(str(url))
    return m.group(1) if m else None


def load_corpus(path=DATA_PATH):
    """Charge le corpus et ajoute les colonnes dérivées utilisées partout."""
    df = pd.read_excel(path)

    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df = df.dropna(subset=["Date"]).sort_values("Date").reset_index(drop=True)

    # Nature du message : NaN = message original (1er maillon de la chaîne)
    df["et"] = df["Engagement Type"].fillna("ORIGINAL").str.upper()
    df["is_rt"] = df["et"].eq("RETWEET")

    # Auteur retweeté (cible de l'amplification)
    df["rt_target"] = df["X Repost of"].apply(_rt_target)

    # Engagement consolidé du post
    for c in ["Likes", "Shares", "Comments", "Reach", "Impressions"]:
        df[c] = pd.to_numeric(df.get(c), errors="coerce").fillna(0)
    df["eng"] = df["Likes"] + df["Shares"] + df["Comments"]

    # Granularités temporelles
    df["day"] = df["Date"].dt.date
    df["hour"] = df["Date"].dt.floor("h")

    # Pertinence sujet (filtre du bruit homonyme)
    norm = df["message_normalizer"].astype(str).str.lower()
    tags = df["Hashtags"].astype(str).str.lower()
    mask = False
    for kw in ON_TOPIC_KW:
        mask = mask | norm.str.contains(kw, na=False)
    df["on_topic"] = mask | df["Author"].eq(INSTITUTION)

    # Injection hors-sujet (campagne fiscale #racketfiscal greffée sur le trend).
    # Flaggée, pas supprimée : SIGNAL la signale, NARRATIF l'exclut de l'analyse.
    inj = "|".join(INJECTION_KW)
    df["is_injection"] = (norm.str.contains(inj, na=False)
                          | tags.str.contains(inj, na=False))

    return df


if __name__ == "__main__":
    d = load_corpus()
    print(f"Corpus chargé : {len(d):,} messages | "
          f"{d['Date'].min()} -> {d['Date'].max()}")
    print(f"On-topic : {d['on_topic'].mean():.0%} | RT : {d['is_rt'].mean():.0%}")
