// Pinned historical script on a synthetic build; only substitute the domain literal.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
import {spawnSync} from 'node:child_process';
import {checkSeo} from '../check-seo.mjs';
import {build,write,profile,origin,html} from './fixtures.mjs';

const raw=readFileSync(process.argv[2]);
assert.equal(createHash('sha1').update(`blob ${raw.length}\0`).update(raw).digest('hex'),
 'fb2c6f6ba3643412955e078923b47a124938bcef');
const source=raw.toString('utf8');
assert.equal((source.match(/const origin = '[^']+';/g)||[]).length,1);
const neutral=source.replace(/const origin = '[^']+';/,`const origin = '${origin}';`);
const cases=[
 {indexable:true}, {indexable:false},
 {indexable:true,mutate:root=>write(root,'dist/robots.txt','User-agent: *\nDisallow: /')},
 {indexable:true,mutate:root=>write(root,'dist/sitemap.xml','<urlset/>')},
 {indexable:true,mutate:root=>write(root,'dist/index.html',html('',true).replace(origin,'https://different.invalid'))},
 {indexable:true,mutate:root=>write(root,'dist/presentation.html',html('presentation',true).replace('Electrician','Other'))},
 {indexable:true,mutate:root=>write(root,'dist/mentions-legales/index.html','<meta name="robots" content="index,follow">')}
];
for(const fixture of cases) {
 const root=mkdtempSync(join(tmpdir(),'seo-parity-'));
 try {
  build(root,fixture.indexable);fixture.mutate?.(root);
  const old=join(root,'upstream.mjs');writeFileSync(old,neutral);
  const historical=spawnSync(process.execPath,[old],{cwd:root,encoding:'utf8'});
  assert.equal(historical.error,undefined);
  let current=true;
  try { checkSeo(join(root,'dist'),profile(fixture.indexable)); } catch { current=false; }
  assert.equal(current,historical.status===0,historical.stderr);
  assert.equal(current,!fixture.mutate);
 } finally { rmSync(root,{recursive:true,force:true}); }
}
console.log('SEO parity: 7 builds, only historical origin literal replaced');
