# 🎤 Script de pitch — Datathon Ultia × CNC

**Durée cible : ~10 min + questions.** Le deck `DATATHON_deck.pptx` a 12 slides.
Texte « À dire » = à paraphraser (pas à réciter mot pour mot).

**Répartition suggérée (3 présentateurs) :**
- **A** — slides 1 à 4 (contexte, chiffres, insights, problématique)
- **B** — slides 5 à 9 (architecture + les 4 agents)
- **C** — slide 10 (démo live) + 11-12 (limites, conclusion)

> ⚙️ **Avant de commencer** : dashboard déjà lancé (`streamlit run app.py`),
> connexion internet OK (Mistral), deck ouvert. Lance une 1ʳᵉ question au Copilot
> en coulisse pour « réchauffer » l'agent (le 1ᵉʳ appel est plus lent).

---

## Slide 1 — Titre  ⏱ 20 s
🎙️ « Bonjour, nous sommes l'équipe **[nom]**. Notre sujet : **gérer une crise
virale avec des agents IA**, sur l'affaire **Ultia × CNC**. Notre fil rouge en une
phrase : *comprendre la dynamique, et outiller la riposte.* »
👉 *Transition : « D'abord, que s'est-il passé ? »*

## Slide 2 — Storytelling & chiffres  ⏱ 60 s
🎙️ « Tout part d'une phrase en **live** : Ultia, jurée d'une commission du CNC,
tient des propos polémiques. Le CNC l'écarte par un communiqué… qui devient viral.
En 4 temps : l'étincelle, la réaction, l'emballement, la capitulation — le CNC
suspend un fonds de **3 M€**.
En chiffres : **35 396 messages**, **86 % de retweets** — c'est une machine à
**amplification**, pas à création. Pic le **27 mars à 7 303 messages/jour**. Notre
indicateur de danger est au maximum, **100/100, rouge**. Et **731 messages** d'une
campagne hors-sujet qu'on a su isoler. »
👉 *« Avant de coder quoi que ce soit, on a analysé cette dynamique. »*

## Slide 3 — Insights analytiques  ⏱ 75 s
🎙️ « Quatre constats, chacun nourrit un agent :
1. **Amplification asymétrique** : une poignée de comptes porte la vague —
   concentration de Gini **0,87** → ça justifie l'agent **SIGNAL**.
2. **Une injection coordonnée** : trois hashtags hors-sujet à **655 pile** —
   SIGNAL la détecte, NARRATIF l'exclut. Nos agents *collaborent*.
3. Notre **Score de Danger Viral est avancé** : il alerte le **26**, AVANT le pic
   du 27 — et même dès le 25 sur le sentiment.
4. Le récit **« copinage / argent public » domine à 42,5 %** → ça oriente la
   riposte. » *(préciser : mesure par lexique, pas une donnée brute)*
👉 *« D'où la question qu'on s'est posée. »*

## Slide 4 — Problématique  ⏱ 30 s
🎙️ « **Comment outiller une cellule de crise pour comprendre un déferlement viral
et y répondre — en temps réel, de façon neutre, et sans halluciner ?**
Notre réponse tient en 4 verbes : **comprendre, décider, agir, prouver.** »
👉 *« Voici comment c'est construit. »*

## Slide 5 — Architecture & pipeline  ⏱ 60 s
🎙️ « Le principe clé : **les chiffres sont calculés en Python, de façon
déterministe. Le LLM ne calcule rien — il appelle des outils vérifiables.** C'est
notre garde-fou anti-hallucination.
Les agents s'enchaînent via **LangGraph** : SIGNAL → NARRATIF → **validation
humaine** → RIPOSTE. Le LLM, c'est **Mistral**. Et rien n'est publié sans un
humain dans la boucle. »
👉 *« Détaillons chaque agent. »*

## Slides 6-8 — Agents SIGNAL / NARRATIF / RIPOSTE  ⏱ 40 s chacun
Pour **chaque** agent, dérouler les 4 cases de la slide :
🎙️ « L'agent **[NOM]** : **ce qu'il fait** […], **à quoi il répond** […], il prend
en entrée **[colonnes de la base]**, et produit **[outputs]**. LLM : **Mistral**.
Et toujours : les chiffres viennent **d'outils**, jamais du modèle. »
- **SIGNAL** → dynamique, pics, amplificateurs, coordination, Score de Danger.
- **NARRATIF** → 3 camps, part de voix, vocabulaire, sentiment.
- **RIPOSTE** → communiqué, FAQ, escalade, ancrés sur les **faits vérifiés**.

## Slide 9 — Crisis Copilot  ⏱ 40 s
🎙️ « Notre innovation : le **Crisis Copilot**. Ce n'est pas un simple chatbot —
c'est un **chef d'orchestre conversationnel**. Selon la question, il convoque le
bon agent : *« fais le point »* réunit **SIGNAL + NARRATIF**, *« rédige la
riposte »* déclenche **RIPOSTE**. L'orchestration… rendue conversationnelle. »
👉 *« Le mieux, c'est de vous le montrer. »*

## Slide 10 — DÉMO LIVE  ⏱ 2 min 30  🎬
> **Runbook (à cliquer dans cet ordre) :**
> 1. **Hero du dashboard** : « Voici notre centre de contrôle. En haut, le niveau
>    de danger : **SDV 100, rouge**, et les chiffres clés. »
> 2. **Onglet 🚨 Danger** : montrer la **jauge SDV** + l'**alerte précoce du 25/03**.
> 3. **Onglet 💬 Copilot → bouton « 📊 Faire le point »** : « Je pose une question
>    en langage naturel. Il **réunit SIGNAL et NARRATIF** et propose une posture. »
>    → *montrer la mention* `🔧 outils : synthese_crise`.
> 4. **Bouton « 🛡️ Rédiger la riposte »** : « Là, il déclenche l'agent **RIPOSTE**,
>    qui rédige un communiqué neutre **en direct**. » *(≈15-30 s — commenter
>    pendant : « tout est validé par un humain avant publication »)*.
>    → *montrer* `🔧 outils : rediger_riposte`.
> 5. *(option si le temps)* **Onglet 🔄 Orchestration** : « Et tout le pipeline en
>    un clic, avec le point de validation humaine. »

⚠️ *Plan B si le réseau lâche* : « La démo tourne aussi **hors-ligne** en mode
déterministe » → montrer un onglet d'analyse (Propagation / Acteurs), sans LLM.

## Slide 11 — Argumentaires  ⏱ 45 s
🎙️ « On **assume nos limites** : la classification des narratifs est une
**heuristique par lexique** — les camps se recouvrent ; le LLM a un **coût** ;
l'hallucination est **mitigée** (outils + faits + validation).
Et nos **optimisations** : classification **multi-label**, **prévision** du pic
(modèle de cascade), détection de coordination **par graphe**, et **veille temps
réel**. »
👉 *« Pour conclure. »*

## Slide 12 — Conclusion  ⏱ 20 s
🎙️ « Notre fil rouge : **décrire avant de juger, prouver plutôt qu'halluciner.**
Quatre agents IA, orchestrés, ancrés sur des outils vérifiables, et réutilisables
sur **toute** crise. Merci — nous sommes prêts pour vos questions. »

---

## ❓ Questions probables du jury (et réponses)
- **« Y a-t-il des bots ? »** → Pas de copier-coller de masse ; la coordination
  passe par le retweet. La seule signature nette est l'injection #racketfiscal.
- **« Comment ça passe à l'échelle ? »** → Le cœur d'analyse est déterministe
  (tout le corpus instantanément) ; le LLM est réservé à la synthèse/rédaction.
- **« Et l'hallucination ? »** → Les chiffres viennent d'outils ; les faits d'un
  ancrage vérifié (RAG) ; la publication passe par un humain.
- **« Pourquoi Mistral ? »** → Gratuit, excellent en français, et modèle
  **souverain** pour une institution française. Et c'est interchangeable en 1 ligne.
- **« D'où sortent les 42,5 % de “copinage” ? »** → Ce n'est pas dans la base :
  on l'estime par un **lexique** de mots-clés, appliqué aux 34 522 messages.
  Transparent et reproductible — on assume que c'est une heuristique.
- **« Que veut dire le palier ? »** → Le niveau d'alerte (vert/orange/rouge) qui
  traduit le score chiffré en action concrète, comme la vigilance météo.
- **« C'est neutre ? »** → Oui : on décrit la dynamique, on ne prend pas parti.
  On distingue le **fait**, le **narratif** et la **dynamique**.

## ✅ Checklist avant de monter sur scène
- [ ] Dashboard lancé et **rafraîchi** (les 9 onglets, les 3 boutons Copilot).
- [ ] **1ʳᵉ question Copilot lancée en coulisse** (réchauffer l'agent).
- [ ] Clé Mistral OK (`python llm_factory.py` → clé=✓).
- [ ] Deck ouvert en plein écran. Guide Word à portée si besoin.
- [ ] Qui dit quoi : rôles A / B / C répartis et **chronométrés une fois**.
