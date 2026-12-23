'use strict';
// Compare reviewed source validation block with purely synthetic catalog and files.
const fs=require('node:fs');const crypto=require('node:crypto');const path=require('node:path');const os=require('node:os');const assert=require('node:assert/strict');
const {rendererIds,validateManifest}=require('../webp_manifest.cjs');
const data=fs.readFileSync(path.join(process.argv[2],'tests/card-art-manifest.test.js'));
const blob=crypto.createHash('sha1').update('blob '+data.length+'\0').update(data).digest('hex');
assert.equal(blob,'486d31cbf887af8323773559bbacd6f7072b9289');
const text=data.toString('utf8');
const code=text.slice(text.indexOf('const byId='),text.indexOf('console.log('));
const old=Function('fs','path','assert','manifest','cards','ART_DIR','RENDERER_PATH',code);
function run(which){
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'manifest-parity-'));
 try{
  const catalog=Array.from({length:504},(_,i)=>({id:i+1,name:'Asset '+(i+1)}));
  const entry=id=>({id,name:'Asset '+id,file:String(id).padStart(3,'0')+'.webp'});
  const manifest=[1,2].map(id=>({...entry(id),width:256,height:256,transparent:true,sha256:'a'.repeat(64)}));
  for(const item of manifest){const bytes=Buffer.alloc(24);bytes.write('RIFF');bytes.write('WEBP',8);fs.writeFileSync(path.join(dir,item.file),bytes);}
  const queue=[3,4].map(id=>({...entry(id),status:'generation-pending',reference:'Neutral visual reference'}));
  let renderer='const GENERATED_IDS=new Set([1,2]);';
  if(which==='name') manifest[0].name='wrong';
  if(which==='hash') manifest[0].sha256='bad';
  if(which==='duplicate') manifest.push({...manifest[0]});
  if(which==='header') fs.writeFileSync(path.join(dir,'001.webp'),'RIFF');
  if(which==='orphan') fs.writeFileSync(path.join(dir,'009.webp'),'orphan');
  if(which==='renderer') renderer='const GENERATED_IDS=new Set([2,1]);';
  if(which==='queue') Object.assign(queue[1],entry(6));
  if(which==='status') queue[0].status='done';
  if(which==='dimensions') manifest[0].width=123;
  const rendererPath=path.join(dir,'renderer.js');
  fs.writeFileSync(rendererPath,renderer);fs.writeFileSync(path.join(dir,'queue-003-004.json'),JSON.stringify(queue));
  function outcome(fn){try{fn();return 'accepted';}catch(e){if(e.code==='ERR_ASSERTION')return 'rejected';throw e;}}
  const a=outcome(()=>old(fs,path,assert,manifest,catalog,dir,rendererPath));
  const b=outcome(()=>validateManifest({manifest,catalog,assetDir:dir,renderedIds:rendererIds(renderer),queues:[queue],expectedCount:504,queueStart:manifest.length+1}));
  assert.equal(a,b,which);
  assert.equal(a,which==='valid'?'accepted':'rejected',which);
 }finally{fs.rmSync(dir,{recursive:true,force:true});}
}
const cases=['valid','name','hash','duplicate','header','orphan','renderer','queue','status','dimensions'];
cases.forEach(run);console.log('Asset manifest parity: '+cases.length+' cases');
