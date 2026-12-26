# Mesure et simulation AR locales (P2-B)

Temps d'exécution : Node.js 22+ (CommonJS/ESM) et Python 3.11+, sans dépendances externes. Modules purs et outils hors ligne, aucune caméra ouverte, aucun service, aucun réseau, aucun SDK. Les données d'entrée sont synthétiques ou exclusivement des relevés locaux autorisés et minimisés. Ne jamais déposer d'images, journaux de pièce, positions personnelles ou identifiants réels dans le toolkit.

| Capacité existante | Entrée | Origine |
|---|---|---|
| Caméra/plancher/room synthétiques | synthetic-floor-camera.cjs et synthetic-room.cjs | Jade AR Lite |
| Suivi 2D local par bloc | patch-tracking.cjs | Japan Architecture AR, archive tracking-2d |
| Télémétrie de présentation | presentation-telemetry.mjs | Japan Architecture AR, live/core |
| Déplacement sous retard supposé | pose_delay.py | AR Pet, check-delay.py |
| Mesures optiques rotation seule | optical_metrics.py | AR Pet, check-motion.py |

## Fixtures Jade : observations synthétiques, vérité terrain distincte

Depuis le dossier du toolkit :

```js
const floor = require("./tools/data-measurement/ar/synthetic-floor-camera.cjs");
const camera = floor({width: 120, height: 160});
const observed = camera.frame(35); // grey: Uint8Array, x et z en mètres
const {room, orbit, axes} = require("./tools/data-measurement/ar/synthetic-room.cjs");
const world = room({width:90, height:160, table:true});
const truth = orbit(30, 1.4, 55, 1.25);
const luma = world.exposure(truth, 0);
```

Le test doit passer seulement la luminance, les paramètres de caméra connus et l'orientation autorisée à l'estimateur. Conserver la vraie position et les coordonnées cible exclusivement pour l'évaluation indépendante. La caméra au sol accepte width/height (pixels, 1–2048), cameraHeight (m), tiltDegrees (0–90 exclus à droite), fov vertical (degrés), textureSpacing (m), blankValue (octet). frame(degrees, blank=false, range=radius, pitchDegrees=tilt de départ) restitue la même trajectoire à paramètres historiques. Le plancher est idéal, sans murs.

La fixture room reprend le raycast de la pièce avec plafond à 2,75 m, murs à ±walls et table optionnelle. Paramètres historiques inchangés : width=90, height=160, fov=70, contrast=.48, noise=1.7, walls=3, table=false. exposure(pose,id) attend une pose intérieure métrique, yaw/tilt en degrés et un id entier positif ou nul pour le bruit déterministe. tx/ty : tangentes de demi-champ horizontal/vertical. axes donne right/up/back ; orbit donne la vérité terrain. Ne pas traiter les résultats comme une validation sur un bâtiment réel ni mesurer un algorithme avec sa propre vérité terrain. Aucun modèle Jade, asset, moteur de suivi ou export Android n'est inclus.

## Suivi minimal et télémétrie

```js
const {gray, estimate, summarize} = require("./tools/data-measurement/ar/patch-tracking.cjs");
const previous = new Uint8Array(80*60);
const current = new Uint8Array(80*60);
// Entrées luma de même dimension, centre local (x,y), patch et recherche en pixels.
console.log(estimate(previous,current,80,60,40,30,6,8)); // null sur image plate
```

gray convertit RGBA en luminance ; estimate recherche une translation entière avec erreur absolue moyenne, seuil de variance 45, erreur maximale 35, stride 2, tie-break déplacement minimal. Sortie {dx,dy,error,confidence} ou null (bord, texture insuffisante, erreur). Ce module historique archivé n'est pas le moteur actif de Japan Architecture AR : aucune reconstruction de scène, suivi de personne, SLAM, modèle IA ou repérage métrique. summarize calcule count/average/p95 de valeurs positives ou nulles finies, sans mutation.

```js
import {Telemetry} from "./tools/data-measurement/ar/presentation-telemetry.mjs";
const t = new Telemetry(0);
t.frame("raw",10); t.frame("raw",110);
t.frame("output",20); t.frame("output",70);
t.requestReveal(80,"output"); t.drawn("original",90);
console.log(t.snapshot(120));
```

Horodatages monotones ms, fenêtre limitée à 1800 intervalles, p50/p95/p99 et moyenne, cadence des callbacks et délai local demande/dessin. fallback compte les replis. setRtc reçoit uniquement un rapport local déjà disponible (ou Map synthétique) et conserve des nombres sur la liste blanche vidéo ; aucun identifiant, adresse, connexion ou collecte automatique. Ne pas interpréter cadence callback comme FPS capteur, ni dessin comme photon-à-photon ; aucune preuve de contenu IA. reset/redémarrage moteur : voir la classe. summarize attend des mesures numériques finies non négatives.

## Déplacement et optique AR Pet

```sh
python tools/data-measurement/ar/pose_delay.py tools/data-measurement/ar/examples/poses.json --delay 100 300 600 --tolerance 55
```

Format JSON : tableau de [timestamp_ns, segment_id, [x,y,z] en mètres, [ax,ay,az] axe optique unitaire]. Timestamps int strictement croissants non négatifs, segments entiers non décroissants : changer de segment à toute interruption, pause, reset ou rupture d'alignement. Convertir le journal dans le projet consommateur ; ne pas recopier le schéma métier. Le premier échantillon à partir du délai (tolérance +55 ms par défaut) doit appartenir au même segment. Sortie médiane/p95 nearest-rank/count de distances cm et rotations degrés. Une absence de paires produit null plutôt qu'un faux zéro. La méthode estime le mouvement des poses déjà estimées durant un retard hypothétique : ce n'est ni une mesure de la latence réelle ni une vérité terrain.

optical_metrics.py s'importe directement depuis son dossier. overlap(previous,current) prend deux tuples (view[:11] de la matrice colonne-major 4x4, fx, fy), coefficients de projection positifs, et renvoie la fraction des 49 rayons échantillonnés orientés vers le sol qui restent cadrés (ou None si vue absente). calculate(camera, rotation, stamps, middle, ty, image_height_px=2176) reprend l'approximation de rotation pendant l'exposition : camera=(exposure_ns, iso), rotation={timestamp_ns: axe optique unitaire}, stamps triés, middle en ns, ty tangent demi-champ vertical. Retour : flou rotationnel estimé en pixels, None si données absentes/hors fenêtre. Hauteur de référence 2176 conservée, désormais explicite. Le résultat ne mesure ni netteté réelle ni translation ; extrapolation non permise, tolérances historiques préservées. Entrées matricielles et horodatages à valider côté adaptateur.

## Vérification

```sh
node --test tools/data-measurement/ar/tests/ar.test.cjs
python -m unittest discover -s tools/data-measurement/ar/tests -p 'test_*.py' -v
```

La [procédure locale](../../../docs/CI-AUTONOMY.md) compare les sorties aux sept blobs d'origine épinglés, uniquement sur cas synthétiques. [Provenance](PROVENANCE.md) · [Audit P2-B](../../../docs/P2-B-AR-SIMULATION-AUDIT.md). Aucun test sur caméra, appareil, moteur AR, vraie pièce, performance GPU, ou réseau ; ni expérimentation scientifique. La recette de l'intégration et les seuils prédéfinis restent propres à chaque projet, sous GOLD-R&D.
