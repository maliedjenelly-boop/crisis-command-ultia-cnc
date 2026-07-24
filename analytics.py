# -*- coding: utf-8 -*-
"""
analytics.py — Fonctions d'analyse pures (axes Acteurs / Propagation /
Coordination / Sémantique) + Score de Danger Viral (SDV).

Aucune I/O ni effet de bord : chaque fonction prend le DataFrame nettoyé
et renvoie une structure simple. Testable et réutilisable.
"""
import numpy as np
import pandas as pd

LOW_HISTORY_Q = 0.10   # seuil "compte à faible historique" (10e percentile X Posts)

# Pondérations du SDV (documentées pour le pitch)
SDV_WEIGHTS = {"vel": 0.30, "neg": 0.25, "amp": 0.15, "reach": 0.15, "coord": 0.15}


# --- helpers -----------------------------------------------------------------
def _minmax(s):
    s = pd.Series(s, dtype="float64")
    rng = s.max() - s.min()
    return (s - s.min()) / rng if rng else s * 0.0


def gini(values):
    """Indice de Gini (concentration) d'une distribution positive."""
    x = np.sort(np.asarray([v for v in values if v > 0], dtype="float64"))
    if x.size == 0:
        return 0.0
    n = x.size
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum()))


# --- AXE PROPAGATION ---------------------------------------------------------
def timeline_daily(df):
    """Volume par jour + part de négatif (pour graphiques & SDV)."""
    g = df.groupby("day")
    out = pd.DataFrame({"volume": g.size()})
    sent = g["Sentiment"].apply(lambda s: (s == "negative").mean())
    out["pct_neg"] = sent
    out["reach"] = g["Reach"].sum()
    out["amp_ratio"] = g["is_rt"].mean()
    out = out.reset_index().sort_values("day").reset_index(drop=True)
    out["accel"] = out["volume"].diff().fillna(0)
    return out


def detect_peaks(tl, k=2.0):
    """Jours de pic = volume > moyenne + k écarts-types."""
    thr = tl["volume"].mean() + k * tl["volume"].std()
    peaks = tl[tl["volume"] > thr][["day", "volume"]]
    return peaks.sort_values("volume", ascending=False).reset_index(drop=True), thr


def patient_zero(df, min_eng=1000, n=6):
    """Étincelles : 1ers messages originaux/quote, on-topic, à fort engagement."""
    cand = df[df["et"].isin(["ORIGINAL", "QUOTE"]) & df["on_topic"]
              & (df["eng"] >= min_eng)].sort_values("Date")
    cols = ["Date", "Author", "et", "X Followers", "eng", "Full Text"]
    return cand[cols].head(n).reset_index(drop=True)


# --- AXE ACTEURS -------------------------------------------------------------
def top_amplifiers(df, n=12):
    """Comptes les plus retweetés = têtes de pont de l'amplification."""
    return df["rt_target"].value_counts().head(n)


def top_emitters(df, n=12):
    """Comptes au plus gros volume de messages = 'fantassins'."""
    return df["Author"].value_counts().head(n)


# --- AXE COORDINATION --------------------------------------------------------
def coordination_report(df):
    """Faisceau de signaux de coordination (descriptif, non accusatoire)."""
    rt_counts = df["rt_target"].value_counts()
    low_hist_thr = df["X Posts"].quantile(LOW_HISTORY_Q)

    # Clusters de hashtags suspects : fréquents MAIS hors-sujet (injection)
    on_topic_tags = {"#cnc", "#ultia", "#twitch", "#cinema", "#cinéma",
                     "#subventions", "#francetv", "#scandale"}
    tags = (df["Hashtags"].dropna().astype(str)
            .str.lower().str.replace(",", " ").str.split(expand=True)
            .stack().value_counts())
    suspicious = tags[(tags >= 300) & (~tags.index.isin(on_topic_tags))]

    return {
        "amplification_ratio": float(df["is_rt"].mean()),
        "relay_emitter_ratio": float(df["is_rt"].sum()
                                     / max((~df["is_rt"]).sum(), 1)),
        "repost_concentration_gini": gini(rt_counts.values),
        "low_history_share": float((df["X Posts"] < low_hist_thr).mean()),
        "exact_copypasta_pairs": int(
            df.loc[~df["is_rt"], "message_normalizer"]
            .value_counts().gt(1).sum()),
        "suspicious_hashtag_clusters": suspicious.to_dict(),
        "top_amplified_source": rt_counts.index[0] if len(rt_counts) else None,
        "top_amplified_count": int(rt_counts.iloc[0]) if len(rt_counts) else 0,
    }


# --- SCORE DE DANGER VIRAL ---------------------------------------------------
def sdv_daily(df):
    """Calcule le SDV (0-100, relatif à la période) jour par jour.

    SDV = 100 * Σ w_i * feature_i  avec features normalisées [0,1] :
      vel   = vélocité (volume + accélération)
      neg   = part de sentiment négatif
      amp   = part de retweets (amplification)
      reach = portée cumulée
      coord = proxy de coordination (concentration des relais du jour)
    """
    tl = timeline_daily(df).copy()
    low_hist_thr = df["X Posts"].quantile(LOW_HISTORY_Q)

    # proxy coordination journalier : Gini des relais + part faible historique
    def day_coord(d):
        sub = df[df["day"] == d]
        g = gini(sub["rt_target"].value_counts().values)
        lh = (sub["X Posts"] < low_hist_thr).mean()
        return 0.6 * g + 0.4 * lh
    tl["coord_raw"] = tl["day"].apply(day_coord)

    feats = pd.DataFrame({
        "vel": _minmax(0.6 * _minmax(tl["volume"]) + 0.4 * _minmax(tl["accel"].clip(lower=0))),
        "neg": tl["pct_neg"].fillna(0),
        "amp": tl["amp_ratio"].fillna(0),
        "reach": _minmax(tl["reach"]),
        "coord": _minmax(tl["coord_raw"]),
    })
    sdv = sum(SDV_WEIGHTS[k] * feats[k] for k in SDV_WEIGHTS)
    tl["SDV"] = (100 * _minmax(sdv)).round(1)
    # sous-signal d'alerte précoce : sentiment négatif seul (indépendant du volume)
    tl["early_neg_signal"] = (100 * tl["pct_neg"].fillna(0)).round(1)
    for k in feats:
        tl[f"f_{k}"] = feats[k].round(3)
    return tl


def sdv_level(score):
    """Palier opérationnel à partir d'un score SDV."""
    if score >= 66:
        return "ROUGE"
    if score >= 33:
        return "ORANGE"
    return "VERT"
