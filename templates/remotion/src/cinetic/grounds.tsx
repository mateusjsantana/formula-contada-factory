// Cinetic-VOX living grounds (adapted from Leonxlnx/cinetic, MIT).
// Fast CPU-renderable SVG + CSS gradients (zero feGaussianBlur, zero canvas loops).
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { ease, at } from './motion';

/** Subtle drifting oversized background watermark word bleeding off edges. */
export const GhostWord: React.FC<{
  text: string;
  color?: string;
  opacity?: number;
  fontSize?: number;
  fontFamily?: string;
  driftPxPerFrame?: number;
  yPct?: number;
}> = ({
  text,
  color = '#FFFFFF',
  opacity = 0.045,
  fontSize = 360,
  fontFamily,
  driftPxPerFrame = 0.45,
  yPct = 52,
}) => {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        position: 'absolute',
        left: '50%',
        top: `${yPct}%`,
        transform: `translate(calc(-50% + ${(-frame * driftPxPerFrame).toFixed(2)}px), -50%)`,
        fontFamily,
        fontSize,
        fontWeight: 900,
        letterSpacing: -8,
        whiteSpace: 'nowrap',
        color,
        opacity,
        textTransform: 'uppercase',
        pointerEvents: 'none',
        userSelect: 'none',
      }}
    >
      {text}
    </div>
  );
};

/** Subtle top chapter progress rail showing exact scene progression. */
export const ProgressRail: React.FC<{ accentColor?: string; dark?: boolean }> = ({
  accentColor = '#E10600',
  dark = true,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = Math.min(1, frame / Math.max(1, durationInFrames));
  return (
    <div
      style={{
        position: 'absolute',
        top: 0,
        left: 0,
        right: 0,
        height: 4,
        backgroundColor: dark ? 'rgba(255,255,255,0.08)' : 'rgba(20,20,19,0.08)',
        zIndex: 50,
      }}
    >
      <div
        style={{
          height: '100%',
          width: `${(p * 100).toFixed(2)}%`,
          backgroundColor: accentColor,
        }}
      />
    </div>
  );
};

/** Dark F1 carbon telemetry stage with scrolling 3D perspective floor grid & spotlight. */
export const TelemetryGrid: React.FC<{
  accentColor?: string;
  ghostWord?: string;
  fontFamily?: string;
  children?: React.ReactNode;
}> = ({ accentColor = '#E10600', ghostWord, fontFamily, children }) => {
  const frame = useCurrentFrame();
  const scroll = (frame * 1.6) % 72;
  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#0C0D10',
        backgroundImage: `radial-gradient(ellipse 68% 58% at 50% 44%, rgba(255,255,255,0.055) 0%, rgba(12,13,16,0) 72%)`,
        color: '#F7F5F0',
        overflow: 'hidden',
      }}
    >
      {/* Subtle 3D perspective telemetry floor grid */}
      <div
        style={{
          position: 'absolute',
          left: '-30%',
          right: '-30%',
          bottom: '-22%',
          height: '62%',
          perspective: 680,
          overflow: 'hidden',
          pointerEvents: 'none',
          opacity: 0.42,
        }}
      >
        <div
          style={{
            width: '100%',
            height: '200%',
            transformOrigin: '50% 0%',
            transform: `rotateX(66deg) translateY(${scroll.toFixed(2)}px)`,
            backgroundImage:
              'linear-gradient(rgba(255,255,255,0.085) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.085) 1px, transparent 1px)',
            backgroundSize: '72px 72px',
          }}
        />
      </div>
      {/* Fade horizon mask for floor grid */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'linear-gradient(180deg, rgba(12,13,16,0.92) 0%, rgba(12,13,16,0.18) 54%, rgba(12,13,16,0.72) 100%)',
          pointerEvents: 'none',
        }}
      />
      {ghostWord ? <GhostWord text={ghostWord} fontFamily={fontFamily} opacity={0.04} /> : null}
      {/* Corner registration ticks */}
      {[
        { top: 28, left: 32 },
        { top: 28, right: 32 },
        { bottom: 28, left: 32 },
        { bottom: 28, right: 32 },
      ].map((pos, i) => (
        <div
          key={i}
          style={{
            position: 'absolute',
            ...pos,
            color: 'rgba(255,255,255,0.22)',
            fontFamily: 'monospace',
            fontSize: 22,
            lineHeight: 1,
            pointerEvents: 'none',
          }}
        >
          +
        </div>
      ))}
      <ProgressRail accentColor={accentColor} dark />
      {children}
    </AbsoluteFill>
  );
};

/** Tactile drafting cutting mat slowly tracking under tabletop compositions (no feGaussianBlur). */
export const CuttingMat: React.FC<{
  mode?: 'paper' | 'slate';
  accentColor?: string;
  children?: React.ReactNode;
}> = ({ mode = 'paper', accentColor = '#1E40AF', children }) => {
  const frame = useCurrentFrame();
  const tx = -(frame * 0.35) % 96;
  const ty = -(frame * 0.18) % 96;
  const blindShift = (frame * 0.42) % 240;

  const isSlate = mode === 'slate';
  const desk = isSlate ? '#EAE3D6' : '#E7E0D3';
  const matBg = isSlate ? '#2D3E4C' : '#F4F0E7';
  const majorLine = isSlate ? 'rgba(255,255,255,0.16)' : 'rgba(20,20,19,0.10)';
  const minorLine = isSlate ? 'rgba(255,255,255,0.07)' : 'rgba(20,20,19,0.045)';

  return (
    <AbsoluteFill
      style={{
        backgroundColor: desk,
        color: isSlate ? '#F7F5F0' : '#141413',
        overflow: 'hidden',
      }}
    >
      {/* Slowly drifting tilted cutting mat */}
      <div
        style={{
          position: 'absolute',
          inset: '-8%',
          backgroundColor: matBg,
          transform: `rotate(-1.6deg) translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0)`,
          backgroundImage: `
            linear-gradient(${majorLine} 1.5px, transparent 1.5px),
            linear-gradient(90deg, ${majorLine} 1.5px, transparent 1.5px),
            linear-gradient(${minorLine} 1px, transparent 1px),
            linear-gradient(90deg, ${minorLine} 1px, transparent 1px)
          `,
          backgroundSize: '96px 96px, 96px 96px, 24px 24px, 24px 24px',
        }}
      />
      {/* Fast diagonal window-blind shadow bands */}
      <div
        style={{
          position: 'absolute',
          inset: '-30%',
          transform: `rotate(24deg) translateY(${blindShift.toFixed(2)}px)`,
          backgroundImage: isSlate
            ? 'repeating-linear-gradient(180deg, rgba(0,0,0,0) 0px, rgba(0,0,0,0) 140px, rgba(0,0,0,0.09) 170px, rgba(0,0,0,0.09) 210px, rgba(0,0,0,0) 240px)'
            : 'repeating-linear-gradient(180deg, rgba(20,18,14,0) 0px, rgba(20,18,14,0) 140px, rgba(20,18,14,0.04) 170px, rgba(20,18,14,0.04) 210px, rgba(20,18,14,0) 240px)',
          pointerEvents: 'none',
        }}
      />
      <ProgressRail accentColor={accentColor} dark={isSlate} />
      {children}
    </AbsoluteFill>
  );
};

/** Archival cream paper sheet with drifting grid + subtle diagonal highlight sweep. */
export const PaperGrid: React.FC<{
  accentColor?: string;
  ghostWord?: string;
  fontFamily?: string;
  children?: React.ReactNode;
}> = ({ accentColor = '#E10600', ghostWord, fontFamily, children }) => {
  const frame = useCurrentFrame();
  const enter = at(frame, 0, 20, ease.out);
  const shift = (frame * 0.28) % 64;
  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#F3EFE6',
        color: '#141413',
        overflow: 'hidden',
      }}
    >
      <div
        style={{
          position: 'absolute',
          inset: '-6%',
          transform: `translate3d(${shift.toFixed(2)}px, ${(shift * 0.5).toFixed(2)}px, 0)`,
          backgroundImage:
            'linear-gradient(rgba(20,20,19,0.065) 1px, transparent 1px), linear-gradient(90deg, rgba(20,20,19,0.065) 1px, transparent 1px)',
          backgroundSize: '64px 64px',
          opacity: 0.85,
        }}
      />
      {ghostWord ? (
        <GhostWord text={ghostWord} color="#141413" opacity={0.04 * enter} fontFamily={fontFamily} />
      ) : null}
      <ProgressRail accentColor={accentColor} dark={false} />
      {children}
    </AbsoluteFill>
  );
};
