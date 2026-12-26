# Contrat statique de pages et fichiers web

Extraction des assertions locales de [Twitch Streamer Dashboard, tests/module-layout.test.cjs](https://github.com/goldaj/twitch-streamer-dashboard/blob/776c0b1d24aab0f6faf57c88bbbc3755c0eaf488/tests/module-layout.test.cjs), blob `5f4934f4e707e1df753e159571c7f88909ca0d0d`. Node.js 22+ sans dépendance. Le test historique vérifie du texte HTML/JS par fragments exacts, une regex de contenu, des chemins relatif de scripts et des contrôles UI déclarés. Le noyau devient indépendant du contenu Dashboard par un profil explicite et une racine d'artifact locale.

```sh
node tools/web-qa/static-page-contract/check.mjs ./build ./profil.json
```

[Profil synthétique](examples/profile.json). required_files : fichiers relatifs attendus, sans ouverture du contenu. files : liste d'objets path, required (fragments littéraux) et required_regex (sources de RegExp JS, sans flags). Au moins une règle, chemin sous la racine, texte UTF-8 <=2 Mio, listes <=128, expressions <=4096 caractères. Utiliser uniquement des artefacts et profils locaux de confiance, regex simples et relues. Aucune découverte de chemins ou d'URLs, navigation, lancement du JS, test d'accès, modification, publication ou appel réseau. Les erreurs indiquent le fichier, le type et l'index de la règle, pas le contenu attendu. Sorties 0 conforme, 1 contract failure, 2 entrée invalide.

Ce contrôle reproduit le mécanisme historique de chaînes/regex et présence de fichiers, pas la validité DOM, le chargement effectif, la navigation, la recette fonctionnelle ou l'accessibilité. Une chaîne dans un commentaire peut satisfaire le test. Seuils et règles de chaque app dans son repo ; ne pas recopier le contenu de production ou identifiant privé. Pour ordre des scripts, syntaxe JavaScript et références SVG/OGG, voir [WebView QA existant](../../mobile-qa/android/README.md) (pas de duplication de ces fonctions). Les tests de récupération, analytics et contrôles métiers du dashboard restent locaux.

```sh
node --test tools/web-qa/static-page-contract/tests/contract.test.mjs
node tools/web-qa/static-page-contract/tests/compare_source.mjs /chemin/source/tests/module-layout.test.cjs
```

La comparaison exécute uniquement les assertions connues du fichier source figé après [vérification locale de son empreinte](../../../docs/CI-AUTONOMY.md), sur cinq artefacts synthétiques minimaux avec test stub local. Aucun fichier réel du dashboard lu, URL contactée ou action de produit déclenchée. Licence [MIT d'origine](LICENSE-twitch-streamer-dashboard), copyright et texte conservés. Réemploi dans le toolkit privé du propriétaire ; les autres ressources du projet ne sont pas importées.
