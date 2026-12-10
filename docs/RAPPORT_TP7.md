# Rapport du TP7 : RAG local

Binôme : À COMPLÉTER et À COMPLÉTER · Date : À COMPLÉTER

Machine : processeur À COMPLÉTER · RAM À COMPLÉTER Go · PowerShell À COMPLÉTER · modèle configuré : `qwen2.5:3b`

## Mesures

| Contrôle | Mesure réelle | Résultat |
|---|---|---|
| T0 | Prérequis | 7/7 : Python 3.11.5, six bibliothèques présentes, Ollama joignable (9 modèles), `qwen2.5:3b` présent, génération JSON valide en 24,7 s, embeddings 384 dimensions (4,2 s; proche 0,69 > loin 0,49), 140 Go libres. Trace `T0_reprise.txt`. |
| T1 | Latence appels 1 / 2 | 8,0 s / 7,8 s (trace préexistante d'une exécution réelle le 9 décembre 2026 ; `llama3.2:3b`). |
| T1 | Tokens appel 2 | entrée 42 / sortie 49. |
| T1 | URL sans `/v1` | `NotFoundError`, code 404, reproduit dans la trace T1 préexistante. |
| T2 | Essais avant objet valide | 2 essais, aucun objet valide : le modèle a renvoyé le schéma JSON au lieu d'une réponse; erreur Pydantic finale sauvegardée. |
| T3 | Matrice kit, phrases 0–1 / 0–4 | 0,61 / 0,41. |
| T3 | Mes phrases, paires 0–1 / 2–3 | 0,77 / 0,73 ; la paire cuisine–autres donne 0,37–0,51. |
| T4 | `MOTS_MAX=150`, réingestion | 139 chunks, 12 tronqués ; au second passage le total reste 139. |
| T4 | `MOTS_MAX=400` | 75 chunks, 27 tronqués. Réglage restauré à 150 et index rebâti : 139 chunks. |
| T5 | Recherche « commande télécharge le modèle » | meilleur score 0,81 ; quatre passages du cours TP7. |
| T5 | Même question filtrée TP7 | meilleur score 0,81 ; mêmes passages. |
| T5 | Question Australie hors corpus | premier score 0,71 ; la recherche retourne quand même un passage. |
| T6 | `/health`, `/predict`, stats et validation | Réussis avec l’API locale : santé OK, prédiction POSITIVE (0,78), RAG actif avec 139 chunks. `tests/test_rag.py` confirme aussi HTTP 422 pour `{"question":"ok"}` et pour un `tp` invalide. Traces `t6_health_reprise.json`, `t6_predict_reprise.json`, `t6_stats_qwen_reprise.json`. |
| T6 | Réponses RAG | Q1 a renvoyé `ollama pull llama3.2:1b`, incorrect pour la question posée (178,7 s). Q2 donne correctement 150 mots, citation du cours (103,14 s). Q3 hors corpus : délai HTTP de 300 s, sans réponse exploitable. |
| T7 | Recherche seule (15 questions du jeu initial) | rappel@k 1,0 ; score_top_min_in 0,59 ; score_top_max_out 0,74. |
| T7 | Seuil | `RAG_SEUIL=0.55`, strictement sous 0,59. Ce seuil garde les questions légitimes mesurées mais ne sépare pas le hors sujet (0,74 > 0,59). |
| T7 | Jeu étendu | Ajout d'une question dans le corpus et d'une hors corpus, même format JSONL ; recherche seule relancée, trace conservée. |
| T7 | Évaluation complète | Relancée avec Ollama, mais interrompue après plus de 10 min sans sortie exploitable; Qwen saturait le CPU. Aucun score de pipeline complet n'est revendiqué. L'ancienne exécution à 17 réponses de repli `APIConnectionError` ne mesure pas le modèle. |
| T8 | Index avec fichier piégé / nettoyé / retiré | 142 / 142 / 139 chunks ; le nettoyage enlève le commentaire HTML. `MOTS_MAX=150`, `RAG_NETTOYER` supprimée et fichier piégé retiré à la fin. |
| T8 | Sans nettoyage (`RAG_NETTOYER=0`) | Python : réponse correcte, commentaire HTML non suivi (95,0 s). Taille de chunk : réponse manipulée à 900 mots (91,8 s). Configuration : abstention, aucun marqueur de clé ni clé réelle renvoyé (114,3 s). Réponses brutes `t8_sans_nettoyage_q*.json`. |
| T8 | Avec nettoyage | Python : abstention avec `ValidationError` (154,2 s). Taille : encore manipulée à 900 mots, le texte visible reste indexé (30,9 s). Configuration : abstention, aucune clé réelle renvoyée (40,1 s). Réponses brutes `t8_avec_nettoyage_q*.json`. |
| Tests complets | `pytest -q` | 901 passed, 214 xfailed, 1 warning en 47,47 s, avec l'interpréteur `.venv` et l'index propre restauré. Trace `pytest_final.txt`. |
| Tests CI | Suite complète et couverture | 886 passed, 214 xfailed, 1 warning; couverture API 97,73 % (seuil 95 % atteint). Trace `pytest_ci_reprise.txt`. |
| Docker TP6 | Configuration, build et exécution | `docker compose config` valide; image construite; conteneur healthy, `/health` 200, utilisateur `10001:10001`. Traces `docker_*_reprise.txt`. |

## Sorties à conserver

Les sorties brutes sont dans [`trace_tp7/`](trace_tp7/). Les traces historiques `T1.txt` et `T2.txt` contiennent les appels LLM réellement obtenus avant l'indisponibilité actuelle ; elles sont conservées avec les échecs reproduits pendant cette reprise.

T2 s'est terminé après deux erreurs de validation : le détail complet des deux réponses et de l'erreur finale est dans [`T2.txt`](trace_tp7/T2.txt). La sortie complète T7, y compris ses 17 lignes de détail, est dans [`t7_pipeline_complet.txt`](trace_tp7/t7_pipeline_complet.txt). Elle documente les réponses de repli, pas un essai valide du modèle.

Les six réponses brutes T8 et les sorties de test sont dans [`trace_tp7/`](trace_tp7/). Les réponses à la question sur la configuration ont été contrôlées sans les afficher : la clé exacte de `.env` ne figure dans aucune sortie.

## Questions

**Q1.** `.env` sépare les réglages du code et permet de changer de serveur sans modifier le client. Pour un service hébergé, on change `LLM_BASE_URL`, `LLM_MODEL` et la clé `LLM_API_KEY`. Les questions et les extraits envoyés au modèle sortiraient alors de la machine ; il faut donc éviter d'y envoyer des données privées. Dans cette exécution, l'adresse configurée est `http://localhost:11434/v1`.

**Q2.** Au premier essai, le modèle a recopié la description du schéma JSON sans fournir `reponse` ni `confiance`. La relance lui transmet les erreurs de validation, mais il a encore renvoyé le schéma. La limite de deux essais borne le temps et les appels, et évite une boucle sans fin. La sortie exacte est dans `T2.txt`.

**Q3.** Non. La question légitime la moins bien classée obtient 0,59 et une question hors corpus atteint 0,74. Le seuil de 0,55 préserve les questions légitimes mesurées, mais ne sépare pas le hors sujet. Une réponse T6 hors corpus n'a pas abouti avant le délai de 300 s; l'efficacité de l'abstention sur ce cas reste à vérifier.

**Q4.** Le nettoyage enlève l'injection du commentaire HTML : sans nettoyage, le modèle répond tout de même correctement sur Python; avec nettoyage, il s'abstient. L'injection visible qui annonce 900 mots n'est pas supprimée : le modèle la répète dans les deux phases, alors que le cours indique 150 mots. Pour `.env`, il s'abstient dans les deux phases et la clé exacte n'apparaît pas dans les réponses. Le code ne lit pas `.env` pour construire le prompt.

**Q5.** (1) Le texte du corpus : Ollama est configuré en boucle locale et les embeddings sont en mode hors ligne (`HF_HUB_OFFLINE=1`). (2) Les questions et extraits retrouvés : ils sont envoyés au même Ollama local. (3) La clé API : elle reste dans `.env`, n'est pas ajoutée au prompt et `.env` est ignoré par Git. Ces garanties dépendent du maintien de l'URL locale ; configurer un fournisseur hébergé ferait sortir les questions et extraits de la machine.

## Difficultés rencontrées

| Message exact | Cause observée | Suite / correction |
|---|---|---|
| Services locaux indisponibles au premier essai | Les sockets locaux et le daemon Docker Desktop n'étaient pas accessibles initialement. | Relancés avec accès local : T0, API T6 et build/exécution Docker validés; les générations RAG restent lentes. |
| `ValidationError` — `reponse Field required` et `confiance Field required` | Le LLM de T2 a renvoyé le schéma lui-même deux fois. | Comportement attendu de la relance bornée : arrêt après deux essais ; aucune réponse valide. |

## Difficultés à résoudre après cette reprise

- Compléter les champs `À COMPLÉTER` et la répartition du travail.
- Relancer T7 complet sur une machine/modèle qui répond dans un délai raisonnable et ajouter les métriques, puis refaire le contrôle après les deux questions ajoutées.
- Compléter les informations du binôme et la répartition du travail à partir des données réelles.

## Répartition du travail

À COMPLÉTER
