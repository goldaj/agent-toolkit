import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import {check} from "../check.mjs";
const profile={required_files:["scripts/view.js"],files:[{path:"index.html",required:['id="heading"','src="scripts/view.js"'],required_regex:["<h1[^>]*>[^<]+</h1>"]},{path:"scripts/view.js",required:["function render"]}]};
function setup(t){
 const root=fs.mkdtempSync(path.join(os.tmpdir(),"page-contract-"));
 t.after(()=>fs.rmSync(root,{recursive:true,force:true}));
 fs.mkdirSync(path.join(root,"scripts"));
 fs.writeFileSync(path.join(root,"scripts/view.js"),"function render() {}");
 fs.writeFileSync(path.join(root,"index.html"),'<h1 id="heading">Title</h1><script src="scripts/view.js"></script>');
 return root;
}
test("multi-file literal and regex contract",t=>{const root=setup(t);assert.deepEqual(check(root,profile),{passed:true,failures:[]});});
test("missing markers and script content",t=>{const root=setup(t);fs.writeFileSync(path.join(root,"index.html"),"<p>Title</p>");fs.writeFileSync(path.join(root,"scripts/view.js"),"const x=1;");const result=check(root,profile);assert.equal(result.passed,false);assert.equal(result.failures.length,4);assert.ok(result.failures.every(x=>!("value" in x)));});
test("missing file or directory as file",t=>{const root=setup(t);fs.rmSync(path.join(root,"scripts/view.js"));fs.mkdirSync(path.join(root,"scripts/view.js"));assert.deepEqual(check(root,profile).failures.map(x=>x.rule),["exists","exists"]);});
test("bad profile and out-of-root paths rejected",t=>{const root=setup(t);for(const candidate of [{},{files:[{path:"index.html"}]},{files:[{path:"index.html",required_regex:["["]}]},{required_files:["../local"]},{required_files:["https://fixture.invalid/x"]},{files:[{path:"index.html",required:["x"]},{path:"index.html",required:["x"]}]}])assert.throws(()=>check(root,candidate));});
test("external file through a link is rejected", t => {
  const root = setup(t);
  const outside = fs.mkdtempSync(path.join(os.tmpdir(), "outside-"));
  t.after(() => fs.rmSync(outside, {recursive: true, force: true}));
  const target = path.join(outside, "test.txt");
  fs.writeFileSync(target, "marker");
  const link = path.join(root, "link");
  let file = "link";
  try {
    fs.symlinkSync(target, link, "file");
  } catch (error) {
    if (process.platform !== "win32" || error.code !== "EPERM") throw error;
    // Windows may allow directory junctions but not file symlinks.
    fs.symlinkSync(outside, link, "junction");
    file = "link/test.txt";
  }
  assert.throws(() => check(root, {required_files: [file]}), /leaves artifact root/);
});
test("literal check does not execute content",t=>{const root=setup(t);fs.writeFileSync(path.join(root,"scripts/view.js"),"function render(){throw new Error('never executed')}");assert.equal(check(root,profile).passed,true);});
