'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const cp=require('node:child_process');
const L=require('../layout_snapshot.cjs');
function element(id,left=0,top=0,width=20,height=20,extra={}){
  return {id,rect:{left,top,right:left+width,bottom:top+height,width,height},
    style:{display:'block',visibility:'visible',opacity:'1'},
    clientWidth:width,scrollWidth:width,clientHeight:height,scrollHeight:height,...extra};
}
function snapshot(...elements){return {viewport:{width:100,height:100},elements};}
test('visible + rounding and raw aspect ratio',()=>{
 const e=element('a',.6,1.7,20.2,17.4);
 assert.equal(L.visible(e),true);
 assert.equal(L.rectOf(e).left,1);assert.equal(L.rectOf(e).width,20);
 assert.equal(L.rectOf(e).aspectRatio,20.2/17.4);
 const hidden=element('x',0,0,20,20,{style:{display:'none',visibility:'visible',opacity:'1'}});
 assert.equal(L.visible(hidden),false);assert.equal(L.rectOf(null),null);
});
test('native tolerance 2, strict positive intersection',()=>{
 const a=element('a',0,0,20,20,{scrollHeight:22});
 assert.equal(L.overflowOf(a),false);a.scrollHeight=23;assert.equal(L.overflowOf(a),true);
 assert.equal(L.rectsIntersect(L.rectOf(a),L.rectOf(element('b',20,0))),false);
 assert.equal(L.rectsIntersect(L.rectOf(a),L.rectOf(element('b',19,0))),true);
});
test('viewport uses raw coordinates and visibility',()=>{
 assert.equal(L.outOfViewport(element('a',80.2,0,22,10),{width:100,height:100}),true);
 assert.equal(L.outOfViewport(element('a',80,0,22,10),{width:100,height:100}),false);
 const hidden=element('a',-3,0,20,20,{style:{display:'block',visibility:'hidden',opacity:'1'}});
 assert.equal(L.outOfViewport(hidden,{width:100,height:100}),false);
});
test('valid audit',()=>{
 const result=L.audit(snapshot(element('a'),element('b',0,24)),{
  required:['a'],requiredVisible:['b'],overflowChecks:['a','b'],
  disjointPairs:[['a','b']],verticalOrder:['a','b']});
 assert.deepEqual(result,{ok:true,failures:[]});
});
test('reports ordering, clipping, viewport, missing, intersection',()=>{
 const a=element('a',0,90,25,20,{scrollHeight:30}),b=element('b',0,92,25,20);
 const result=L.audit(snapshot(a,b),{required:['absent'],requiredVisible:['hidden'],overflowChecks:['a'],
  disjointPairs:[['a','b']],verticalOrder:['a','b']});
 assert.equal(result.ok,false);
 assert.deepEqual(new Set(result.failures.map(x=>x.kind)),
  new Set(['missing','not-visible','overflow','viewport-overflow','intersection','vertical-overlap']));
});
test('validation rejects repeated IDs and malformed profile',()=>{
 assert.throws(()=>L.audit(snapshot(element('a'),element('a'))),TypeError);
 assert.throws(()=>L.audit(snapshot(element('a')),{tolerance:-1}),TypeError);
 assert.throws(()=>L.audit(snapshot(element('a')),{disjointPairs:[['a','a']]}),TypeError);
});
test('CLI only reads snapshot and profile',()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'layout-'));
 try{
  const a=path.join(dir,'snapshot.json'),b=path.join(dir,'profile.json');
  fs.writeFileSync(a,JSON.stringify(snapshot(element('a'))));fs.writeFileSync(b,'{"required":["a"]}');
  const before=fs.readFileSync(a);
  const out=cp.spawnSync(process.execPath,[path.join(__dirname,'../layout_snapshot.cjs'),a,b],{encoding:'utf8'});
  assert.equal(out.status,0,out.stderr);assert.equal(JSON.parse(out.stdout).ok,true);
  assert.deepEqual(fs.readFileSync(a),before);
 }finally{fs.rmSync(dir,{recursive:true,force:true});}
});
module.exports={element,snapshot};
