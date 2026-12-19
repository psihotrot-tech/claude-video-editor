import React from 'react';
import {AbsoluteFill, interpolate, Easing, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {Pozadina, useIzlaz, useJedinica} from './zajednicko';

type Props = {od?: number; do?: number; prefiks?: string; sufiks?: string; opis?: string; boja?: string; pozadina?: string; tekstBoja?: string; decimala?: number};

export const Brojka: React.FC<Props> = (p) => {
	const {od = 0, prefiks = '', sufiks = '', opis, boja = '#ff6a3d', pozadina, tekstBoja = '#fff', decimala = 0} = p;
	const doBr = p.do ?? 100;
	const f = useCurrentFrame();
	const {fps, durationInFrames} = useVideoConfig();
	const u = useJedinica();
	const izlaz = useIzlaz(12);
	const v = interpolate(f, [0, Math.min(durationInFrames - 20, fps * 1.8)], [od, doBr], {
		extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic),
	});
	const txt = v.toLocaleString('sr-RS', {minimumFractionDigits: decimala, maximumFractionDigits: decimala});
	const op = spring({frame: f - fps * 0.6, fps, config: {damping: 200}});
	return (
		<Pozadina pozadina={pozadina}>
			<AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', opacity: izlaz}}>
				<div style={{color: boja, fontWeight: 800, fontSize: u * 22, lineHeight: 1, fontVariantNumeric: 'tabular-nums'}}>
					{prefiks}{txt}{sufiks}
				</div>
				{opis ? <div style={{color: tekstBoja, fontWeight: 500, fontSize: u * 5, marginTop: u * 2, opacity: op}}>{opis}</div> : null}
			</AbsoluteFill>
		</Pozadina>
	);
};
