# -*- coding: utf-8 -*-
"""
make_sample.py — Génère un échantillon ANONYMISÉ du corpus pour le dépôt public.

Masque toute donnée personnelle : pseudos, @mentions, handles dans les URLs et
les IDs → remplacés par des identifiants factices (user_XXXX). Le texte reste
pour la démo, mais sans identifiants réels. message_normalizer est régénéré.

Sortie : sample_data/data_sample.xlsx (utilisé en fallback si aucune vraie
donnée n'est présente — cf. corpus_io.DATA_PATH).
"""
import os
import re
import unicodedata

import pandas as pd

from corpus_io import BASE_DIR, CLEAN_DATA_PATH

SRC = os.environ.get("SAMPLE_SRC", CLEAN_DATA_PATH)
N = 2000
OUT_DIR = os.path.join(BASE_DIR, "sample_data")
os.makedirs(OUT_DIR, exist_ok=True)

BASE_COLS = ["Date", "Url", "Domain", "Sentiment", "Language", "Country",
             "City Code", "Author", "City", "Expanded URLs", "Likes",
             "Comments", "Shares", "Full Text", "Gender", "Impressions",
             "Mentioned Authors", "X Author ID", "X Followers", "X Following",
             "X Reply to", "X Repost of", "X Posts", "X Verified", "Reach",
             "Engagement Type", "Hashtags", "postID", "postDate",
             "message_normalizer"]

_map = {}


def pseudo(h):
    h = str(h).strip()
    if not h or h.lower() == "nan":
        return h
    if h not in _map:
        _map[h] = f"user_{len(_map) + 1:04d}"
    return _map[h]


def repl_ats(text):
    return re.sub(r"@(\w+)", lambda m: "@" + pseudo(m.group(1)), str(text))


def repl_mentions(v):
    if pd.isna(v):
        return v
    return re.sub(r"@?([A-Za-z0-9_]+)",
                  lambda m: "@" + pseudo(m.group(1)), str(v))


def repl_url(u):
    if pd.isna(u):
        return u
    u = re.sub(r"((?:twitter|x)\.com/)([^/?\s]+)",
               lambda m: m.group(1) + pseudo(m.group(2)), str(u))
    return re.sub(r"/status(?:es)?/\d+",
                  lambda m: "/status/" + str(abs(hash(m.group(0))) % 10**12), u)


def norm(t):
    t = str(t).lower()
    t = "".join(c for c in unicodedata.normalize("NFD", t)
                if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", t).strip()


def main():
    full = pd.read_excel(SRC)
    # Échantillon STRATIFIÉ par jour : préserve la forme de la crise (le pic).
    full["_d"] = pd.to_datetime(full["Date"], errors="coerce").dt.date
    frac = min(1.0, N / max(len(full), 1))
    df = (full.groupby("_d", group_keys=False)
          .apply(lambda g: g.sample(n=max(1, round(len(g) * frac)),
                                    random_state=42))
          .reset_index(drop=True))
    df = df[[c for c in BASE_COLS if c in df.columns]].copy()  # colonnes de base

    df["Author"] = df["Author"].apply(pseudo)
    df["X Reply to"] = df["X Reply to"].apply(
        lambda x: pseudo(x) if pd.notna(x) and str(x).strip() else x)
    df["Mentioned Authors"] = df["Mentioned Authors"].apply(repl_mentions)
    for col in ("Url", "X Repost of", "Expanded URLs"):
        df[col] = df[col].apply(repl_url)
    df["Full Text"] = df["Full Text"].apply(lambda t: repl_url(repl_ats(t)))
    df["message_normalizer"] = df["Full Text"].apply(norm)
    df["X Author ID"] = df["Author"].apply(
        lambda a: "AID_" + a.split("_")[-1] if str(a).startswith("user_") else a)
    df["postID"] = [f"POST_{i:05d}" for i in range(len(df))]

    out = os.path.join(OUT_DIR, "data_sample.xlsx")
    with pd.ExcelWriter(out, engine="xlsxwriter",
                        engine_kwargs={"options": {"strings_to_urls": False}}) as w:
        df.to_excel(w, index=False)
    print(f"OK échantillon anonymisé : {df.shape[0]} lignes × {df.shape[1]} col. "
          f"| {len(_map)} pseudos -> {out}")


if __name__ == "__main__":
    main()
