# Novel Writing Toolkit — fournisseur littéraire autonome

**Décision du propriétaire (23 décembre 2026) :** conserver l'ensemble de Novel Writing Toolkit dans son [dépôt dédié](https://github.com/goldaj/novel-writing-toolkit/tree/e5f8ca181169f61feebc2d13281212756246d1b8), sur le même principe que VTube Physics Lab. Agent Toolkit est son point d'entrée de découverte et de gouvernance ; le code, la documentation détaillée, les exemples et les tests restent au fournisseur. Ne pas recopier une deuxième implémentation dans `tools/writing/`.

**Référence figée pour cette cartographie :** `goldaj/novel-writing-toolkit`, `main`, [`e5f8ca181169f61feebc2d13281212756246d1b8`](https://github.com/goldaj/novel-writing-toolkit/tree/e5f8ca181169f61feebc2d13281212756246d1b8). Dépôt public : ne jamais y versionner textes privés, dossiers de travail, rapports, annotations ou clés. Les scripts génériques recommandés utilisent Python 3.10+ et la bibliothèque standard ; les anciens utilitaires ont des contrats distincts. Aucune installation automatique chez les consommateurs.

## Choisir une capacité

| Besoin | Identifiant catalogue | Entrées dans le fournisseur |
|---|---|---|
| Préparer, vérifier, assembler et exporter EPUB 3 | `manuscript-tooling` | [manuscript_pipeline.py](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/tools/manuscript_pipeline.py), bibliothèque [epub_export.py](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/tools/epub_export.py) |
| Détecter des conséquences de révisions | `narrative-impact-analysis` | [narrative_impact.py](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/tools/narrative_impact.py), [chronology_to_dossier.py](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/tools/chronology_to_dossier.py) |
| Analyser chronologie, savoirs, causalité et revoir les alertes | `narrative-memory-tooling` | [narrative_intelligence.py](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/tools/narrative_intelligence.py), [narrative_memory.py](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/tools/narrative_memory.py), [narrative_reviews.py](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/tools/narrative_reviews.py), [import_legacy_narrative.py](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/tools/import_legacy_narrative.py) |
| Métriques, style et conversion DOCX | `editorial-text-analysis` | [manuscript_metrics.py](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/tools/manuscript_metrics.py), [prose_style_metrics.py](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/tools/prose_style_metrics.py), reflow_narrative_paragraphs.py, extract_docx_corpus.py |
| Produire un livre audio local | `local-audiobook-production` | prepare_audiobook_chapters.py, generate_audiobook_audio.py, assemble_audiobook_m4b.py |
| Examiner une maquette PDF | `pdf-print-qa` | render_pdf.py |
| Proposer des annotations via un modèle local et valider à la main | `local-narrative-assistance` | [narrative_local_assist.py](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/tools/narrative_local_assist.py), [narrative_curator.py](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/tools/narrative_curator.py) |

## Installation et usage local

Cloner le fournisseur séparément (ou réutiliser un clone local de confiance) et sélectionner la révision de référence. Depuis la racine du clone :

```sh
git clone https://github.com/goldaj/novel-writing-toolkit.git
cd novel-writing-toolkit
git checkout --detach e5f8ca181169f61feebc2d13281212756246d1b8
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

Contrôles de sections, en-têtes, mots, phrases requises/interdites et sorties encadrées ; construction seulement après QA. Les sorties existantes ne sont pas remplacées sans option explicite. EPUB 3 reflowable : contrôler la liseuse et EPUBCheck avant publication. [Guide générique](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/docs/GENERIC_WORKFLOW.md) · [Guide EPUB](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/docs/EPUB_EXPORT.md).

### Révisions et mémoire narrative

```sh
python tools/narrative_impact.py examples/narrative-impact/avant examples/narrative-impact/apres --dossier examples/narrative-impact/dossier.json
python tools/narrative_intelligence.py audit examples/narrative-intelligence/avant examples/narrative-intelligence/memory-before.json
python tools/narrative_intelligence.py compare examples/narrative-intelligence/avant examples/narrative-intelligence/apres examples/narrative-intelligence/memory-before.json examples/narrative-intelligence/memory-after.json
```

Ces exemples sont les fixtures fictives du fournisseur. Les outils de conversion et d'import exposent leurs options avec `--help`. Les rapports peuvent contenir des extraits de texte : ne pas les envoyer sur un service ni les committer sans accord. Les liens/chronologies sont déclaratifs : une chaîne causale, une hypothèse lexicale ou une alerte ne prouvent pas à elles seules la cohérence ou l'incohérence d'un roman. [Narrative Impact](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/docs/NARRATIVE_IMPACT.md) · [Narrative Intelligence Engine](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/docs/NARRATIVE_INTELLIGENCE_ENGINE.md).

### Assistance IA locale facultative

Le modèle Ollama local est distinct du pipeline sans IA. Autorisation explicite `--allow-local-model`, endpoint loopback seulement, pas de proxy et redirections refusées dans le code inspecté. L'opérateur choisit un modèle local approuvé ; pas d'installation ni d'exécution de modèle par le catalogue. Consulter `python tools/narrative_local_assist.py --help` et les étapes `narrative_curator.py template/apply`. Les candidats sont refusés par défaut et nécessitent une validation humaine et un contrôle des sources avant intégration en mémoire. Les tests à réponses simulées ne qualifient pas un modèle réel ; vérifier aussi que le serveur local lui-même ne relaie pas de données vers un fournisseur tiers.

## Outils historiques généralisés et média — P1-C.2

[Guide des interfaces, profils, dépendances et provenance](https://github.com/goldaj/novel-writing-toolkit/blob/e5f8ca181169f61feebc2d13281212756246d1b8/docs/LOCAL_EDITORIAL_MEDIA.md). Les sept scripts existants ont été adaptés ou exposent désormais un mode générique : assemblage par découverte, préparation par frontières configurées, QA par profil, métriques par noms, tics stylistiques paramétrables, reflow avec exceptions explicites, import DOCX en dossier neuf. Les voies historiques fixes d'assemblage/préparation/QA restent disponibles pour compatibilité ; préférer le pipeline généraliste lorsque pertinent. Les calculs restent mécaniques et la tokenisation/style principalement français.

### Livre audio local

Trois scripts reprennent la chaîne de Résurrectés : découpe à l'identique, segmentation/rendu Kokoro local, assemblage M4B indexé. Entrées explicites `--root`, `--manifest` et source/sortie selon usage. FFmpeg/ffprobe requis, modèle Kokoro et voix préinstallés localement pour la synthèse. Aucun modèle réel n'a été testé ici ; rendu synthétique de substitution et encodeurs natifs testés.

### QA PDF

Le rendu de maquette du Garçon et la libellule est repris sous `tools/render_pdf.py` : pages, doubles-pages choisies par le projet et planches contacts. Dépendances locales PDFium/Pillow, dossier de sortie neuf ; aucune maquette, ressource ou règle confidentielle du livre copiée. Le contrôle visuel et prépresse reste humain.

### Autres utilitaires non hors ligne

`extract_chatgpt_shares.py` appelle le réseau et dépend de requests ; `narrative_impact_ai.py` utilise une API distante explicitement autorisée. Ces deux scripts ne font pas partie des capacités locales recommandées et ne sont pas invoqués par le catalogue ou par les tests avec des données privées.

Le fournisseur compte **24 scripts Python** (19 précédents, 4 commandes audio/PDF issues d'outils existants et 1 module commun de validation du manifeste). Sept capacités externes sont référencées. Aucun nouveau moteur, aucun duplicata dans Agent Toolkit.

## Tests et maintenance

Contrôles historiques de la version initialement référencée : [Generic manuscript toolkit](https://github.com/goldaj/novel-writing-toolkit/actions/runs/50511764051) et [Novel toolkit checks](https://github.com/goldaj/novel-writing-toolkit/actions/runs/50511764079), succès constatés. P1-C.2 : [94 tests réussis, aucun ignoré](https://github.com/goldaj/novel-writing-toolkit/actions/runs/51337314095) avec dépendances natives, y compris FFmpeg/ffprobe, DOCX et PDF synthétiques. [Contrôles Python 3.10/3.12](https://github.com/goldaj/novel-writing-toolkit/actions/runs/51337314114) réussis. Depuis le 26 décembre 2026, Agent Toolkit vérifie uniquement la cohérence des références locales. Les tests du fournisseur, y compris les dépendances optionnelles, restent dans sa propre CI. Pas de modèle réel, de manuscrit privé ou de service externe. Ne pas confondre un test synthétique avec une recette éditoriale réelle.

Preuve historique d'intégration Agent Toolkit du 23 décembre 2026 : [workflow Literary provider reference](https://github.com/goldaj/agent-toolkit/actions/runs/51335406380), commit `8478f14c3d02d765275485c690ca310865ed9553` : catalogue de 14 capacités validé, **82 tests du fournisseur réussis** sur Python 3.11. Les quatre workflows historiques (bundles, Live2D, équilibrage, couverture jeux) ont également réussi. Aucun appel Ollama ni OpenAI réel et aucun manuscrit privé utilisés.

Quand une évolution générique est utile, proposer la modification et les tests **dans Novel Writing Toolkit**, puis remonter révision, interface, limites et preuve dans Agent Toolkit. Les améliorations d'un skill/prompt transversal restent dans Agent Toolkit. Le fournisseur n'est pas une dépendance vendored ; un consommateur choisit et fige sa révision. N'effectuer aucune migration de projet ni suppression de copie historique sans recette et autorisation.

[Cartographie littéraire et backlog](../P1-C-LITERARY-AUDIT.md) · [Skill narrative-review](../../skills/narrative-review/SKILL.md) · [Catalogue](../../TOOLING.md).

## Portabilité du 26 décembre 2026

[PR du fournisseur nº 11](https://github.com/goldaj/novel-writing-toolkit/pull/11) fusionnée en [e5f8ca1](https://github.com/goldaj/novel-writing-toolkit/tree/e5f8ca181169f61feebc2d13281212756246d1b8). Les sept références externes suivent ensemble cette révision. La précédente `91a4cf91f6738fc6d67cfa87d568a305a479c660` reste la référence historique de P1-C.2 et le point de retour. Sous Windows, deux échecs sur 94 tests ont motivé la correction. Les profils reconnaissent désormais les titres CRLF sans changer les octets ni leur empreinte. Les documents PDF sont fermés même après rejet d’une paire de pages. [CI avec dépendances](https://github.com/goldaj/novel-writing-toolkit/actions/runs/51977778799) et 96 tests locaux réussis avec Python 3.11, FFmpeg, ffprobe et les dépendances éditoriales. Uniquement des exemples neutres, sans modèle réel, prépresse ni recette d’une œuvre.
