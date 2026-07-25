# 🛡️ Crisis Command — Gérer une crise virale avec des agents IA

Analyse d'un **déferlement viral sur X** et **cellule de crise outillée par des
agents IA**, appliquée au cas réel **Ultia × CNC** (mars–avril 2026).

> **Fil rouge :** *décrire avant de juger, prouver plutôt qu'halluciner.*
> Les chiffres sont calculés de façon déterministe (pandas) ; le LLM ne calcule
> rien — il appelle des **outils vérifiables**. Anti-hallucination par conception.

---

## ✨ Ce que fait le projet

- **Analyse descriptive** de la dynamique (5 axes : acteurs, narratifs,
  propagation, coordination, sémantique) + un **Score de Danger Viral (SDV)**.
- **4 agents IA (LangChain)** :
  - 🛰️ **SIGNAL** — dynamique & coordination
  - 🗣️ **NARRATIF** — discours & ton
  - 🛡️ **RIPOSTE** — stratégie & rédaction (ancrée sur des faits vérifiés)
  - 💬 **Crisis Copilot** — chef d'orchestre conversationnel qui **réunit les 3
    agents** selon la question
- **Orchestration LangGraph** avec **validation humaine** avant publication.
- **Dashboard Streamlit** (9 onglets) — le centre de contrôle de la cellule.

## 🏗️ Architecture (en couches)

```
data.xlsx → corpus_io → analytics / analytics_text → tools_* → agents (LangChain)
          → orchestrator_langgraph → dashboard (Streamlit)
```

| Fichier | Rôle |
|---|---|
| `corpus_io.py` | Chargement + nettoyage + colonnes dérivées |
| `analytics.py` / `analytics_text.py` | Analyses déterministes (SDV, narratifs…) |
| `tools_*.py` | Analyses exposées comme outils LangChain |
| `agent_*_lc.py` | Les agents SIGNAL / NARRATIF / RIPOSTE |
| `tools_copilot.py` / `agent_copilot.py` | Le Crisis Copilot |
| `orchestrator_langgraph.py` | Orchestration des agents |
| `llm_factory.py` | Choix du LLM (Mistral par défaut, provider-agnostic) |
| `dashboard_logic.py` / `app.py` / `ui.py` | Tableau de bord Streamlit |
| `make_charts.py` / `build_deck.py` / `build_doc.py` | Graphiques + livrables |
| `clean_dataset.py` | Nettoyage → `data_clean.xlsx` |

## 🚀 Installation & lancement

```bash
pip install -r requirements.txt

# 1. Placer le corpus fourni dans : Dataset/Dataset/data.xlsx
# 2. Configurer la clé LLM :
cp .env.example .env        # puis renseigner MISTRAL_API_KEY (gratuit : console.mistral.ai)

# Lancer le tableau de bord
streamlit run app.py
```

Autres commandes :

```bash
python orchestrator_langgraph.py     # pipeline orchestré (console)
python agent_copilot.py "que s'est-il passé le 27 mars ?"   # Copilot en CLI
python test_echantillon.py           # agents testés sur un échantillon
python make_charts.py                # (re)génère les graphiques
```

## ♻️ Réutilisable sur une autre crise

Le projet est **provider-agnostic** et piloté par la config : pour une autre
crise/entreprise, il suffit d'adapter **3 lignes** dans `corpus_io.py`
(`DATA_PATH`, `ON_TOPIC_KW`, `INSTITUTION`) et de fournir une clé LLM.

## 📁 Données

Le corpus réel (données X fournies) n'est **pas** versionné : confidentialité
(données personnelles) + taille. Le fichier `.env` (clé API) est aussi exclu.

À la place, le dépôt inclut un **échantillon anonymisé** —
`sample_data/data_sample.xlsx` (2000 messages ; pseudos, @mentions, URLs et IDs
masqués en `user_XXXX` ; généré par `make_sample.py`). Le projet l'utilise
**automatiquement en fallback** : le dashboard **tourne dès le clone**, sans
donnée réelle. Pour l'analyse complète, placez le vrai `data.xlsx` dans
`Dataset/Dataset/` — il est prioritaire sur l'échantillon.

---

*Projet réalisé dans le cadre du Datathon Nexa Digital School.*
