# Contrôle de corpus et contamination entre partitions

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

Python 3.11+ ; bibliothèque standard, aucune génération, entraînement, téléchargement ou API. Port léger du contrôleur pédagogique existant, pour des **petits corpus** au format JSONL local. À chaque ligne : id, text, license, source et family (chaînes non vides). Déclarer explicitement la provenance et les droits des textes ; l'outil teste la conformité de la déclaration à une liste d'autorisation, pas l'existence des droits réels.

```sh
python tools/ai/corpus-audit/corpus_audit.py corpus.jsonl --seed 7 --threshold 0.8 --ngram-size 5
# Pour une politique de corpus approuvée différente, donner explicitement --allowed-licenses
```

load valide les champs et licences, normalise NFKC + casefold + espaces pour détecter les doublons exacts ; même contenu dans deux familles ou identifiant répété = erreur, doublon exact dans une famille = dédoublonnage conservant la première occurrence. La liste historique CC0-1.0, CC-BY-4.0, PDM-1.0 est une politique pédagogique conservatrice, paramétrable (allowed_licenses). Le module ne modifie pas les textes.

split exige au moins 3 familles. Classement déterministe via SHA-256 seed:family, max(1, nombre de familles // 10) familles pour validation, autant pour test, autres pour train ; aucune famille scindée. Il s’agit du comportement historique, pas d'une proportion par nombre de documents, ni d'une stratification optimale. summary rapporte documents, familles, licences par partition. check_overlap compare toutes les paires inter-partitions par Jaccard de n-grammes de mots (5 par défaut, seuil 0,8 inclus), échoue si une paire dépasse le seuil ; les textes avec moins de n mots n'ont pas de shingles. Adapter taille/seuil selon un protocole préétabli. Pour des partitions fournies, appeler check_overlap directement (le contrôle d'identité/famille exact effectué par load/split n'est pas répété par cette seule fonction). Aucun contrôle sémantique ou preuve d'indépendance complète ; coût quadratique, pas de prétention à l'audit de corpus massifs. Le CLI fonctionne en mémoire et ne crée ni split ni corpus sur disque : rapport agrégé sur stdout, code d'erreur si contrôle non conforme. En cas d'échec, l'identifiant des documents peut être affiché ; ne pas utiliser d'identifiants personnels.

## Tests

```sh
python -m unittest discover -s tools/ai/corpus-audit/tests -p 'test_*.py' -v
python tools/ai/corpus-audit/tests/compare_source.py /chemin/checkout-tutoriel-fige
```

Fixtures synthétiques uniquement, parité avec les fonctions sources figées et tests de validation négative ; aucun corpus réel n'est copié, entraîné ou exploité.

## Provenance

[mini_llm/corpus.py](https://github.com/goldaj/tuto-mini-llm-from-scratch/blob/9681e96cc4329a78a41a4d52b982d8ec1630bb4f/mini_llm/corpus.py) · blob `39ab65d2b1c102f180b8fd6512030c3319ffb020` : load/validate_record, normalized/shingles/check_overlap, family_rank/split/summary. Seules options nouvelles : taille de n-grammes et allowlist de licences explicites, et wrapper CLI en lecture seule. Defaults et algorithmes historiques préservés. mini_llm/disk_corpus.py, SQLite, tokenizer et pipeline d'entraînement restent dans le tutoriel ; pas de transfert de données ni nouvelle infrastructure. Source sans fichier LICENSE racine détecté ; réemploi interne autorisé par le propriétaire dans son référentiel privé, sans présumer de droits de redistribution à un tiers.
