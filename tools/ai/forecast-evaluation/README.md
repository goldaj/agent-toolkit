# Évaluation locale de prévisions (P2-C)

Trois capacités existantes généralisées depuis TRAME et AR Pet. Les outils évaluent exclusivement des sorties préalablement calculées et autorisées ; aucun modèle, entraînement, téléchargement de données ou API, aucun traitement d'ordres ni déploiement. Utiliser des exemples fictifs, documenter unités, provenance, splits et protocole conformément à GOLD-R&D. Python 3.11+ ; binary_scores.py n'utilise que la bibliothèque standard. Les deux autres conservent NumPy pour la parité des quantiles et du générateur pseudo-aléatoire (version testée : 2.3.5 ; dépendance figée dans requirements.txt).

```sh
python -m pip install -r tools/ai/forecast-evaluation/requirements.txt
python tools/ai/forecast-evaluation/binary_scores.py tools/ai/forecast-evaluation/examples/binary.json
python tools/ai/forecast-evaluation/ensemble_scores.py tools/ai/forecast-evaluation/examples/ensemble.json
python tools/ai/forecast-evaluation/paired_block.py tools/ai/forecast-evaluation/examples/paired-gains.json --block 4 --resamples 100
```

## 1. Brier et ROC-AUC (AR Pet)

Input JSON : liste non vide de paires [probabilité, résultat réel binaire entier], probabilité finie entre 0 et 1. binary_scores(data) calcule les effectifs, Brier (erreur quadratique moyenne sur probabilité, plus faible meilleur), et ROC-AUC (rang de positives contre négatives, demi-crédit pour ex aequo). AUC non définie s'il manque une classe : **null** plutôt que le 0 sentinelle historique. Un score AUC ne vérifie pas la calibration et ne choisit pas de seuil opérationnel. L'apprenant de risque de perdre le suivi visuel, variables de caméra, lecture des journaux, variantes et génération des poids restent dans le dépôt AR Pet.

## 2. Calibration d'ensemble et CRPS (TRAME)

Input JSON : objet {draws: [...], observed: valeur, anchor: référence}. Toutes les valeurs doivent être finies strictement positives, en **même unité** de mesure (durée, longueur, etc.), au moins deux tirages pour score_ensemble. Cette restriction conserve celle du code original et la renormalisation numérique par observation. L'outil ne convient pas tel quel aux variables signées ou nulles. Calcule quantiles empiriques linéaires, erreurs absolues médiane/référence, CRPS empirique en unité native et couverture/largeur des intervalles 50/80/90 %. Couverture ponctuelle : un booléen par intervalle, pas une preuve de bonne calibration populationnelle. Plus petit CRPS empirique est meilleur à observations comparables ; ne pas le présenter comme estimation non biaisée de CRPS de la loi sous-jacente. Le champ historique crps_price_units devient crps_native_units. Les autres sorties numériques sont conservées.

Le module expose également empirical_crps(draws, observed) (un tirage minimum) et mc_replicate_crps(draw_group, observed) : au moins trois ensembles simulés **indépendants** évalués sur la même observation, erreur standard Monte Carlo, pas incertitude entre cas/régimes d'évaluation. Aucun tirage généré par cet outil et aucune simulation déclenchée.

## 3. Bootstrap apparié par blocs (TRAME)

Input JSON : vecteur ordonné de gains appariés déjà calculés, finis, tous dans une unité comparable et sur mêmes cas. Conserver chronologie, provenance, groupements et dépendances ; calculer le gain avec convention de signe prédéfinie dans le projet consommateur. Ne pas mélanger différentes populations ou unités. Les blocs glissants (longueur block, historique 20) sont tirés avec remise, concaténés et tronqués à la taille initiale, puis moyen des gains. Il faut au moins deux longueurs de blocs ; resamples entre 100 et 10000 (défaut 1000), seed entier non négatif (défaut historique 20261025). Sortie : gain moyen observé, intervalle percentile 95 %, moyenne des réplications, seed et paramètres.

**Exploratoire** : l'intervalle conditionné sur les données observées ne tient pas automatiquement compte des changements de régime, sélection, chevauchement de labels, multiplicité ou contamination. Ne pas lire l'intervalle comme p-value ou transformer en preuve d'une supériorité confirmatoire. Choisir longueur de bloc et critères a priori, documenter incertitude, conserver échecs. L'outil n'induit aucune recommandation d'investissement ni règle d'exécution.

## Tests

```sh
python -m unittest discover -s tools/ai/forecast-evaluation/tests -p 'test_*.py' -v
```

Parité sur fonctions figées via compare_source.py (source AST pure ; pas d'import du projet, aucune expérience). 11 tests locaux positifs/négatifs ; comparaison des sorties sur 3 intervalles seedés, 3 cas CRPS et ensemble, 1 comparaison Monte Carlo, 5 cas Brier/AUC et changement explicite de la valeur indéfinie. [Provenance](PROVENANCE.md). Tests synthétiques uniquement, aucune exécution modèle, GPU, réel marché ou données de production.
