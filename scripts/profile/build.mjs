// Renders the profile page and cuts it into the images README.md uses.
//   npm install && node build.mjs [output folder]
// Landscapes come from dune.js, product screens from public/shot, sections from src/main.tsx.
import {chromium} from 'playwright';import sharp from 'sharp';import http from 'http';import fs from 'fs';import path from 'path';
const here=import.meta.dirname,dist=here+'/dist',out=path.resolve(process.argv[2]||here+'/../../assets');const M={'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png','.webp':'image/webp','.woff2':'font/woff2'};
const srv=http.createServer((q,r)=>fs.readFile(path.join(dist,decodeURIComponent(q.url.split('?')[0]).replace(/\/$/,'/index.html')),(e,d)=>{r.writeHead(e?404:200,{'content-type':M[path.extname(q.url.split('?')[0])]||'text/html'});r.end(d)})).listen(0);
const b=await chromium.launch();const rows={};let bytes=0;
await Promise.all([[0,846,2],[1,340,3]].map(async([ph,w,dpr])=>{const p=await b.newPage({viewport:{width:w,height:1000},deviceScaleFactor:dpr});const bad=[];p.on('response',r=>r.status()>399&&!/favicon/.test(r.url())&&bad.push(r.url()));p.on('pageerror',e=>bad.push(e.message));
 await p.goto(`http://localhost:${srv.address().port}/?ph=${ph}`,{waitUntil:'networkidle'});await p.waitForSelector('[data-part=contact]');await p.waitForTimeout(1500);if(bad.length)throw Error(bad.join('\n'));
 const R=await p.evaluate(()=>[...document.querySelectorAll('[data-part]')].flatMap(e=>{const c=[...e.querySelectorAll('[data-cut]')];const f=(x,n)=>{const r=x.getBoundingClientRect();return{n,x:Math.round(r.x),y:Math.round(r.y+scrollY),w:Math.round(r.width),h:Math.round(r.bottom+scrollY)-Math.round(r.y+scrollY)}};return c.length?c.map(x=>f(x,e.dataset.part+'-'+x.dataset.cut)):[f(e,e.dataset.part)]}));
 const H=Math.max(...R.map(r=>r.y+r.h));const text=/title|jobs|skills|edu|stack|arch|career/;const strips={};
 for(const r of R){// The page's outer corners are see-through, so they also look right in GitHub's dark mode.
  const edge=/^(hero-brand|hero-nav-3|contact)$/.test(r.n);await p.evaluate(e=>{document.body.style.background=document.documentElement.style.background=e?'transparent':''},edge);
  let png=await p.screenshot({clip:{x:r.x,y:r.y,width:r.w,height:r.h},fullPage:true,animations:'disabled',omitBackground:edge});
  if(r.n==='contact')png=await sharp(png).composite([{input:{create:{width:r.w*dpr,height:Math.round(r.h*dpr/2),channels:4,background:'#fff'}},gravity:'north',blend:'dest-over'}]).png().toBuffer();
  const s=sharp(png);const lossy=await s.clone().webp({quality:90,effort:5,smartSubsample:true}).toBuffer();let buf=lossy;if(text.test(r.n)){const l=await s.clone().webp({lossless:true,effort:5}).toBuffer();if(l.length<lossy.length*1.6)buf=l}
  const f=`${out}/${r.n}${ph?'-phone':''}.webp`;fs.mkdirSync(path.dirname(f),{recursive:true});fs.writeFileSync(f,buf);bytes+=buf.length;(rows[r.n]??={})[ph?'phone':'desk']=[r.w,r.h]}}));
fs.writeFileSync(here+'/sizes.json',JSON.stringify(rows));console.log(Object.keys(rows).length,'pieces,',Math.round(bytes/1024),'KB');await b.close();srv.close();
