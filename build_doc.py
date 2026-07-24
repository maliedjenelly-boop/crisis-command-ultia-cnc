# -*- coding: utf-8 -*-
"""
build_doc.py — Génère GUIDE_PROJET.docx : guide pédagogique complet du projet,
de la base de données à l'application Streamlit. (python-docx, pas de Node)
"""
import os

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Inches, Pt, RGBColor

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, "outputs")
INDIGO = RGBColor(0x5A, 0x40, 0xC8)
INK = RGBColor(0x21, 0x1C, 0x4F)
TEAL = RGBColor(0x1D, 0x9E, 0x75)
GRAY = RGBColor(0x5F, 0x5E, 0x5A)

doc = Document()

# Police par défaut
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)
for hid, color, sz in [("Heading 1", INDIGO, 17), ("Heading 2", INK, 13.5),
                       ("Heading 3", TEAL, 11.5)]:
    s = doc.styles[hid]
    s.font.name = "Calibri"
    s.font.color.rgb = color
    s.font.size = Pt(sz)


def p(text="", size=11, bold=False, italic=False, color=None, align=None,
      after=6):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(after)
    if align:
        par.alignment = align
    r = par.add_run(text)
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    if color:
        r.font.color.rgb = color
    return par


def bullets(items):
    for it in items:
        par = doc.add_paragraph(style="List Bullet")
        par.paragraph_format.space_after = Pt(2)
        if isinstance(it, tuple):
            r = par.add_run(it[0]); r.bold = True
            par.add_run(it[1])
        else:
            par.add_run(it)


def numbered(items):
    for it in items:
        doc.add_paragraph(it, style="List Number")


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    try:
        t.style = "Light Grid Accent 1"
    except KeyError:
        t.style = "Table Grid"
    for i, h in enumerate(t.rows[0].cells):
        run = h.paragraphs[0].add_run(headers[i])
        run.bold = True
        run.font.size = Pt(10)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].paragraphs[0].add_run(str(val)).font.size = Pt(10)
    if widths:
        for i, w in enumerate(widths):
            for c in t.columns[i].cells:
                c.width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


def image(name, width=6.3, caption=None):
    path = os.path.join(IMG, name)
    if os.path.exists(path):
        doc.add_picture(path, width=Inches(width))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        if caption:
            p(caption, size=9, italic=True, color=GRAY,
              align=WD_ALIGN_PARAGRAPH.CENTER, after=10)


def add_toc():
    par = doc.add_paragraph()
    run = par.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-2" \\h \\z \\u'
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = "Clic droit → « Mettre à jour les champs » pour générer le sommaire."
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end")
    for e in (f1, instr, f2, t, f3):
        run._r.append(e)


# ============================================================ PAGE DE GARDE
t = p("GUIDE DU PROJET", size=30, bold=True, color=INDIGO,
      align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
p("De la base de données à l'application Streamlit", size=15, color=INK,
  align=WD_ALIGN_PARAGRAPH.CENTER, after=18)
p("Datathon Nexa Digital School — « Gérer une crise virale avec des agents IA »",
  size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
p("Cas réel : l'affaire Ultia × CNC (mars–avril 2026)", size=12, color=GRAY,
  align=WD_ALIGN_PARAGRAPH.CENTER, after=24)
p("Document de référence pour l'équipe — comprendre, expliquer, pitcher.",
  size=11, italic=True, color=GRAY, align=WD_ALIGN_PARAGRAPH.CENTER)

doc.add_heading("Sommaire", level=1)
add_toc()
doc.add_page_break()

# ============================================================ 1. CONTEXTE
doc.add_heading("1. Le contexte — l'affaire Ultia × CNC", level=1)
p("Le CNC (Centre national du cinéma et de l'image animée) finance la création : "
  "cinéma, et désormais YouTube / TikTok / Twitch. La streameuse Ultia, jurée d'une "
  "commission d'aides, tient des propos polémiques en direct (favoriser ses proches, "
  "écarter des projets qualifiés « d'extrême droite »). Le CNC publie un communiqué "
  "sur X et met fin à ses fonctions avec effet immédiat. Le tweet devient viral : "
  "camps qui s'affrontent, quote tweets en cascade, médias qui relaient, accusations "
  "de cyberharcèlement. Sous la pression et face à des menaces, le CNC finit par "
  "suspendre un fonds d'aide de 3 M€.")

doc.add_heading("Le piège à éviter : 3 niveaux à distinguer", level=2)
p("Ce n'est PAS un cas de fausse information : les faits de départ sont vrais. "
  "Toute l'analyse consiste à ne pas confondre :")
bullets([
    ("Le fait — ", "les propos en live, le communiqué du CNC. Vérifiable, daté."),
    ("Le narratif — ", "l'interprétation de chaque camp : « censure » vs "
     "« copinage » vs « cyberharcèlement »."),
    ("La dynamique — ", "qui amplifie, comment, à quelle vitesse. C'est le cœur "
     "de l'analyse."),
])
p("Règle d'or : décrire avant de juger. Le ton reste neutre — c'est de l'analyse "
  "de dynamique, pas un débat politique.", italic=True, color=GRAY)

doc.add_heading("Notre mission", level=2)
bullets([
    "Comprendre et expliquer ce qui se passe sur X (qui a lancé / amplifié, "
    "comment, pourquoi ça a pris, depuis quand, à quelle vitesse).",
    "Imaginer des réponses concrètes, automatisables par des agents IA et "
    "réutilisables pour d'autres crises.",
    "Construire et orchestrer 2-3 agents qui travaillent ensemble, avec une démo.",
])

# ============================================================ 2. BASE DE DONNÉES
doc.add_page_break()
doc.add_heading("2. La base de données", level=1)
p("Le corpus fourni est un export de messages X (Twitter) — fichier data.xlsx — "
  "accompagné d'un dictionnaire des colonnes (dictionnaire_bdd.xlsx).")
bullets([
    ("Volume : ", "35 396 messages, du 19 mars au 1ᵉʳ mai 2026, 100 % en français."),
    ("Composition : ", "86 % de retweets, 10 % de réponses, 2 % de quotes, 2 % de "
     "messages originaux."),
    ("Comptes : ", "91 % de comptes non vérifiés (la vague est portée par la masse, "
     "pas par les officiels)."),
])

doc.add_heading("Les colonnes clés", level=2)
table(["Colonne", "Signification"], [
    ["Date", "Date et heure du message"],
    ["Author", "Pseudo de l'auteur"],
    ["Full Text", "Contenu du message"],
    ["Sentiment", "Tonalité (negative / neutral / positive)"],
    ["Likes / Shares / Comments", "Engagement reçu"],
    ["X Followers", "Abonnés du compte au moment du message"],
    ["X Repost of", "Auteur retweeté (vide = pas un retweet)"],
    ["Engagement Type", "retweet / reply / quote / vide = message original"],
    ["Hashtags", "Hashtags du message"],
    ["message_normalizer", "Texte nettoyé (minuscules, sans accents)"],
], widths=[2.1, 4.2])

doc.add_heading("Le nettoyage : data_clean.xlsx", level=2)
p("Bonne surprise : le corpus était déjà sain (0 doublon, 0 date invalide, 0 "
  "valeur négative). « Nettoyer » a donc consisté à fiabiliser et enrichir, sans "
  "supprimer une seule ligne :")
bullets([
    "Standardiser les vides catégoriels (Engagement Type vide → ORIGINAL, etc.).",
    "Caster les métriques en entiers positifs.",
    "Ajouter des colonnes prêtes à l'analyse : is_retweet, retweet_target, "
    "engagement_total, is_on_topic, is_injection_hors_sujet.",
])
p("Tout le projet lit ensuite ce fichier nettoyé (script : clean_dataset.py).",
  italic=True, color=GRAY)

# ============================================================ 3. ARCHITECTURE
doc.add_page_break()
doc.add_heading("3. L'architecture du projet", level=1)
p("Principe directeur : une séparation en couches, chaque fichier ayant une seule "
  "responsabilité. Les chiffres sont calculés de façon déterministe (pandas) ; le "
  "LLM ne fait que raisonner et rédiger. C'est la garantie anti-hallucination.")
p("Chaîne de traitement :", bold=True)
p("data_clean.xlsx  →  corpus_io  →  analytics / analytics_text  →  tools_*  →  "
  "agents (LangChain)  →  orchestrator (LangGraph)  →  dashboard (Streamlit)",
  italic=True, color=INK)

doc.add_heading("Les fichiers et leur rôle", level=2)
table(["Fichier", "Rôle"], [
    ["corpus_io.py", "Chargement + nettoyage + colonnes dérivées"],
    ["analytics.py", "Analyses chiffrées : pics, SDV, amplificateurs, coordination"],
    ["analytics_text.py", "Narratifs (3 camps), part de voix, sentiment, termes"],
    ["tools_*.py", "Analyses exposées comme outils LangChain"],
    ["agent_signal/narratif/riposte_lc.py", "Les 3 agents (LangChain)"],
    ["sample_agents.py / test_echantillon.py", "Agents Jour 2 + test sur échantillon"],
    ["tools_copilot.py / agent_copilot.py", "Le Crisis Copilot (chat)"],
    ["orchestrator_langgraph.py", "Orchestration des agents (LangGraph)"],
    ["llm_factory.py", "Choix du LLM (Mistral par défaut)"],
    ["dashboard_logic.py / app.py / ui.py", "Le tableau de bord Streamlit"],
    ["make_charts.py / build_deck.py", "Graphiques + deck de restitution"],
], widths=[2.6, 3.7])

# ============================================================ 4. ANALYSES
doc.add_page_break()
doc.add_heading("4. Les analyses descriptives (les 5 axes)", level=1)

doc.add_heading("Axe 1 — Acteurs", level=2)
bullets([
    "Cible institutionnelle : @LeCNC.",
    "Têtes de pont (les plus retweetés) : @SirAfuera (1 852 RT), @LeDindonFiscal, "
    "@ojim_france, @jon_delorraine, @anatolium.",
    "« Fantassins » : des comptes anonymes à très fort volume de messages.",
])
image("03_top_amplificateurs.png", caption="Les comptes les plus retweetés.")

doc.add_heading("Axe 2 — Narratifs", level=2)
p("Trois cadres concurrents d'interprétation des mêmes faits, avec leur part de "
  "voix estimée par lexique (voir l'encadré ci-dessous) :")
bullets([
    ("Copinage / argent public — ", "42,5 % (le récit dominant)."),
    ("Cyberharcèlement / défense — ", "23,5 %."),
    ("Censure / liberté d'expression — ", "1,6 %."),
])
note = p("", after=8)
r = note.add_run("Comment c'est calculé — ")
r.bold = True
r.font.color.rgb = INDIGO
note.add_run(
    "ces parts de voix ne figurent PAS dans la base : nous les estimons. Pour "
    "chacun des 3 camps, nous avons défini un lexique de mots-clés (≈ 18 mots, ex. "
    "« copinage », « subvention », « harcèlement », « censure »). Un message est "
    "rattaché à un camp s'il contient au moins un de ces mots ; le pourcentage "
    "rapporte ces messages aux 34 522 messages on-topic (hors injection). "
    "Limites assumées : un message peut relever de plusieurs camps (les % ne "
    "somment donc pas à 100), 45,6 % ne correspondent à aucun lexique "
    "(« hors-cadre »), et c'est une heuristique — à présenter comme une mesure "
    "par lexique, transparente et reproductible, pas comme une vérité absolue."
).italic = True

doc.add_heading("Axe 3 — Propagation", level=2)
p("Bruit de fond jusqu'au 25/03, puis explosion : le 26/03 la sphère streaming "
  "s'empare du sujet le matin (patient zéro : @TwitchGauchiste à 08h25), AVANT le "
  "communiqué du CNC à 14h08. Pic le 27/03 (7 303 messages), puis décrue et échos "
  "en avril.")
image("01_timeline_volume.png", caption="Volume de messages par jour.")

doc.add_heading("Axe 4 — Coordination", level=2)
bullets([
    "86 % de retweets : la mécanique est l'amplification, pas la création.",
    "Concentration des relais très élevée (indice de Gini = 0,87).",
    "6× plus de relais que d'émetteurs ; quasi aucun copier-coller de masse "
    "(donc pas de bots naïfs).",
    "Signature nette : une injection hors-sujet — #racketfiscal, #carburant, "
    "#vachealait à 655 occurrences pile chacun (731 messages), greffée sur le "
    "trending et exclue de l'analyse narrative.",
])

doc.add_heading("Axe 5 — Sémantique & le Score de Danger Viral", level=2)
p("La part de messages négatifs monte de ~3 % à ~42 %. Signal clé : dès le 25/03, "
  "42 % de négatif sur un faible volume — une agitation détectable AVANT la vague.")
p("Le Score de Danger Viral (SDV) est notre indicateur synthétique (0-100) "
  "combinant vélocité, amplification, sentiment négatif, portée et coordination, "
  "avec trois paliers : VERT / ORANGE / ROUGE. Il culmine à 100 le 26/03 — un jour "
  "AVANT le pic de volume : c'est un indicateur avancé.")
image("04_sdv_curve.png", width=5.6, caption="Le SDV jour par jour.")

# ============================================================ 5. AGENTS
doc.add_page_break()
doc.add_heading("5. Les agents IA", level=1)
p("Un LLM seul prédit du texte (il écrit, résume, classe). Un agent ajoute une "
  "boucle de décision et des outils : il réfléchit → agit (appelle un outil) → "
  "observe le résultat, et recommence jusqu'à la réponse. Autrement dit : un LLM "
  "écrit ; un agent écrit ET agit.")
p("Garde-fou central : nos agents ne calculent jamais un chiffre eux-mêmes. Ils "
  "appellent des outils déterministes (pandas) dont les résultats sont vérifiables "
  "sur la base. C'est l'anti-hallucination par construction.", bold=True)

doc.add_heading("Les trois agents principaux (LangChain)", level=2)
table(["Agent", "Rôle", "Produit"], [
    ["SIGNAL", "Dynamique & coordination", "Pics, SDV, amplificateurs, "
     "signaux de coordination"],
    ["NARRATIF", "Discours & ton", "Part de voix des camps, vocabulaire, "
     "courbe de sentiment"],
    ["RIPOSTE", "Stratégie & rédaction", "Communiqué, FAQ, plan d'escalade "
     "(ancrés sur les faits vérifiés)"],
], widths=[1.2, 1.9, 3.2])

doc.add_heading("Agents complémentaires", level=2)
bullets([
    ("Agents Jour 2 — ", "classer les narratifs et résumer un pic, testés sur un "
     "échantillon avec une évaluation (itération)."),
    ("Crisis Copilot — ", "un agent conversationnel qui réunit les trois autres : "
     "selon la question, il convoque l'analyse (SIGNAL), les narratifs (NARRATIF) "
     "ou la rédaction de la riposte (RIPOSTE), et répond en interrogeant la base "
     "via ses outils (zéro hallucination). Ex. : « fais le point » (SIGNAL + "
     "NARRATIF), « rédige la riposte » (RIPOSTE), « qui est @X ? » (requête ciblée)."),
])
p("Backend LLM : Mistral par défaut (modèle français), interchangeable en une "
  "variable d'environnement grâce à llm_factory.py.", italic=True, color=GRAY)

# ============================================================ 6. ORCHESTRATION
doc.add_heading("6. L'orchestration (LangGraph)", level=1)
p("L'orchestrateur enchaîne les agents et coordonne le travail, avec un point de "
  "contrôle humain avant toute publication :")
p("Corpus  →  SIGNAL  →  NARRATIF  →  [ Validation humaine ]  →  RIPOSTE  →  "
  "Sorties", italic=True, color=INK)
bullets([
    "Les agents se passent l'information via un état de crise partagé (fichiers JSON).",
    "La validation humaine garantit qu'aucune riposte n'est publiée sans contrôle.",
    "Le pipeline tourne hors-ligne (cœurs déterministes) ou en mode full LLM.",
])

# ============================================================ 7. DASHBOARD
doc.add_page_break()
doc.add_heading("7. Le tableau de bord Streamlit", level=1)
p("Tout est réuni dans une application web (app.py) : un centre de contrôle unique "
  "pour la cellule de crise, organisé en 9 onglets.")
table(["Onglet", "Contenu"], [
    ["Propagation", "Timeline du volume de messages"],
    ["Acteurs", "Têtes de pont + réseau d'amplification"],
    ["Narratifs", "Part de voix des camps + vocabulaire + sentiment"],
    ["Danger & coordination", "Jauge SDV + courbe + signaux de coordination"],
    ["Riposte", "Génération de la riposte (Mistral) avec validation humaine"],
    ["Prototypage (J2)", "Classer un échantillon + résumer un pic"],
    ["Orchestration", "Lancer le pipeline complet en direct"],
    ["Copilot", "Chat : poser des questions à la base"],
    ["Méthodo", "Architecture, limites, scalabilité"],
], widths=[2.0, 4.3])
image("05_reseau_amplification.png", width=4.0,
      caption="Exemple : le réseau d'amplification (onglet Acteurs).")

# ============================================================ 8. LANCER
doc.add_heading("8. Comment lancer et tester", level=1)
p("Prérequis : Python installé, puis dans le dossier du projet :")
numbered([
    "Installer les dépendances : pip install -r requirements.txt",
    "Créer le fichier .env et y mettre la clé Mistral "
    "(MISTRAL_API_KEY=…, gratuite sur console.mistral.ai).",
    "Lancer le tableau de bord : streamlit run app.py",
])
p("Autres commandes utiles :", bold=True)
table(["Commande", "Effet"], [
    ["streamlit run app.py", "Ouvre le tableau de bord (la démo principale)"],
    ["python orchestrator_langgraph.py", "Lance le pipeline orchestré en console"],
    ["python agent_copilot.py \"...\"", "Pose une question au Copilot en console"],
    ["python test_echantillon.py", "Teste les agents Jour 2 sur un échantillon"],
    ["python make_charts.py", "(Re)génère les graphiques"],
    ["python clean_dataset.py", "(Re)génère data_clean.xlsx (fermer Excel d'abord)"],
], widths=[2.9, 3.4])

# ============================================================ 9. GLOSSAIRE
doc.add_page_break()
doc.add_heading("9. Glossaire", level=1)
table(["Terme", "Définition"], [
    ["LLM", "Modèle de langage : une IA qui prédit/écrit du texte."],
    ["Agent", "Un LLM doté d'outils et d'une boucle réfléchir → agir → observer."],
    ["Tool / function calling", "Le modèle déclenche une fonction (chercher, "
     "calculer) plutôt que d'inventer."],
    ["RAG", "On fournit au modèle des documents/faits vérifiés avant qu'il réponde."],
    ["Orchestration", "Coordonner plusieurs agents/étapes (ici via LangGraph)."],
    ["LangChain / LangGraph", "Bibliothèques pour construire et orchestrer des agents."],
    ["Hallucination", "Quand un modèle invente. On l'évite via les outils + la "
     "validation."],
    ["SDV", "Score de Danger Viral (0-100) : notre indicateur de gravité de crise."],
    ["Indice de Gini", "Mesure de concentration (0 = égal, 1 = très concentré)."],
    ["Injection", "Campagne hors-sujet greffée sur le sujet pour gonfler le bruit."],
    ["Part de voix", "Poids relatif de chaque narratif dans la conversation."],
    ["Patient zéro", "Le(s) premier(s) message(s) qui déclenche(nt) la viralité."],
], widths=[2.2, 4.1])

# ============================================================ 10. PITCH
doc.add_heading("10. Points clés pour le pitch", level=1)
p("Cinq messages à faire passer :", bold=True)
numbered([
    "On distingue le fait, le narratif et la dynamique — et on reste neutre.",
    "La dynamique est une amplification asymétrique (peu d'émetteurs, masse de "
    "relais), avec une injection hors-sujet détectée.",
    "Notre Score de Danger Viral est un indicateur AVANCÉ (il alerte avant le pic).",
    "Nos agents ne hallucinent pas : chaque chiffre est une requête vérifiable "
    "sur la base.",
    "Tout est orchestré et démontrable en direct, avec une validation humaine.",
])
p("Questions probables du jury (et réponses) :", bold=True)
bullets([
    ("« Y a-t-il des bots ? » — ", "Pas de copier-coller de masse ; la coordination "
     "passe par le retweet. La seule signature nette est l'injection #racketfiscal."),
    ("« Comment ça passe à l'échelle ? » — ", "Le cœur d'analyse est déterministe "
     "(tout le corpus instantanément) ; le LLM est réservé à la synthèse."),
    ("« Et l'hallucination ? » — ", "Les chiffres viennent d'outils ; les faits "
     "d'un ancrage vérifié ; la publication passe par un humain."),
    ("« Pourquoi Mistral ? » — ", "Gratuit, performant en français, et c'est un "
     "modèle souverain pour une institution française."),
])

out = os.path.join(BASE, os.environ.get("DOC_OUT", "GUIDE_PROJET.docx"))
doc.save(out)
print("OK GUIDE_PROJET.docx genere :", len(doc.paragraphs), "paragraphes")
