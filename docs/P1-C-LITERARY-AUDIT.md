# P1-C — Cartographie littéraire Goldaj

Photographie du 23 décembre 2026, issue des 44 dépôts visibles et des arbres/README pertinents, des registres d'idées et de connaissances. Les manuscrits, exports de conversation, contenus de puzzles et données personnelles ne sont pas transférés ni nécessaires à l'inventaire. Contrôles sur branche par défaut, pas examen de toutes les archives/branches historiques.

**Décision du propriétaire :** Novel Writing Toolkit reste autonome comme VTube Physics Lab. Il est le fournisseur canonique des outils littéraires généralistes ; Agent Toolkit référence ses usages, révisions et garanties. Le lot précédent envisageant de copier le fournisseur sous tools/writing n'a pas été publié. Aucun outil littéraire inédit n'est créé.

| Dépôt ou projet | Situation | Décision |
|---|---|---|
| [Novel Writing Toolkit](https://github.com/goldaj/novel-writing-toolkit/tree/44500d443f333291cd869608aa695f38dc56f86b) | 19 scripts : pipeline, EPUB, métriques historiques, impact, mémoire, annotation locale et curation ; tests synthétiques | [Fournisseur autonome](providers/novel-writing-toolkit.md), 4 capacités externes indexées ; aucun duplicata |
| [Résurrectés](https://github.com/goldaj/resurrectes/tree/2ddc81b71e8e8298dc4c478d4cbd31704350db07) | Outils historiques d'assemblage/extraction, métriques, QA, contrôle mémoire et chaîne audiobook | Les usages communs du pipeline sont déjà disponibles chez le fournisseur ; conserver les adaptations et les fichiers privés ; candidats audio à qualifier |
| [Le garçon et la libellule](https://github.com/goldaj/le-garcon-et-la-libellule/tree/f3a0fde51bce3324b8264407800fadf50ae9d002) | Contrôles éditoriaux, scripts visuels (rendus pages/doubles-pages/planches contacts), QA maquettes PDF et contrôle spécifique du livre | Rendu PDF candidat à rendre paramétrable dans le fournisseur ; contraintes de mise en page, texte et contenu privé du livre restent locaux. Aucun contenu ou outil d'énigme transféré. |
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

## Backlog de généralisation — outils **existants**, à traiter dans le fournisseur

1. Adapter métriques (noms suivis, tics et conventions), exceptions du reflow et import DOCX (sorties explicites, dépendance et non-écrasement), après comparaison de sorties synthétiques. Ne pas dupliquer le pipeline existant.
2. Examiner l'audiobook de Résurrectés : découpe textuelle à l'identique, segmentation pour synthèse locale Kokoro, assemblage M4B indexé FFmpeg/ffprobe. Découplage des chemins, nombre de chapitres, manifestes, modèles, métadonnées et licence ; tests synthétiques et contrôles natifs. Pas de transfert du livre audio ni de voix ou de ressources du projet.
3. Examiner l'outil existant de rendu PDF du Garçon et la libellule : pages PNG, paires de pages et planches contacts, PDFium et Pillow ; conserver le même calcul, rendre les paires et noms des sorties explicites et vérifier sur PDF synthétique. Les règles de maquette propres au livre et les audits de contenu confidentiel restent dans le dépôt source. Aucun contenu d'énigme, secret ou fichier de livre transféré.
4. Qualifier les autres contrôles éditoriaux spécifiques avant tout rapprochement avec les outils de mémoire/QA du fournisseur ; ne pas inventer d'équivalence ou d'adaptateur sans preuve.

## Idées nouvelles — non implémentées

- Profil éditorial partagé (longueur, terminologie, tics, conventions typographiques) après généralisation des scripts existants.
- Recette visuelle de publication PDF/EPUB et livre audio avec critères reproductibles.
- Interface commune pour suivi des alertes et provenance de décisions, seulement si les fonctionnalités existantes ne suffisent pas.

## État et limites

Cartographie du corpus GitHub accessible ; aucune lecture des manuscrits ou recettes sur les véritables œuvres. Aucun changement de dépôt consommateur ; pas de suppression des scripts historiques. Les candidats doivent être validés en équivalence et intégrés dans Novel Writing Toolkit, puis référencés ici. La livraison de la fiche/catalogue ne constitue pas un transfert des outils audio ou PDF, ni une validation des usages réels.
