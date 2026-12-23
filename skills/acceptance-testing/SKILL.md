---
name: acceptance-testing
description: "Préparer la recette. Utiliser lorsque la mission correspond à cet objectif."
---
# Préparer la recette

## Préconditions
Lire AGENTS.md commun et local, vérifier le périmètre autorisé et les accès. Ne pas modifier un dépôt en lecture seule.

## Procédure
1. Relier critères et scénarios
2. exécuter uniquement dans environnement autorisé
3. consigner résultats et validation propriétaire distinctement.

## Livrable
Matrice de recette.

## Contrôle final
Citer les preuves, signaler les vérifications non exécutées et les décisions autonomes. Respecter les règles locales et la confidentialité.

## Placement d'interface
Le [contrôle de relevé géométrique](../../tools/web-qa/layout-snapshot/README.md) issu de Moonrail analyse un instantané numérique déjà collecté : présence, visibilité, overflow, intersections et ordre. Expliciter viewport, seuils et zones scrollables/recouvertes. Le relevé n'est pas une preuve du rendu réel ou de l'accessibilité ; garder les parcours et preuves propres à l'application.
