'use strict';
// Accept only reviewed immutable source; execute selected pure formulas, no Playwright.
const fs=require('node:fs');
const crypto=require('node:crypto');
const path=require('node:path');
const assert=require('node:assert/strict');
const L=require('../layout_snapshot.cjs');
const sourcePath=path.join(process.argv[2],'tools/combat_fit_smoke.cjs');
const data=fs.readFileSync(sourcePath);
const blob=crypto.createHash('sha1').update('blob '+data.length+'\0').update(data).digest('hex');
assert.equal(blob,'b0abc4546d2c6fc101b473b306c76ec32a88c9e6');
const text=data.toString('utf8');
const measure=text.slice(text.indexOf('async function measureCombat'),text.indexOf('async function measureRewardCardProbe'));
const helpers=measure.slice(measure.indexOf('    const visible ='),measure.indexOf('    const elementMetric ='));
const intersection=text.match(/const rectsIntersect =[^;]+;/)[0];
const bounds=measure.match(/return rect\.left < -2[^;]+;/)[0];
const old=Function('getComputedStyle',helpers+intersection+'return {visible,rectOf,overflowOf,rectsIntersect,outOfViewport:(element,innerWidth,innerHeight)=>{const rect=element.getBoundingClientRect();return visible(element)&&(()=>{'+bounds+'})()}}')(el=>el.style);
const samples=[
 {left:0,top:0,width:20,height:30,scroll:30,style:{display:'block',visibility:'visible',opacity:'1'}},
 {left:80.1,top:70,width:22,height:32,scroll:35,style:{display:'block',visibility:'visible',opacity:'0.3'}},
 {left:-4,top:1.9,width:40.2,height:10.4,scroll:11,style:{display:'none',visibility:'visible',opacity:'1'}},
 {left:30,top:30,width:1,height:1,scroll:1,style:{display:'block',visibility:'visible',opacity:'1'}},
];
let count=0;const els=samples.map((s,i)=>{
 const rect={left:s.left,top:s.top,right:s.left+s.width,bottom:s.top+s.height,width:s.width,height:s.height};
 return {id:String(i),rect,style:s.style,scrollWidth:s.width,clientWidth:s.width,scrollHeight:s.scroll,clientHeight:s.height,
         getBoundingClientRect:()=>rect};
});
for(const e of els){
 assert.equal(L.visible(e),old.visible(e));assert.deepEqual(L.rectOf(e),old.rectOf(e));
 assert.equal(L.overflowOf(e),old.overflowOf(e));assert.equal(L.outOfViewport(e,{width:100,height:100}),old.outOfViewport(e,100,100));count+=4;
}
for(const a of els)for(const b of els){const x=L.rectOf(a),y=L.rectOf(b);
 assert.equal(L.rectsIntersect(x,y),old.rectsIntersect(x,y));count++;}
const orderedBlock=text.slice(text.indexOf('  const ordered = [metrics.header'),text.indexOf('  for (const item of metrics.overflow)'));
const oldOrdered=Function('metrics','fail',orderedBlock);
const a={id:'a',rect:{left:0,right:10,top:0,bottom:10,width:10,height:10},style:{display:'block',visibility:'visible',opacity:'1'}};
const b={...a,id:'b',rect:{...a.rect,top:3,bottom:13}};
const c={...a,id:'c',rect:{...a.rect,top:11,bottom:21}};
for(const rows of [[a,b,c],[a,c],[a,{...b,style:{...b.style,visibility:'hidden'}},c]]){
 const metrics={}; rows.forEach((e,i)=>metrics[['header','forecast','lane'][i]]={visible:L.visible(e),rect:L.rectOf(e)});
 let failures=0;oldOrdered(metrics,()=>failures++);assert.equal(L.verticalOverlaps(rows).length,failures);count++;
}
console.log('Layout snapshot parity: '+count+' cases');
