// Ray-marched dunes. usage: node dune.cjs name:palette:w:h:camY:pitch:seed[:sunAz] ...
const {chromium}=require('playwright'),fs=require('fs');
const P={ // skyTop, skyLow, sunGlow, sandLit, sandShade, haze
 dawn:['#8fc3ea','#fde6d2','#fff3dc','#f3c79c','#b98a86','#f6dcc9'],
 noon:['#5fb0ee','#dff1fb','#ffffff','#f7dcb4','#c9a48a','#e6eff2'],
 sea:['#2f7fae','#cfeaf0','#f3fbf8','#dfe9e2','#6d9fb0','#cde5ea'],
 gold:['#e9b872','#fbe8c4','#fff4d6','#eebb6a','#a8703a','#f7dfb2'],
 plum:['#5b1550','#f0a48f','#ffd9ae','#c9677a','#5a1c4e','#c97a86'],
 indigo:['#1b1f5e','#8f9be8','#dfe3ff','#8088d6','#2a2c70','#8a92de'],
 ivory:['#dfe3df','#fbf6ea','#ffffff','#f3e7cf','#cbb89c','#f5eddd'],
 dusk2:['#1b3a78','#ee9872','#ffcf95','#e58f6e','#5d4072','#ee9e80'],
 dusk:['#234a8f','#ffb38a','#ffe0a8','#e58f6e','#6a4a78','#f0a88f']};
const hex=h=>[1,3,5].map(i=>Math.pow(parseInt(h.slice(i,i+2),16)/255,2.2));
const FS=`precision highp float;uniform vec2 R,O;uniform float H,PT,S,AZ,MK;uniform vec3 C[6];
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float ridge(float x){x=fract(x);float a=.68;float t=x<a?x/a:(1.-x)/(1.-a);return mix(t*t*(3.-2.*t),t,.55);}
float D(vec2 p){vec2 q=p+vec2(n(p*.11+S)*7.,n(p*.09+S+9.)*6.);float m=.35+.9*n(p*.06+S*1.7);
 float v=ridge(q.x*.085+q.y*.052+S)*2.5*m;v+=ridge(q.x*.19-q.y*.11+S*2.3)*.62*m;v+=n(p*.05+S)*1.7;return v;}
float ND(vec2 p,float d){float r=smoothstep(26.,4.,d);vec2 q=p+n(p*.35)*.7+n(p*.12)*1.6;return D(p)+r*.0085*sin(q.x*13.+q.y*21.+n(p*.9)*1.6);}
vec3 sky(vec3 r,vec3 s){float y=clamp(r.y*2.1,0.,1.);vec3 c=mix(C[1],C[0],pow(y,.62));float g=max(dot(r,s),0.);c+=C[2]*(pow(g,6.)*.22+pow(g,60.)*.25);
 float cl=n(vec2(r.x*2.4+S,r.y*17.))*.6+n(vec2(r.x*6.+S,r.y*42.))*.4;c=mix(c,C[2],smoothstep(.52,.9,cl)*.38*smoothstep(.0,.14,r.y)*smoothstep(.75,.2,r.y));return c;}
void main(){vec2 u=(gl_FragCoord.xy+O-.5*R)/R.y;vec3 ro=vec3(S*3.,0.,S*5.);float mx=D(ro.xz);for(int i=1;i<9;i++){float k=float(i)*1.4;mx=max(mx,max(D(ro.xz+vec2(-k*.35,k)),D(ro.xz+vec2(k*.35,k)))-k*.10);}ro.y=mx+H;vec3 r=normalize(vec3(u.x,u.y+PT,1.25));vec3 s=normalize(vec3(sin(AZ),.30,cos(AZ)));
 float t=.6,lt=t;bool hit=false;for(int i=0;i<230;i++){vec3 p=ro+r*t;float d=p.y-D(p.xz);if(d<.0015*t){hit=true;break;}lt=t;t+=max(d*.36,.006*t);if(t>120.)break;}
 vec3 bg=sky(r,s),c=bg;if(hit){float a=lt,b=t;for(int i=0;i<6;i++){float m=.5*(a+b);vec3 p=ro+r*m;if(p.y<D(p.xz))b=m;else a=m;}t=b;vec3 p=ro+r*t;float e=.0022*t+.006;
 float h=ND(p.xz,t);vec3 N=normalize(vec3(h-ND(p.xz+vec2(e,0),t),e,h-ND(p.xz+vec2(0,e),t)));
 float sh=1.,q=.12;for(int i=0;i<220;i++){vec3 z=p+s*q;float d=z.y-D(z.xz);sh=min(sh,9.*d/q+.05);if(sh<.0)break;q+=max(d*.16,.014+.006*q);if(q>22.)break;}sh=smoothstep(0.,1.,clamp(sh,0.,1.));
 float df=clamp(dot(N,s)*1.7,0.,1.);float am=.5+.5*N.y;c=mix(C[4]*(.55+.6*am),C[3]*1.12,df*sh);c+=C[2]*pow(max(dot(reflect(r,N),s),0.),14.)*.10*sh;c*=.985+.03*h1(p.xz*90.);
 c=mix(c,mix(C[5],bg,.45),1.-exp(-pow(t*.021,1.35)));}
 c=pow(c,vec3(1./2.2));c+=(fract(sin(dot(gl_FragCoord.xy+O*1.37,vec2(12.9898,78.233)))*43758.5453)-.5)*.016;if(MK>0.){float m=(hit&&t<MK)?1.:0.;gl_FragColor=vec4(c*m,m);return;}gl_FragColor=vec4(c,1);}`;
(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
await Promise.all(process.argv.slice(2).map(async a=>{const [name,pal,w,h,H,PT,S,AZ='-.95',MK='0']=a.split(':');const p=await b.newPage();const t0=Date.now();
const url=await p.evaluate(async({FS,w,h,H,PT,S,AZ,MK,C})=>{const out=document.createElement('canvas');out.width=w;out.height=h;const x=out.getContext('2d');const T=256;const g=document.createElement('canvas');g.width=T;g.height=T;const gl=g.getContext('webgl',{preserveDrawingBuffer:true});
const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw gl.getShaderInfoLog(o);return o};const pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0,1);}'));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(pr);gl.useProgram(pr);
gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);const U=n=>gl.getUniformLocation(pr,n);
gl.uniform2f(U('R'),w,h);gl.uniform1f(U('H'),H);gl.uniform1f(U('PT'),PT);gl.uniform1f(U('S'),S);gl.uniform1f(U('AZ'),AZ);gl.uniform1f(U('MK'),MK);gl.uniform3fv(U('C'),new Float32Array(C.flat()));
for(let y=0;y<h;y+=T)for(let X=0;X<w;X+=T){gl.uniform2f(U('O'),X,y);gl.drawArrays(gl.TRIANGLES,0,3);gl.finish();x.clearRect(X,h-y-T,T,T);x.drawImage(g,X,h-y-T);await new Promise(r=>setTimeout(r))}return out.toDataURL('image/png')},{FS,w:+w,h:+h,H:+H,PT:+PT,S:+S,AZ:+AZ,MK:+MK,C:P[pal].map(hex)});
fs.writeFileSync(`${__dirname}/public/bg/${name}.png`,Buffer.from(url.split(',')[1],'base64'));console.log(name,Date.now()-t0,'ms');await p.close()}));await b.close()})().catch(e=>{console.error(String(e).slice(0,600));process.exit(1)})
