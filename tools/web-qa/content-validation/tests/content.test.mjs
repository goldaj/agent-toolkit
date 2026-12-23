import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,rmSync,symlinkSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {checkContent} from '../check-content.mjs';
import {profile,data,assets,write} from './fixtures.mjs';
function fixture(t) {
 const tmp=mkdtempSync(join(tmpdir(),'content-fixture-'));
 t.after(()=>rmSync(tmp,{recursive:true,force:true}));
 assets(tmp);
 return {tmp,root:join(tmp,'public'),d:data()};
}

test('valid draft retains placeholders',t=>{
 const {root,d}=fixture(t);
 assert.deepEqual(checkContent(d,profile,root),{valid:true,ready:false,errors:[]});
});
test('missing fields, invalid contacts and empty collections',t=>{
 const {root,d}=fixture(t);
 d.home.headline=' '; d.site.contact.phoneLink='555'; d.site.contact.email='wrong'; d.services.items=[];
 const report=checkContent(d,profile,root);
 assert.equal(report.valid,false);
 assert.deepEqual(report.errors.map(x=>x.reason),['required-text','invalid-international-phone','invalid-email','nonempty-array-required']);
});
test('local and external reference syntax, empty optional ignored',t=>{
 const {root,d}=fixture(t);
 d.home.heroImage='/absent.svg'; d.site.seo.image='http://example.invalid/img'; d.presentation.videoPoster='';
 d.presentation.social.network='ftp://example.invalid/';
 const errors=checkContent(d,profile,root).errors;
 assert.deepEqual(errors.map(x=>x.reason),['local-file-missing-or-outside-root','https-or-local-path-required','https-required']);
});
test('publication checks placeholder and incomplete information',t=>{
 const {root,d}=fixture(t);
 d.site.publication.ready=true; d.legal.company='à compléter';
 assert.equal(checkContent(d,profile,root).errors.length,4);
 d.legal.company='Synthetic'; d.presentation.videoUrl='https://example.invalid/video';
 d.gallery.items[0].placeholder=false; d['gallery-presentation'].items[0].placeholder=false;
 assert.equal(checkContent(d,profile,root).valid,true);
});
test('wrong types and empty profiles',t=>{
 const {root,d}=fixture(t);
 d.gallery.items='wrong';d.presentation.social=[];
 assert.equal(checkContent(d,profile,root).errors.length,2);
 assert.throws(()=>checkContent(d,{},root),/vide/);
 assert.throws(()=>checkContent(d,{text:['home..headline']},root),/Champ JSON/);
});
test('outside references are never read',t=>{
 const {tmp,root,d}=fixture(t);
 write(tmp,'outside.txt','Synthetic');
 d.home.heroImage='/../outside.txt';
 assert.equal(checkContent(d,profile,root).valid,false);
 try {symlinkSync(join(tmp,'outside.txt'),join(root,'link'));}
 catch(e) { if(e.code==='EPERM') return t.skip('symlink unavailable'); throw e; }
 d.home.heroImage='/link';
 assert.equal(checkContent(d,profile,root).valid,false);
});
test('CLI',t=>{
 const {tmp,root,d}=fixture(t);
 write(tmp,'data.json',JSON.stringify(d));write(tmp,'profile.json',JSON.stringify(profile));
 const command=[fileURLToPath(new URL('../check-content.mjs',import.meta.url)),join(tmp,'data.json'),join(tmp,'profile.json'),root];
 const result=spawnSync(process.execPath,command,{encoding:'utf8'});
 assert.equal(result.status,0,result.stderr);
 assert.equal(JSON.parse(result.stdout).valid,true);
 d.home.headline='';write(tmp,'data.json',JSON.stringify(d));
 assert.equal(spawnSync(process.execPath,command,{encoding:'utf8'}).status,1);
});
