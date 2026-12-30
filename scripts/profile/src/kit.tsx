import * as React from 'react';import * as si from 'simple-icons';import * as s11 from 'si11';import {cn} from '@/lib/utils';
export const INK='#0a0b0f',TEXT='#40444f',MUTE='#5c616d',HAIR='#e4e6eb';
export const Ph=React.createContext(false);export const usePh=()=>React.useContext(Ph);export const useW=()=>usePh()?340:846;export const usePad=()=>usePh()?16:28;
const slug=(n:string)=>'si'+n[0].toUpperCase()+n.slice(1);
const FIX:Record<string,string>={nodedotjs:'#5FA04E',javascript:'#E8B500',linux:'#E3A600',amazonwebservices:'#FF9900',microsoftazure:'#0078D4',microsoft:'#5E5E5E',openai:'#0a0b0f',deepgram:'#0a0b0f'};
/** Colours too dark to read on a dark card turn white there; mid tones are lifted. */
const lift=(h:string)=>{const v=[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));const l=(.2126*v[0]+.7152*v[1]+.0722*v[2])/255;return l<.16?'#fff':l<.42?'#'+v.map(x=>Math.round(x+(255-x)*.42).toString(16).padStart(2,'0')).join(''):h};
/** A tool's logo, in its own colour unless c is given. */
export function Logo({n,s=18,c,dark}:{n:string;s?:number;c?:string;dark?:boolean}){const i=(si as any)[slug(n)]||(s11 as any)[slug(n)];if(!i){(window as any).MISSING=[...((window as any).MISSING||[]),n];return null}return <svg width={s} height={s} viewBox="0 0 24 24" className="shrink-0" fill={c||(dark?lift(FIX[n]||'#'+i.hex):FIX[n]||'#'+i.hex)}><path d={i.path}/></svg>}
export const Cut=({n,x,y,w,h,className,children}:any)=><div data-cut={n} className={cn('absolute',className)} style={{left:x,top:y,width:w,height:h}}>{children}</div>;
export const P=({children,s=16,className,c=TEXT}:any)=><p className={className} style={{fontSize:s,lineHeight:1.5,color:c}}>{children}</p>;
