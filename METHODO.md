# Méthodologie — Jour 2 (architecture, limites, scalabilité)

## 1. Architecture en couches
```
data.xlsx (35 396 msgs)
   │
corpus_io.py        → chargement, nettoyage, flags (on_topic, is_injection)
   │
analytics(.py / _text.py)  → fonctions PURES, déterministes (pandas)
   │                          timeline, pics, SDV, coordination, narratifs
   ├── tools_*.py           → analyses exposées en @tool LangChain
   │      │
   │   agent_signal_lc / agent_narratif_lc / agent_riposte_lc (LangChain)
   │      │
   │   orchestrator_langgraph.py  → SIGNAL→NARRATIF→[validation]→RIPOSTE
   │
   ├── sample_agents.py     → agents de prototypage (classer_narratifs, resumer_pic)
   │   test_echantillon.py  → test sur échantillon + évaluation
   │
   └── dashboard_logic.py → app.py (Streamlit temps réel)
```
**Principe** : les chiffres viennent de fonctions déterministes vérifiables ;
le LLM (Mistral) ne fait que raisonner/rédiger. Anti-hallucination par design.

## 2. Agents créés (5)
| Agent | Sortie utile | Type |
|---|---|---|
| SIGNAL | état de crise (pics, SDV, coordination) | LangChain + tools |
| NARRATIF | part de voix des camps, ton | LangChain + tools |
| RIPOSTE | communiqué, FAQ, escalade | LangChain + RAG faits |
| classer_narratifs | camp + justification par tweet | LLM (Jour 2) |
| resumer_pic | résumé neutre d'un pic | LLM (Jour 2) |

## 3. Test sur échantillon (reproductible, seed=42)
- 12 tweets on-topic (hors injection), classés par l'agent.
- **Évaluation vs baseline lexicale** : accord global 33 %, accord quand le
  lexique tranche 40 %, **5 tweets « récupérés »** par l'agent (que le lexique
  classait hors-cadre).
- Le résumé du pic du 27/03 extrait correctement montants, comptes et narratifs.

## 4. Itérations tirées du test
1. Le **lexique sous-détecte** (rate « mes impôts », ironie) → bon pour la part
   de voix rapide à l'échelle, faible pour le cas par cas.
2. Les **camps se recouvrent** (un tweet = copinage *et* harcèlement) → la
   classification mono-label est lossy. Itération prévue : **multi-label**.
3. Le **LLM capte le contexte** → on l'utilise pour le cas par cas / l'ambigu,
   le lexique pour le volume.

## 5. Limites
- Baseline lexicale grossière (mots-clés, pas de sémantique).
- Camps non exclusifs → vérité terrain difficile, métrique à interpréter.
- LLM : coût/latence par item, quotas du palier gratuit, risque d'hallucination
  sur la prose (mitigé : chiffres via tools, faits via RAG, validation humaine).

## 6. Scalabilité
- **Cœur déterministe** : passe tout le corpus (et plus) instantanément.
- **LLM** : réservé à la synthèse et au cas par cas → on **échantillonne / batch**
  pour maîtriser coût et latence.
- **Provider-agnostic** (`LLM_PROVIDER`) : Mistral aujourd'hui, swap en 1 ligne.
- **Réutilisable** : changer de crise = changer 3 lignes de config (corpus,
  mots-clés, institution).
