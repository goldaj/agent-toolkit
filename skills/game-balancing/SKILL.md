---
name: game-balancing
description: "Équilibrer un jeu. Utiliser lorsque la mission correspond à cet objectif."
---
# Équilibrer un jeu

## Préconditions
Lire AGENTS.md commun et local, vérifier le périmètre autorisé et les accès. Ne pas modifier un dépôt en lecture seule.

## Procédure
1. Identifier règles et objectifs
2. simuler avec graines documentées
3. comparer distributions
4. distinguer simulation et playtest.

## Livrable
Recommandations d'équilibrage mesurées.

## Contrôle final
Citer les preuves, signaler les vérifications non exécutées et les décisions autonomes. Respecter les règles locales et la confidentialité.

## Outils existants disponibles localement

Consulter [les trois outils généralisés](../../tools/game-development/balancing/README.md) et le [catalogue](../../TOOLING.md). Ne pas réinventer ces calculs.

- Cartes/decks : audit statique des courbes et des écarts, ou score théorique de budget. Utiliser les profils déclarés, les coûts explicites et des paramètres justifiés par le projet ; ne pas prendre les poids d'un autre jeu pour des règles universelles.
- Parties jouées : agrégation en lecture seule des observations autorisées, par dimensions et issue ; intervalle de Wilson descriptif. Biais et sélection restent visibles.
- Jeu incrémental : calcul de prix arrondis, conseil de rentabilité de production et lot théorique d'achats. Ne jamais effectuer d'achat ou de jeu automatique.
- Garder les simulateurs spécifiques dans leur moteur de jeu. Documenter les sources, les contrôles non réalisés et la [cartographie P1-B](../../docs/P1-B-GAME-BALANCING-AUDIT.md). Les idées nouvelles restent au backlog jusqu'à autorisation.
