// Pinned historical script run solely against synthetic JSON and assets.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
import {spawnSync} from 'node:child_process';
import {checkContent} from '../check-content.mjs';
import {data,profile,assets,writeData} from './fixtures.mjs';

const raw=readFileSync(process.argv[2]);
assert.equal(createHash('sha1').update(`blob ${raw.length}\0`).update(raw).digest('hex'),
 '29b1b8e327c3c39eb69aa0200883af1d2da72709');
const cases=[
 {n:0,mutate:d=>{}},
 {n:4,mutate:d=>{d.home.headline='';d.site.contact.phoneLink='555';d.site.contact.email='wrong';d.services.items=[];}},
 {n:3,mutate:d=>{d.home.heroImage='/absent.svg';d.site.brand.logo='http://example.invalid/logo';d.presentation.social.network='ftp://example.invalid/';}},
 {n:4,mutate:d=>{d.site.publication.ready=true;d.legal.company='à compléter';}},
 {n:0,mutate:d=>{d.site.publication.ready=true;d.presentation.videoUrl='https://example.invalid/video';d.gallery.items[0].placeholder=false;d['gallery-presentation'].items[0].placeholder=false;}},
 {n:2,mutate:d=>{d.gallery.items[0].title='';d.gallery.items[0].image='';}}
];
for(const fixture of cases) {
 const root=mkdtempSync(join(tmpdir(),'content-parity-'));
 try {
  const d=data();fixture.mutate(d);assets(root);writeData(root,d);
  const old=join(root,'upstream.mjs');writeFileSync(old,raw);
  const historical=spawnSync(process.execPath,[old],{cwd:root,encoding:'utf8'});
  assert.equal(historical.error,undefined);
  const count=historical.stderr.split(/\r?\n/).filter(line=>line.startsWith('- ')).length;
  const report=checkContent(d,profile,join(root,'public'));
  assert.equal(report.valid,historical.status===0,historical.stderr);
  assert.equal(report.errors.length,count,historical.stderr);
  assert.equal(count,fixture.n);
 } finally { rmSync(root,{recursive:true,force:true}); }
}
console.log('Content parity: 6 fixtures, matching result and error count');
