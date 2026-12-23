# Intégration
1. Identifier une révision approuvée du toolkit (SHA).
2. ChatGPT : lire AGENTS.md et le SKILL.md pertinent via le connecteur GitHub, à cette révision.
3. Codex : cloner le dépôt privé avec les droits habituels, puis charger les instructions et installer les skills sélectionnés dans le répertoire de skills pris en charge par sa configuration. Vérifier la découverte effective ; aucun chargement automatique distant supposé.
4. Conserver les AGENTS locaux ; proposer un lien vers la révision commune dans une PR séparée uniquement après autorisation.
5. En cas d'accès indisponible, signaler la limite ; ne pas prétendre avoir chargé le référentiel.
6. Mettre à jour la révision par validation explicite, sans écraser les adaptations locales.

Pour les cinq skills de production et de mesure, consulter [les dépendances, les exemples et les contrôles de compatibilité](PORTABLE-SKILLS.md). Une copie de leur dossier complet suffit avec les dépendances indiquées. Vérifier les deux chaînes de traitement après une mise à jour des formats.
