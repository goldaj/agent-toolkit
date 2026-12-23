'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const cp=require('node:child_process');
const {rendererIds,validateManifest}=require('../webp_manifest.cjs');
function fixture(expectedCount=10){
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'manifest-'));
 const catalog=Array.from({length:expectedCount},(_,i)=>({id:i+1,name:'Asset '+(i+1)}));
 const entry=id=>({id,name:'Asset '+id,file:String(id).padStart(3,'0')+'.webp'});
 const manifest=[1,2].map(id=>({...entry(id),width:256,height:256,transparent:true,sha256:'a'.repeat(64)}));
 for(const item of manifest){
   const bytes=Buffer.alloc(24);bytes.write('RIFF');bytes.write('WEBP',8);
   fs.writeFileSync(path.join(dir,item.file),bytes);
 }
 const queues=[[3,4].map(id=>({...entry(id),status:'generation-pending',reference:'Neutral visual reference'}))];
 return {dir,manifest,catalog,queues,expectedCount,queueStart:3,renderedIds:[1,2],assetDir:dir,
         cleanup:()=>fs.rmSync(dir,{recursive:true,force:true})};
}
test('renderer literal IDs only, no execution',()=>{
 assert.deepEqual(rendererIds('const GENERATED_IDS=new Set([1, 2, 3])'),[1,2,3]);
 assert.deepEqual(rendererIds('const ASSETS=new Set([5])','ASSETS'),[5]);
 assert.throws(()=>rendererIds('const GENERATED_IDS=someCode()'));
});
test('valid integrated & pending assets and static headers',()=>{
 const x=fixture();try{assert.deepEqual(validateManifest(x),{integrated:2,expected:10,queued:2});}
 finally{x.cleanup();}
});
test('mismatched name, ID, width, hash shape are rejected',()=>{
 for(const patch of [{name:'wrong'},{id:2},{width:255},{sha256:'bad'}]){
  const x=fixture();try{Object.assign(x.manifest[0],patch);assert.throws(()=>validateManifest(x));}
  finally{x.cleanup();}
 }
});
test('renderer order, orphan and truncated headers',()=>{
 const x=fixture();try{
  assert.throws(()=>validateManifest({...x,renderedIds:[2,1]}));
  fs.writeFileSync(path.join(x.dir,'009.webp'),'orphan');assert.throws(()=>validateManifest(x));
  fs.unlinkSync(path.join(x.dir,'009.webp'));fs.writeFileSync(path.join(x.dir,'001.webp'),'RIFF');
  assert.throws(()=>validateManifest(x));
 }finally{x.cleanup();}
});
test('queue contiguity, integrated duplicates, invalid status',()=>{
 for(const mutate of [x=>{x.queueStart=4;},x=>{x.queues[0][1].id=6;x.queues[0][1].file='006.webp';x.queues[0][1].name='Asset 6';},
  x=>{x.queues[0][1].status='done';},x=>{x.queues[0][1]=x.manifest[0];}]){
   const x=fixture();try{mutate(x);assert.throws(()=>validateManifest(x));}finally{x.cleanup();}
 }
});
test('profile CLI reads files, performs no image or script generation',()=>{
 const x=fixture();try{
  const write=(name,value)=>fs.writeFileSync(path.join(x.dir,name),JSON.stringify(value));
  write('manifest.json',x.manifest);write('catalog.json',x.catalog);write('queue.json',x.queues[0]);
  fs.writeFileSync(path.join(x.dir,'renderer.js'),'const GENERATED_IDS=new Set([1,2]); throw new Error("not executed")');
  write('profile.json',{manifest:'manifest.json',catalog:'catalog.json',assetDir:'.',renderer:'renderer.js',
                        queueFiles:['queue.json'],expectedCount:10,queueStart:3});
  const file=path.join(x.dir,'manifest.json'),before=fs.readFileSync(file);
  const result=cp.spawnSync(process.execPath,[path.join(__dirname,'../webp_manifest.cjs'),path.join(x.dir,'profile.json')],{encoding:'utf8'});
  assert.equal(result.status,0,result.stderr);assert.equal(JSON.parse(result.stdout).queued,2);
  assert.deepEqual(fs.readFileSync(file),before);
 }finally{x.cleanup();}
});
module.exports={fixture};
