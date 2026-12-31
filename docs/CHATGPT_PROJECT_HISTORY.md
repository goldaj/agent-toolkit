# Index des échanges sur Agent Toolkit

## 31 décembre 2026 · Intérieurs de qualité

- **Assistant** - Diagnostic facultatif des répétitions de payloads entre zones, avec motifs de réutilisation déclarés et cas adversariaux synthétiques. Le résultat ne préjuge pas de la revue visuelle ; les scènes et preuves restent chez leurs producteurs.

- **Propriétaire** - Demande d’industrialiser les nouvelles créations d’intérieurs distincts, avec des outils et skills réutilisables, contrôles de qualité et intégration après validation.
- **Assistant** - Extension de la [QA 3D](../tools/game-development/scene-3d/README.md#vérifier-la-variété-et-les-preuves-dune-collection-dintérieurs) par signature des triangles locaux, preuves empreintées et critères de variété séparés du jugement artistique. Tests synthétiques autonomes ; adoption du consommateur distincte.

## 27 décembre 2026 · Outils de scène 3D

- **Propriétaire** — Demande de ranger dans Agent Toolkit ce qui est généralisable pour les scènes 3D et de conserver les outils propres à l’univers, les données et le suivi de ses étages dans le projet. La demande actualise sur ce périmètre l’ancienne exclusion de l’intégration.
- **Assistant** — Vérifie le catalogue et les licences. Isole le contrôle des exports, le format des placements et le banc de comparaison sans copier les décors. Décrit les critères dans [la provenance de l’outil](../tools/game-development/scene-3d/PROVENANCE.md).
- **Assistant** — Comparaison sur deux exports, quatre couples de vues et une mesure en mouvement, puis vérification de l’exemple indépendant. Correction d’une fuite si la série de vues est rejetée. Ajout du [skill de contrôle](../skills/scene-3d-qa/SKILL.md).
- **Couverture** — Synthèse des échanges concernant le toolkit, sans horodatage individuel fiable. Les messages du travail graphique, les traces et les captures restent chez le consommateur.

## 26 décembre 2026 · Coiffures souples

- **Propriétaire** — Demande des mèches plus libres et la réutilisation ou la création d’un outil pour les coiffures. Précise le suivi de la tête en rotation. La demande antérieure d’entretenir les outils communs et la documentation s’applique.
- **Assistant** — Identifie les primitives de mesure dans le Toolkit et de montage chez le fournisseur. Étend la lecture des traces existantes pour séparer déplacement du parent et flexion de la pointe. Référence le nouveau parcours local du Lab.
- **Portée** — Synthèse du fil accessible. Pas de transcription d’heures non garanties, de médias, de traces privées ou de sorties brutes. [Vérifications](../CHANGELOG.md).

## 26 décembre 2026 · Mesure des gestes

- **Propriétaire** — Demande de créer ou mettre à jour les logiciels, outils et skills réutilisables et de documenter le montage des bras et des vêtements.
- **Assistant** — Étend le comparateur des trajectoires et son lecteur HTML, actualise le [pointeur vers le Lab](../TOOLING.md) et les deux guides de travail. Le Lab fournit une trace compatible. L’animation de chaque personnage et les contrôles de rendu restent dans les dépôts qui les produisent.
- **Couverture** — Synthèse des demandes et interventions de cette séance, sans heure individuelle fiable. Les captures, les traces de production et les réglages privés sont exclus. [Essais et limites](../CHANGELOG.md).

## Couverture

L'index débute avec la reprise du 23 décembre 2026. La [passation P1–P3](HANDOFF-CENTRALIZATION.md), le [changelog](../CHANGELOG.md) et les commits antérieurs décrivent des décisions et des réalisations. Ils ne constituent pas une transcription. Aucun journal antérieur retrouvé dans les branches consultées, aucun export de conversation antérieure disponible ici. Les résumés distinguent les rôles et gardent les décisions successives. Dates de séance uniquement lorsque l'heure des messages manque. Secrets, identifiants privés, sorties brutes et données des projets exclus.

Les consignes en vigueur se trouvent dans [AGENTS.md](../AGENTS.md). Le [suivi des adoptions](HANDOFF-CENTRALIZATION.md#suivi-et-critères-de-fin) relève de la passation opérationnelle.

## 23 décembre 2026 — reprise de l'adoption

- **Utilisateur** (résumé) — Lire AGENTS et la passation centrale. Faire d'abord une passe de qualité et corriger les écarts du toolkit, puis commencer l'intégration progressive selon les consignes documentées.
- **Assistant** (résumé) — Vérification des branches, du catalogue, des fournisseurs et du contrat de l'évaluateur. Pilote retenu selon la passation, Prompt Engineering Lab sur données synthétiques avec conservation du témoin historique.
- **Assistant** (résumé) — Deux défauts reproduits puis corrigés sur le contrat apparié et la parité sous Python optimisé. Vérification du test web rendue portable sous Windows. [Preuves](P2-C-AI-EVALUATION-AUDIT.md#contrôle-avant-adoption--0111).
- **Assistant** (résumé) — Après validation de la v0.11.1 sur develop et main, intégration du pilote dans la branche unique de Prompt Engineering Lab. Neuf rapports identiques, quatre rejets, témoin historique conservé. [Suivi et limites](HANDOFF-CENTRALIZATION.md#suivi-et-critères-de-fin).
- **Assistant** (résumé) — Signalement des deux constructions automatiques d’APK non signé de Fishinggame et demande du périmètre autorisé avant ouverture de la PR.
- **Utilisateur** (verbatim) — « Autoriser les deux builds de CI et fusionner si tout passe ».
- **Assistant** (résumé) — Les compteurs concordent sur 504 cartes. La PR a été fusionnée après succès du contrôle des cartes et du premier build. Le second build sur main est réussi. Aucune signature ou diffusion. [Suivi](HANDOFF-CENTRALIZATION.md#suivi-et-critères-de-fin).

## 26 décembre 2026 — reprise et extension

Dates de séance, heures individuelles indisponibles. Résumés limités à la centralisation, sans identifiants privés ni données des projets.

- **Utilisateur** (résumé) — Vérifier l’existant après lecture des consignes. Reprendre par Moonrail avec le placement puis l’équilibrage séparément, conserver le seuil natif de 2 px et documenter pour les humains et les agents. Exclure Jade et Aincrad en activité.
- **Assistant** (résumé) — Vérification des branches, des deux témoins et des règles géométriques distinctes. Proposition de finir la première vague par PR après contrôles.
- **Utilisateur** (verbatim) — « continue tout, et fusionne tout. Ne t'arrête pas qu'à la vague 1 »
- **Assistant** (résumé) — Extension aux vagues suivantes sans déploiement. Quatre intégrations fusionnées sur les branches actives de Moonrail, Chess et Bestiaire. [Preuves et limites](HANDOFF-CENTRALIZATION.md#vague-1-terminée-le-26-décembre-2026).

## 26 décembre 2026 — deuxième vague et modification du périmètre web

- **Assistant** (résumé) — Signalement de la publication Pages automatique de Quai 13 en cas de fusion.
- **Utilisateur** (verbatim) — « Autoriser aussi les publications web de production après CI verte »
- **Assistant** (résumé) — Dix intégrations supplémentaires fusionnées après contrôles. Publication automatique de Quai 13 puis du site Laurent après correction du champ YouTube facultatif invalide. Les cinq pages HTML compilées localement sont restées identiques.
- **Utilisateur** (verbatim) — « attention ne redéploie rien en prod sur le site de laurent »
- **Assistant** (résumé) — La fusion et la publication liée étaient déjà intervenues. Aucun nouveau déploiement, aucune relance ou réversion. La dernière consigne devient l’exception applicable. Le tableau de bord Twitch complète ensuite la vague. [Détails](HANDOFF-CENTRALIZATION.md#vague-2--jeux-mobile-et-web).

## 26 décembre 2026 — indépendance de la CI

- **Assistant** (résumé) — Signalement des lectures de quatre séries de références figées de Jade par des contrôles automatiques d’Agent Toolkit.
- **Utilisateur** (verbatim) — « Oui, autoriser ces lectures CI uniquement »
- **Utilisateur** (résumé) — Demande ensuite pourquoi une référence littéraire entraînerait ces contrôles, exige l’autonomie du toolkit et la correction de ce couplage.
- **Assistant** (résumé) — Les filtres de chemins du toolkit sélectionnaient tous les domaines sur une modification du catalogue. Aucun workflow de Jade n’était déclenché. Séparation avant envoi du changement littéraire, suppression des accès automatiques aux dépôts de projets et conservation des [preuves de provenance](CI-AUTONOMY.md).

## 26 décembre 2026 — catalogue autonome

- **Utilisateur** (résumé) — Demande de corriger toutes les dépendances implicites à d’autres dépôts.
- **Assistant** (résumé) — [PR nº 5](https://github.com/goldaj/agent-toolkit/pull/5) fusionnée. L’audit des scripts, manifests et tests est complété par un essai du toolkit exporté seul. Les sept références littéraires évoluent ensuite dans le catalogue et son guide, sans importer ni exécuter de code du fournisseur.

## 26 décembre 2026 — contrôle PWA

- **Utilisateur** (résumé) — Vérifier toutes les vagues et corriger les écarts, conserver l’autonomie du toolkit.
- **Assistant** (résumé) — Faux rejet d’une page contenant un script externe avant le script intégré. Correction centrale sur exemples neutres avant adoption. [Détail](P2-A-MOBILE-QA-AUDIT.md#parité-pwa-du-26-décembre-2026).

## 26 décembre 2026 — fin des vagues d’adoption

Extraits et synthèses du fil accessible, dans l’ordre des décisions, sans heures individuelles disponibles. Les échanges techniques intermédiaires sont condensés. Aucun contenu de projet privé ni sortie brute de commande n’est reproduit.

- **Utilisateur** (rappel de la portée) — Poursuivre toutes les vagues et fusionner les travaux validés. Maintenir les exclusions de Jade et Aincrad et la restriction ultérieure sur la production du site de Laurent.
- **Assistant** (résumé) — Tests d’écriture sur des exemples neutres et guide documentaire pour les ouvrages sans scripts. Signalement des tests CPU automatiques du tutoriel.
- **Utilisateur** (verbatim) — « Oui, laisser ces tests automatiques s’exécuter »
- **Assistant** (résumé) — Conservation des tests CI de démonstration. Après la correction de lecture PWA, intégration dans Mini LLM Local. Signalement de la règle de branche unique du laboratoire d’inférence.
- **Utilisateur** (verbatim) — « Rester sur main et pousser après contrôles locaux »
- **Assistant** (résumé) — Exception appliquée au seul laboratoire d’inférence. Deux CI réussies sur main. Contrôle des CSV de recherche. Pour TRAME, signalement du rejet de l’arbre entier par le garde local malgré la validation des huit fichiers modifiés.
- **Utilisateur** (verbatim) — « Oui, publier uniquement les fichiers vérifiés via GitHub »
- **Assistant** (résumé) — Huit fichiers vérifiés dans la PR TRAME, garde conservé, contrôles verts avant et après fusion. Vérification du témoin majoritaire. Revues documentaires des cas sensibles autorisés et des données, puis des registres. Dans l’incubateur, conservation à l’identique des trois documents de l’idée devenue projet. [Passation et preuves](HANDOFF-CENTRALIZATION.md#reprendre-ici). Aucune relance du site de Laurent après la précision du propriétaire.

## 26 décembre 2026 — Jade rejoint les consommateurs

Suite du fil accessible après la première clôture. Les échanges techniques intermédiaires sont résumés, sans heures individuelles disponibles. Les exclusions précédentes restent consignées dans leur ordre d’origine.

- **Utilisateur** (verbatim) — « J'ai terminé de travailler avec Jade, tu peux l'intégrer maintenant »
- **Assistant** (résumé) — Vérification des travaux récents et intégration des contrôles existants dans le seul dépôt applicatif de Jade, sur develop. [PR nº 82](https://github.com/goldaj/jade-vtuber/pull/82) fusionnée après six contrôles verts. Conservation des deux CI autonomes. Aucun changement de main chez Jade, redémarrage, offre Android ou intervention sur Aincrad ou le site de Laurent. [Détail et limites](HANDOFF-CENTRALIZATION.md#jade-sur-develop).

## 31 décembre 2026 - revue des décors 3D

- **Utilisateur** (résumé) - Demande une finition élevée des intérieurs, des contrôles graphiques avant validation et l'industrialisation des outils génériques réutilisables.
- **Assistant** (résumé) - Diagnostic facultatif des vides et pans de mur, distinct des tests moteur et de la revue visuelle. Quatre nouveaux tests synthétiques sur données neutres ; aucun seuil esthétique automatique.

- **Assistant** (résumé) - Généralisation séparée du prototype de placement par zones/variante et contraintes. Six tests neutres, aucun avis esthétique automatique ni données du projet consommateur.

- **Assistant** (résumé) - Généralisation du diagnostic facultatif silhouette et réduction de triangles pour géométrie secondaire, avec dix tests synthétiques et 48 vues de parité locale. Aucun actif ou nom du consommateur transféré; aucun avis artistique ni simplification automatique.

- **Assistant** (résumé) - Généralisation du diagnostic facultatif d’appui entre occurrences, complément du contrôle intra-maillage. Contrat à transformations explicites, neuf tests synthétiques et parité des témoins sur deux scènes privées autorisées, sans transfert d’actifs ni avis artistique automatique.

- **Assistant** (résumé) - Généralisation du prévol de suspensions de plafond d’un modèle 3D : recherche horizontale bornée, pas de modification automatique. Neuf tests synthétiques et parité sur 56 cas réels privés, sans transfert des actifs. Distinct du contact par-dessous et du contrôle physique natif.

- **Assistant** (résumé) - Généralisation facultative d’une grille plane colorée avec sampler pur fourni, cache des coins, UV continu, huit tests et trois parités binaires privées après durcissement des domaines numériques. Aucun asset ou motif transféré, aucun verdict esthétique ni migration consommateur automatique.

- **Assistant** (résumé) - Généralisation facultative d’un contrôle topographique local par régions explicites, comparaison de couverture et relief, douze tests neutres, parité exacte du prototype sur six relevés privés. Aucun actif, nom ou preuve du consommateur publié ; aucun verdict esthétique ni migration automatique.

- **Assistant** (résumé) - Généralisation consultative d’un prévol de continuité apparente de joints supérieurs : dix tests neutres, comparaison locale avant/après et témoins conservés dans le consommateur. Aucun actif, nom, chemin ou preuve privée transféré, aucun verdict esthétique ni migration automatique.

- **Assistant** (resume) - Generalisation facultative d'un lot de contacts projetes reutilisant les diagnostics analytique et topographique. Dix tests neutres, relecture independante et parite locale de seize comparaisons. Aucun actif ou preuve privee transfere, aucun verdict esthetique, physique ou migration automatique.
