import {mkdirSync, writeFileSync} from 'node:fs';
import {dirname, join} from 'node:path';

export const origin = 'https://example.invalid';
export function profile(indexable=true) {
  return {origin,indexable,pages:[{route:'',structuredType:'Electrician'},
    {route:'presentation',structuredType:'Electrician'}],noindexRoutes:['mentions-legales']};
}

export function write(root, file, content) {
  const full=join(root,file);
  mkdirSync(dirname(full),{recursive:true});
  writeFileSync(full,content,'utf8');
}
export function html(route, indexable) {
  return `<html><head><meta name="robots" content="${indexable?'index,follow':'noindex,nofollow'}"><link rel="canonical" href="${origin}/${route}"><script type="application/ld+json">{"@type":"Electrician"}</script></head></html>`;
}
export function build(root,indexable=true) {
  write(root,'dist/robots.txt',`User-agent: *\nAllow: /\nSitemap: ${origin}/sitemap.xml\n`);
  write(root,'dist/sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+(indexable?`<url><loc>${origin}/</loc></url><url><loc>${origin}/presentation</loc></url>`:'')+'</urlset>');
  write(root,'dist/index.html',html('',indexable));
  write(root,'dist/presentation.html',html('presentation',indexable));
  write(root,'dist/mentions-legales/index.html','<meta name="robots" content="noindex,follow">');
  write(root,'src/data/site.json',JSON.stringify({seo:{indexable}}));
  write(root,'src/data/legal.json',JSON.stringify({siret:'à confirmer'}));
}
