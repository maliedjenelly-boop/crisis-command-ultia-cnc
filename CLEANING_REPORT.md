# Rapport de nettoyage — data_clean.xlsx

## Diagnostic (le corpus était déjà sain)
- Lignes : **35,396** · doublons exacts : **0** · dates invalides : **0** · métriques négatives : **0**
- Colonnes constantes (sans info) : {'Domain': ['twitter.com'], 'Language': ['fr'], 'Country': ['France']} — conservées mais ignorables
- Hors-sujet (homonyme, etc.) : **143** lignes · injection #racketfiscal : **731** lignes

## Nettoyage appliqué (aucune ligne supprimée)
1. Vides catégoriels standardisés : Engagement Type, City, City Code, Gender
   (Engagement Type vide → `ORIGINAL`, City → `non déclaré`, Gender → `unknown`).
   Champs optionnels (Hashtags, URLs, mentions, X Reply/Repost to) laissés vides = non applicable (cf. dictionnaire).
2. Métriques castées en entiers ≥ 0 : Likes, Comments, Shares, Impressions, Reach, X Followers, X Following, X Posts
3. Espaces superflus retirés (Author, Full Text, message_normalizer)
4. Colonnes d'analyse ajoutées : is_retweet, retweet_target, engagement_total, is_on_topic, is_injection_hors_sujet
   → dont les flags `is_on_topic` et `is_injection_hors_sujet` pour filtrer le bruit

## Résultat
- Fichier : `data_clean.xlsx` (35,396 lignes × 35 colonnes)
- Rien n'est supprimé : pour l'analyse focalisée, filtrer `is_on_topic == True` et `is_injection_hors_sujet == False`.
