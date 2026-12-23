---
name: narrative-review
description: "Contrôler la cohérence narrative. Utiliser lorsque la mission correspond à cet objectif."
---
# Contrôler la cohérence narrative

## Préconditions
Lire AGENTS.md commun et local, vérifier le périmètre autorisé et les accès. Ne pas modifier un dépôt en lecture seule.

## Procédure
1. Lire bible et contraintes
2. vérifier chronologie, causalité, personnages et style
3. préserver confidentialité
4. distinguer suggestion et décision.

## Livrable
Rapport éditorial ciblé.

## Contrôle final
Citer les preuves, signaler les vérifications non exécutées et les décisions autonomes. Respecter les règles locales et la confidentialité.

## Outils locaux existants — fournisseur autonome

Avant toute création d'outil de rédaction, lire la [fiche Novel Writing Toolkit](../../docs/providers/novel-writing-toolkit.md) et le [catalogue](../../TOOLING.md) ; sélectionner et noter la révision du fournisseur. Le code reste dans ce dépôt dédié. Utiliser le pipeline configurable pour assemblage et QA/EPUB ; narrative_impact pour comparer des révisions, narrative_intelligence pour les connaissances/causalités annotées, narrative_curator pour des décisions explicites. Le modèle local est facultatif, loopback approuvé uniquement ; n'envoyer aucun texte à une API distante sans autorisation spécifique. Une annotation suggérée ne devient jamais un fait sans validation de l'auteur. Les scripts historiques ont des modes paramétrables et des modes hérités ; fournir le profil de l'œuvre et ne pas traiter les règles fixes comme universelles. La chaîne audio locale et le rendu PDF existants sont également disponibles chez le fournisseur ; recette du modèle Kokoro réel et contrôle visuel/prépresse distincts.

Pour auditer un récit à choix, l'[audit de fins accessibles](../../tools/game-development/branching-story/README.md) existe déjà dans Agent Toolkit. Le [périmètre littéraire GitHub](../../docs/P1-C-LITERARY-AUDIT.md) recense les œuvres et les pistes d'évolution ; ne pas confondre état de l'outil et état du manuscrit.
