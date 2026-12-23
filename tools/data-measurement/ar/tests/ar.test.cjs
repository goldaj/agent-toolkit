const test=require("node:test"), assert=require("node:assert/strict");
const floor=require("../synthetic-floor-camera.cjs");
const R=require("../synthetic-room.cjs");
const T=require("../patch-tracking.cjs");
function grid(w,h){const a=new Uint8Array(w*h);for(let y=0;y<h;y++)for(let x=0;x<w;x++)a[y*w+x]=(x*x+3*y*y+11*x*y)%251;return a;}
test("floor fixture deterministic, blank and configurable",()=>{
 const a=floor(), f=a.frame(12), b=a.frame(12);
 assert.deepEqual(f,b);assert.equal(f.grey.length,120*160);
 assert.ok(a.frame(0,true).grey.every(x=>x===110));
 const small=floor({width:24,height:32,cameraHeight:1.5,tiltDegrees:30,blankValue:80});
 assert.equal(small.frame(0,true).grey.length,768);assert.ok(small.frame(0,true).grey.every(x=>x===80));
 assert.throws(()=>floor({width:0}),RangeError);
});
test("room fixture stable with metric pose and independent textured walls",()=>{
 const a=R.room({width:32,height:48,table:true}), p=R.orbit(35,1,55);
 assert.deepEqual(a.exposure(p,3),a.exposure(p,3));
 assert.notDeepEqual(a.exposure(p,3),a.exposure({...p,x:p.x+.15},3));
 assert.equal(a.exposure(p,0).length,1536);assert.throws(()=>a.exposure({...p,x:5}),RangeError);
 assert.throws(()=>R.room({fov:180}),RangeError);
});
test("grayscale converts input",()=>{assert.deepEqual([...T.gray(new Uint8ClampedArray([255,0,0,255,0,255,0,255]),2,1)],[76,150]);});
test("block tracker detects pure translation",()=>{const w=80,h=60,ref=grid(w,h),cur=new Uint8Array(w*h);for(let y=0;y<h;y++)for(let x=0;x<w;x++){const nx=x+3,ny=y-2;if(nx>=0&&nx<w&&ny>=0&&ny<h)cur[ny*w+nx]=ref[y*w+x];}
 const r=T.estimate(ref,cur,w,h,40,30,6,6);assert.equal(r.dx,3);assert.equal(r.dy,-2);assert.equal(r.error,0);});
test("tracker rejects flat input",()=>{const a=new Uint8Array(80*60).fill(100);assert.equal(T.estimate(a,a,80,60,40,30),null);});
test("tracker rejects unmatchable noisy target",()=>{const a=grid(80,60),b=new Uint8Array(80*60).fill(0);assert.equal(T.estimate(a,b,80,60,40,30),null);});
test("tracking near boundaries safely returns null",()=>{const a=grid(80,60);assert.equal(T.estimate(a,a,80,60,2,2),null);assert.throws(()=>T.estimate(a,a,80,60,NaN,30),RangeError);});
test("summary computes p95 without modifying samples",()=>{const a=[10,1,3,2,100],before=a.slice();const s=T.summarize(a);assert.equal(s.average,23.2);assert.equal(s.p95,100);assert.deepEqual(a,before);});
test("summary allows empty list",()=>assert.deepEqual(T.summarize([]),{count:0,average:0,p95:0}));
test("callback telemetry distinguishes raw, output, draw delay and strips identifiers",async()=>{
 const {Telemetry,sanitizeRtcStats}=await import("../presentation-telemetry.mjs");
 const t=new Telemetry(0);t.frame("raw",10);t.frame("raw",110);assert.equal(t.frame("raw",110),false);
 t.frame("output",20);t.frame("output",70);t.requestReveal(80,"output");t.drawn("original",90);
 t.requestReveal(100,"original");t.drawn("original",110);t.fallback();
 t.setRtc(new Map([["fixture",{type:"inbound-rtp",kind:"video",framesDecoded:12,jitterBufferDelay:1,jitterBufferEmittedCount:20,id:"ignored",ip:"ignored"}]]));
 const s=t.snapshot(120);assert.equal(s.raw.callbackFps,10);assert.equal(s.output.callbackFps,20);
 assert.equal(s.revealRequestToRawDrawMs.count,1);assert.equal(s.revealRequestToRawDrawMs.p95,10);assert.equal(s.automaticFallbacks,1);
 assert.deepEqual(s.rtcInboundVideo,[{framesDecoded:12,jitterBufferDelay:1,jitterBufferEmittedCount:20,meanJitterBufferMs:50}]);assert.equal(sanitizeRtcStats(new Map()),null);
});
test("telemetry rolling window and reset",async()=>{
 const {Telemetry,summarize}=await import("../presentation-telemetry.mjs");
 const t=new Telemetry(0); for(let i=0;i<1900;i++)t.frame("raw",i*10);
 assert.equal(t.snapshot(19000).raw.callbackIntervalsMs.count,1800);
 t.reset(20000);assert.equal(t.snapshot(20001).raw.presentedCallbacks,0);
 assert.deepEqual(summarize([]),{count:0,p50:null,p95:null,p99:null,mean:null});
});
