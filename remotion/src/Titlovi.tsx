import React from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {Pozadina, useJedinica} from './zajednicko';

type Rec = {w: string; s: number; e: number};
type Props = {reci: Rec[]; boja?: string; tekstBoja?: string; pozadina?: string; recPoRedu?: number; pozicija?: number; velikaSlova?: boolean};

// Grupisanje reči u kratke redove (prekid i na pauzi ili kraju rečenice)
const grupe = (reci: Rec[], n: number) => {
	const out: Rec[][] = [];
	let cur: Rec[] = [];
	for (const r of reci) {
		const prev = cur[cur.length - 1];
		if (cur.length && (cur.length >= n || r.s - prev.e > 0.45 || /[.!?]$/.test(prev.w))) {
			out.push(cur);
			cur = [];
		}
		cur.push(r);
	}
	if (cur.length) out.push(cur);
	return out;
};

export const Titlovi: React.FC<Props> = ({reci, boja = '#ffe14d', tekstBoja = '#fff', pozadina, recPoRedu = 3, pozicija = 0.72, velikaSlova = true}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const u = useJedinica();
	const t = f / fps;
	const gr = grupe(reci, recPoRedu);
	const gi = gr.findIndex((g, i) => t >= g[0].s && t < (gr[i + 1]?.[0].s ?? g[g.length - 1].e + 0.5) && t < g[g.length - 1].e + 0.5);
	if (gi < 0) return <Pozadina pozadina={pozadina}><span /></Pozadina>;
	const g = gr[gi];
	const ulaz = spring({frame: f - Math.round(g[0].s * fps), fps, config: {damping: 12, mass: 0.5}});
	return (
		<Pozadina pozadina={pozadina}>
			<AbsoluteFill style={{alignItems: 'center'}}>
				<div style={{position: 'absolute', top: `${pozicija * 100}%`, transform: `translateY(-50%) scale(${0.8 + 0.2 * ulaz})`,
					display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: `0 ${u * 2}px`, padding: `0 ${u * 6}px`}}>
					{g.map((r, i) => {
						const aktivna = t >= r.s && t < (g[i + 1]?.s ?? r.e + 0.5);
						const sk = aktivna ? 1 + 0.1 * spring({frame: f - Math.round(r.s * fps), fps, config: {damping: 10}}) : 1;
						return (
							<span key={i} style={{
								color: aktivna ? boja : tekstBoja, fontWeight: 800, fontSize: u * 8.5, lineHeight: 1.15,
								display: 'inline-block', transform: `scale(${sk})`,
								WebkitTextStroke: `${u * 0.5}px #000`, paintOrder: 'stroke fill',
								textShadow: `0 ${u * 0.5}px ${u * 1.2}px rgba(0,0,0,.6)`,
							}}>{velikaSlova ? r.w.toUpperCase() : r.w}</span>
						);
					})}
				</div>
			</AbsoluteFill>
		</Pozadina>
	);
};
