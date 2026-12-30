import * as React from 'react';import * as si from 'simple-icons';import * as s11 from 'si11';import {ArrowUpRight} from 'lucide-react';import {cn} from '@/lib/utils';
export const INK='#0c1222',BLUE='#1d3fd1',TEXT='#3d465a',MUTE='#535c70',PANEL='#f3f4f6';
export const Ph=React.createContext(false);export const usePh=()=>React.useContext(Ph);export const useW=()=>usePh()?340:846;export const usePad=()=>usePh()?16:28;
const slug=(n:string)=>'si'+n[0].toUpperCase()+n.slice(1);
export function Logo({n,s=18,c=INK}:{n:string;s?:number;c?:string}){const i=(si as any)[slug(n)]||(s11 as any)[slug(n)];if(!i){(window as any).MISSING=[...((window as any).MISSING||[]),n];return null}return <svg width={s} height={s} viewBox="0 0 24 24" className="shrink-0" fill={c}><path d={i.path}/></svg>}
/** A product screen: the real interface, with a thin edge and one soft shadow. */
export const Screen=({src,style}:{src:string;style:React.CSSProperties})=><img src={`./shot/${src}.webp`} className="absolute block max-w-none rounded-[9px]" style={{boxShadow:'0 0 0 1px rgba(12,18,34,.12),0 20px 44px -12px rgba(12,18,34,.30)',...style}}/>;
export const Go=({t,className}:{t:string;className?:string})=><span className={cn('inline-flex items-center gap-[5px] font-semibold text-[#1d3fd1]',className)} style={{fontSize:16}}>{t}<ArrowUpRight size={17} strokeWidth={2.2}/></span>;
export const P=({children,s=16,className}:any)=><p className={className} style={{fontSize:s,lineHeight:1.5,color:TEXT}}>{children}</p>;
