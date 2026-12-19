import React from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {Pozadina, useJedinica} from './zajednicko';

type Props = {ime: string; uloga?: string; boja?: string; pozadina?: string; strana?: 'levo' | 'desno'; tekstBoja?: string};

export const DonjaTraka: React.FC<Props> = ({ime, uloga, boja = '#ff6a3d', pozadina, strana = 'levo', tekstBoja = '#fff'}) => {
	const f = useCurrentFrame();
	const {fps, durationInFrames, width, height} = useVideoConfig();
	const u = useJedinica();
	const ulaz = spring({frame: f, fps, config: {damping: 18}});
	const izlaz = spring({frame: f - (durationInFrames - 18), fps, config: {damping: 200}});
	const k = ulaz - izlaz;
	const ulaz2 = spring({frame: f - 6, fps, config: {damping: 18}}) - izlaz;
	const smer = strana === 'levo' ? -1 : 1;
	const vert = height > width;
	return (
		<Pozadina pozadina={pozadina}>
			<AbsoluteFill style={{justifyContent: 'flex-end', alignItems: strana === 'levo' ? 'flex-start' : 'flex-end',
				padding: `0 ${u * 6}px ${vert ? height * 0.28 : u * 9}px`}}>
				<div style={{transform: `translateX(${smer * (1 - k) * u * 60}px)`, opacity: Math.min(1, k * 1.5)}}>
					<div style={{background: boja, color: '#140a05', fontWeight: 800, fontSize: u * 5.6, padding: `${u * 1.2}px ${u * 2.6}px`,
						borderRadius: u * 0.8, display: 'inline-block', boxShadow: `0 ${u * 0.6}px ${u * 2}px rgba(0,0,0,.35)`}}>{ime}</div>
				</div>
				{uloga ? (
					<div style={{transform: `translateX(${smer * (1 - ulaz2) * u * 60}px)`, opacity: Math.min(1, ulaz2 * 1.5), marginTop: u * 0.8}}>
						<div style={{background: 'rgba(16,20,24,.88)', color: tekstBoja, fontWeight: 500, fontSize: u * 3.6,
							padding: `${u * 0.8}px ${u * 2.6}px`, borderRadius: u * 0.8, display: 'inline-block'}}>{uloga}</div>
					</div>
				) : null}
			</AbsoluteFill>
		</Pozadina>
	);
};
