const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync(require('path').join(__dirname,'../index.html'),'utf8');
const mod=html.match(/<script type="module">([\s\S]*?)<\/script>/)[1];
const os=require('os'),path=require('path'),cp=require('child_process');
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'viewer-'));
try { const file=path.join(tmp,'viewer.mjs');fs.writeFileSync(file,mod);cp.execFileSync(process.execPath,['--check',file]); } finally {fs.rmSync(tmp,{recursive:true,force:true});}
const ids=[...html.matchAll(/<button id="(detail|location|photos|drone|video)OpenButton"/g)].map(m=>m[1]);
assert.deepEqual(ids,['detail','location','photos','drone','video']);
function fn(name){const start=mod.indexOf('function '+name+'('); let pos=mod.indexOf('{',start),n=1; const bodyStart=++pos; for(;n;pos++){if(mod[pos]==='{')n++;if(mod[pos]==='}')n--;}return mod.slice(start,pos);}
const ctx={URL,Number,Math};vm.createContext(ctx);
vm.runInContext(['locationTarget','drivePreviewTarget','detailTarget'].map(fn).join('\n'),ctx);
assert(ctx.locationTarget('https://www.google.com/maps/search/?api=1&query=41.0123%2C28.5678'));
for(const url of ['',null,'https://drive.google.com/file/d/old/view','https://www.google.com/maps/search/?api=1&query=NaN,28','https://www.google.com/maps/search/?api=1&query=91,28','https://www.google.com/maps/search/?api=1&query=,']) assert.equal(ctx.locationTarget(url),null);
assert.equal(ctx.detailTarget('https://drive.google.com/file/d/photos/view'),'https://drive.google.com/file/d/photos/preview');
assert.equal(ctx.detailTarget('https://docs.google.com/document/d/details/edit'),'https://docs.google.com/document/d/details/preview');
assert.equal(ctx.detailTarget('javascript:alert(1)'),null);
Object.assign(ctx,{closeVideo(){},closeDetail(){},canonicalVideoRef:v=>String(v).replace(/^0+/,''),getPortfolioConfig:folder=>({ref:folder}),photoLinks:{'64v':'https://drive.google.com/file/d/photos/view'},webVideos:{},videoLinks:{},locationLinks:{'64v':'https://www.google.com/maps/search/?api=1&query=41,28'},droneLinks:{'64v':'https://drive.google.com/file/d/drone/view'},detailLinks:{'998d':'https://docs.google.com/document/d/detail/edit'},prices:{},photosButton:{},droneButton:{},locationButton:{},videoButton:{},detailButton:{},portfolioPrice:{hidden:true,textContent:''},displayPrice:()=>''});
ctx.document={getElementById:()=>ctx.portfolioPrice};
vm.runInContext(fn('videoTarget')+'\n'+fn('applyVideo'),ctx);
ctx.applyVideo('064v','');
assert.equal(ctx.photosButton.hidden,false); assert.equal(ctx.droneButton.hidden,false); assert.equal(ctx.locationButton.hidden,false);
ctx.applyVideo('0998d','');
assert.equal(ctx.photosButton.hidden,true); assert.equal(ctx.droneButton.hidden,true); assert.equal(ctx.locationButton.hidden,true);assert.equal(ctx.detailButton.hidden,false);
ctx.applyVideo('999v','');
assert([ctx.photosButton,ctx.droneButton,ctx.locationButton,ctx.videoButton,ctx.detailButton].every(b=>b.hidden));
console.log('Viewer Maps validation, photo preview, button order and unsafe URL tests passed');
