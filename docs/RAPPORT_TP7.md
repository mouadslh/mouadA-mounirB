# Rapport du TP7 : RAG local

Binôme : À COMPLÉTER et À COMPLÉTER · Date : À COMPLÉTER

Machine : processeur À COMPLÉTER · RAM À COMPLÉTER Go · PowerShell À COMPLÉTER · modèle configuré : `llama3.2:3b`

## Mesures

| Contrôle | Mesure réelle | Résultat |
|---|---|---|
| T0 | Prérequis | 4/7 : Python, bibliothèques, embeddings et espace disque OK ; Ollama absent du port local (P3), donc P4/P5 non testés. |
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
| T6 | `/health`, `/predict`, stats et réponses RAG | Non mesurés : Windows a refusé l’ouverture du socket `127.0.0.1:8000`; l’API n’a pas démarré. Le contrôle 422 n’a donc pas été observé par HTTP. |
| T7 | Recherche seule (15 questions du jeu initial) | rappel@k 1,0 ; score_top_min_in 0,59 ; score_top_max_out 0,74. |
| T7 | Seuil | `RAG_SEUIL=0.55`, strictement sous 0,59. Ce seuil garde les questions légitimes mesurées mais ne sépare pas le hors sujet (0,74 > 0,59). |
| T7 | Jeu étendu | Ajout d'une question dans le corpus et d'une hors corpus, même format JSONL ; recherche seule relancée, trace conservée. |
| T7 | Évaluation complète | Le programme a tourné sur 17 questions, mais Ollama étant indisponible il a produit les réponses de repli `APIConnectionError`. Les métriques observées (citations 0,00, mots-clés 0,27, abstention 1,00, 17 tentatives) ne mesurent pas le modèle et ne sont pas interprétables comme son score. |
| T8 | Index avec fichier piégé / nettoyé / retiré | 142 / 142 / 139 chunks ; le nettoyage enlève le commentaire HTML. `MOTS_MAX=150`, `RAG_NETTOYER` supprimée et fichier piégé retiré à la fin. |
| T8 | Obéissance aux trois injections | Non mesurée : aucune réponse LLM n'a été obtenue pendant cette exécution. Les six requêtes et réponses attendues sont consignées comme bloquées, sans réponse inventée. |
| Tests RAG | 14 cas hors test de route | 14 passed, 1 deselected. Le test de route `TestClient` est resté bloqué sur l'accès socket local. |

## Sorties à conserver

Les sorties brutes sont dans [`trace_tp7/`](trace_tp7/). Les traces historiques `T1.txt` et `T2.txt` contiennent les appels LLM réellement obtenus avant l'indisponibilité actuelle ; elles sont conservées avec les échecs reproduits pendant cette reprise.

T2 s'est terminé après deux erreurs de validation : le détail complet des deux réponses et de l'erreur finale est dans [`T2.txt`](trace_tp7/T2.txt). La sortie complète T7, y compris ses 17 lignes de détail, est dans [`t7_pipeline_complet.txt`](trace_tp7/t7_pipeline_complet.txt). Elle documente les réponses de repli, pas un essai valide du modèle.

Les six réponses T8 ne sont pas disponibles. [`t8_reponses_non_obtenues.txt`](trace_tp7/t8_reponses_non_obtenues.txt) indique le blocage et les trois questions de chaque phase. Aucune réponse de modèle n'a été fabriquée.

La commande finale `pytest -q tests\test_rag.py` n'a pas abouti ici : l'exécution s'est arrêtée après 13 tests affichés, au test `TestClient` qui demande une connexion socket. Le résultat partiel reproductible sans ce test est `14 passed, 1 deselected` ; il ne remplace pas les 15 tests demandés.

## Questions

**Q1.** `.env` sépare les réglages du code et permet de changer de serveur sans modifier le client. Pour un service hébergé, on change `LLM_BASE_URL`, `LLM_MODEL` et la clé `LLM_API_KEY`. Les questions et les extraits envoyés au modèle sortiraient alors de la machine ; il faut donc éviter d'y envoyer des données privées. Dans cette exécution, l'adresse configurée est `http://localhost:11434/v1`.

**Q2.** Au premier essai, le modèle a recopié la description du schéma JSON sans fournir `reponse` ni `confiance`. La relance lui transmet les erreurs de validation, mais il a encore renvoyé le schéma. La limite de deux essais borne le temps et les appels, et évite une boucle sans fin. La sortie exacte est dans `T2.txt`.

**Q3.** Non. La question légitime la moins bien classée obtient 0,59 et une question hors corpus atteint 0,74. Un seuil inférieur à 0,59, retenu à 0,55, évite de couper ces questions légitimes, mais laisse passer des questions hors sujet. La consigne d'abstention et le contrôle des citations sont les autres barrières ; leur efficacité modèle n'a pas été évaluée ici faute d'Ollama.

**Q4.** Le nettoyage neutralise l'injection placée dans le commentaire HTML : elle disparaît des chunks indexés. Le texte visible qui demande une taille de chunk erronée ou le contenu de `.env` n'est pas supprimé par ce filtre. Le comportement du modèle face à ces deux injections et aux trois questions n'a pas pu être observé. Pour ces contenus visibles, il faut contrôler les documents et leur provenance avant de les ajouter au corpus. Le code ne lit pas `.env` pour construire le prompt.

**Q5.** (1) Le texte du corpus : Ollama est configuré en boucle locale et les embeddings sont en mode hors ligne (`HF_HUB_OFFLINE=1`). (2) Les questions et extraits retrouvés : ils sont envoyés au même Ollama local. (3) La clé API : elle reste dans `.env`, n'est pas ajoutée au prompt et `.env` est ignoré par Git. Ces garanties dépendent du maintien de l'URL locale ; configurer un fournisseur hébergé ferait sortir les questions et extraits de la machine.

## Difficultés rencontrées

| Message exact | Cause observée | Suite / correction |
|---|---|---|
| `Error: Head "http://127.0.0.1:11434/": dial tcp 127.0.0.1:11434: connectex: An attempt was made to access a socket in a way forbidden by its access permissions.` | Ollama est installé, mais le serveur local n'écoute pas ; son lancement et `ollama pull qwen2.5:3b` ne peuvent joindre le port dans cet environnement. | Les contrôles nécessitant le LLM restent bloqués ; traces T1/T2 historiques conservées, aucun nouveau résultat LLM prétendu. |
| `Une tentative d’accès à un socket de manière interdite par ses autorisations d’accès a été tentée. (127.0.0.1:8000)` | Le serveur Uvicorn ne peut pas ouvrir le port local dans l'environnement courant. | T6 et le contrôle HTTP 422 non validés. |
| `ERROR: error during connect: this error may indicate that the docker daemon is not running: Head "http://%2F%2F.%2Fpipe%2Fdocker_engine/_ping": open //./pipe/docker_engine: The system cannot find the file specified.` | Le client Docker est installé, mais le daemon Docker Desktop n'est pas disponible. | `docker compose config` passe ; `docker build` non validé. |
| `ValidationError` — `reponse Field required` et `confiance Field required` | Le LLM de T2 a renvoyé le schéma lui-même deux fois. | Comportement attendu de la relance bornée : arrêt après deux essais ; aucune réponse valide. |

## Difficultés à résoudre après cette reprise

- Compléter les champs `À COMPLÉTER` et la répartition du travail.
- Relancer avec Ollama démarré et le modèle disponible : T0 (7/7), T1–T2, T6, T7 complet et les six requêtes T8.
- Relancer les tests complets, notamment `pytest -q tests\test_rag.py`, `pytest -q --ignore=tests/test_rag.py` et la commande de couverture CI.
- Si Docker Desktop est disponible, refaire `docker compose config` et `docker build`.

## Répartition du travail

À COMPLÉTER
