# Métriques hors ligne de preuves d'inférence déjà collectées

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

Noyaux existants de vérification par run d'Inference Optimisation Lab, séparés de son protocole A0/A1 + A/B/C/D. Python 3.11+ et bibliothèque standard uniquement. Rien n'est mesuré par cet outil : il traite des fichiers locaux fournis explicitement. Les fixtures et tous les exemples sont synthétiques.

## Mesures de latence

`samples.json` contient une liste d'entiers en nanosecondes (par exemple `[1000000,2000000,3000000]`). La durée totale en ns est fournie séparément :

```sh
python tools/ai/inference-evidence/evidence_metrics.py latency samples.json --duration-ns 1000000000
```

`latency_metrics(values, duration_ns)` calcule count, p50, p95, p99 et max en millisecondes par rang le plus proche arrondi vers le haut, sans interpolation. 1–200 000 observations, entiers entre 0 et la durée inclus. `sparse_p99_tail` signale n inférieur à 1 000, pas une mesure d'incertitude. Les événements et la fenêtre de collecte doivent être comparables, sans prétendre à une latence de modèle si la trace porte sur des canaris applicatifs ou le système.

## Cohérence de séquences enregistrées

Fichiers séparés `candidate.json` : `{"fixture-1":[2,5]}` ; `reference.json` : `{"fixture-1":[2,5,6]}`.

```sh
python tools/ai/inference-evidence/evidence_metrics.py prefixes candidate.json reference.json
```

L'appel `compare_tokens(candidate, reference)` renvoie un booléen et le nombre de tokens enregistrés appartenant aux requêtes dont toute la séquence est un préfixe exact de la référence. Une requête divergente n'est pas comptée même partiellement. Une requête absente de la référence échoue ; une référence avec des requêtes non observées, ou même un candidat vide, peut donner cohérence vraie avec un nombre de tokens nul. Une cohérence vraie n'est pas une preuve de complétude, d'indépendance de la référence, de fidélité réelle du modèle ou d'authenticité des données. Requêtes de 1–80 caractères ASCII selon le format historique, identifiants de tokens entiers non négatifs sur 32 bits, référence non vide, maximum 20 000 requêtes et 200 000 tokens par table ; maximum 2 Mo par fichier JSON. Les entrées invalides sont rejetées (code 2) ; une divergence rapportée est un résultat calculé, non une erreur d'exécution.

Ne pas publier de chaînes de tokens pouvant reconstruire du contenu utilisateur, d'identifiants de session ni de journaux réels. Utiliser uniquement des relevés locaux autorisés et minimisés. Ce programme ne collecte pas de télémétrie, ne calcule pas de hash d'identité du modèle, n'exécute pas de modèle, n'active pas de contrôleur de ressources et ne produit aucun verdict scientifique. Les portes d'admissibilité spécifiques, vérification des manifestes/empreintes et sonde passive restent définies dans le Lab. L'évaluation du coût, cache et quota par lot reste couverte par le [bundle existant ai-production-benchmark](../../../skills/ai-production-benchmark/SKILL.md) et n'est pas dupliquée ici.

## Vérification et provenance

```sh
python -B -m unittest discover -s tools/ai/inference-evidence/tests -p 'test_*.py' -v
```

Sources épinglées au commit `73d7c2d9c0533637f5c0c270a68d12393bf28694` :

- [lab/scripts/verify_run.py](https://github.com/goldaj/inference-optimisation-lab/blob/73d7c2d9c0533637f5c0c270a68d12393bf28694/lab/scripts/verify_run.py), blob `df8e5dc49a0ae17d40262762de863f0ed8d222e4` : `latency_metrics, token_map, compare_tokens`.
- [lab/scripts/audit_experiment.py](https://github.com/goldaj/inference-optimisation-lab/blob/73d7c2d9c0533637f5c0c270a68d12393bf28694/lab/scripts/audit_experiment.py), blob `37c4bb7942d2b5ccd304172897bd9dd91694bbf6` : `InvalidStudy, _id, _int` et leurs constantes.

Adaptation : interface explicite de lecture locale, durée directement validée, règles et formules historiques conservées, aucune identité réelle ou schéma du protocole repris. Pas de licence racine détectée ; réemploi interne autorisé par le propriétaire dans son référentiel privé, aucune concession de droits à des tiers déduite. Script `tests/compare_source.py` : vérifier les deux blobs exacts, puis comparer 4 fixtures de latence et 5 de préfixes à leurs fonctions source. Lui passer les deux fichiers originaux dans l'ordre verify_run.py puis audit_experiment.py, obtenus via accès autorisé.
