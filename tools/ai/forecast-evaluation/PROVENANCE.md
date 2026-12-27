# Provenance — métriques probabilistes

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

| Fichier source figé | Blob | Adaptation |
|---|---|---|
| [trame-chartist-research/research/benchmark_synthetic/bootstrap.py](https://github.com/goldaj/trame-chartist-research/blob/7be7eb18b2fa09dc27b5c53e66841c8c040f215a/research/benchmark_synthetic/bootstrap.py) | `a3c803eab60d09cfc7f8112cbdb10f23dce49203` | moving_block_interval conservé, validation de seed et entrée explicite ; pas des données ou fonctions de regroupement de marché |
| [trame-chartist-research/research/p1b0_numerics/rollout.py](https://github.com/goldaj/trame-chartist-research/blob/7be7eb18b2fa09dc27b5c53e66841c8c040f215a/research/p1b0_numerics/rollout.py) | `a6a239b427385f964b803422b571b43e09e95548` | empirical_crps seul, noms en unités génériques ; aucun modèle |
| [trame-chartist-research/research/p1b0_numerics/calibration.py](https://github.com/goldaj/trame-chartist-research/blob/7be7eb18b2fa09dc27b5c53e66841c8c040f215a/research/p1b0_numerics/calibration.py) | `80257c4317abac950556e1b5c08ee916a74adffe` | score_ensemble et mc_replicate_crps, champ CRPS et avertissement neutralisés ; mêmes métriques |
| [arpet/tools/train-forecast.py](https://github.com/goldaj/arpet/blob/28cdce01f837a0b5ef5c11ad6e0e07ed6ab05e27/tools/train-forecast.py) | `17a9e1a459e17606998705b56dc9a5e2993ea8e9` | performance, paires prédites/réelles passées sans callback ; null si ROC-AUC indéfinie, validation entrées |

Dépôts publics du propriétaire ; pas de LICENSE racine détectée pour AR Pet ou TRAME. Réutilisation autorisée dans Agent Toolkit privé, sans présumer de droits à une redistribution. NumPy reste une dépendance séparée avec sa propre licence (pas de code NumPy copié). Aucun prix, modèle, trace AR, portefeuille, configuration, règle de trading ni résultat expérimental importé.

Parité : compare_source.py extrait exclusivement les définitions de fonctions revues via AST. Vérifier les SHA des blobs selon la [procédure locale](../../../docs/CI-AUTONOMY.md). Les tests automatiques restent synthétiques. Modifications de validation sur entrées invalides et renommage explicités dans README. Ne pas généraliser à une preuve d'efficacité d'un modèle ou une validation de sécurité ou d'exploitation. Adoption consommateur distincte.
