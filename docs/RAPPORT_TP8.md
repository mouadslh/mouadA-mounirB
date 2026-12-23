# Rapport du TP 8 — Kubeflow Pipelines

Binôme — Elhamss Med Mounir & Mouad Salah

| Tâche | Responsable |
| --- | --- |
| T0 | Elhamss Med Mounir |
| T1 | Mouad Salah |
| T2 | Elhamss Med Mounir |
| T3 | Mouad Salah |
| T4 | Elhamss Med Mounir |
| T5 | Mouad Salah |
| T6 | Elhamss Med Mounir |
| T7 | Mouad Salah |
| T8 | Elhamss Med Mounir |
| T9 | Mouad Salah |
| T10 | Elhamss Med Mounir |

## T0 — Environnement

L’image `tp8-kfp` a été construite avec Python 3.12, KFP 2.18.3, pandas 3.1.2, scikit-learn 1.10.0 et joblib 1.6.0. L’image `tp8-kfp:cluster` ajoute le CSV sous `/donnees/demo_reviews.csv`.

## T1 — Exécution à 0,80

Sortie Docker, avec les trois essais initiaux

```text
train : 217 avis, test : 73 avis
ngram_max = 1 : F1 macro = 0.8445
ngram_max = 2 : F1 macro = 0.8368
ngram_max = 3 : F1 macro = 0.7693
Meilleur F1 : 0.8445
Modèle promu (F1 = 0.8445)
```

Le modèle à unigrammes est retenu. Son artefact `champion` est produit par `promouvoir` dans `local_outputs`.

## T2 — Graphe et compilation

```mermaid
flowchart TD
    P[preparer : train et test] --> E1[entrainer : n = 1]
    P --> E2[entrainer : n = 2]
    P --> E3[entrainer : n = 3]
    P -. ajouté au T4 .-> E4[entrainer : n = 4]
    E1 --> C[choisir : meilleur F1]
    E2 --> C
    E3 --> C
    E4 --> C
    C --> D{F1 ≥ seuil}
    D -->|oui| M[promouvoir : champion]
    D -. ajouté au T5 : non .-> R[signaler_refus]
```

La compilation de la variante initiale produit quatre images de composants et une condition. Le YAML contient les dépendances `dependentTasks`, la liste de `ParallelFor`, la condition et les images. La compilation ne lance aucun entraînement. La version finale contient cinq images de composants et deux conditions complémentaires.

## T3 — Refus à 0,85

Avec les trois essais initiaux, le meilleur F1 reste à 0,8445. Le pipeline termine avec `SUCCESS` et ignore la promotion. Dans la version initiale, l’absence de message de refus peut laisser croire qu’un modèle a été livré. Une alerte explicite permet de distinguer un calcul réussi d’une décision de promotion.

## T4 — Cache

Durées mesurées par `lancer.py` dans Docker, hors démarrage du conteneur

| Lancement | Durée | Étapes exécutées |
| --- | ---: | --- |
| Premier, trois essais | 19,3 s | Préparation, trois entraînements, choix, promotion |
| Deuxième, entrées inchangées | 0,1 s | Aucune étape recalculée |
| Troisième, ajout de n = 4 | 7,1 s | Nouvel entraînement, choix et promotion |

Le quatrième essai obtient 0,7564. Le meilleur reste l’essai n = 1.

## T5 — Branches explicites

```python
@dsl.component(base_image=IMAGE)
def signaler_refus(f1: float, seuil: float):
    print(f"Refus : F1 = {f1:.4f}, sous le seuil {seuil}")
```

La branche `dsl.Else()` appelle `signaler_refus` après `dsl.If`. Les quatre essais ont été exécutés sans cache pour chaque seuil.

| Seuil | Sortie observée | Durée Docker |
| --- | --- | ---: |
| 0,85 | `Refus : F1 = 0.8445, sous le seuil 0.85` | 27,6 s |
| 0,80 | `Modèle promu (F1 = 0.8445)` | 17,9 s |

Les journaux montrent l’exclusion de la branche opposée dans les deux cas.

## Discussion — Questions de synthèse

Les questions suivantes reprennent les concepts du support. L’énoncé lié dans la démarche n’était pas accessible lors du travail.

1. **Orchestrer et tracer.** KFP planifie les tâches, transmet leurs sorties et applique les conditions. MLflow conserve les paramètres, métriques et versions des essais pour les comparer.
2. **DAG et cycles.** Les flèches expriment les dépendances. Un cycle empêcherait de déterminer quelles tâches peuvent démarrer.
3. **Composants et sorties.** Chaque composant dispose de son propre environnement, d’où les imports internes. Le F1 est un paramètre numérique, le modèle est un artefact écrit sur disque.
4. **Compilation, cache et condition.** Compiler décrit le graphe. Le cache réutilise les sorties si la tâche et ses entrées sont inchangées et les artefacts disponibles. Une condition ignore la branche dont le prédicat est faux.
5. **Choix d’une plateforme.** Dix modèles entraînés régulièrement par plusieurs équipes justifient une orchestration partagée si l’équipe peut l’exploiter. Pour sentiment-app, un entraînement occasionnel de quelques secondes peut rester sous forme de scripts et de DVC. Une plateforme devient utile si la fréquence, le nombre de modèles ou le nombre d’équipes augmente.

## Interface Kubeflow — T6 à T10

### T6 — Interface

Un cluster local kind avec Kubernetes 1.31.4 a été démarré. L’interface Kubeflow Pipelines a été ouverte sur `http://localhost:8081` avec un port-forward. Elle affiche les pipelines, expériences, exécutions et artefacts.

Les sondes de disponibilité de l’installation de développement ont été adaptées aux routes effectivement exposées par les images utilisées.

### T7 — Adaptation au cluster

`pipeline_cluster.py` utilise l’image `tp8-kfp:cluster`, le chemin `/donnees/demo_reviews.csv` et produit `pipeline_cluster.yaml`. La compilation a été vérifiée et les cinq exécuteurs référencent cette image. Le YAML généré est exclu de Git.

### T8 — Import et exécution à 0,80

Le pipeline compilé a été importé sous le nom `sentiment-app-tp8` et une expérience `TP8 sentiment-app` a été créée. Le graphe était visible dans l’interface. Le run `TP8 promotion 0.80` est resté bloqué pendant le démarrage du pod, lors du montage d’un volume requis par Kubeflow. Il a été arrêté. La promotion sur cluster et sa durée n’ont donc pas été vérifiées.

### T9 — Refus et cache sur cluster

Deux runs supplémentaires, à 0,80 et 0,85 avec le cache désactivé, ont rencontré le même blocage au démarrage. Le cache et le refus ont été vérifiés dans les exécutions Docker de T4 et T5. Aucune durée ni capture de promotion ou de refus réussi sur cluster n’est disponible.

Le cluster local `tp8-lab` a été suspendu après les essais. Ses données sont conservées dans le conteneur Docker `tp8-lab-control-plane`. Sur ce poste, il peut être redémarré avec `docker start tp8-lab-control-plane`. Le fichier de configuration Kubernetes utilisé est conservé localement dans `tp8/.tools/kubeconfig` et exclu de Git.

### T10 — Bilan

1. Le T1 Docker local a duré 17,6 s. La durée sur cluster n’a pas pu être mesurée. Elle dépend des démarrages de pods, de l’ordonnancement et du transfert des artefacts.
2. En local, les essais passent successivement, comme le montrent les horodatages des journaux. Sur un cluster, les branches indépendantes peuvent se chevaucher si les ressources le permettent. Les runs bloqués ne permettent pas de confirmer ce chevauchement.
3. Les pods ne voient pas le dossier du poste. L’image embarque le petit CSV. Pour 10 Go, un stockage objet partagé ou un volume persistant permettrait de lire les données sans reconstruire l’image à chaque modification.
4. Kubeflow affiche le graphe, les dépendances, les pods et les branches exécutées. MLflow facilite la comparaison des métriques et paramètres des essais ainsi que la gestion des versions de modèles.
