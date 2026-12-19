import React from 'react';
import {AbsoluteFill, staticFile, useCurrentFrame, useVideoConfig, interpolate} from 'remotion';
import {loadFont} from '@remotion/fonts';

export const FONT = 'Montserrat';
loadFont({family: FONT, url: staticFile('fonts/Montserrat-ExtraBold.ttf'), weight: '800'});
loadFont({family: FONT, url: staticFile('fonts/Montserrat-Bold.ttf'), weight: '700'});
loadFont({family: FONT, url: staticFile('fonts/Montserrat-Medium.ttf'), weight: '500'});

export const Pozadina: React.FC<{pozadina?: string; children: React.ReactNode}> = ({pozadina, children}) => (
	<AbsoluteFill style={{backgroundColor: !pozadina || pozadina === 'providno' ? 'transparent' : pozadina, fontFamily: FONT}}>
		{children}
	</AbsoluteFill>
);

// Glatko nestajanje u poslednjih N kadrova
export const useIzlaz = (kadrova = 12) => {
	const f = useCurrentFrame();
	const {durationInFrames} = useVideoConfig();
	return interpolate(f, [durationInFrames - kadrova, durationInFrames], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
};

// Veličina slova srazmerna kraćoj strani kadra
export const useJedinica = () => {
	const {width, height} = useVideoConfig();
	return Math.min(width, height) / 100;
};
