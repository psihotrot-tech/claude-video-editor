import React from 'react';
import {AbsoluteFill, Sequence, spring, useCurrentFrame, useVideoConfig, interpolate} from 'remotion';
import {Pozadina, useJedinica} from './zajednicko';

type Slajd = {naslov: string; tekst?: string};
type Props = {slajdovi: Slajd[]; poSlajdu?: number; boja?: string; pozadina?: string; tekstBoja?: string};

const Jedan: React.FC<{s: Slajd; i: number; n: number; boja: string; tekstBoja: string; trajanje: number}> = ({s, i, n, boja, tekstBoja, trajanje}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const u = useJedinica();
	const ul = spring({frame: f, fps, config: {damping: 200}});
	const iz = i < n - 1 ? interpolate(f, [trajanje - 10, trajanje], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 0;
	const t2 = spring({frame: f - 8, fps, config: {damping: 200}});
	return (
		<AbsoluteFill style={{justifyContent: 'center', padding: `0 ${u * 9}px`, opacity: 1 - iz,
			transform: `translateX(${(1 - ul) * u * 12 - iz * u * 12}px)`}}>
			<div style={{color: boja, fontWeight: 700, fontSize: u * 4, marginBottom: u * 1.5}}>{i + 1} / {n}</div>
			<div style={{color: tekstBoja, fontWeight: 800, fontSize: u * 12, lineHeight: 1.05}}>{s.naslov}</div>
			{s.tekst ? (
				<div style={{color: tekstBoja, opacity: 0.85 * t2, fontWeight: 500, fontSize: u * 5.6, marginTop: u * 2.5, lineHeight: 1.3,
					transform: `translateY(${(1 - t2) * u * 2}px)`, maxWidth: '85%'}}>{s.tekst}</div>
			) : null}
			<div style={{position: 'absolute', left: 0, bottom: 0, height: u * 0.8, background: boja,
				width: `${((i + Math.min(1, f / trajanje)) / n) * 100}%`}} />
		</AbsoluteFill>
	);
};

export const Slajdovi: React.FC<Props> = ({slajdovi, poSlajdu = 3, boja = '#ff6a3d', pozadina, tekstBoja = '#fff'}) => {
	const {fps, durationInFrames} = useVideoConfig();
	const n = slajdovi.length || 1;
	const d = Math.floor(durationInFrames / n) || Math.round(poSlajdu * fps);
	return (
		<Pozadina pozadina={pozadina}>
			{slajdovi.map((s, i) => (
				<Sequence key={i} from={i * d} durationInFrames={i === n - 1 ? durationInFrames - i * d : d}>
					<Jedan s={s} i={i} n={n} boja={boja} tekstBoja={tekstBoja} trajanje={d} />
				</Sequence>
			))}
		</Pozadina>
	);
};
