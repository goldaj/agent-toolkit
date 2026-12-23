# Évaluation IA hors ligne (P2-C)

Entrées locales explicites : sorties autorisées déjà calculées, fixtures fictives uniquement dans Agent Toolkit. Aucun lancement de modèle, d'agent, de campagne, d'entraînement, d'expérience ou d'API ; les adaptateurs et jeux de données restent dans les projets. Lire [cartographie et preuves P2-C](../../docs/P2-C-AI-EVALUATION-AUDIT.md) et [GOLD-R&D](../../standards/scientific-methodology.md).

| Besoin | Outil et documentation | Origine |
|---|---|---|
| Latence des étapes d'un tour et usage de tokens réellement observé, agrégation Jade hors ligne. | [turn_metrics.py](turn-measurement/README.md) | Jade |
| Mesure du rappel top-k, résultats supplémentaires et négatifs, tailles et durées, extraite de Jade. | [retrieval_metrics.py](retrieval-evaluation/README.md) | Jade |
| Exactitude de réponses enregistrées, complétude, discordance et comparaison appariée, Prompt Engineering Lab. | [paired_evaluate.py](paired-evaluation/README.md) | Prompt Engineering Lab |
| Percentiles de latence et cohérence de préfixes enregistrés, Inference Optimisation Lab. | [evidence_metrics.py](inference-evidence/README.md) | Inference Optimisation Lab |
| Notations humaines préexistantes, grille et appariement vérifié, tutoriel Mini LLM. | [human_review.py](human-review/README.md) | Tutoriel Mini LLM |
| Contrôle de petites partitions de corpus, doublons, licences déclarées, familles et Jaccard, tutoriel Mini LLM. | [corpus_audit.py](corpus-audit/README.md) | Tutoriel Mini LLM |
| Brier et ROC-AUC sur probabilités enregistrées, issu d'AR Pet sans entraînement. | [binary_scores.py](forecast-evaluation/README.md) | AR Pet |
| CRPS empirique, quantiles et couverture d'ensembles positifs déjà calculés, issu de TRAME. | [ensemble_scores.py](forecast-evaluation/README.md) | TRAME |
| Intervalle exploratoire de gains appariés par bootstrap en blocs, issu de TRAME. | [paired_block.py](forecast-evaluation/README.md) | TRAME |

Le [bundle benchmark de production IA](../../skills/ai-production-benchmark/SKILL.md) déjà disponible conserve ses fonctionnalités de compteurs/temps/cache/coût et son emplacement. Les guides expliquent contrats, provenance, tests et limites. Sauf ensemble_scores.py et paired_block.py (NumPy figé), outils en bibliothèque standard Python 3.11+. Suivre les tests du dossier et distinguer validation technique de preuve de qualité empirique.
