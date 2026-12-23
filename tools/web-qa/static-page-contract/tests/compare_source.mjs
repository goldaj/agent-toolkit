/** Compare the reviewed historical test's assertions with synthetic local artifacts. */
import nodeAssert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import vm from "node:vm";
import {check} from "../check.mjs";
const upstream=fs.readFileSync(process.argv[2],"utf-8");
const root=fs.mkdtempSync(path.join(os.tmpdir(),"page-parity-"));
const relative="modules/stream-desk/";
const names=["core","archive","analytics","app"];
const ids=["archive-recovery","archive-recovery-controls","archive-recovery-export","archive-recovery-reset","session-recovery","session-recovery-export"];
const profile={required_files:names.map(n=>relative+"src/"+n+".js"),files:[
 {path:"index.html",required:['http://127.0.0.1:8767/','href="modules/stream-desk/"'],required_regex:["voyant de santé.*seul MVP"]},
 {path:relative+"index.html",required:[...names.map(n=>'src="src/'+n+'.js"'),...ids.map(n=>'id="'+n+'"')]},
 {path:relative+"src/app.js",required:["if(archiveBlocked)throw new Error","sessionRecovery=saved"]}
]};
function populate(){
 fs.writeFileSync(path.join(root,"index.html"),'voyant de santé : seul MVP <a href="http://127.0.0.1:8767/">A</a><a href="modules/stream-desk/">B</a>');
 fs.mkdirSync(path.join(root,relative,"src"),{recursive:true});
 fs.writeFileSync(path.join(root,relative,"index.html"),[...names.map(n=>'<script src="src/'+n+'.js"></script>'),...ids.map(n=>'<div id="'+n+'"></div>')].join(""));
 for(const n of names)fs.writeFileSync(path.join(root,relative,"src",n+".js"),n==="app"?"if(archiveBlocked)throw new Error(); sessionRecovery=saved;":"// synthetic");
}
function original(){
 let passed=true;
 const test=(_name,fn)=>{try{fn();}catch(e){passed=false;}};
 const allowed=new Map([["node:test",test],["node:assert/strict",nodeAssert],["node:fs",fs],["node:path",path]]);
 const context={__dirname:path.join(root,"tests"),require:key=>{if(!allowed.has(key))throw new Error("Unexpected module in reviewed source");return allowed.get(key);}};
 vm.runInNewContext(upstream,context,{filename:"pinned-module-layout.test.cjs",timeout:1000});
 return passed;
}
try{
 const cases=[()=>{},()=>fs.writeFileSync(path.join(root,"index.html"),"<p>missing</p>"),
  ()=>fs.rmSync(path.join(root,relative,"src/core.js")),
  ()=>fs.writeFileSync(path.join(root,relative,"index.html"),"<p>missing controls</p>"),
  ()=>fs.writeFileSync(path.join(root,relative,"src/app.js"),"// missing fragments")];
 for(const [i,change] of cases.entries()){populate();change();nodeAssert.equal(check(root,profile).passed,original(),"case "+i);}
 console.log("Static page parity: 5 synthetic module-layout fixtures");
}finally{fs.rmSync(root,{recursive:true,force:true});}
