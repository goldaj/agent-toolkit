// Explicit parity against reviewed, immutable source files only, not project applications.
const fs=require("node:fs"), path=require("node:path"), vm=require("node:vm"), assert=require("node:assert/strict");
const {pathToFileURL}=require("node:url");
const root=process.argv[2]; if(!root)throw new Error("Source root required");
function reviewedCjs(file){
 const ctx={module:{exports:{}},Uint8Array,Uint8ClampedArray,Math,Number,Object,RangeError};
 vm.runInNewContext(fs.readFileSync(path.join(root,file),"utf8"),ctx,{filename:file,timeout:1000});
 return ctx.module.exports;
}
const oldFloor=reviewedCjs("jade/tests/fixtures/ar-lite-camera.js"), floor=require("../synthetic-floor-camera.cjs");
const a=oldFloor(),b=floor();
for(const args of [[0],[35],[50,true],[20,false,1.5,50],[-90,false,2,70]]){
 const x=a.frame(...args),y=b.frame(...args);
 assert.equal(x.x,y.x);assert.equal(x.z,y.z);assert.deepEqual(Buffer.from(x.grey),Buffer.from(y.grey));
}
const oldRoom=reviewedCjs("jade/tests/fixtures/ar-lite-room.js"),room=require("../synthetic-room.cjs");
for(const opts of [{},{width:48,height:64,table:true,contrast:.3,noise:3}]){
 const x=oldRoom.room(opts),y=room.room(opts);
 assert.equal(x.tx,y.tx);assert.equal(x.ty,y.ty);
 for(let i=0;i<5;i++){
  const p=room.orbit(i*30,1.4,55);
  assert.deepEqual(Buffer.from(x.exposure(p,i)),Buffer.from(y.exposure(p,i)));
 }
}
const oldT=reviewedCjs("japan/archive/experiments/tracking-2d/web/tracking.js"),T=require("../patch-tracking.cjs");
const x=new Uint8Array(80*60).map((_,i)=>(i*i+193*i)%251), y=new Uint8Array(x.length);
for(let row=0;row<59;row++)for(let col=0;col<78;col++)y[(row+1)*80+col+2]=x[row*80+col];
for(const args of [[x,y,80,60,30,30],[x,x,80,60,2,2],[y,x,80,60,35,25]]){
 assert.equal(JSON.stringify(oldT.estimate(...args)),JSON.stringify(T.estimate(...args)));
}
assert.equal(JSON.stringify(oldT.summarize([5,2,100,3])),JSON.stringify(T.summarize([5,2,100,3])));
(async()=>{
 const A=await import(pathToFileURL(path.resolve(root,"japan/live/core/telemetry.mjs")).href);
 const B=await import("../presentation-telemetry.mjs");
 function run(C){const t=new C.Telemetry(0);t.frame("raw",10);t.frame("raw",20);t.frame("output",15);t.frame("output",25);t.requestReveal(30,"output");t.drawn("original",48);t.setRtc(new Map([["fixture",{type:"inbound-rtp",kind:"video",framesDecoded:10}]]));return t.snapshot(50);}
 assert.deepEqual(run(A),run(B));console.log("JS parity: 5 floor frames, 10 room exposures, 3 patch estimates, summary and telemetry");
})().catch(err=>{console.error(err);process.exitCode=1;});
