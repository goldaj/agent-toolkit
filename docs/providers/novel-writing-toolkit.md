# Novel Writing Toolkit — fournisseur littéraire autonome

**Décision du propriétaire (23 décembre 2026) :** conserver l'ensemble de Novel Writing Toolkit dans son [dépôt dédié](https://github.com/goldaj/novel-writing-toolkit/tree/44500d443f333291cd869608aa695f38dc56f86b), sur le même principe que VTube Physics Lab. Agent Toolkit est son point d'entrée de découverte et de gouvernance ; le code, la documentation détaillée, les exemples et les tests restent au fournisseur. Ne pas recopier une deuxième implémentation dans `tools/writing/`.

**Référence figée pour cette cartographie :** `goldaj/novel-writing-toolkit`, `main`, [`44500d443f333291cd869608aa695f38dc56f86b`](https://github.com/goldaj/novel-writing-toolkit/tree/44500d443f333291cd869608aa695f38dc56f86b). Dépôt public : ne jamais y versionner textes privés, dossiers de travail, rapports, annotations ou clés. Les scripts génériques recommandés utilisent Python 3.10+ et la bibliothèque standard ; les anciens utilitaires ont des contrats distincts. Aucune installation automatique chez les consommateurs.

## Choisir une capacité

| Besoin | Identifiant catalogue | Entrées dans le fournisseur |
|---|---|---|
| Préparer, vérifier, assembler et exporter EPUB 3 | `manuscript-tooling` | [manuscript_pipeline.py](https://github.com/goldaj/novel-writing-toolkit/blob/44500d443f333291cd869608aa695f38dc56f86b/tools/manuscript_pipeline.py), bibliothèque [epub_export.py](https://github.com/goldaj/novel-writing-toolkit/blob/44500d443f333291cd869608aa695f38dc56f86b/tools/epub_export.py) |
| Détecter des conséquences de révisions | `narrative-impact-analysis` | [narrative_impact.py](https://github.com/goldaj/novel-writing-toolkit/blob/44500d443f333291cd869608aa695f38dc56f86b/tools/narrative_impact.py), [chronology_to_dossier.py](https://github.com/goldaj/novel-writing-toolkit/blob/44500d443f333291cd869608aa695f38dc56f86b/tools/chronology_to_dossier.py) |
| Analyser chronologie, savoirs, causalité et revoir les alertes | `narrative-memory-tooling` | [narrative_intelligence.py](https://github.com/goldaj/novel-writing-toolkit/blob/44500d443f333291cd869608aa695f38dc56f86b/tools/narrative_intelligence.py), [narrative_memory.py](https://github.com/goldaj/novel-writing-toolkit/blob/44500d443f333291cd869608aa695f38dc56f86b/tools/narrative_memory.py), [narrative_reviews.py](https://github.com/goldaj/novel-writing-toolkit/blob/44500d443f333291cd869608aa695f38dc56f86b/tools/narrative_reviews.py), [import_legacy_narrative.py](https://github.com/goldaj/novel-writing-toolkit/blob/44500d443f333291cd869608aa695f38dc56f86b/tools/import_legacy_narrative.py) |
| Proposer des annotations via un modèle local et valider à la main | `local-narrative-assistance` | [narrative_local_assist.py](https://github.com/goldaj/novel-writing-toolkit/blob/44500d443f333291cd869608aa695f38dc56f86b/tools/narrative_local_assist.py), [narrative_curator.py](https://github.com/goldaj/novel-writing-toolkit/blob/44500d443f333291cd869608aa695f38dc56f86b/tools/narrative_curator.py) |

## Installation et usage local

Cloner le fournisseur séparément (ou réutiliser un clone local de confiance) et sélectionner la révision de référence. Depuis la racine du clone :

```sh
git clone https://github.com/goldaj/novel-writing-toolkit.git
cd novel-writing-toolkit
git checkout --detach 44500d443f333291cd869608aa695f38dc56f86b
python -m unittest discover -s tests -v
```

Aucune clé API ni abonnement IA nécessaire pour le workflow déterministe. Dans les commandes suivantes, utiliser un dossier de travail hors des dépôts publics et remplacer les chemins d'exemple par des chemins locaux autorisés.

### Production de manuscrit et EPUB

```sh
python tools/manuscript_pipeline.py init /chemin/prive/roman --chapters 5
# Renseigner les sections du projet et son project.json
python tools/manuscript_pipeline.py check /chemin/prive/roman --json
python tools/manuscript_pipeline.py build /chemin/prive/roman
python tools/manuscript_pipeline.py epub /chemin/prive/roman --author "Auteur"
```

Contrôles de sections, en-têtes, mots, phrases requises/interdites et sorties encadrées ; construction seulement après QA. Les sorties existantes ne sont pas remplacées sans option explicite. EPUB 3 reflowable : contrôler la liseuse et EPUBCheck avant publication. [Guide générique](https://github.com/goldaj/novel-writing-toolkit/blob/44500d443f333291cd869608aa695f38dc56f86b/docs/GENERIC_WORKFLOW.md) · [Guide EPUB](https://github.com/goldaj/novel-writing-toolkit/blob/44500d443f333291cd869608aa695f38dc56f86b/docs/EPUB_EXPORT.md).

### Révisions et mémoire narrative

```sh
python tools/narrative_impact.py examples/narrative-impact/avant examples/narrative-impact/apres --dossier examples/narrative-impact/dossier.json
python tools/narrative_intelligence.py audit examples/narrative-intelligence/avant examples/narrative-intelligence/memory-before.json
python tools/narrative_intelligence.py compare examples/narrative-intelligence/avant examples/narrative-intelligence/apres examples/narrative-intelligence/memory-before.json examples/narrative-intelligence/memory-after.json
```

Ces exemples sont les fixtures fictives du fournisseur. Les outils de conversion et d'import exposent leurs options avec `--help`. Les rapports peuvent contenir des extraits de texte : ne pas les envoyer sur un service ni les committer sans accord. Les liens/chronologies sont déclaratifs : une chaîne causale, une hypothèse lexicale ou une alerte ne prouvent pas à elles seules la cohérence ou l'incohérence d'un roman. [Narrative Impact](https://github.com/goldaj/novel-writing-toolkit/blob/44500d443f333291cd869608aa695f38dc56f86b/docs/NARRATIVE_IMPACT.md) · [Narrative Intelligence Engine](https://github.com/goldaj/novel-writing-toolkit/blob/44500d443f333291cd869608aa695f38dc56f86b/docs/NARRATIVE_INTELLIGENCE_ENGINE.md).

### Assistance IA locale facultative

Le modèle Ollama local est distinct du pipeline sans IA. Autorisation explicite `--allow-local-model`, endpoint loopback seulement, pas de proxy et redirections refusées dans le code inspecté. L'opérateur choisit un modèle local approuvé ; pas d'installation ni d'exécution de modèle par le catalogue. Consulter `python tools/narrative_local_assist.py --help` et les étapes `narrative_curator.py template/apply`. Les candidats sont refusés par défaut et nécessitent une validation humaine et un contrôle des sources avant intégration en mémoire. Les tests à réponses simulées ne qualifient pas un modèle réel ; vérifier aussi que le serveur local lui-même ne relaie pas de données vers un fournisseur tiers.

## Utilitaires historiques : ne pas les confondre avec les entrées génériques

| Script déjà présent | Qualification |
|---|---|
| assemble_manuscript.py, prepare_manuscript_sections.py, final_manuscript_qa.py | Variantes historiques à conventions éditoriales et chapitres spécifiques ; préférer le pipeline générique. |
| manuscript_metrics.py | Mesures utilisables sur chemin explicite mais liste de personnages par défaut liée au projet initial ; rendre la liste configurable avant recommandation générale. |
| prose_style_metrics.py | Mesures de prose française, tics lexicaux et conventions fixés ; interpréter avec précaution, profil éditorial à rendre configurable. |
| reflow_narrative_paragraphs.py | Fusion de paragraphes courts, exceptions textuelles spécifiques ; option écriture explicite, à généraliser avant emploi sur un autre livre. |
| extract_docx_corpus.py | Extraction locale DOCX, dépendance python-docx ; prévoir dossier de sortie neuf, gérer risque d'écrasement et erreurs de lot avant adoption. |
| extract_chatgpt_shares.py | Dépendance requests et accès réseau à des partages ; pas un outil hors ligne, ne jamais récupérer des conversations privées sans autorisation. |
| narrative_impact_ai.py | Extension OpenAI distante avec autorisation d'upload ; hors offre locale, aucune invocation ni clé. |

Le fournisseur compte **19 scripts Python** (10 du workflow et de la mémoire/assistance recommandés ci-dessus, bibliothèques comprises ; 8 historiques et 1 extension distante). Le catalogue ne prétend pas rendre les 19 scripts génériques ou testés sur chaque roman. Aucun développement de nouvelle capacité, aucune copie des sources du fournisseur et aucune consommation de manuscrit réel dans ce lot.

## Tests et maintenance

Contrôles remontés par GitHub au SHA de référence : [Generic manuscript toolkit](https://github.com/goldaj/novel-writing-toolkit/actions/runs/50511764051) et [Novel toolkit checks](https://github.com/goldaj/novel-writing-toolkit/actions/runs/50511764079), succès constatés. Agent Toolkit vérifie l'index et réexécute les tests du fournisseur figé sur ses fixtures historiques ; pas de modèle réel, de manuscrit privé ou de service externe. Ne pas confondre un test synthétique avec une recette éditoriale réelle.

Preuve d'intégration Agent Toolkit du 23 décembre 2026 : [workflow Literary provider reference](https://github.com/goldaj/agent-toolkit/actions/runs/51335406380), commit `8478f14c3d02d765275485c690ca310865ed9553` : catalogue de 14 capacités validé, **82 tests du fournisseur réussis** sur Python 3.11. Les quatre workflows historiques (bundles, Live2D, équilibrage, couverture jeux) ont également réussi. Aucun appel Ollama ni OpenAI réel et aucun manuscrit privé utilisés.

Quand une évolution générique est utile, proposer la modification et les tests **dans Novel Writing Toolkit**, puis remonter révision, interface, limites et preuve dans Agent Toolkit. Les améliorations d'un skill/prompt transversal restent dans Agent Toolkit. Le fournisseur n'est pas une dépendance vendored ; un consommateur choisit et fige sa révision. N'effectuer aucune migration de projet ni suppression de copie historique sans recette et autorisation.

[Cartographie littéraire et backlog](../P1-C-LITERARY-AUDIT.md) · [Skill narrative-review](../../skills/narrative-review/SKILL.md) · [Catalogue](../../TOOLING.md).
