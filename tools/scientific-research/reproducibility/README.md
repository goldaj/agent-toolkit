# Comparaison sémantique de résultats scientifiques (CSV)

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

Le comparateur existant de RETRO-LAB (recherche-anciens-brevets) est détaché de la régénération des modèles physiques. Il prend deux fichiers CSV UTF-8 locaux déjà produits ; il ne lance aucun modèle ni expérience, n'écrit pas de résultat et n'appelle aucun service. Python 3.11+, bibliothèque standard.

```sh
python tools/scientific-research/reproducibility/compare_csv.py reference.csv resultat.csv --numeric measure --rel-tol 1e-10 --abs-tol 1e-9
```

Colonnes, ordre des lignes et textes sont strictement comparés. Indiquer explicitement les colonnes numériques (math.isclose, valeurs finies uniquement, tolérances historiques par défaut). CSV vides, lignes malformées, doublons de noms, différence de cardinalité et valeurs non finies sont rejetés. Échec : code de sortie non nul et premier écart localisé ; succès : OK. Le comparateur n'est pas un test statistique, une preuve de modèle correct ou un comparateur insensible à l'ordre. Préparer unités, schéma et seuils avant le test. Ne pas utiliser de données confidentielles dans les fixtures.

```sh
python -m unittest discover -s tools/scientific-research/reproducibility/tests -p 'test_*.py' -v
```

Source : [tools/check_results.py figé](https://github.com/goldaj/recherche-anciens-brevets/blob/f5f6f1ee535fafbd25eeef9e27385addcf331c99/tools/check_results.py), blob 2cfb931569b19d766a2d9e5c6d7ce8df3e12199b. Extraction de read_csv et compare_csv ; la liste JOBS, la génération des simulations et les fichiers de résultats restent au laboratoire. Dépôt source sans licence racine détectée : réemploi autorisé par le propriétaire dans son référentiel privé ; aucune concession de droits à des tiers déduite. Parité sur cinq cas synthétiques via la [procédure locale](../../../docs/CI-AUTONOMY.md) ; [preuves et limites](../../../docs/P2-B-AR-SIMULATION-AUDIT.md).
