'use strict';
/* Static manifest checks from Fishinggame, for explicitly authorized local files.
   Does not decode images, execute renderers, generate assets, or call the network. */
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

function rendererIds(source, setName = 'GENERATED_IDS') {
  assert(typeof setName === 'string' && /^[A-Za-z_][A-Za-z0-9_]*$/.test(setName),
    'Nom de constante invalide');
  assert(typeof source === 'string','Source du renderer requise');
  const match = source.match(new RegExp('(?:^|[^A-Za-z0-9_$])'+setName+'=new Set\\(\\[([^\\]]*)\\]\\)'));
  assert(match,'Ensemble littéral du renderer absent');
  const ids = match[1].split(',').map(x=>x.trim()).filter(Boolean).map(Number);
  assert(ids.every(Number.isSafeInteger),'IDs du renderer invalides');
  return ids;
}
function validateManifest({
  manifest,catalog,assetDir,renderedIds,queues=[],
  expectedCount,width=256,height=256,transparent=true,idWidth=3,orphanMaxDigits=4,
  queueStart,queueStatus='generation-pending',minReferenceLength=20,
}) {
  assert(Array.isArray(manifest),'Manifeste tableau requis');
  assert(Array.isArray(catalog),'Catalogue tableau requis');
  assert(Number.isSafeInteger(expectedCount) && expectedCount >= 0,'Taille attendue requise');
  assert.strictEqual(catalog.length,expectedCount,'Taille de catalogue inattendue');
  assert(Number.isSafeInteger(width) && width>0 && Number.isSafeInteger(height) && height>0 &&
    typeof transparent==='boolean','Dimensions et transparence attendues requises');
  assert(Number.isSafeInteger(idWidth) && idWidth>=1 && idWidth<=15 &&
    Number.isSafeInteger(orphanMaxDigits) && orphanMaxDigits>=idWidth && orphanMaxDigits<=16,
    'Largeur des noms invalide');
  assert(Array.isArray(queues) && queues.every(Array.isArray),'Files en tableaux requises');
  assert(typeof queueStatus==='string' && Number.isSafeInteger(minReferenceLength) && minReferenceLength>=0,
    'Profil des files invalide');
  const byId=new Map(catalog.map(entry=>[Number(entry.id),entry]));
  assert(byId.size===catalog.length && [...byId.keys()].every(id=>Number.isSafeInteger(id)&&id>=0),
    'IDs de catalogue invalides ou dupliqués');
  const root=fs.realpathSync(assetDir);
  assert(fs.statSync(root).isDirectory(),'Répertoire des assets requis');
  const seenIds=new Set(),seenFiles=new Set();
  const expectedFile=id=>String(id).padStart(idWidth,'0')+'.webp';
  function entryContract(entry) {
    assert(entry&&Number.isSafeInteger(entry.id)&&entry.id>=0,'ID invalide');
    const ref=byId.get(entry.id);
    assert(ref && typeof ref.name==='string' && ref.name.length>0,'ID absent du catalogue ou nom invalide');
    assert.strictEqual(entry.name,ref.name,'Nom incorrect : '+entry.id);
    assert.strictEqual(entry.file,expectedFile(entry.id),'Nom de fichier incorrect : '+entry.id);
  }
  for(const entry of manifest) {
    entryContract(entry);
    assert(!seenIds.has(entry.id),'ID dupliqué : '+entry.id);
    seenIds.add(entry.id);
    assert(!seenFiles.has(entry.file),'Fichier dupliqué : '+entry.file);
    seenFiles.add(entry.file);
    assert.strictEqual(entry.width,width,'Largeur déclarée inattendue : '+entry.file);
    assert.strictEqual(entry.height,height,'Hauteur déclarée inattendue : '+entry.file);
    assert.strictEqual(entry.transparent,transparent,'Transparence déclarée inattendue : '+entry.file);
    assert(/^[0-9a-f]{64}$/i.test(entry.sha256||''),'SHA-256 déclaré invalide : '+entry.file);
    const filePath=path.join(root,entry.file);
    assert(fs.existsSync(filePath),'Asset absent : '+entry.file);
    // Do not dereference links to files elsewhere.
    assert(fs.realpathSync(filePath)===filePath && fs.lstatSync(filePath).isFile(),
      'Asset local régulier requis : '+entry.file);
    const bytes=fs.readFileSync(filePath);
    assert(bytes.length>20,'Asset vide ou tronqué : '+entry.file);
    assert.strictEqual(bytes.subarray(0,4).toString('ascii'),'RIFF','En-tête RIFF absent : '+entry.file);
    assert.strictEqual(bytes.subarray(8,12).toString('ascii'),'WEBP','En-tête WEBP absent : '+entry.file);
  }
  assert(Array.isArray(renderedIds),'IDs du renderer requis');
  assert.deepStrictEqual(renderedIds,[...seenIds],'Ordre des IDs du renderer différent du manifeste');
  const orphanPattern=new RegExp('^\\d{'+idWidth+','+orphanMaxDigits+'}\\.webp$');
  const orphanWebps=fs.readdirSync(root).filter(name=>orphanPattern.test(name)&&!seenFiles.has(name));
  assert.deepStrictEqual(orphanWebps,[],'Assets WebP absents du manifeste');
  const queuedIds=new Set(),queuedFiles=new Set();
  for(const queue of queues) {
    for(const entry of queue) {
      entryContract(entry);
      assert(!seenIds.has(entry.id),'ID déjà intégré : '+entry.id);
      assert(!queuedIds.has(entry.id),'ID dupliqué entre les files : '+entry.id);
      queuedIds.add(entry.id);
      assert(!seenFiles.has(entry.file),'Fichier déjà intégré : '+entry.file);
      assert(!queuedFiles.has(entry.file),'Fichier dupliqué entre les files : '+entry.file);
      queuedFiles.add(entry.file);
      assert.strictEqual(entry.status,queueStatus,'Statut de file inattendu : '+entry.file);
      assert(typeof entry.reference==='string'&&entry.reference.trim().length>=minReferenceLength,
        'Référence visuelle insuffisante : '+entry.file);
    }
  }
  if(queues.length) {
    assert(Number.isSafeInteger(queueStart)&&queueStart>=0,'Prochain ID attendu explicite requis');
    const queued=[...queuedIds].sort((a,b)=>a-b);
    assert.strictEqual(queued[0],queueStart,'Prochain ID de file inattendu');
    for(let i=1;i<queued.length;i++) assert.strictEqual(queued[i],queued[i-1]+1,'Trou dans la file');
  }
  return {integrated:seenIds.size,expected:expectedCount,queued:queuedIds.size};
}

module.exports={rendererIds,validateManifest};
if(require.main===module){
  try{
    if(process.argv.length!==3) throw new Error('Usage: node webp_manifest.cjs profil.json');
    const profilePath=path.resolve(process.argv[2]);
    const profile=JSON.parse(fs.readFileSync(profilePath,'utf8'));
    const resolve=value=>path.resolve(path.dirname(profilePath),value);
    const load=value=>JSON.parse(fs.readFileSync(resolve(value),'utf8'));
    const result=validateManifest({...profile,
      manifest:load(profile.manifest),catalog:load(profile.catalog),assetDir:resolve(profile.assetDir),
      renderedIds:rendererIds(fs.readFileSync(resolve(profile.renderer),'utf8'),profile.setName),
      queues:(profile.queueFiles??[]).map(load),
    });
    console.log(JSON.stringify(result,null,2));
  }catch(error){console.error(error.message);process.exitCode=1;}
}
