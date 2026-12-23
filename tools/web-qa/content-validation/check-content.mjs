/** Local content checks, adapted from site_laurent/scripts/check-content.mjs. */
import assert from 'node:assert/strict';
import { readFileSync, realpathSync, statSync } from 'node:fs';
import { join, relative, isAbsolute, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const present = value => typeof value === 'string' && value.trim().length > 0;
const https = value => typeof value === 'string' && /^https:\/\//.test(value);
const pathParts = key => {
  assert(typeof key === 'string' && key.split('.').every(part => /^[a-zA-Z0-9_-]+$/.test(part)),
    'Champ JSON invalide');
  return key.split('.');
};
function at(object, key) {
  for (const part of pathParts(key)) {
    if (!object || typeof object !== 'object' || !Object.hasOwn(object, part)) return undefined;
    object = object[part];
  }
  return object;
}
function list(value) {
  if (value === undefined) return [];
  assert(Array.isArray(value), 'Liste de profil invalide');
  return value;
}
function fieldList(value) { return list(value).map(key => (pathParts(key), key)); }

function localAsset(root, value) {
  const segments = value.slice(1).split('/');
  if (segments.some(part => !part || part === '.' || part === '..' || /[?#%\\]/.test(part))) return false;
  try {
    const file = realpathSync(join(root, ...segments));
    const rel = relative(root, file);
    return rel !== '' && rel !== '..' && !rel.startsWith('../') && !rel.startsWith('..\\')
      && !isAbsolute(rel) && statSync(file).isFile();
  } catch { return false; }
}

export function checkContent(data, profile, publicRoot) {
  const root = realpathSync(publicRoot);
  assert(statSync(root).isDirectory(), 'Dossier public requis');
  assert(data && typeof data === 'object' && !Array.isArray(data), 'Contenu JSON invalide');
  assert(profile && typeof profile === 'object' && !Array.isArray(profile), 'Profil JSON invalide');
  const errors = [];
  const ok = (condition, field, reason) => { if (!condition) errors.push({field, reason}); };
  const safeURL = (value, label) => {
    if (value === undefined || value === null || value === '') return;
    if (typeof value === 'string' && value.startsWith('/') && !value.startsWith('//')) {
      ok(localAsset(root, value), label, 'local-file-missing-or-outside-root');
    } else {
      ok(https(value), label, 'https-or-local-path-required');
    }
  };
  const text = (object, key, label) => ok(present(at(object,key)), label, 'required-text');
  for (const key of fieldList(profile.text)) text(data, key, key);
  for (const key of fieldList(profile.phones)) ok(present(at(data,key)) && /^\+[1-9]\d{6,14}$/.test(at(data,key)), key, 'invalid-international-phone');
  for (const key of fieldList(profile.emails)) ok(present(at(data,key)) && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(at(data,key)), key, 'invalid-email');
  for (const key of fieldList(profile.assets)) safeURL(at(data,key), key);

  const publication = profile.publication;
  let ready = false;
  if (publication !== undefined) {
    assert(publication && typeof publication === 'object', 'Profil publication invalide');
    const flag = at(data, publication.readyField);
    assert(flag === undefined || typeof flag === 'boolean', 'Indicateur publication doit être booléen');
    ready = flag === true;
  }
  for (const collection of list(profile.collections)) {
    assert(collection && typeof collection === 'object', 'Profil collection invalide');
    const items = at(data, collection.field);
    const itemText = fieldList(collection.text);
    const itemAssets = fieldList(collection.assets);
    if (collection.placeholderField !== undefined) pathParts(collection.placeholderField);
    ok(Array.isArray(items) && items.length > 0, collection.field, 'nonempty-array-required');
    if (!Array.isArray(items)) continue;
    for (const [i, item] of items.entries()) {
      for (const key of itemText) text(item, key, `${collection.field}[${i}].${key}`);
      for (const key of itemAssets) safeURL(at(item,key), `${collection.field}[${i}].${key}`);
    }
    if (ready && collection.placeholderField !== undefined) {
      ok(items.every(item=>!at(item,collection.placeholderField)), collection.field, 'placeholder-before-publication');
    }
  }
  for (const key of fieldList(profile.httpsMaps)) {
    const entries = at(data,key);
    if (entries === undefined || entries === null) continue;
    ok(typeof entries === 'object' && !Array.isArray(entries), key, 'object-required');
    if (typeof entries !== 'object' || Array.isArray(entries)) continue;
    for (const [name,url] of Object.entries(entries)) {
      if (url !== undefined && url !== null && url !== '') ok(https(url), `${key}.${name}`, 'https-required');
    }
  }
  if (publication !== undefined) {
    const texts = fieldList(publication.text);
    const completed = fieldList(publication.completedText);
    const markers = publication.incompleteMarkers ?? ['à compléter', 'à confirmer', 'provisoire'];
    assert(Array.isArray(markers) && markers.every(present), 'Marqueurs de brouillon invalides');
    if (ready) {
      for (const key of texts) text(data,key,key);
      for (const key of completed) {
        const value = at(data,key);
        ok(present(value) && !markers.some(marker => value.toLowerCase().includes(marker.toLowerCase())),
          key, 'incomplete-before-publication');
      }
    }
  }
  assert((profile.text?.length||0)+(profile.phones?.length||0)+(profile.emails?.length||0)
    +(profile.assets?.length||0)+(profile.collections?.length||0)+(profile.httpsMaps?.length||0)
    +(publication?.text?.length||0)+(publication?.completedText?.length||0)>0, 'Profil de contrôle vide');
  return { valid: errors.length===0, ready, errors };
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  try {
    assert.equal(process.argv.length, 5, 'Usage: node check-content.mjs DATA.json PROFILE.json PUBLIC_ROOT');
    const result = checkContent(JSON.parse(readFileSync(process.argv[2],'utf8')),
      JSON.parse(readFileSync(process.argv[3],'utf8')), process.argv[4]);
    console.log(JSON.stringify(result,null,2));
    if (!result.valid) process.exitCode = 1;
  } catch (error) {
    console.error(`Contrôle de contenu invalide : ${error.message}`);
    process.exitCode = 2;
  }
}
