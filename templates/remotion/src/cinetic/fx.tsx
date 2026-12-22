// Cinetic-VOX compositing FX, hand-drawn PenMarks & matched-velocity transitions (MIT, Leonxlnx/cinetic).
import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { at, clamp, ease, logScale, mix, onTwos, rand } from './motion';

export type PenMarkKind = 'loop' | 'ring' | 'arrow' | 'underline' | 'zigzag';

export interface PenMarkSpec {
  kind: PenMarkKind;
  x: number;
  y: number;
  r?: number;
  tx?: number;
  ty?: number;
  bend?: number;
  at_sec?: number;
  dur_sec?: number;
  color?: string;
  width?: number;
}

type Pt = [number, number];

const buildPoints = (m: PenMarkSpec, seed: number): Pt[] => {
  const r = m.r ?? 88;
  if (m.kind === 'loop' || m.kind === 'ring') {
    const turns = m.kind === 'loop' ? 1.14 : 1.0;
    const n = 56;
    return Array.from({ length: n + 1 }, (_, i) => {
      const ang = -Math.PI * 0.62 + (i / n) * turns * Math.PI * 2;
      const wob = m.kind === 'loop' ? 1 + 0.07 * Math.sin(i * 0.24 + rand(seed) * 6) : 1;
      return [m.x + Math.cos(ang) * r * wob * 1.18, m.y + Math.sin(ang) * r * wob * 0.78] as Pt;
    });
  }
  const tx = m.tx ?? m.x + 280;
  const ty = m.ty ?? m.y;
  if (m.kind === 'underline') {
    return Array.from({ length: 24 }, (_, i) => {
      const t = i / 23;
      const wave = Math.sin(t * Math.PI * 2 + seed) * 3.5;
      return [mix(t, m.x, tx), mix(t, m.y, ty) + wave] as Pt;
    });
  }
  if (m.kind === 'zigzag') {
    const steps = Math.max(3, Math.round(m.bend ?? 5));
    return Array.from({ length: steps + 1 }, (_, i) => {
      const t = i / steps;
      const kick = i > 0 && i < steps ? (i % 2 ? -1 : 0.7) * 20 : 0;
      return [mix(t, m.x, tx), mix(t, m.y, ty) + kick] as Pt;
    });
  }
  // Curved arrow
  const bend = m.bend ?? 0.26;
  const mx = (m.x + tx) / 2 - (ty - m.y) * bend;
  const my = (m.y + ty) / 2 + (tx - m.x) * bend;
  return Array.from({ length: 32 }, (_, i) => {
    const t = i / 31;
    return [
      (1 - t) * (1 - t) * m.x + 2 * (1 - t) * t * mx + t * t * tx,
      (1 - t) * (1 - t) * m.y + 2 * (1 - t) * t * my + t * t * ty,
    ] as Pt;
  });
};

const pathLength = (pts: Pt[]): number =>
  pts.slice(1).reduce((s, p, i) => s + Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]), 0);

const toSvgD = (pts: Pt[]): string =>
  pts.map((p, i) => `${i === 0 ? 'M' : 'L'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ');

/** Hand-drawn SVG ink annotations stepped on twos (15fps tactile editorial feel). */
export const PenMarks: React.FC<{
  marks: PenMarkSpec[];
  defaultColor?: string;
  defaultWidth?: number;
  seed?: number;
}> = ({ marks, defaultColor = '#1E40AF', defaultWidth = 6, seed = 7 }) => {
  const frame0 = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const frame = onTwos(frame0, 2);

  if (!marks.length) return null;
  return (
    <AbsoluteFill style={{ pointerEvents: 'none', zIndex: 30 }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ overflow: 'visible' }}>
        {marks.map((m, i) => {
          const pts = buildPoints(m, seed + i * 11);
          const L = pathLength(pts);
          const startF = Math.round((m.at_sec ?? 0.6) * fps);
          const durF = Math.max(4, Math.round((m.dur_sec ?? 0.48) * fps));
          const p = ease.out(clamp((frame - startF + 1) / durF));
          if (p <= 0) return null;
          const shown = p * L;
          const stroke = m.color ?? defaultColor;
          const sw = m.width ?? defaultWidth;
          const end = pts[pts.length - 1];
          const prev = pts[Math.max(0, pts.length - 4)];
          const ang = Math.atan2(end[1] - prev[1], end[0] - prev[0]);
          const hl = Math.max(18, Math.min(34, L * 0.14));
          const head = m.kind === 'arrow' ? clamp((p - 0.78) / 0.22) : 0;

          return (
            <g key={i} fill="none" stroke={stroke} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round">
              <path d={toSvgD(pts)} strokeDasharray={`${shown.toFixed(1)} ${(L * 2).toFixed(1)}`} />
              {head > 0 ? (
                <path
                  d={`M${(end[0] + Math.cos(ang + Math.PI * 0.8) * hl * head).toFixed(1)} ${(end[1] + Math.sin(ang + Math.PI * 0.8) * hl * head).toFixed(1)} L${end[0].toFixed(1)} ${end[1].toFixed(1)} L${(end[0] + Math.cos(ang - Math.PI * 0.8) * hl * head).toFixed(1)} ${(end[1] + Math.sin(ang - Math.PI * 0.8) * hl * head).toFixed(1)}`}
                />
              ) : null}
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

/** Single diagonal specular highlight sheen across a card or badge. */
export const LightSweep: React.FC<{ start?: number; dur?: number; opacity?: number }> = ({
  start = 10,
  dur = 22,
  opacity = 0.24,
}) => {
  const frame = useCurrentFrame();
  const p = at(frame, start, dur, ease.inOut);
  if (p <= 0 || p >= 1) return null;
  const x = mix(p, -120, 140);
  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        pointerEvents: 'none',
        overflow: 'hidden',
        zIndex: 8,
      }}
    >
      <div
        style={{
          position: 'absolute',
          top: '-20%',
          bottom: '-20%',
          width: '45%',
          left: `${x.toFixed(1)}%`,
          transform: 'skewX(-22deg)',
          background: `linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,${opacity}) 50%, rgba(255,255,255,0) 100%)`,
        }}
      />
    </div>
  );
};

/** Editorial photo container with continuous float64 Ken Burns & monochrome-to-color develop. */
export const PhotoDevelop: React.FC<{
  src: string;
  focusY?: number;
  zoomFrom?: number;
  zoomTo?: number;
  panX?: [number, number];
  developFrames?: number;
  monochrome?: boolean;
  style?: React.CSSProperties;
}> = ({
  src,
  focusY = 0.25,
  zoomFrom = 1.0,
  zoomTo = 1.06,
  panX = [0, -14],
  developFrames = 26,
  monochrome = false,
  style,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = clamp(frame / Math.max(1, durationInFrames));
  const scale = logScale(zoomFrom, zoomTo, ease.glide(p));
  const tx = mix(ease.glide(p), panX[0], panX[1]);
  const dev = at(frame, 0, developFrames, ease.out);
  const resolved = /^(https?:|data:|file:)/i.test(src) ? src : staticFile(src.replace(/^\/+/, ''));
  const grayPct = monochrome ? 100 : mix(dev, 90, 0);
  const contrast = monochrome ? 1.16 : mix(dev, 1.14, 1.04);

  return (
    <Img
      src={resolved}
      style={{
        width: '100%',
        height: '100%',
        objectFit: 'cover',
        objectPosition: `50% ${(focusY * 100).toFixed(1)}%`,
        transform: `translate3d(${tx.toFixed(2)}px, 0, 0) scale(${scale.toFixed(4)})`,
        filter: `grayscale(${grayPct.toFixed(1)}%) contrast(${contrast.toFixed(2)})`,
        ...style,
      }}
    />
  );
};

export type TransitionKind = 'none' | 'whip_left' | 'whip_right' | 'whip_up' | 'iris_circle' | 'shutter_wipe' | 'zoom_punch';

/** Matched-velocity Cinetic scene entrance & exit wrapper (zero black frames). */
export const SceneTransitionWrapper: React.FC<{
  transitionIn?: TransitionKind;
  transitionOut?: TransitionKind;
  accentColor?: string;
  children: React.ReactNode;
}> = ({ transitionIn = 'none', transitionOut = 'none', accentColor = '#E10600', children }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const inDur = 12;
  const outDur = 7;
  const outStart = Math.max(inDur + 4, durationInFrames - outDur);

  const pIn = transitionIn === 'none' ? 1 : at(frame, 0, inDur, ease.expoOut);
  const pOut = transitionOut === 'none' || frame < outStart ? 0 : at(frame, outStart, outDur, ease.expoIn);

  let transform = '';
  let clipPath: string | undefined;
  let ringOverlay: React.ReactNode = null;
  let barOverlay: React.ReactNode = null;

  if (pIn < 1) {
    if (transitionIn === 'whip_left') {
      const tx = (1 - pIn) * 180;
      const sx = 1 + (1 - pIn) * 0.08;
      transform += ` translateX(${tx.toFixed(1)}px) scaleX(${sx.toFixed(4)})`;
    } else if (transitionIn === 'whip_right') {
      const tx = -(1 - pIn) * 180;
      const sx = 1 + (1 - pIn) * 0.08;
      transform += ` translateX(${tx.toFixed(1)}px) scaleX(${sx.toFixed(4)})`;
    } else if (transitionIn === 'whip_up') {
      const ty = (1 - pIn) * 130;
      transform += ` translateY(${ty.toFixed(1)}px) scaleY(${(1 + (1 - pIn) * 0.05).toFixed(4)})`;
    } else if (transitionIn === 'zoom_punch') {
      transform += ` scale(${logScale(1.18, 1.0, pIn).toFixed(4)})`;
    } else if (transitionIn === 'iris_circle') {
      const r = logScale(40, 1280, pIn);
      clipPath = `circle(${r.toFixed(1)}px at 50% 50%)`;
      ringOverlay = (
        <div
          style={{
            position: 'absolute',
            left: '50%',
            top: '50%',
            width: r * 2,
            height: r * 2,
            transform: 'translate(-50%, -50%)',
            borderRadius: '50%',
            border: `${mix(pIn, 12, 2).toFixed(1)}px solid ${accentColor}`,
            opacity: 1 - pIn,
            pointerEvents: 'none',
            zIndex: 60,
          }}
        />
      );
    } else if (transitionIn === 'shutter_wipe') {
      const rightPct = (1 - pIn) * 100;
      clipPath = `inset(0 ${rightPct.toFixed(2)}% 0 0)`;
      barOverlay = (
        <div
          style={{
            position: 'absolute',
            top: 0,
            bottom: 0,
            left: `${(pIn * 100).toFixed(2)}%`,
            width: 10,
            backgroundColor: accentColor,
            opacity: 1 - pIn * 0.85,
            pointerEvents: 'none',
            zIndex: 60,
          }}
        />
      );
    }
  }

  if (pOut > 0) {
    if (transitionOut === 'whip_left') {
      transform += ` translateX(${(-pOut * 160).toFixed(1)}px) scaleX(${(1 + pOut * 0.05).toFixed(4)})`;
    } else if (transitionOut === 'whip_right') {
      transform += ` translateX(${(pOut * 160).toFixed(1)}px) scaleX(${(1 + pOut * 0.05).toFixed(4)})`;
    } else if (transitionOut === 'whip_up') {
      transform += ` translateY(${(-pOut * 120).toFixed(1)}px)`;
    } else if (transitionOut === 'zoom_punch') {
      transform += ` scale(${logScale(1.0, 1.12, pOut).toFixed(4)})`;
    } else if (transitionOut === 'shutter_wipe') {
      const leftPct = pOut * 100;
      clipPath = `inset(0 0 0 ${leftPct.toFixed(2)}%)`;
    }
  }

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <AbsoluteFill
        style={{
          transform: transform.trim() || undefined,
          clipPath,
        }}
      >
        {children}
      </AbsoluteFill>
      {ringOverlay}
      {barOverlay}
    </AbsoluteFill>
  );
};
