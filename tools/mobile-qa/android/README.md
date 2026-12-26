# QA locale Android et mobile — P2-A

Quatre usages préexistants, adaptés à des chemins et profils explicites. Python 3.11+ (stdlib), Node.js pour la vérification syntaxique, Android SDK build-tools 35.0.0 et JDK adapté pour la vérification d'un APK réel. Aucun Android SDK, modèle, application, secret, keystore, programme de publication ou appareil embarqué.

## 1. Contrôle statique d'un APK local de confiance

```sh
python tools/mobile-qa/android/apk_release_check.py /chemin/app.apk --tools /chemin/sdk/build-tools/35.0.0 --profile /chemin/apk-profile.json
```

[Profil exemple neutre](examples/apk-profile.json). Les champs obligatoires package/version_code/version_name sont confrontés aux métadonnées aapt. Le profil peut préciser launchers exacts, required_permissions/forbidden_permissions, require_non_debuggable, manifest_required (fragments littéraux), required_files, forbidden_globs (noms d'entrées ZIP) et sha256 (hashes des membres précis). Le script vérifie un signataire unique via apksigner verify, zipalign en mode contrôle 16 KiB, intégrité ZIP et digests en lecture seule ; le rapport n'affiche pas l'identité du signataire. Sans profil approprié, les permissions et fichiers non spécifiés ne sont pas examinés au titre de la politique du projet. --previous permet de vérifier même signataire et versionCode strictement croissant pour deux APK locaux autorisés ; aucun renouvellement de signature, changement de paquet ou contournement de contrôle. Les archives sont limitées à 2 GiB décompressés et ne sont pas extraites. Le contrôle n'installe ni ne lance l'APK. Ne pas utiliser sur un paquet inconnu ; aucune affirmation de sûreté globale ou de validation Google Play.

## 2. Contrôle des sources Gradle/manifeste

```sh
python tools/mobile-qa/android/android_source_check.py --gradle /chemin/app/build.gradle --manifest /chemin/app/src/main/AndroidManifest.xml --profile /chemin/source-profile.json
```

[Profil exemple](examples/source-profile.json). Règles explicites gradle_required/forbidden, manifest_required/forbidden et minimum_counts par famille. Vérification textuelle identique au principe de la QA Luciole ; compte des fragments, sensible à la casse/espaces. Un commentaire peut contenir un fragment : **ne remplace pas Gradle, AAPT ou les tests fonctionnels**. Messages d'échec limités aux numéros de règles ; profils à conserver avec les consommateurs. Ce script n'analyse aucun secret ni config distante.

## 3. QA des modules WebView

```sh
python tools/mobile-qa/android/webview_qa.py --root /chemin/app/src/main/assets --profile /chemin/webview-profile.json
```

[Profil exemple](examples/webview-profile.json). Liste scripts dans l'ordre attendu, marqueurs littéraux dans index (par défaut index.html), Node --check de chaque fichier (pas d'exécution JS), flag facultatif de contrôle de zoom et références SVG/OGG littérales résolues dans les dossiers explicitement listés. Les chemins doivent rester sous la racine d'assets. Détection heuristique similaire à l'original : chemins construits dynamiquement, modules vite/bundlers, chargement réseau, rendu, comportement et accessibilité complète ne sont pas couverts. Les suites de gameplay restent locales.

## 4. JavaScript embarqué dans une PWA Python

```sh
python tools/mobile-qa/android/embedded_js_check.py /chemin/mobile/app.py --html-variable INDEX --worker-variable SERVICE_WORKER
```

Analyse AST des constantes littérales de premier niveau, exactement un bloc plain `<script>` et une constante worker ; Node --check sur fichiers temporaires. Ne pas importer/exécuter le serveur Python ou le JavaScript. Les références externes avec src et corps vide sont ignorées sans accès réseau. Valider ces fichiers séparément. Deux blocs intégrés, une balise ambiguë ou une fermeture absente restent refusés. Les templates dynamiques nécessitent une autre recette. Le contrôle ne teste ni service worker en navigateur ni API.

## Vérification

```sh
python -m unittest discover -s tools/mobile-qa/android/tests -p "test_*.py" -v
```

Tests de ZIP/digests, règles positives/négatives, ordre, assets et syntaxe Node réelle. Sorties des Android build-tools **simulées** ; la [procédure locale facultative](../../../docs/CI-AUTONOMY.md) compare aussi la fonction metadata d'AR Pet isolée sur trois cas synthétiques. Pas de compilation Android native, vrai APK signé, instrumentation ni téléphone réel : ces recettes restent à exécuter avec un projet de confiance. Codes de sortie 0 OK, non-zéro échec ou entrée invalide.

[Provenance et limites](PROVENANCE.md) · [Inventaire complet des projets mobiles](../../../docs/P2-A-MOBILE-QA-AUDIT.md). Les dépôts consommateurs conservent leurs scripts, configurations et tests. Ne retirer aucune copie sans recette.
