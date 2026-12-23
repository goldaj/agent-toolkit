/** Local multi-file literal/layout contract, from Twitch dashboard module-layout tests.
 * No browser, script execution, network, automatic navigation or deployment.
 */
import fs from "node:fs";
import path from "node:path";
import {pathToFileURL} from "node:url";

const MAX_TEXT=2*1024*1024;
function object(v){return v && typeof v==="object"&&!Array.isArray(v);}
function strings(values,field){
 if(!Array.isArray(values)||values.length>128||!values.every(v=>typeof v==="string"&&v.length>0&&v.length<=4096))
   throw new TypeError("Invalid "+field+" list");
 return values;
}
function local(root,name){
 if(typeof name!=="string"||!name||name.includes("\\")||name.includes("\0")||path.isAbsolute(name)
     ||name.split("/").some(part=>part===".."||part==="."||part==="")||name.includes(":"))
   throw new TypeError("Expected relative artifact file path");
 const target=path.resolve(root,name);
 let actual;
 try {actual=fs.realpathSync(target);} catch(e){if(e.code==="ENOENT"||e.code==="ENOTDIR")return null;throw e;}
 const rel=path.relative(root,actual);
 if(rel===".."||rel.startsWith(".."+path.sep)||path.isAbsolute(rel))throw new Error("Path leaves artifact root");
 return fs.statSync(actual).isFile()?actual:null;
}
function text(file){
 const stat=fs.statSync(file);
 if(stat.size>MAX_TEXT)throw new Error("Text artifact exceeds 2 MiB");
 return new TextDecoder("utf-8",{fatal:true}).decode(fs.readFileSync(file));
}

export function check(rootDir,profile){
 if(!object(profile)||Object.keys(profile).some(k=>!["files","required_files"].includes(k)))
   throw new TypeError("Expected explicit contract");
 const root=fs.realpathSync(rootDir);
 if(!fs.statSync(root).isDirectory())throw new TypeError("Artifact root must be a directory");
 const required= strings(profile.required_files??[],"required_files");
 const pages=profile.files??[];
 if(!Array.isArray(pages)||pages.length>128||(!required.length&&!pages.length))throw new TypeError("At least one explicit check required");
 const seen=new Set(), failures=[];
 for(const item of required){
   if(!local(root,item))failures.push({file:item,rule:"exists"});
 }
 for(const item of pages){
   if(!object(item)||Object.keys(item).some(k=>!["path","required","required_regex"].includes(k))||typeof item.path!=="string"||seen.has(item.path))throw new TypeError("Invalid or repeated file contract");
   seen.add(item.path);
   const literals=strings(item.required??[],"required");
   const regex=strings(item.required_regex??[],"required_regex").map(x=>new RegExp(x));
   if(!literals.length&&!regex.length)throw new TypeError("File contract must have at least one rule");
   const file=local(root,item.path);
   if(!file){failures.push({file:item.path,rule:"exists"});continue;}
   const source=text(file);
   literals.forEach((value,i)=>{if(!source.includes(value))failures.push({file:item.path,rule:"required",index:i+1});});
   regex.forEach((value,i)=>{if(!value.test(source))failures.push({file:item.path,rule:"required_regex",index:i+1});});
 }
 return {passed:failures.length===0,failures};
}

function main(){
 const args=process.argv.slice(2);
 if(args.length!==2||args.some(a=>a==="--help"||a==="-h")){
   console.error("Usage: node check.mjs ARTIFACT_ROOT PROFILE_JSON");
   process.exitCode=args.includes("--help")||args.includes("-h")?0:2;
   return;
 }
 try{
   const result=check(args[0], JSON.parse(text(args[1])));
   console.log(JSON.stringify(result,null,2));process.exitCode=result.passed?0:1;
 }catch(e){console.error("Invalid local input: "+e.message);process.exitCode=2;}
}
if(process.argv[1]&&pathToFileURL(path.resolve(process.argv[1])).href===import.meta.url)main();
