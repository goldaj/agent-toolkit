---
name: ai-production-benchmark
description: "Mesurer le temps, les jetons avec et sans cache, les variations de quota et les coûts estimés d’un lot produit avec une IA. Utiliser pour contrôler des compteurs cumulés ou comparer deux procédés à périmètre et qualité identiques, quel que soit le modèle, le projet ou le livrable."
---

# Mesurer un lot de production IA

Traiter un lot comme un intervalle entre deux événements observables. Lancer le calcul sur des relevés locaux. Utiliser Python 3.11+ sans dépendance, depuis le dossier du skill. Le script ne contacte aucun service et ne déclenche aucune production.

## Essayer sur un cas synthétique

Comparer la fabrication de dix icônes avec et sans gabarit. Les tarifs des exemples sont fictifs.

```sh
python scripts/benchmark.py examples/run.json
python scripts/benchmark.py examples/run.json --baseline examples/baseline.json
python -B -m unittest discover -s tests -p "test_*.py"
```

Vérifier sur [le lot avec gabarit](examples/run.json) les 120 s écoulées, 110 s actives, 8 000 entrées en cache sur 10 000 et 1 000 sorties. Le calcul donne 3 000 jetons hors cache, 11 000 au total, 0,013 € en jetons et 0,263 € avec les frais déclarés. La première lecture précède le départ de 2 s. Face au [témoin](examples/baseline.json), l’écart observé est de −60 s et de −0,014 €. N’en déduire aucun gain général.

## Préparer une mesure

1. Définir avant observation le cas, les livrables attendus, les critères qualité, le début et la fin. Distinguer une fabrication complète, une reconstruction et une retouche. Noter les étapes exclues, les réutilisations, les interventions humaines, les autres tâches concurrentes et les tentatives échouées.
2. En R&D, suivre le protocole local et GOLD-R&D. Figer la référence, les versions, les données, le matériel, le budget, l’état initial du cache, l’ordre des essais et les règles d’arrêt. Préciser quelle variable change. Ne pas lancer un nouvel essai sans autorisation.
3. Copier l’exemple en local. Donner des identifiants pseudonymes aux lots et compteurs. Garder les relevés bruts hors Git. Ne joindre aucun journal de conversation, secret, identifiant de compte ou fichier client. Utiliser un intervalle par compteur et barème homogènes.
4. Capturer les deux relevés cumulés du même compteur. Pour des compteurs par appel, agréger chaque appel une fois en amont et utiliser une origine à zéro documentée. Ne jamais confondre une donnée absente et un zéro observé.

## Renseigner le JSON

| Champs | Convention |
| --- | --- |
| `run_id`, `variant` | Identifiant unique de l’essai et nom de la méthode. |
| `case`, `scope`, `environment`, `quality_gate` | Chaînes non vides communes aux essais appariés. Décrire le cas et sa version, le périmètre, les conditions contrôlées et le critère qualité. |
| `accepted` | Booléen du contrôle qualité externe. Inscrire `false` si la conformité reste à démontrer et conserver le motif dans le rapport. |
| `start`, `end` | Deux objets. Fournir `at` pour la borne et `meter_id` pour le compteur. Ajouter `sampled_at` pour l’heure réelle de lecture. Horodatages ISO avec secondes et fuseau, par exemple `2026-01-03T11:00:00+01:00`. |
| Compteurs dans chaque borne | Entiers cumulés `input` incluant déjà `cached`, `output` et `total` égal à `input + output`. Convertir les télémétries avec cache séparé avant calcul. Ne pas compter deux fois les sorties de raisonnement déjà incluses. |
| `pause_seconds` | Facultatif. Additionner les pauses sans chevauchement. Sans valeur, la durée active reste inconnue. |
| `quota` dans chaque borne | Facultatif. Indiquer `period` commun au même quota sur la même période, `used_percent` entre 0 et 100 et éventuellement `sampled_at`. Interpréter la différence en points affichés. Un quota partagé ou arrondi ne donne aucun coût attribuable. |
| `tariff`, `extra_cost` | Facultatifs. Donner la source datée du tarif, la devise sur trois lettres et les prix par million d’entrées hors cache (`input`), en cache (`cached`) et de sorties (`output`). Fournir les frais additionnels dans cette devise pour le lot complet, dont outils ou appels d’image, uniquement si connus. Utiliser des décimaux positifs ou nuls en chaînes avec point. |

## Lire et transmettre

- Calculer chaque variation par différence finale moins initiale. Vérifier `excluding_cache = Δinput − Δcached + Δoutput`, la proportion de lectures en cache sur les seules entrées et la concordance avec `Δtotal`. Les décalages de lecture sont signés en secondes. Signaler toute contamination possible aux bornes.
- Lire `notes` et `problems`. Un champ `null` indique une mesure indisponible ou sans objet. Un compteur absent ou réinitialisé invalide les valeurs dépendantes. Une incohérence des totaux ou un changement de compteur invalide toute la ventilation. Si la fenêtre de lecture est entièrement hors du lot ou touche seulement sa borne, écarter les jetons et leur coût (`samples_outside_window`) ou le quota concerné (`quota_outside_window`). Le programme le fait dès qu’une borne connue suffit à le prouver. Une lecture qui ne couvre qu’une partie du lot doit être signalée même si elle reste calculable. Un quota réinitialisé ne compromet pas le reste.
- Vérifier le code de sortie. `0` indique un calcul effectué, même si le lot est refusé. `2` signale une entrée invalide sur la sortie d’erreur. `3` fournit un rapport JSON partiel ou une comparaison bloquée. Ne jamais présenter un rapport partiel comme une mesure complète.
- Lire les écarts dans le sens **lot courant moins témoin**. Le calcul les bloque si les identifiants d’essai coïncident, si les quatre conditions communes diffèrent ou si un contrôle qualité manque son objectif. Vérifier manuellement la comparabilité des conditions déclarées, des offsets de lecture et des tarifs. Les montants en devises distinctes ne sont pas soustraits. Les prix estimés excluent tout poste non renseigné.
- Joindre au rapport les commandes, la révision, les empreintes SHA-256 renvoyées, la qualité obtenue, les écarts et limites. Archiver les données locales utiles à une reproduction. Pour conclure sur une amélioration, utiliser des répétitions indépendantes appariées, des critères préfixés, un intervalle d’incertitude et une revue indépendante. Le script décrit des observations individuelles.

Les tests vérifient également les deux séries de compteurs agrégés du [protocole de fabrication du Lab](https://github.com/goldaj/vtube-physics-lab/blob/9e200c04ff2b81ef618a0d1ee91c34309dde8b97/docs/auto-clothing/06-MESURES-FABRICATION.md). Ils reproduisent les formules à partir des chiffres publiés, sans accès aux comptes ni aux relevés privés.
