'use strict';
/* Offline layout measurements from the Moonrail combat fit check.
   Only caller-supplied local snapshots; no browser, network or page execution. */
const fs = require('node:fs');

function visible(element) {
  if (!element) return false;
  const {style, rect} = element;
  return style.display !== 'none' && style.visibility !== 'hidden' &&
    Number(style.opacity) > 0 && rect.width > 1 && rect.height > 1;
}
function rectOf(element) {
  if (!element) return null;
  const rect = element.rect;
  return {
    left: Math.round(rect.left), right: Math.round(rect.right),
    top: Math.round(rect.top), bottom: Math.round(rect.bottom),
    width: Math.round(rect.width), height: Math.round(rect.height),
    aspectRatio: rect.height ? rect.width / rect.height : 0,
  };
}
function overflowOf(element, tolerance = 2) {
  return element
    ? element.scrollHeight > element.clientHeight + tolerance ||
      element.scrollWidth > element.clientWidth + tolerance
    : false;
}
function rectsIntersect(a, b) {
  return a && b && a.left < b.right && a.right > b.left &&
    a.top < b.bottom && a.bottom > b.top;
}
function outOfViewport(element, viewport, tolerance = 2) {
  return visible(element) && (
    element.rect.left < -tolerance || element.rect.top < -tolerance ||
    element.rect.right > viewport.width + tolerance ||
    element.rect.bottom > viewport.height + tolerance);
}
function verticalOverlaps(elements, tolerance = 2) {
  const ordered = elements.map(element => ({ element, rect: rectOf(element) }))
    .filter(({element, rect}) => visible(element) && rect);
  const overlaps = [];
  for (let index = 1; index < ordered.length; index++) {
    if (ordered[index].rect.top < ordered[index - 1].rect.bottom - tolerance) {
      overlaps.push([ordered[index - 1].element.id, ordered[index].element.id]);
    }
  }
  return overlaps;
}

function audit(snapshot, profile = {}) {
  const finite = value => typeof value === 'number' && Number.isFinite(value);
  const nonnegative = value => finite(value) && value >= 0;
  if (!snapshot || typeof snapshot !== 'object' ||
      !snapshot.viewport || !nonnegative(snapshot.viewport.width) || snapshot.viewport.width === 0 ||
      !nonnegative(snapshot.viewport.height) || snapshot.viewport.height === 0 ||
      !Array.isArray(snapshot.elements)) throw new TypeError('Viewport et éléments requis');
  if (!profile || typeof profile !== 'object' || Array.isArray(profile))
    throw new TypeError('Profil objet requis');
  const tolerance = profile.tolerance ?? 2;
  if (!nonnegative(tolerance)) throw new TypeError('Tolérance finie non négative requise');
  const elements = new Map();
  for (const element of snapshot.elements) {
    if (!element || typeof element.id !== 'string' || !element.id.trim() || elements.has(element.id) ||
        !element.rect || !['left','right','top','bottom','width','height'].every(k => finite(element.rect[k])) ||
        element.rect.width < 0 || element.rect.height < 0 ||
        element.rect.right < element.rect.left || element.rect.bottom < element.rect.top ||
        !element.style || typeof element.style.display !== 'string' || typeof element.style.visibility !== 'string' ||
        !finite(Number(element.style.opacity)) || element.style.opacity === '' ||
        !['scrollHeight','clientHeight','scrollWidth','clientWidth'].every(k => nonnegative(element[k])))
      throw new TypeError('Mesure invalide ou identifiant dupliqué');
    elements.set(element.id, element);
  }
  const idsFor = (key, fallback = []) => {
    const ids = profile[key] ?? fallback;
    if (!Array.isArray(ids) || ids.some(id => typeof id !== 'string' || !id.trim()))
      throw new TypeError('Liste d’identifiants requise: ' + key);
    return ids;
  };
  const failures = [];
  for (const id of idsFor('required')) {
    if (!elements.has(id)) failures.push({kind:'missing', id});
  }
  for (const id of idsFor('requiredVisible')) {
    if (!visible(elements.get(id))) failures.push({kind:'not-visible', id});
  }
  for (const id of idsFor('overflowChecks')) {
    if (!elements.has(id)) failures.push({kind:'missing',id});
    else if (overflowOf(elements.get(id),tolerance)) failures.push({kind:'overflow', id});
  }
  for (const id of idsFor('viewportChecks', [...elements.keys()])) {
    if (!elements.has(id)) failures.push({kind:'missing',id});
    else if (outOfViewport(elements.get(id),snapshot.viewport,tolerance)) failures.push({kind:'viewport-overflow',id});
  }
  const pairs = profile.disjointPairs ?? [];
  if (!Array.isArray(pairs) || pairs.some(pair => !Array.isArray(pair) || pair.length !== 2 ||
      pair.some(id => typeof id !== 'string' || !id.trim()) || pair[0] === pair[1]))
    throw new TypeError('Paires d’identifiants distincts requises');
  for (const [a,b] of pairs) {
    if (!elements.has(a) || !elements.has(b)) failures.push({kind:'missing-pair', ids:[a,b]});
    else if (rectsIntersect(rectOf(elements.get(a)),rectOf(elements.get(b))))
      failures.push({kind:'intersection',ids:[a,b]});
  }
  const ordered = idsFor('verticalOrder');
  for (const id of ordered) if (!elements.has(id)) failures.push({kind:'missing',id});
  for (const pair of verticalOverlaps(ordered.map(id=>elements.get(id)).filter(Boolean),tolerance))
    failures.push({kind:'vertical-overlap',ids:pair});
  return {ok:failures.length===0, failures};
}
module.exports={visible,rectOf,overflowOf,rectsIntersect,outOfViewport,verticalOverlaps,audit};

if (require.main === module) {
  try {
    if (process.argv.length !== 4) throw new Error('Usage: node layout_snapshot.cjs snapshot.json profil.json');
    const [snapshot,profile] = process.argv.slice(2).map(p=>JSON.parse(fs.readFileSync(p,'utf8')));
    const result = audit(snapshot,profile);
    console.log(JSON.stringify(result,null,2));
    if (!result.ok) process.exitCode = 1;
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
