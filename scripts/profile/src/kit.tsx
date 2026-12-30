import * as React from 'react';import * as si from 'simple-icons';import * as s11 from 'si11';import {ArrowUpRight} from 'lucide-react';import {cn} from '@/lib/utils';
export const INK='#0c1222',BLUE='#1d3fd1',TEXT='#3d465a',MUTE='#535c70',PANEL='#eaf0fd';
export const Ph=React.createContext(false);export const usePh=()=>React.useContext(Ph);export const useW=()=>usePh()?340:846;export const usePad=()=>usePh()?16:28;
const slug=(n:string)=>'si'+n[0].toUpperCase()+n.slice(1);
const FIX:Record<string,string>={nodedotjs:'#5FA04E',javascript:'#E8B500',linux:'#E3A600',amazonwebservices:'#FF9900',microsoftazure:'#0078D4',microsoft:'#5E5E5E',openai:'#0c1222',deepgram:'#0c1222'};
/** A tool's logo, in its own colour unless c is given. */
export function Logo({n,s=18,c}:{n:string;s?:number;c?:string}){const i=(si as any)[slug(n)]||(s11 as any)[slug(n)];if(!i){(window as any).MISSING=[...((window as any).MISSING||[]),n];return null}return <svg width={s} height={s} viewBox="0 0 24 24" className="shrink-0" fill={c||FIX[n]||'#'+i.hex}><path d={i.path}/></svg>}
export const Cut=({n,x,y,w,h,className,children}:any)=><div data-cut={n} className={cn('absolute',className)} style={{left:x,top:y,width:w,height:h}}>{children}</div>;
/** Soft light behind product screens and diagrams. */
export const SKY='radial-gradient(70% 90% at 88% 0%,#c9dcff 0%,rgba(201,220,255,0) 70%),radial-gradient(60% 80% at 0% 100%,#d3e4ff 0%,rgba(211,228,255,0) 72%),radial-gradient(50% 60% at 45% 40%,#f7faff 0%,rgba(247,250,255,0) 80%),#eaf0fd';
export const NIGHT='radial-gradient(62% 86% at 24% 36%,#1f46e6 0%,rgba(24,58,205,.72) 26%,rgba(12,28,120,.45) 55%,rgba(6,12,44,0) 84%),radial-gradient(70% 70% at 100% 100%,#132a8c 0%,rgba(8,18,66,0) 70%),#060b26';
/** A product screen: the real interface, with a thin edge and one soft shadow. */
export const Screen=({src,style}:{src:string;style:React.CSSProperties})=><img src={`./shot/${src}.webp`} className="absolute block max-w-none rounded-[9px]" style={{boxShadow:'0 0 0 1px rgba(12,18,34,.12),0 20px 44px -12px rgba(12,18,34,.30)',...style}}/>;
export const Go=({t,className}:{t:string;className?:string})=><span className={cn('inline-flex items-center gap-[5px] font-semibold text-[#1d3fd1]',className)} style={{fontSize:16}}>{t}<ArrowUpRight size={17} strokeWidth={2.2}/></span>;
export const P=({children,s=16,className}:any)=><p className={className} style={{fontSize:s,lineHeight:1.5,color:TEXT}}>{children}</p>;
