// Motion for a page that can only show images. Moving pieces are normal React elements, marked as layers:
//   <L c="name">   a piece of the page, exported as its own picture
//   <Raw src="">   a product screen, embedded as it is
//   <V w h>        drawn shapes, exported as vectors
// build.mjs puts the still page and its layers into one animated SVG. The keyframes below are shared by both.
import * as React from 'react';import {cn} from '@/lib/utils';
export const KF:Record<string,string>={};(window as any).KF=KF;
const OUT='cubic-bezier(.22,.8,.24,1)',IO='cubic-bezier(.6,0,.25,1)';
export type Pt=[number,string];
export const tl=(n:string,T:number,pts:Pt[],ease=OUT,x='')=>{KF[n]=`@keyframes ${n}{${pts.map(([t,s])=>`${+(Math.max(0,Math.min(1,t/T))*100).toFixed(3)}%{${s}}`).join('')}}.${n}{animation:${n} ${T}s ${ease} infinite both;${x}}`;return n};
const o=(v:number,tr='none')=>`opacity:${v};transform:${tr}`;
/** Appears at a, leaves at b. */
export const show=(n:string,T:number,a:number,b:number,from='translateY(10px)',x='')=>tl(n,T,[[0,o(0,from)],[a,o(0,from)],[a+.5,o(1)],[b,o(1)],[b+.35,o(0)],[T,o(0)]],OUT,x);
/** The placeholder that show() replaces. */
export const hide=(n:string,T:number,a:number,b:number,x='')=>tl(n,T,[[0,o(1)],[a,o(1)],[a+.25,o(0)],[b,o(0)],[b+.4,o(1)],[T,o(1)]],OUT,x);
/** Word i of n rolls up through a window h pixels high. */
export const roll=(p:string,i:number,n:number,h:number,d=2.3)=>{const T=n*d,y=(v:number,a:number)=>`opacity:${a};transform:translateY(${v}px)`;return tl(p+i,T,i?[[0,y(h,0)],[i*d-.55,y(h,0)],[i*d,y(0,1)],[(i+1)*d-.55,y(0,1)],[(i+1)*d,y(-h,0)],[T,y(-h,0)]]:[[0,y(0,1)],[d-.55,y(0,1)],[d,y(-h,0)],[d+.02,y(h,0)],[T-.55,y(h,0)],[T,y(0,1)]],IO)};
/** Slide i of n, each d seconds, panning down by pan pixels while it is on screen. */
export const slide=(p:string,i:number,n:number,d:number,pan=0)=>{const T=n*d,s=(a:number,y:number)=>`opacity:${a};transform:translateY(${-y}px)`;if(!i)return tl(p+0,T,[[0,s(1,0)],[1,s(1,0)],[d-.2,s(1,pan)],[d+.6,s(1,pan)],[d+.62,s(1,0)],[T,s(1,0)]],IO);const a=i*d,b=a+d,L=i===n-1;return tl(p+i,T,[[0,s(0,0)],[a,s(0,0)],[a+.45,s(1,0)],[a+1,s(1,0)],[b-.2,s(1,pan)],...(L?[[T,s(0,pan)]]:[[b+.5,s(1,pan)],[b+.52,s(0,pan)],[T,s(0,0)]]) as Pt[]],IO)};
export const tab=(p:string,i:number,n:number,d:number)=>{const T=n*d;return tl(p+i,T,i?[[0,o(0)],[i*d-.12,o(0)],[i*d+.12,o(1)],[(i+1)*d-.12,o(1)],[Math.min(T,(i+1)*d+.12),o(0)],[T,o(0)]]:[[0,o(1)],[d-.12,o(1)],[d+.12,o(0)],[T-.12,o(0)],[T,o(1)]],'linear')};
/** Scrolls through stops (in page pixels), holding at each. */
export const scroll=(n:string,k:number,stops:number[],hold=2.6,move=1.25)=>{const P:Pt[]=[];let t=0;stops.forEach(y=>{const v=`transform:translateY(${(-y*k).toFixed(1)}px)`;P.push([t,v],[t+hold,v]);t+=hold+move});P.push([t,`transform:translateY(${(-stops[0]*k).toFixed(1)}px)`]);return tl(n,t,P,IO)};
type LP={c?:string;pad?:number;hid?:any;rep?:boolean;photo?:boolean;className?:string;style?:React.CSSProperties;children?:any};
export const L=({c='',pad=0,hid,rep,photo,className,style,children}:LP)=><div data-l={c} data-pad={pad} data-hid={hid?1:undefined} data-rep={rep?1:undefined} data-photo={photo?1:undefined} className={cn(c,className)} style={style}>{children}</div>;
export const Raw=({c='',src,hid,style}:{c?:string;src:string;hid?:any;style:React.CSSProperties})=><img data-l={c} data-raw={src} data-hid={hid?1:undefined} src={`./shot/${src}.webp`} className={cn('absolute block max-w-none',c)} style={style}/>;
export const V=({w,h,x=0,y=0,children}:{w:number;h:number;x?:number;y?:number;children?:any})=><svg data-vec="1" width={w} height={h} viewBox={`0 0 ${w} ${h}`} className="pointer-events-none absolute" style={{left:x,top:y,overflow:'visible'}}>{children}</svg>;
/** Size of an element after layout. */
export function useSize(){const r=React.useRef<any>(null);const [s,S]=React.useState<[number,number]|null>(null);React.useEffect(()=>{const id=setTimeout(()=>{if(r.current)S([r.current.offsetWidth,r.current.offsetHeight])},500);return()=>clearTimeout(id)},[]);return [r,s] as const}
