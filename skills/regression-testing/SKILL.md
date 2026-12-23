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
