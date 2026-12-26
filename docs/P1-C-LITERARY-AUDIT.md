# P1-C — Cartographie littéraire Goldaj

Photographie du 23 décembre 2026, issue des 44 dépôts visibles et des arbres/README pertinents, des registres d'idées et de connaissances. Les manuscrits, exports de conversation, contenus de puzzles et données personnelles ne sont pas transférés ni nécessaires à l'inventaire. Contrôles sur branche par défaut, pas examen de toutes les archives/branches historiques.

**Décision du propriétaire :** Novel Writing Toolkit reste autonome comme VTube Physics Lab. Il est le fournisseur canonique des outils littéraires généralistes ; Agent Toolkit référence ses usages, révisions et garanties. Le lot précédent envisageant de copier le fournisseur sous tools/writing n'a pas été publié. Aucun outil littéraire inédit n'est créé.

| Dépôt ou projet | Situation | Décision |
|---|---|---|
| [Novel Writing Toolkit](https://github.com/goldaj/novel-writing-toolkit/tree/91a4cf91f6738fc6d67cfa87d568a305a479c660) | 24 scripts (19 à l'inventaire initial) : pipeline, EPUB, métriques historiques, impact, mémoire, annotation locale et curation ; tests synthétiques | [Fournisseur autonome](providers/novel-writing-toolkit.md), 7 capacités externes indexées après P1-C.2 ; aucun duplicata |
| [Résurrectés](https://github.com/goldaj/resurrectes/tree/2ddc81b71e8e8298dc4c478d4cbd31704350db07) | Outils historiques d'assemblage/extraction, métriques, QA, contrôle mémoire et chaîne audiobook | Les usages communs du pipeline sont déjà disponibles chez le fournisseur ; conserver les adaptations et les fichiers privés ; chaîne audio généralisée dans Novel Writing Toolkit ; adoption/voix réelle à recetter |
| [Le garçon et la libellule](https://github.com/goldaj/le-garcon-et-la-libellule/tree/f3a0fde51bce3324b8264407800fadf50ae9d002) | Contrôles éditoriaux, scripts visuels (rendus pages/doubles-pages/planches contacts), QA maquettes PDF et contrôle spécifique du livre | Rendu PDF paramétré dans le fournisseur ; contraintes de mise en page, texte et contenu privé du livre restent locaux. Aucun contenu ou outil d'énigme transféré. |
| [Books Prototypes](https://github.com/goldaj/books-prototypes/tree/d5c55d62ed13db79d951c1bc7d8cb37f7246e687) — Le Président utile | Manuscrits PDF versions 1.0/1.1 et Word de travail | Aucun outil dédié repéré ; consommateur possible de DOCX/pipeline et QA PDF |
| Books Prototypes — Le Dernier Train | Fiction courte en cours, source texte | Aucun outil dédié repéré ; consommateur possible de pipeline/QA |
| [Projects Incubator](https://github.com/goldaj/projects-incubator/tree/6425871c971b777b9c01f0731fd30ee79ceeead1/creatif-et-ecriture) | Livre pédagogique « Comprendre l'investissement — un livre pour ma famille », idée explicitement retenue | Cadrage seulement, pas de manuscrit ni outil actif identifié |
| Projects Incubator — Romance Multiverse et atelier de récits entrelacés | Concepts de visual novel et d'outillage narratif | Documentaire ; futur consommateur, aucune création anticipée |
| Notepad — Manga Director | Idée d'atelier de planches graphiques | Pas d'outil lancé repéré ; distinguer narration et composition graphique |
| Knowledge — écriture/culture/loisirs | Références de projets, dont Résurrectés et Le garçon et la libellule | Index de contexte, non un fournisseur de code |
| Programming Experiments — aventure à embranchements | Moteur Python et audit de fins accessibles | [Déjà centralisé dans P1-B](../tools/game-development/branching-story/README.md), outil connexe ; ne pas en refaire une copie littéraire |
| Moonrail et La Septième Aube | Jeux narratifs ; règles et contenu intégrés aux jeux | Couverture dans [P1-B](P1-B-GAME-COVERAGE.md), pas de nouveau moteur rédactionnel identifié |

## Comparaison des huit scripts communs aux deux dépôts historiques

Les blobs de Résurrectés et Novel Writing Toolkit ont été comparés sur leurs commits figés. Quatre scripts sont byte-identiques par SHA Git : extract_chatgpt_shares.py, extract_docx_corpus.py, prose_style_metrics.py, reflow_narrative_paragraphs.py. Quatre ont des blobs différents : assemble_manuscript.py, final_manuscript_qa.py, manuscript_metrics.py, prepare_manuscript_sections.py ; les variantes contiennent notamment des conventions de livre et chemins spécifiques. Les ressemblances n'impliquent pas une équivalence fine des sorties. Ne pas importer les constantes de livres dans une implémentation générique.

Les fonctionnalités de préparation/assemblage/QA sont déjà couvertes par manuscript_pipeline.py sur des projets configurables. EPUB et la mémoire sourcée sont déjà structurés en modules du fournisseur. Les utilitaires historiques nécessitent parfois une adaptation ; le détail est dans la [fiche fournisseur](providers/novel-writing-toolkit.md).

## P1-C.2 — généralisation des outils existants dans le fournisseur

[Implémentation et preuves](https://github.com/goldaj/novel-writing-toolkit/blob/91a4cf91f6738fc6d67cfa87d568a305a479c660/docs/LOCAL_EDITORIAL_MEDIA.md). Les sept scripts éditoriaux historiques ont été adaptés ; les capacités audio de Résurrectés et rendu de pages/doubles-pages/planches contacts du Garçon et la libellule sont généralisées, sans données originales ni transfert de code spécifique aux énigmes. Les tests natifs sur fixtures neutres réussissent (94 tests). Les modes à conventions de l'œuvre initiale sont conservés pour compatibilité ; les profils et chemins explicites sont la voie réutilisable.

Restent hors recette : moteur Kokoro réel (qualité de la voix, prononciation, cache des modèles, plateformes), recette visuelle humaine et prépresse, compatibilité EPUB/M4B sur lecteurs réels, adoption séparée par chaque projet. Les autres contrôles éditoriaux ou de maquette propres à une œuvre restent spécifiques, à qualifier seulement si un besoin réellement commun est confirmé. Les propositions nouvelles sont consignées ci-dessous.

## Idées nouvelles — non implémentées

- Profil éditorial partagé (longueur, terminologie, tics, conventions typographiques) après généralisation des scripts existants.
- Recette visuelle de publication PDF/EPUB et livre audio avec critères reproductibles.
- Interface commune pour suivi des alertes et provenance de décisions, seulement si les fonctionnalités existantes ne suffisent pas.

## État et limites

Cartographie du corpus GitHub accessible ; aucune lecture des manuscrits ou recettes sur les véritables œuvres. Aucun changement de dépôt consommateur ; pas de suppression des scripts historiques. Les candidats doivent être validés en équivalence et intégrés dans Novel Writing Toolkit, puis référencés ici. Le fournisseur possède désormais les outils audio et PDF généralisés ; la référence ne vaut pas validation d'un usage réel ni migration des consommateurs.

## Portabilité du 26 décembre 2026

[PR du fournisseur nº 11](https://github.com/goldaj/novel-writing-toolkit/pull/11) fusionnée en [e5f8ca1](https://github.com/goldaj/novel-writing-toolkit/tree/e5f8ca181169f61feebc2d13281212756246d1b8). Les sept références externes suivent ensemble cette révision. La précédente `91a4cf91f6738fc6d67cfa87d568a305a479c660` reste la référence historique de P1-C.2 et le point de retour. Sous Windows, deux échecs sur 94 tests ont motivé la correction. Les profils reconnaissent désormais les titres CRLF sans changer les octets ni leur empreinte. Les documents PDF sont fermés même après rejet d’une paire de pages. [CI avec dépendances](https://github.com/goldaj/novel-writing-toolkit/actions/runs/51977778799) et 96 tests locaux réussis avec Python 3.11, FFmpeg, ffprobe et les dépendances éditoriales. Uniquement des exemples neutres, sans modèle réel, prépresse ni recette d’une œuvre.
