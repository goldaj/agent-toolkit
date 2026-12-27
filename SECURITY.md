# Politique de sécurité

## Signaler une vulnérabilité

Utiliser l’option **Report a vulnerability** dans l’onglet Security du dépôt si elle est disponible. Ne jamais publier de clé, jeton, donnée personnelle, trace de production ou exploit contenant des informations sensibles dans une issue ou une pull request publique. Si le signalement privé est indisponible, ouvrir une issue sans détail sensible pour demander un canal privé au mainteneur.

## Prévention

- Les outils utilisent des entrées locales explicites et des exemples synthétiques ; les références de provenance n’autorisent ni lecture privée ni exécution automatique.
- Ne pas committer de données confidentielles, mots de passe, clés, fichiers d’environnement réels ou identifiants donnant des pistes d’accès à des secrets. Ne pas afficher un secret dans un journal CI.
- Utiliser une adresse GitHub noreply ou une identité technique autorisée pour les commits.
- Avant publication, examiner le diff, exécuter les contrôles de domaine et `python scripts/check-publication.py`. Ce dernier est un filtre de prévention à signatures, pas une garantie d’absence de secrets.
- Les workflows de PR sont en lecture seule, sans accès automatique à des projets tiers. Toute action externe, dépendance et élargissement de permission doit être explicitement revue.

En cas d’exposition réelle, révoquer ou renouveler d’abord le secret concerné, prévenir le mainteneur de manière privée et traiter l’historique, les journaux et les copies. Supprimer un fichier dans un nouveau commit ne retire pas les anciennes versions.
