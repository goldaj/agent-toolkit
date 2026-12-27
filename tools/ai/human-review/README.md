# Notation humaine appariée (hors ligne)

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

Python 3.11+ ; bibliothèque standard, aucun modèle, réseau, compte, ni appel d'API. Ce port du tutoriel analyse des réponses **déjà générées et notées humainement**. Il n'évalue pas automatiquement la pertinence, la factualité ou la qualité d'un modèle.

```sh
python tools/ai/human-review/human_review.py ratings.jsonl key.json
# Profil explicite et comparaison à une référence, après notation
python tools/ai/human-review/human_review.py ratings.jsonl key.json --criteria accuracy clarity --min-scenarios 100 --pass-mean 1.5 --baseline reference --candidate variante
```

Entrée : JSONL dont chaque ligne contient id (identifiant opaque), user (prompt), answer (réponse), history facultatif (historique structuré ; défaut []) et les notes par critère (entiers de 0 à 2, pas de notes manquantes). Clé JSON séparée : liste d'objets id, checkpoint (nom de candidat), scenario (identifiant de scénario), family (famille), digest (SHA-256 produit **avant** notation avec la fonction response_digest). Ce digest lie id, user, answer, history mais n'est ni une signature, ni une protection si la clé est aussi modifiée. Conserver la clé à part des annotateurs jusqu'au dépouillement, ne jamais publier de prompts ou de réponses privées ; manipuler des fixtures et artefacts locaux autorisés.

Chaque scénario doit présenter exactement le même prompt, historique et famille pour tous les candidats ; au moins deux candidats distincts et un plan apparié complet. Les critères historiques sont pertinence, fluidite, coherence, style ; pour un autre projet déclarer ses critères et fixer le seuil et le minimum **avant** campagne, sans prétendre qu'un choix pédagogique (100 scénarios, moyenne >= 1,5 pour chaque critère) constitue une preuve statistique. La fonction paired_report calcule le delta des moyennes et un gate provisoire : minimum atteint, candidat au-dessus du seuil sur chaque critère, aucune dégradation de moyenne, au moins une amélioration. Ce n'est pas une décision automatique d'adoption.

Le module expose response_digest, diagnostics (texte vide, caractère de remplacement, fraction de mots répétés), score, paired_report et score_files. Les diagnostics automatiques ne sont pas des notes humaines. Le CLI lit les deux fichiers, écrit seulement le rapport JSON sur stdout et quitte avec erreur si les entrées sont invalides. Le rapport contient les noms de candidats fournis, jamais le contenu des prompts/réponses. Des horodatages, fingerprints de poids, licences de données et contrôles de génération restent du ressort du projet.

## Tests

```sh
python -m unittest discover -s tools/ai/human-review/tests -p 'test_*.py' -v
python tools/ai/human-review/tests/compare_source.py /chemin/checkout-tutoriel-fige
```

Tests de contrats et parité sur fixtures **synthétiques** uniquement, aucune évaluation humaine ni campagne réelle menée. Le second script compare les fonctions examinées dans les sources immuables, après vérification des blobs de référence.

## Provenance

- [mini_llm/evaluation.py](https://github.com/goldaj/tuto-mini-llm-from-scratch/blob/9681e96cc4329a78a41a4d52b982d8ec1630bb4f/mini_llm/evaluation.py) · blob `7d6ff56659a3c69c8ada40f769cea576d5952ebf` : response_digest, diagnostics, score, JSONL. Les fonctions de tokenisation et génération de prompts propres au tutoriel restent locales.
- [pretrained_llm/assessment.py](https://github.com/goldaj/tuto-mini-llm-from-scratch/blob/9681e96cc4329a78a41a4d52b982d8ec1630bb4f/pretrained_llm/assessment.py) · blob `b7b5e9c1ecc5536ea5d19b95df8a5e8acbb3a0ac` : paired_report.
- [score_evaluation.py](https://github.com/goldaj/tuto-mini-llm-from-scratch/blob/9681e96cc4329a78a41a4d52b982d8ec1630bb4f/score_evaluation.py) · blob `9b31b8e810bc261e1b678d14ced4eb9ab4c95fbe` : CLI historique, étendu aux profils explicites et au rapport apparié.

Les valeurs par défaut, le format de digest, la notation 0–2 et la forme des rapports restent compatibles. Source sans fichier LICENSE racine détecté ; réemploi dans le référentiel privé du propriétaire, sans présumer une licence de redistribution. Aucune source métier, donnée personnelle ou scénario du tutoriel transféré.
