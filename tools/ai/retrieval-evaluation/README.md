# Mesures locales de recherche d'information / rappel

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

Évaluation des résultats déjà produits d'une recherche classée, issue du benchmark contexte Jade. Python 3.11+, bibliothèque standard, aucun modèle, encodeur, stockage mémoire, corpus, fournisseur ou conversation requis.

```python
import sys
sys.path.insert(0, "tools/ai/retrieval-evaluation")
from retrieval_metrics import score

rows = [
    ("expected-a", ["other", "expected-a"], 42, 3.6),
    ("", [], 0, 1.4), # question négative : aucun élément attendu
]
print(score(rows))
```

Chaque observation : identifiant opaque attendu (chaîne vide pour un négatif), séquence d'identifiants classés (chaînes), taille du résultat encodé mesurée en octets, durée mesurée en ms. Pas de calcul de distance sémantique ou de génération de réponse. Entrées neutres ou relevés minimisés autorisés seulement ; aucun texte, identité ou corpus privé à transférer.

- top3 (top-k si k explicite) : nombre de positifs avec l'élément attendu dans les k premiers éléments. Pas un pourcentage et pas MRR/NDCG.
- extra : nombre d'éléments différents de l'attendu dans les k premiers résultats des positifs. Les doublons sont comptés comme dans le benchmark d'origine.
- false_on_negative : nombre de négatifs ayant au moins un résultat, même hors top-k.
- bytes : somme des tailles mesurées, sans estimation depuis la longueur de texte.
- median_ms : médiane des durées ; p95_ms : quantile nearest-rank historique, arrondis à 0,01 ms.
- Valider les relevés (k et jeu non vide, durées et tailles finies non négatives). Pour comparer des variantes, utiliser mêmes questions, contexte, référentiel de pertinence, échantillonnage et environnement. Un meilleur score synthétique ne constitue pas une preuve de qualité sur la mémoire réelle.

## Provenance et recette
[Source Jade figée](https://github.com/goldaj/jade-vtuber/blob/37350073a1a786cb55c83d3b510af178ea65eda7/tools/jade_context_benchmark.py), blob `c0bccf0690aac96aef525b92eb68ade505680482`. Extraction de distribution et des compteurs correct/extras/unrelated/total_bytes dans la boucle d'évaluation. Top k configurable (défaut 3), observations génériques explicitables et validées ; ni données, ni assertions spécifiques, ni backend, ni benchmark actif copiés. Aucune licence racine détectée dans Jade à cette révision : réemploi dans le toolkit du propriétaire, sans présumer une licence de redistribution.

```sh
python -m unittest discover -s tools/ai/retrieval-evaluation/tests -p 'test_*.py' -v
python tools/ai/retrieval-evaluation/tests/compare_source.py /chemin/source/jade_context_benchmark.py
```

La comparaison vérifie quatre cas synthétiques en extrayant via AST les instructions originales de score et la distribution, sans importer ni lancer le pipeline Jade. Vérifier le blob de la source avant exécution. La recette réelle de recherche et les seuils restent dans chaque projet.
