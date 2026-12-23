import {mkdirSync, writeFileSync} from 'node:fs';
import {dirname,join} from 'node:path';
export const profile = {
 text:['site.brand.name','site.contact.phoneDisplay','home.headline','presentation.title'],
 phones:['site.contact.phoneLink'],emails:['site.contact.email'],
 assets:['home.heroImage','presentation.videoPoster','presentation.videoUrl','site.seo.image','site.brand.logo'],
 collections:[
  {field:'services.items',text:['title','description']},
  {field:'gallery.items',text:['title','image'],assets:['image'],placeholderField:'placeholder'},
  {field:'gallery-presentation.items',text:['title','image'],assets:['image'],placeholderField:'placeholder'}
 ],
 httpsMaps:['presentation.social'],
 publication:{readyField:'site.publication.ready',text:['presentation.videoUrl'],
   completedText:['company','siret','registeredAddress','editor','hostName','hostAddress'].map(x=>'legal.'+x)}
};
export function data() {
 return {
  site:{brand:{name:'Example',logo:'/logo.svg'},contact:{phoneDisplay:'202 555 0123',phoneLink:'+12025550123',email:'fixture@example.invalid'},seo:{image:'https://example.invalid/image'},publication:{ready:false}},
  home:{headline:'Example heading',heroImage:'/logo.svg'},
  services:{items:[{title:'Service',description:'Description'}]},
  gallery:{items:[{title:'Photo',image:'/logo.svg',placeholder:true}]},
  'gallery-presentation':{items:[{title:'Photo 2',image:'/logo.svg',placeholder:true}]},
  presentation:{title:'Presentation',videoPoster:'/logo.svg',videoUrl:'',social:{network:'https://example.invalid/social'}},
  legal:Object.fromEntries(['company','siret','registeredAddress','editor','hostName','hostAddress'].map(x=>[x,'Synthetic fixture']))
 };
}
export function write(root, file, value) {
 const path=join(root,file);
 mkdirSync(dirname(path),{recursive:true});
 writeFileSync(path,value,'utf8');
}
export function assets(root) {
 write(root,'public/logo.svg','<svg xmlns="http://www.w3.org/2000/svg"></svg>');
}
export function writeData(root, data) {
 for(const [key,value] of Object.entries(data)) write(root,'src/data/'+key+'.json',JSON.stringify(value));
}
