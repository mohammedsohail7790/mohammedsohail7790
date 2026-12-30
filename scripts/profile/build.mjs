// Renders the profile page and cuts it into the images README.md uses.
//   npm install && node build.mjs [output folder] [only these pieces, as a pattern]
// Still pieces become WebP. Pieces with moving layers (src/motion.tsx) become animated SVG with everything embedded.
import {chromium} from 'playwright';import sharp from 'sharp';import http from 'http';import fs from 'fs';import path from 'path';
const here=import.meta.dirname,dist=here+'/dist',out=path.resolve(process.argv[2]||here+'/../../assets'),only=process.argv[3]&&new RegExp(process.argv[3]);const M={'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png','.webp':'image/webp','.woff2':'font/woff2'};
const srv=http.createServer((q,r)=>fs.readFile(path.join(dist,decodeURIComponent(q.url.split('?')[0]).replace(/\/$/,'/index.html')),(e,d)=>{r.writeHead(e?404:200,{'content-type':M[path.extname(q.url.split('?')[0])]||'text/html'});r.end(d)})).listen(0);
const b=await chromium.launch();const rows={},kinds={};let bytes=0;fs.mkdirSync(out,{recursive:true});
const b64=(buf,t='webp')=>`data:image/${t};base64,${buf.toString('base64')}`;const n2=v=>+v.toFixed(2);
// Sharp text wants near-lossless; photos do not. Keep near-lossless unless it costs much more.
const enc=async(png,max=1.3,q=88)=>{const [a,l]=await Promise.all([sharp(png).webp({quality:q,effort:4,smartSubsample:true,alphaQuality:95}).toBuffer(),sharp(png).webp({nearLossless:true,quality:50,effort:4}).toBuffer()]);return l.length<a.length*max?l:a};
const CSS=`*{animation:none!important;transition:none!important;caret-color:transparent!important}body.iso *{visibility:hidden!important}body.iso .on,body.iso .on *{visibility:visible!important}body.iso,body.iso .part,body.iso [data-clip],body.iso [data-part]{overflow:visible!important}body.base [data-l],body.base [data-l] *,body.base [data-vec],body.base [data-vec] *{visibility:hidden!important}`;
const job=async([ph,w,dpr,share,of])=>{const p=await b.newPage({viewport:{width:w,height:1000},deviceScaleFactor:dpr});const bad=[];p.on('response',r=>r.status()>399&&!/favicon/.test(r.url())&&bad.push(r.url()));p.on('pageerror',e=>bad.push(e.message));
 await p.goto(`http://localhost:${srv.address().port}/?ph=${ph}`,{waitUntil:'networkidle'});await p.waitForSelector('[data-part=contact]');await p.waitForTimeout(1600);if(bad.length)throw Error(bad.join('\n'));await p.addStyleTag({content:CSS});await p.evaluate(()=>document.body.classList.add('base'));
 const R=await p.evaluate(()=>[...document.querySelectorAll('[data-part]')].flatMap(e=>{const c=[...e.querySelectorAll('[data-cut]')];const f=(x,n)=>{const r=x.getBoundingClientRect(),X=Math.round(r.x),Y=Math.round(r.y+scrollY);x.dataset.piece=n;
   const items=[...x.querySelectorAll('[data-l],[data-vec]')].map((l,i)=>{l.dataset.id=n+'~'+i;const q=l.getBoundingClientRect(),c=l.closest('[data-clip]'),cr=c&&c.getBoundingClientRect(),cs=c&&getComputedStyle(c);return{id:l.dataset.id,c:l.dataset.l||'',raw:l.dataset.raw,pad:+l.dataset.pad||0,hid:!!l.dataset.hid,rep:!!l.dataset.rep,photo:!!l.dataset.photo,x:q.x-X,y:q.y+scrollY-Y,w:q.width,h:q.height,vec:l.dataset.vec?new XMLSerializer().serializeToString(l).replace(/^<svg[^>]*>|<\/svg>$/g,''):null,clip:c&&{x:cr.x-X,y:cr.y+scrollY-Y,w:cr.width,h:cr.height,r:parseFloat(cs.borderTopLeftRadius)||0,b:parseFloat(cs.borderBottomLeftRadius)||0}}});
   return{n,x:X,y:Y,w:Math.round(r.width),h:Math.round(r.bottom+scrollY)-Y,items}};return c.length?c.map(x=>f(x,e.dataset.part+'-'+x.dataset.cut)):[f(e,e.dataset.part)]}));
 const KF=await p.evaluate(()=>window.KF||{});
 const snap=(x,y,w,h,clear)=>p.screenshot({clip:{x,y,width:w,height:h},fullPage:true,animations:'disabled',omitBackground:clear});
 for(const [k,r] of R.entries()){(rows[r.n]??={})[ph?'phone':'desk']=[r.w,r.h];if(k%of!==share||only&&!only.test(r.n))continue;
  // The page's outer corners are see-through, so they also look right in GitHub's dark mode.
  const edge=/^(hero-brand|hero-nav-3|contact-art)$/.test(r.n);await p.evaluate(e=>{document.body.style.background=document.documentElement.style.background=e?'transparent':''},edge);
  const base=await enc(await snap(r.x,r.y,r.w,r.h,edge));const f=`${out}/${r.n}${ph?'-phone':''}`;
  if(!r.items.length){fs.writeFileSync(f+'.webp',base);bytes+=base.length;(kinds[r.n]??={})[ph?'phone':'desk']='webp';continue}
  await p.evaluate(()=>{document.body.style.background=document.documentElement.style.background='transparent';document.body.classList.replace('base','iso')});
  let defs='',body=`<image width="${r.w}" height="${r.h}" href="${b64(base)}"/>`,used=new Set();const clips={};
  for(const i of r.items){let g;for(const c of [i.c,...[...(i.vec||'').matchAll(/class="([^"]+)"/g)].map(m=>m[1])].join(' ').split(/\s+/))if(KF[c])used.add(c);
   if(i.vec)g=`<g transform="translate(${n2(i.x)} ${n2(i.y)})">${i.vec}</g>`;
   else if(i.raw){const W=Math.round(i.w*(ph?2.5:1.9));const im=await sharp(`${here}/public/shot/${i.raw}.webp`).resize({width:W,withoutEnlargement:true}).webp({quality:76,effort:5,smartSubsample:true}).toBuffer();g=`<image x="${n2(i.x)}" y="${n2(i.y)}" width="${n2(i.w)}" height="${n2(i.h)}" preserveAspectRatio="none" href="${b64(im)}"/>`}
   else{await p.evaluate(id=>{document.querySelectorAll('.on').forEach(e=>e.classList.remove('on'));document.querySelector(`[data-id="${id}"]`).classList.add('on')},i.id);const x=Math.max(i.pad?0:-1e9,Math.floor(r.x+i.x-i.pad)),y=Math.floor(r.y+i.y-i.pad),W=Math.min(i.pad?w:1e9,Math.ceil(r.x+i.x+i.w+i.pad))-x,H=Math.ceil(r.y+i.y+i.h+i.pad)-y;const im=await enc(await snap(x,y,W,H,true),i.photo?0:1.3,i.photo?80:88);const id='r'+used.size+'_'+i.id.split('~')[1];g=`<image${i.rep?` id="${id}"`:''} x="${x-r.x}" y="${y-r.y}" width="${W}" height="${H}" href="${b64(im)}"/>`+(i.rep?`<use href="#${id}" x="${n2(i.w)}"/>`:'')}
   if(i.c||i.hid)g=`<g class="${i.c}${i.hid?' hid':''}">${g}</g>`;
   if(i.clip){const c=i.clip,key=[c.x,c.y,c.w,c.h].map(n2).join();if(!clips[key]){clips[key]='c'+Object.keys(clips).length;const {r:a,b:z}=c;defs+=`<clipPath id="${clips[key]}"><path d="M${n2(c.x+a)} ${n2(c.y)}h${n2(c.w-2*a)}a${a} ${a} 0 0 1 ${a} ${a}v${n2(c.h-a-z)}a${z} ${z} 0 0 1 ${-z} ${z}h${n2(-(c.w-2*z))}a${z} ${z} 0 0 1 ${-z} ${-z}v${n2(-(c.h-a-z))}a${a} ${a} 0 0 1 ${a} ${-a}z"/></clipPath>`}g=`<g clip-path="url(#${clips[key]})">${g}</g>`}
   body+=g}
  await p.evaluate(()=>{document.body.style.background=document.documentElement.style.background='';document.body.classList.replace('iso','base')});
  const css=[...used].map(c=>KF[c]).join('')+'.hid{opacity:0}.still{display:none}@media (prefers-reduced-motion:reduce){*{animation:none!important}.smil{display:none}.still{display:inline}}';
  const svg=`<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${r.w}" height="${r.h}" viewBox="0 0 ${r.w} ${r.h}"><style>${css}</style><defs>${defs}</defs>${body}</svg>`;fs.writeFileSync(f+'.svg',svg);bytes+=svg.length;(kinds[r.n]??={})[ph?'phone':'desk']='svg'}
 await p.close()};
await Promise.all([0,1,2].flatMap(k=>[[0,846,2,k,3],[1,340,3,k,3]]).map(job));
if(only)for(const [k,v] of Object.entries(JSON.parse(fs.readFileSync(here+'/sizes.json')).kinds))kinds[k]={...v,...kinds[k]};fs.writeFileSync(here+'/sizes.json',JSON.stringify({rows,kinds}));console.log(Object.keys(kinds).length,'pieces,',Object.values(kinds).filter(x=>x.desk=='svg').length,'animated,',Math.round(bytes/1024),'KB');await b.close();srv.close();
