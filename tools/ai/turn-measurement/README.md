# Mesure locale de tours d'interaction

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

Noyau extrait de Jade, sans runtime, fournisseur, réseau, compte, conversation ou stockage permanent. Python 3.11+, bibliothèque standard. Mesure des étapes d'un tour local ou préenregistré, par catégories neutres (platform, modality).

```python
import sys
sys.path.insert(0, "tools/ai/turn-measurement")
from turn_metrics import TurnMetrics

# Horloge synthétique en secondes : aucune inférence ou autre action.
clock = iter([.1, .2, .3]).__next__
metrics = TurnMetrics(clock=clock, phase_prefixes=("compute",))
metrics.begin(1, "local", "text", 0)
metrics.mark(1, "compute_start")
metrics.mark(1, "compute_end")
metrics.add_tokens(1, input_tokens=20, output_tokens=5)
metrics.end(1)
print(metrics.summary())
```

- Horloge monotone en secondes, queued_at dans la même base. mark conserve le premier horodatage depuis l'admission (ms), pas la durée réelle d'une phase.
- phase_prefixes définit les phases calculées par différence start/end (défaut historique memory, llm, delivery). duration enregistre uniquement une durée explicite finie et non négative pour une étape autorisée dans duration_stages (défaut historique stt_duration).
- max_samples (positif, défaut 128) limite la fenêtre *par groupe*. Le nombre de groupes/tours en attente n'est pas borné : groupes fixes et neutres, appeler end en cas d'échec/annulation, instance éphémère. Le consommateur choisit ses étapes et ne soumet ni identifiants réels ni texte. Les labels de groupe sont visibles dans le résumé.
- Usages tokens observés seulement (deux entiers non négatifs) ; inconnus non imputés. n compte les tours avec usage, non les appels fournisseurs. add_tokens cumule plusieurs usages par tour.
- Summary rapporte nombre d'observations par étape, p50/p95 par interpolation linéaire arrondis à 0,1 ms, failed (y compris les annulations) et usage. first_audible_ms et cost_usd demeurent null : ni mesure de perception ni estimation de coûts.
- Pas de contrôle de budgets, pas d'instrumentation automatique, pas de test de performances machine réel. Synchronisation concurrente, liaison au runtime et validation des labels/horloges restent chez le consommateur.

## Provenance et recette
[Source Jade figée](https://github.com/goldaj/jade-vtuber/blob/37350073a1a786cb55c83d3b510af178ea65eda7/src/jade_runtime/turn_metrics.py), blob `b1599230be1e00c38e9d74229be2801a984a4eea`. Classe TurnMetrics et _percentile extraits ; suppression de la liaison ContextVar/usage actif, phase_prefixes et duration_stages explicitables, validation du max_samples et des tokens au niveau de la classe. Comportement des entrées historiques valides maintenu. Aucune licence racine détectée dans Jade à cette révision : réemploi dans le toolkit du propriétaire, sans présumer une licence de redistribution.

```sh
python -m unittest discover -s tools/ai/turn-measurement/tests -p 'test_*.py' -v
python tools/ai/turn-measurement/tests/compare_source.py /chemin/source/turn_metrics.py
```

La comparaison requiert le fichier source épinglé, dont le blob doit être vérifié. Elle extrait uniquement la classe et la fonction pure via AST, sans importer Jade. Sept tours synthétiques, trois tailles de fenêtre. La recette de l'instrumentation du consommateur reste distincte.
