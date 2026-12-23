---
name: release-management
description: "Préparer une livraison. Utiliser lorsque la mission correspond à cet objectif."
---
# Préparer une livraison

## Préconditions
Lire AGENTS.md commun et local, vérifier le périmètre autorisé et les accès. Ne pas modifier un dépôt en lecture seule.

## Procédure
1. Vérifier SHA, CI, notes, compatibilité et rollback
2. respecter approbations locales
3. distinguer build et déploiement.

## Livrable
Checklist et preuves de livraison ou blocage.

## Contrôle final
Citer les preuves, signaler les vérifications non exécutées et les décisions autonomes. Respecter les règles locales et la confidentialité.

## Artefacts Android

[Contrôle statique d'APK](../../tools/mobile-qa/android/README.md) : sélectionner les métadonnées et règles du projet, SDK de confiance, vérifier configuration, signature et intégrité en lecture seule ; documenter les tests non exécutés. Ce contrôle n'autorise ni signature, modification, installation ni publication, ni changement de production. Les tests du lot P2-A utilisent des sorties SDK simulées.

## Artefacts web avant publication
Utiliser [SEO de build et contrôle de contenu](../../tools/web-qa/README.md) sur artefacts locaux et profil approuvé, compléter avec recette réelle et vérifications propres au site. Un succès statique ne justifie pas une publication sans validation du propriétaire et ne constitue pas un contrôle d'indexation ou de disponibilité.
