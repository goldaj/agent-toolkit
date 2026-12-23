---
name: regression-testing
description: "Vérifier les non-régressions. Utiliser lorsque la mission correspond à cet objectif."
---
# Vérifier les non-régressions

## Préconditions
Lire AGENTS.md commun et local, vérifier le périmètre autorisé et les accès. Ne pas modifier un dépôt en lecture seule.

## Procédure
1. Identifier parcours affectés
2. utiliser fixtures et commandes locales
3. comparer résultats
4. signaler tests impossibles.

## Livrable
Rapport de tests réellement exécutés.

## Contrôle final
Citer les preuves, signaler les vérifications non exécutées et les décisions autonomes. Respecter les règles locales et la confidentialité.

## QA mobile

Consulter [les contrôles statiques P2-A](../../tools/mobile-qa/android/README.md) avant de redévelopper les contrôles de source Gradle/manifeste, de WebView ou de JavaScript embarqué. Ils ne remplacent ni recette d'interface ni tests SDK/appareil. Utiliser des profils du projet et des fixtures locales autorisées ; ne pas déclencher une installation, connexion, publication ou action métier.

## QA web locale
Consulter [les contrôles P3](../../tools/web-qa/README.md) avant de refaire SEO de build, contenu, contrat de fichiers/fragment, cohérence d'assets, manifeste PWA ou contrôle de placement. Fixer profils/viewport et fixtures de confiance dans le projet, ne pas exécuter les scripts contrôlés. Les résultats d'artefacts ne remplacent pas une recette navigateur ni une vérification d'accessibilité, de sécurité ou d'indexation réelle. Ne pas déduire une suppression d'un inventaire de doublons.
