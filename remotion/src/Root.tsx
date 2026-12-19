import React from 'react';
import {Composition, CalculateMetadataFunction} from 'remotion';
import {Naslov} from './Naslov';
import {DonjaTraka} from './DonjaTraka';
import {Slajdovi} from './Slajdovi';
import {Titlovi} from './Titlovi';
import {Brojka} from './Brojka';

// Zajednička podešavanja koja svaka animacija prima kroz --props:
// sirina, visina (px), fps, trajanje (sekunde), pozadina ("providno" ili boja), boja (akcenat)
type Osnova = {sirina?: number; visina?: number; fps?: number; trajanje?: number};

const meta = (podrazumevano: number): CalculateMetadataFunction<any> => ({props}) => {
	const p = props as Osnova & {slajdovi?: unknown[]; poSlajdu?: number; reci?: {e: number}[]};
	const fps = p.fps ?? 30;
	let trajanje = p.trajanje ?? podrazumevano;
	if (!p.trajanje && Array.isArray(p.slajdovi)) trajanje = p.slajdovi.length * (p.poSlajdu ?? 3);
	if (!p.trajanje && Array.isArray(p.reci) && p.reci.length) trajanje = p.reci[p.reci.length - 1].e + 0.5;
	return {
		durationInFrames: Math.max(1, Math.round(trajanje * fps)),
		fps,
		width: p.sirina ?? 1920,
		height: p.visina ?? 1080,
	};
};

export const Root: React.FC = () => (
	<>
		<Composition id="Naslov" component={Naslov} durationInFrames={120} fps={30} width={1920} height={1080}
			defaultProps={{tekst: 'Naslov filma', podnaslov: 'podnaslov', boja: '#ff6a3d', pozadina: '#101418', tekstBoja: '#ffffff'}}
			calculateMetadata={meta(4)} />
		<Composition id="DonjaTraka" component={DonjaTraka} durationInFrames={150} fps={30} width={1920} height={1080}
			defaultProps={{ime: 'Ana Petrović', uloga: 'reditelj', boja: '#ff6a3d', pozadina: 'providno', strana: 'levo'}}
			calculateMetadata={meta(5)} />
		<Composition id="Slajdovi" component={Slajdovi} durationInFrames={270} fps={30} width={1920} height={1080}
			defaultProps={{
				slajdovi: [
					{naslov: 'Korak 1', tekst: 'Snimi video'},
					{naslov: 'Korak 2', tekst: 'Claude ga montira'},
					{naslov: 'Korak 3', tekst: 'Objavi'},
				],
				poSlajdu: 3, boja: '#ff6a3d', pozadina: '#101418', tekstBoja: '#ffffff',
			}}
			calculateMetadata={meta(9)} />
		<Composition id="Titlovi" component={Titlovi} durationInFrames={90} fps={30} width={1080} height={1920}
			defaultProps={{
				reci: [{w: 'Ovo', s: 0, e: 0.4}, {w: 'su', s: 0.4, e: 0.7}, {w: 'animirani', s: 0.7, e: 1.3}, {w: 'titlovi', s: 1.3, e: 2}],
				boja: '#ffe14d', tekstBoja: '#ffffff', pozadina: 'providno', recPoRedu: 3, pozicija: 0.72,
			}}
			calculateMetadata={meta(3)} />
		<Composition id="Brojka" component={Brojka} durationInFrames={120} fps={30} width={1920} height={1080}
			defaultProps={{od: 0, do: 10000, prefiks: '', sufiks: '+', opis: 'zadovoljnih korisnika', boja: '#ff6a3d', pozadina: '#101418', tekstBoja: '#ffffff'}}
			calculateMetadata={meta(4)} />
	</>
);
