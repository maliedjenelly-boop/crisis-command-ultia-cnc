# -*- coding: utf-8 -*-
"""
build_deck.py — Deck de soutenance (python-pptx, 16:9), aligné sur la grille
d'évaluation de l'animateur :
 1 storytelling+chiffres · 2 insights liés aux agents · 3 problématique répondue
 4 schéma architecture/pipeline · 5 1 slide par agent · 6 démo/output
 7 argumentaires (limites + optimisations).
Sortie : DATATHON_deck.pptx
"""
import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

OUT = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(OUT, "outputs")

INK = "211C4F"; INK2 = "2E2766"; PURPLE = "5A40C8"; TEAL = "1D9E75"
CORAL = "D85A30"; AMBER = "C77F1A"; RED = "C0392B"; GRAY = "5F5E5A"
LGRAY = "9A99A6"; WHITE = "FFFFFF"
TINT_P = "F1EFFB"; TINT_T = "E6F5EF"; TINT_C = "FBEEE7"; LINE = "E4E2EE"
SERIF = "Cambria"; SANS = "Calibri"
CENTER = PP_ALIGN.CENTER; MIDDLE = MSO_ANCHOR.MIDDLE

RATIO = {"01_timeline_volume.png": 2.425, "02_sentiment_evolution.png": 2.425,
         "03_top_amplificateurs.png": 1.983, "04_sdv_curve.png": 2.425,
         "05_reseau_amplification.png": 1.0, "sdv_gauge.png": 1.322}

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def C(h):
    return RGBColor.from_string(h)


def slide(bg=WHITE):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = C(bg)
    return s


def add_text(s, x, y, w, h, paras, size=14, color=INK, font=SANS,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, bold=False,
             italic=False, line_spacing=1.0, space_after=4):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    if isinstance(paras, (str, tuple)):
        paras = [paras]
    for i, par in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        runs = par if isinstance(par, list) else [par]
        for run in runs:
            t, o = run if isinstance(run, tuple) else (run, {})
            r = p.add_run()
            r.text = t
            fn = r.font
            fn.size = Pt(o.get("size", size))
            fn.name = o.get("font", font)
            fn.bold = o.get("bold", bold)
            fn.italic = o.get("italic", italic)
            fn.color.rgb = C(o.get("color", color))
    return tb


def rrect(s, x, y, w, h, fill, line=None, radius=0.08):
    sp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                            Inches(x), Inches(y), Inches(w), Inches(h))
    sp.fill.solid()
    sp.fill.fore_color.rgb = C(fill)
    if line:
        sp.line.color.rgb = C(line)
        sp.line.width = Pt(1)
    else:
        sp.line.fill.background()
    sp.shadow.inherit = False
    try:
        sp.adjustments[0] = radius
    except Exception:
        pass
    return sp


def oval(s, x, y, d, fill):
    sp = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y),
                            Inches(d), Inches(d))
    sp.fill.solid()
    sp.fill.fore_color.rgb = C(fill)
    sp.line.fill.background()
    sp.shadow.inherit = False
    return sp


def arrow(s, x, y, w, h, fill):
    sp = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y),
                            Inches(w), Inches(h))
    sp.fill.solid()
    sp.fill.fore_color.rgb = C(fill)
    sp.line.fill.background()
    sp.shadow.inherit = False
    return sp


def pic_fit(s, name, x, y, maxw, maxh):
    r = RATIO[name]
    w = maxw
    hh = w / r
    if hh > maxh:
        hh = maxh
        w = hh * r
    s.shapes.add_picture(os.path.join(IMG, name),
                         Inches(x + (maxw - w) / 2), Inches(y + (maxh - hh) / 2),
                         Inches(w), Inches(hh))


def title(s, txt, color=INK, y=0.5):
    add_text(s, 0.7, y, 12.0, 0.9, txt, size=27, color=color, font=SERIF,
             bold=True)


def card(s, x, y, w, h, label, body, tint, lab_color=INK):
    rrect(s, x, y, w, h, tint, radius=0.08)
    add_text(s, x + 0.25, y + 0.16, w - 0.5, 0.4, label, size=12.5,
             color=lab_color, bold=True)
    add_text(s, x + 0.25, y + 0.6, w - 0.5, h - 0.75, body, size=11.5,
             color=GRAY, line_spacing=1.05)


# ===================================================== 1. TITRE
s = slide(INK)
oval(s, 11.7, 0.8, 0.55, PURPLE)
oval(s, 12.25, 0.8, 0.55, TEAL)
add_text(s, 0.9, 1.3, 11, 0.4, "DATATHON · NEXA DIGITAL SCHOOL", size=14,
         color=TEAL, bold=True)
add_text(s, 0.9, 2.1, 11.5, 1.9,
         [[("Gérer une crise virale", {})], [("avec des agents IA", {})]],
         size=46, color=WHITE, font=SERIF, bold=True, line_spacing=1.05)
add_text(s, 0.9, 4.1, 11, 0.5, "Affaire Ultia × CNC — mars-avril 2026",
         size=20, color="CADCFC")
add_text(s, 0.9, 4.8, 11, 0.4, "Comprendre la dynamique. Outiller la riposte.",
         size=15, color=LGRAY, italic=True)
add_text(s, 0.9, 6.5, 11, 0.4,
         "Analyse · 4 agents IA (Mistral) · Orchestration · Dashboard",
         size=12, color="9b93cf")

# ===================================================== 2. STORYTELLING + CHIFFRES
s = slide(WHITE)
title(s, "Comment une phrase en live a fait plier une institution")
add_text(s, 0.7, 1.4, 12, 0.5,
         "Ultia, jurée d'une commission du CNC, tient des propos polémiques en "
         "direct. Le communiqué du CNC qui l'écarte devient viral.",
         size=13.5, color=GRAY)
stats = [("35 396", "messages", PURPLE), ("86 %", "retweets", TEAL),
         ("7 303", "pic le 27/03", CORAL), ("100/100", "Danger viral — ROUGE", RED)]
for i, (num, lab, col) in enumerate(stats):
    x = 0.7 + i * 3.0
    rrect(s, x, 2.2, 2.8, 1.7, TINT_P if col == PURPLE else
          (TINT_T if col == TEAL else TINT_C), radius=0.1)
    add_text(s, x, 2.42, 2.8, 0.85, num, size=35, color=col, font=SERIF,
             bold=True, align=CENTER)
    add_text(s, x + 0.1, 3.35, 2.6, 0.45, lab, size=12, color=GRAY, align=CENTER)
add_text(s, 0.7, 4.25, 12, 0.4,
         "91 % de comptes non vérifiés · 731 messages d'une injection hors-sujet "
         "(#racketfiscal) détectés et exclus.", size=12, color=GRAY, italic=True)
rrect(s, 0.7, 5.15, 12.0, 1.25, INK, radius=0.08)
add_text(s, 0.9, 5.15, 11.6, 1.25,
         "L'étincelle (live)   →   La réaction (communiqué CNC)   →   "
         "L'emballement (viral)   →   La capitulation (fonds 3 M€ suspendu)",
         size=14, color=WHITE, bold=True, align=CENTER, anchor=MIDDLE)

# ===================================================== 3. INSIGHTS (liés aux agents)
s = slide(WHITE)
title(s, "Insights analytiques — ce qui nourrit nos agents")
ins = [("Amplification asymétrique → agent SIGNAL",
        "86 % de retweets, 6× plus de relais que d'émetteurs, concentration "
        "Gini 0,87 : une poignée de comptes porte la vague."),
       ("Injection coordonnée → SIGNAL informe NARRATIF",
        "#racketfiscal/#carburant/#vachealait à 655 pile (731 msgs) : campagne "
        "hors-sujet détectée puis exclue de l'analyse."),
       ("Indicateur avancé → détection précoce",
        "Le Score de Danger Viral culmine le 26/03, un jour AVANT le pic de "
        "volume ; alerte dès le 25/03 (négatif élevé, faible volume)."),
       ("Récit dominant → oriente l'agent RIPOSTE",
        "« Copinage / argent public » = 42,5 % des narratifs (mesure par "
        "lexique) : c'est l'angle à traiter en priorité.")]
for i, (lab, body) in enumerate(ins):
    x = 0.7 + (i % 2) * 6.15
    y = 1.65 + (i // 2) * 1.65
    card(s, x, y, 5.85, 1.45, lab, body, TINT_P if i % 2 == 0 else TINT_T,
         lab_color=PURPLE if i % 2 == 0 else TEAL)
add_text(s, 0.7, 5.05, 12, 1.4, "", size=8)
pic_fit(s, "04_sdv_curve.png", 3.4, 5.0, 6.5, 2.3)

# ===================================================== 4. PROBLÉMATIQUE
s = slide(INK)
add_text(s, 0.9, 1.0, 11.5, 0.5, "PROBLÉMATIQUE", size=14, color=TEAL, bold=True)
add_text(s, 0.9, 1.7, 11.6, 1.8,
         "Comment outiller une cellule de crise pour comprendre un déferlement "
         "viral et y répondre — en temps réel, de façon neutre, et sans "
         "halluciner ?", size=27, color=WHITE, font=SERIF, bold=True,
         line_spacing=1.1)
add_text(s, 0.9, 3.9, 11, 0.5, "Notre réponse", size=15, color=TEAL, bold=True)
for i, (t, d) in enumerate([
        ("Comprendre", "4 agents lisent la dynamique, les narratifs et le ton."),
        ("Décider", "un Score de Danger Viral + une posture recommandée."),
        ("Agir", "une riposte rédigée, neutre, validée par un humain."),
        ("Prouver", "chaque chiffre = une requête vérifiable (anti-hallucination).")]):
    x = 0.9 + (i % 2) * 5.95
    y = 4.5 + (i // 2) * 1.1
    add_text(s, x, y, 5.7, 1.0,
             [[(t + " — ", {"bold": True, "color": WHITE, "size": 15})],
              [(d, {"color": "CADCFC", "size": 12.5})]], line_spacing=1.0)

# ===================================================== 5. ARCHITECTURE / PIPELINE
s = slide(WHITE)
title(s, "Architecture & pipeline")
add_text(s, 0.7, 1.4, 12, 0.4,
         "Couches : données déterministes (pandas) → outils → agents (LangChain) "
         "→ orchestration (LangGraph) → dashboard (Streamlit).", size=13,
         color=GRAY)
boxes = [("Corpus", "data_clean", GRAY, TINT_P), ("SIGNAL", "dynamique", TEAL, TINT_T),
         ("NARRATIF", "discours", PURPLE, TINT_P), ("Validation", "humaine", CORAL, TINT_C),
         ("RIPOSTE", "rédaction", PURPLE, TINT_P), ("Sorties", "riposte", GRAY, TINT_T)]
bw, gap, x0, by = 1.78, 0.32, 0.5, 3.5
rrect(s, x0 + bw + gap, 2.35, 3 * bw + 2 * gap, 0.7, INK, radius=0.1)
add_text(s, x0 + bw + gap, 2.35, 3 * bw + 2 * gap, 0.7,
         "Orchestrateur — cadence · état partagé", size=13, color=WHITE,
         bold=True, align=CENTER, anchor=MIDDLE)
for i, (t, d, col, tint) in enumerate(boxes):
    x = x0 + i * (bw + gap)
    rrect(s, x, by, bw, 1.05, tint, line=col, radius=0.1)
    add_text(s, x, by + 0.16, bw, 0.5, t, size=14, color=col, bold=True, align=CENTER)
    add_text(s, x, by + 0.63, bw, 0.35, d, size=10.5, color=GRAY, align=CENTER)
    if i < len(boxes) - 1:
        arrow(s, x + bw + 0.02, by + 0.42, gap - 0.04, 0.22, PURPLE)
rrect(s, 9.0, 4.95, 1.7, 0.5, INK, radius=0.25)
add_text(s, 9.0, 4.95, 1.7, 0.5, "Mistral", size=12, color=WHITE, bold=True,
         align=CENTER, anchor=MIDDLE)
add_text(s, 0.7, 5.85, 12.0, 0.9,
         "Le LLM ne calcule rien : il appelle des outils vérifiables. Le pipeline "
         "tourne hors-ligne (déterministe) ou en full LLM, avec validation humaine "
         "avant publication.", size=13, color=GRAY, italic=True)

# ===================================================== 6-9. AGENTS (1 par slide)
LLM_LINE = ("LLM : Mistral (mistral-large-latest) — gratuit, excellent en "
            "français, modèle souverain pour une institution française. Les "
            "chiffres viennent d'outils vérifiables, jamais du LLM.")


def agent_slide(letter, name, role, col, fait, repond, inputs, outputs):
    s = slide(WHITE)
    title(s, f"Agent {name}")
    oval(s, 0.7, 1.5, 0.72, col)
    add_text(s, 0.7, 1.5, 0.72, 0.72, letter, size=24, color=WHITE, font=SERIF,
             bold=True, align=CENTER, anchor=MIDDLE)
    add_text(s, 1.6, 1.55, 11, 0.7, role, size=17, color=col, font=SERIF, bold=True)
    grid = [("Ce que ça fait", fait, TINT_P, INK),
            ("À quoi ça répond", repond, TINT_T, INK),
            ("Inputs (colonnes de la base)", inputs, TINT_C, INK),
            ("Outputs", outputs, TINT_P, INK)]
    pos = [(0.7, 2.5), (6.85, 2.5), (0.7, 4.45), (6.85, 4.45)]
    for (lab, body, tint, lc), (x, y) in zip(grid, pos):
        card(s, x, y, 5.85, 1.75, lab, body, tint, lab_color=lc)
    add_text(s, 0.7, 6.5, 12.0, 0.7,
             [[("Choix du LLM — ", {"bold": True, "color": INK, "size": 12}),
               (LLM_LINE.split("LLM : ")[1], {"size": 11.5, "color": GRAY,
                                              "italic": True})]],
             line_spacing=1.0)


agent_slide("S", "SIGNAL", "Dynamique & coordination", TEAL,
            "Analyse la dynamique virale (volume, vitesse, amplificateurs, "
            "coordination) et calcule le Score de Danger Viral.",
            "Qui amplifie ? À quelle vitesse ? Est-ce coordonné ? Quel niveau "
            "de danger ?",
            "Date, Author, X Repost of, Engagement Type, Reach, Followers.",
            "Timeline + pics, patient zéro, top amplificateurs, indice de "
            "coordination (Gini), SDV + alerte précoce.")
agent_slide("N", "NARRATIF", "Discours & ton", PURPLE,
            "Cartographie les 3 camps, leur part de voix (par lexique), le "
            "vocabulaire dominant et la montée d'agressivité.",
            "Quels récits s'affrontent ? Lequel domine ? Sur quel ton ?",
            "Full Text, message_normalizer, Hashtags, Sentiment.",
            "Part de voix par camp, termes montants, courbe de sentiment, "
            "citations représentatives.")
agent_slide("R", "RIPOSTE", "Stratégie & rédaction", CORAL,
            "Transforme l'analyse en réponses prêtes (communiqué, FAQ, plan "
            "d'escalade), ancrées sur les faits vérifiés.",
            "Que répondre, comment, sans alimenter la crise ?",
            "État de crise (SIGNAL) + narratifs (NARRATIF) + faits vérifiés (RAG).",
            "Posture, communiqué neutre, FAQ anti-questions hostiles, "
            "déclencheurs d'escalade. Publication validée par un humain.")
agent_slide("C", "Crisis Copilot", "Chef d'orchestre conversationnel", INK2,
            "Répond en langage naturel ET réunit les 3 agents : selon la "
            "question, il convoque l'analyse, les narratifs ou la riposte.",
            "« Fais le point » → SIGNAL + NARRATIF · « Rédige la riposte » → "
            "RIPOSTE · « Qui est @X ? » → requête ciblée.",
            "La question + tous les outils : synthese_crise, rediger_riposte, "
            "chercher_tweets, profil_compte…",
            "Bilan, riposte ou réponse factuelle — toujours sourcés et "
            "vérifiables (zéro hallucination).")

# ===================================================== 10. DÉMO / OUTPUT
s = slide(WHITE)
title(s, "Démo & output final")
add_text(s, 0.7, 1.45, 6.0, 0.4, "Dashboard Streamlit — centre de contrôle",
         size=15, color=INK, bold=True)
for i, b in enumerate([
        "9 onglets : analyse, danger, narratifs, riposte, copilot…",
        "Génération de la riposte par Mistral, en direct, avec validation humaine.",
        "Pipeline orchestré (LangGraph) lancé en un clic.",
        "Copilot : on interroge la base en langage naturel."]):
    add_text(s, 0.8, 2.05 + i * 0.62, 6.0, 0.6,
             [[("•  ", {"color": PURPLE, "bold": True}), (b, {"color": GRAY})]],
             size=12.5)
rrect(s, 0.7, 4.7, 6.0, 1.95, TINT_T, radius=0.08)
add_text(s, 0.95, 4.9, 5.5, 0.4, "Extrait de riposte générée (Mistral)",
         size=12, color=TEAL, bold=True)
add_text(s, 0.95, 5.35, 5.5, 1.25,
         "« Le CNC rappelle que l'impartialité et la transparence sont au cœur "
         "de ses missions… Le fonds est suspendu le temps d'un audit "
         "indépendant… » (brouillon, validé avant publication)",
         size=11.5, color=GRAY, italic=True, line_spacing=1.05)
pic_fit(s, "sdv_gauge.png", 7.2, 1.7, 5.6, 2.6)
pic_fit(s, "05_reseau_amplification.png", 8.0, 4.4, 4.0, 2.7)

# ===================================================== 11. ARGUMENTAIRES
s = slide(WHITE)
title(s, "Argumentaires — limites & optimisations")
rrect(s, 0.7, 1.55, 5.85, 5.0, TINT_C, radius=0.08)
add_text(s, 0.95, 1.75, 5.4, 0.5, "Limites assumées", size=16, color=CORAL,
         font=SERIF, bold=True)
for i, b in enumerate([
        "Classification narrative par lexique = heuristique ; les camps se "
        "recouvrent (un tweet = plusieurs camps).",
        "Coût et latence du LLM par message → on échantillonne / on met en lot.",
        "Hallucination possible sur la prose → mitigée par les outils, le RAG "
        "et la validation humaine.",
        "Sentiment fourni par la base (non recalculé)."]):
    add_text(s, 0.95, 2.45 + i * 1.0, 5.4, 0.95,
             [[("•  ", {"color": CORAL, "bold": True}), (b, {"color": GRAY})]],
             size=12, line_spacing=1.05)
rrect(s, 6.8, 1.55, 5.85, 5.0, TINT_T, radius=0.08)
add_text(s, 7.05, 1.75, 5.4, 0.5, "Optimisations possibles", size=16, color=TEAL,
         font=SERIF, bold=True)
for i, b in enumerate([
        "Classification multi-label par LLM à l'échelle du corpus.",
        "Prévision du pic / de l'extinction (modèle de cascade type Hawkes).",
        "Détection de coordination par graphe (clusters de co-retweet).",
        "Veille temps réel + alertes proactives sur le Score de Danger Viral."]):
    add_text(s, 7.05, 2.45 + i * 1.0, 5.4, 0.95,
             [[("•  ", {"color": TEAL, "bold": True}), (b, {"color": GRAY})]],
             size=12, line_spacing=1.05)

# ===================================================== 12. CLOSING
s = slide(INK)
add_text(s, 0.9, 2.6, 11.6, 1.6,
         [[("Décrire avant de juger.", {})], [("Prouver, pas halluciner.", {})]],
         size=34, color=WHITE, font=SERIF, bold=True, align=CENTER,
         line_spacing=1.15)
add_text(s, 0.9, 4.7, 11.6, 0.6,
         "4 agents IA · orchestrés · ancrés sur des outils vérifiables · "
         "réutilisables sur toute crise.", size=15, color=TEAL, align=CENTER)

prs.save(os.path.join(OUT, os.environ.get("DECK_OUT", "DATATHON_deck.pptx")))
print("OK deck genere -", len(prs.slides._sldIdLst), "slides")
