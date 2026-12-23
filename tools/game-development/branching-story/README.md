# Audit de récits à embranchements

Le moteur Python autonome déjà existant dans [Programming Experiments](https://github.com/goldaj/programming-experiments/tree/bf66e7b821819f811f9b7b6dbbfb56ab273f8415/python/branching-adventure-qt) est repris **sans modification** (blob `8f3ec94a9ce6d6ba4fd631d4a522686deaa4f16c`). Son contrôle `play_cli.py --audit` (blob `524117da56d6eee416a86f357ecadd20cc1c4686`) est isolé en commande en lecture seule. Pas de nouveau moteur, GUI, récit ou sauvegarde de joueur.

```sh
python tools/game-development/branching-story/audit_story.py --story /chemin/story.json
```

JSON : title, start, nodes (objet indexé par identifiants) ; chaque nœud contient title, text, choices ou ending terminal. Les choix comportent label, to et éventuellement needs, not_items, requires_flags, not_flags, gives, takes, sets (listes de jetons). L'audit explore les états accessibles avec inventaire et flags, sans exécuter de partie interactive ni écrire de fichier. Code 0 si toutes les fins sont accessibles, 1 si certaines ne le sont pas, 2 si l'entrée ou l'exploration échoue.

Limites héritées : 2 à 100 nœuds, 256000 octets, 10000 états explorés, identifiants ASCII conformes au moteur. L'audit n'est pas une preuve d'intérêt, d'absence de blocage ou de cohérence littéraire. La bibliothèque expose également GameSession, save et restore : interfaces et limitations historiques conservées, notamment historique tronqué à 500 et reprise stricte sur origine ; recette de sauvegarde longue requise avant usage en production. La CLI centrale ne fait aucune sauvegarde. Testée uniquement sur données synthétiques ; le jeu source conserve son récit, ses interfaces et ses tests.

Provenance : code Goldaj destiné à l'usage interne ; aucune nouvelle licence publique déclarée. [Cartographie](../../../docs/P1-B-GAME-COVERAGE.md).
