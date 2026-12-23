/** Local built-output SEO checks, adapted from site_laurent/scripts/check-seo.mjs. */
import assert from 'node:assert/strict';
import { existsSync, readFileSync, realpathSync, statSync } from 'node:fs';
import { join, relative, isAbsolute, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

function routePath(route) {
  assert(typeof route === 'string' && (route === '' || route.split('/').every(
    segment => /^[a-zA-Z0-9_.-]+$/.test(segment) && segment !== '.' && segment !== '..'
  )), 'Route relative invalide (racine: chaîne vide)');
  return route;
}

function localRead(root, file) {
  const full = realpathSync(join(root, file));
  const rel = relative(root, full);
  assert(rel !== '' && !rel.startsWith('../') && !rel.startsWith('..\\') && rel !== '..'
    && !isAbsolute(rel) && statSync(full).isFile(), 'Fichier hors dossier de build ou non régulier');
  return readFileSync(full, 'utf8');
}

export function checkSeo(buildRoot, profile) {
  const root = realpathSync(buildRoot);
  assert(statSync(root).isDirectory(), 'Dossier de build requis');
  assert(profile && typeof profile === 'object', 'Profil requis');
  const origin = profile.origin;
  const parsed = new URL(origin);
  assert(parsed.protocol === 'https:' && origin === parsed.origin, 'Origin HTTPS sans chemin requis');
  assert.equal(typeof profile.indexable, 'boolean', 'indexable doit être booléen');
  const indexable = profile.indexable;
  assert(Array.isArray(profile.pages) && profile.pages.length > 0, 'Pages à vérifier requises');
  const seen = new Set();
  for (const page of profile.pages) {
    assert(page && typeof page === 'object', 'Page invalide');
    routePath(page.route);
    assert(!seen.has(page.route), 'Route dupliquée');
    seen.add(page.route);
    if (page.structuredType !== undefined) {
      assert(typeof page.structuredType === 'string' && page.structuredType.trim(), 'Type structuré invalide');
    }
  }
  const noindexRoutes = profile.noindexRoutes ?? [];
  assert(Array.isArray(noindexRoutes), 'noindexRoutes doit être un tableau');
  noindexRoutes.forEach(routePath);
  const readBuilt = file => localRead(root, file);
  const readPage = route => {
    const dir = route ? `${route}/index.html` : 'index.html';
    const file = route ? `${route}.html` : 'index.html';
    return readBuilt(existsSync(join(root, dir)) ? dir : file);
  };

  const robots = readBuilt('robots.txt');
  assert(/^User-agent:\s*\*/mi.test(robots), 'robots.txt : règle User-agent absente');
  assert(/^Allow:\s*\/$/mi.test(robots), 'robots.txt : accès racine non autorisé');
  assert(robots.includes(`Sitemap: ${origin}/sitemap.xml`), 'robots.txt : URL du sitemap incorrecte');

  const sitemap = readBuilt('sitemap.xml');
  assert(sitemap.startsWith('<?xml version="1.0" encoding="UTF-8"?>'), 'sitemap : déclaration XML absente');
  assert(sitemap.includes('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'), 'sitemap : espace de noms invalide');
  assert(sitemap.includes('</urlset>'), 'sitemap : fermeture XML absente');
  const indexedURLs = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map(match => match[1]);
  assert.deepEqual(indexedURLs, indexable ? profile.pages.map(page => `${origin}/${page.route}`) : [],
    'sitemap : liste des pages indexables incorrecte');

  for (const page of profile.pages) {
    const html = readPage(page.route);
    const label = page.route || 'accueil';
    const robotsMeta = html.match(/<meta\s+name="robots"\s+content="([^"]+)"/)?.[1];
    assert.equal(robotsMeta, indexable ? 'index,follow' : 'noindex,nofollow', `${label} : balise robots incorrecte`);
    const canonical = html.match(/<link\s+rel="canonical"\s+href="([^"]+)"/)?.[1];
    assert(canonical, `${label} : URL canonique absente`);
    assert.equal(new URL(canonical).origin, origin, `${label} : domaine canonique incorrect`);
    if (page.structuredType !== undefined) {
      assert(html.includes('application/ld+json') && html.includes(page.structuredType), `${label} : données structurées manquantes`);
    }
  }
  for (const route of noindexRoutes) {
    const html = readPage(route);
    assert(html.includes('content="noindex,follow"') || html.includes('content="noindex,nofollow"'),
      `${route} : page provisoire indexable`);
  }
  return { indexable, checkedPages: profile.pages.length, checkedNoindexPages: noindexRoutes.length, indexedURLs };
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  try {
    assert.equal(process.argv.length, 4, 'Usage: node check-seo.mjs BUILD_ROOT PROFILE.json');
    const profile = JSON.parse(readFileSync(process.argv[3], 'utf8'));
    console.log(JSON.stringify(checkSeo(process.argv[2], profile), null, 2));
  } catch (error) {
    console.error(`Contrôle SEO échoué : ${error.message}`);
    process.exitCode = 1;
  }
}
