import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync, rmSync, symlinkSync, mkdirSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {checkSeo} from '../check-seo.mjs';
import {build,write,profile,origin,html} from './fixtures.mjs';
function fixture(t, indexable=true) {
  const root=mkdtempSync(join(tmpdir(),'seo-fixture-'));
  t.after(()=>rmSync(root,{recursive:true,force:true}));
  build(root,indexable);
  return [root,join(root,'dist')];
}

test('published local build and ordered sitemap',t=>{
  const [,dist]=fixture(t);
  assert.deepEqual(checkSeo(dist,profile()),{indexable:true,checkedPages:2,checkedNoindexPages:1,indexedURLs:[origin+'/',origin+'/presentation']});
});
test('nonindexable mode',t=>{
  const [,dist]=fixture(t,false);
  assert.deepEqual(checkSeo(dist,profile(false)).indexedURLs,[]);
});
test('robots and sitemap failures',t=>{
  const [root,dist]=fixture(t);
  write(root,'dist/robots.txt','User-agent: *\nDisallow: /');
  assert.throws(()=>checkSeo(dist,profile()),/robots\.txt/);
  build(root);
  write(root,'dist/sitemap.xml','<urlset/>');
  assert.throws(()=>checkSeo(dist,profile()),/sitemap/);
});
test('canonical metadata and structured type failures',t=>{
  const [root,dist]=fixture(t);
  write(root,'dist/index.html',html('',true).replace(origin,'https://different.invalid'));
  assert.throws(()=>checkSeo(dist,profile()),/canonique/);
  write(root,'dist/index.html',html('',true).replace('Electrician','Other'));
  assert.throws(()=>checkSeo(dist,profile()),/structurées/);
  write(root,'dist/index.html',html('',false));
  assert.throws(()=>checkSeo(dist,profile()),/balise robots/);
});
test('provisional page stays noindex',t=>{
  const [root,dist]=fixture(t);
  write(root,'dist/mentions-legales/index.html','<meta name="robots" content="index,follow">');
  assert.throws(()=>checkSeo(dist,profile()),/provisoire/);
});
test('route and origin profile validation',t=>{
  const [,dist]=fixture(t);
  for(const route of ['../other','/absolute','nested/../page','foo?x=1']) {
    assert.throws(()=>checkSeo(dist,{...profile(),pages:[{route}]}),/Route relative/);
  }
  assert.throws(()=>checkSeo(dist,{...profile(),origin:origin+'/path'}),/Origin HTTPS/);
  assert.throws(()=>checkSeo(dist,{...profile(),indexable:1}),/booléen/);
});
test('missing build and symlink outside root',t=>{
  const [root,dist]=fixture(t);
  rmSync(join(dist,'index.html'));
  assert.throws(()=>checkSeo(dist,profile()));
  write(root,'outside.html',html('',true));
  try { symlinkSync(join(root,'outside.html'),join(dist,'index.html')); }
  catch(e) { if(e.code==='EPERM') return t.skip('symlink unavailable'); throw e; }
  assert.throws(()=>checkSeo(dist,profile()),/hors dossier/);
});
test('CLI reports successful check',t=>{
 const [root,dist]=fixture(t);
 write(root,'profile.json',JSON.stringify(profile()));
 const result=spawnSync(process.execPath,[fileURLToPath(new URL('../check-seo.mjs',import.meta.url)),dist,join(root,'profile.json')],{encoding:'utf8'});
 assert.equal(result.status,0,result.stderr);
 assert.equal(JSON.parse(result.stdout).checkedPages,2);
});
