import React from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig, interpolate} from 'remotion';
import {Pozadina, useIzlaz, useJedinica} from './zajednicko';

type Props = {tekst: string; podnaslov?: string; boja?: string; pozadina?: string; tekstBoja?: string};

export const Naslov: React.FC<Props> = ({tekst, podnaslov, boja = '#ff6a3d', pozadina, tekstBoja = '#fff'}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const u = useJedinica();
	const izlaz = useIzlaz(15);
	const reci = tekst.split(' ');
	const crta = spring({frame: f - 4, fps, config: {damping: 200}});
	const pod = spring({frame: f - 10 - reci.length * 3, fps, config: {damping: 200}});
	return (
		<Pozadina pozadina={pozadina}>
			<AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', opacity: izlaz, padding: u * 6}}>
				<div style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: `0 ${u * 2.2}px`}}>
					{reci.map((r, i) => {
						const s = spring({frame: f - i * 3, fps, config: {damping: 14, mass: 0.6}});
						return (
							<span key={i} style={{
								display: 'inline-block', color: tekstBoja, fontWeight: 800, fontSize: u * 13, lineHeight: 1.05,
								transform: `translateY(${(1 - s) * u * 6}px) scale(${0.85 + 0.15 * s})`, opacity: s,
								textShadow: pozadina === 'providno' || !pozadina ? `0 ${u * 0.4}px ${u * 1.5}px rgba(0,0,0,.55)` : 'none',
							}}>{r}</span>
						);
					})}
				</div>
				<div style={{width: u * 18 * crta, height: u * 0.9, background: boja, borderRadius: u, margin: `${u * 3}px 0`}} />
				{podnaslov ? (
					<div style={{color: tekstBoja, fontWeight: 500, fontSize: u * 5, opacity: pod,
						transform: `translateY(${interpolate(pod, [0, 1], [u * 2, 0])}px)`, textAlign: 'center'}}>{podnaslov}</div>
				) : null}
			</AbsoluteFill>
		</Pozadina>
	);
};
