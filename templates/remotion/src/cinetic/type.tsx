// Cinetic-VOX kinetic typography primitives (adapted from Leonxlnx/cinetic, MIT).
import React from 'react';
import { staticFile, useCurrentFrame } from 'remotion';
import { at, clamp, ease, fmtPtBr, mix, rand } from './motion';

/** Masked baseline-rise words: zero lazy opacity fades — each word rises from inside an overflow clip. */
export const RiseWords: React.FC<{
  text: string;
  start?: number;
  gap?: number;
  dur?: number;
  leaveAt?: number;
  color?: string;
  accentWords?: string[];
  accentColor?: string;
  style?: React.CSSProperties;
  align?: 'left' | 'center' | 'right';
}> = ({
  text,
  start = 0,
  gap = 2.5,
  dur = 13,
  leaveAt,
  color,
  accentWords = [],
  accentColor = '#E10600',
  style,
  align = 'left',
}) => {
  const frame = useCurrentFrame();
  const words = text.split(/\s+/).filter(Boolean);
  const accentSet = new Set(accentWords.map((w) => w.toLowerCase().replace(/[^a-z0-9à-ÿ]/gi, '')));
  const justify = align === 'center' ? 'center' : align === 'right' ? 'flex-end' : 'flex-start';

  return (
    <div
      style={{
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: justify,
        columnGap: '0.26em',
        rowGap: '0.06em',
        lineHeight: 1.06,
        ...style,
      }}
    >
      {words.map((w, i) => {
        const rise = at(frame, start + i * gap, dur, ease.expoOut);
        const exit = leaveAt === undefined ? 0 : at(frame, leaveAt + (words.length - 1 - i), 8, ease.expoIn);
        const clean = w.toLowerCase().replace(/[^a-z0-9à-ÿ]/gi, '');
        const isAccent = accentSet.has(clean);
        const ty = (1 - rise) * 112 + exit * 115;
        return (
          <span
            key={`${w}-${i}`}
            style={{
              display: 'inline-block',
              overflow: 'hidden',
              paddingBottom: '0.08em',
              marginBottom: '-0.08em',
              verticalAlign: 'top',
            }}
          >
            <span
              style={{
                display: 'inline-block',
                color: isAccent ? accentColor : color,
                transform: `translateY(${ty.toFixed(2)}%)`,
                opacity: frame >= start + i * gap - 1 ? 1 : 0,
              }}
            >
              {w}
            </span>
          </span>
        );
      })}
    </div>
  );
};

/** Full-width solid bar wipe headline (Cinetic BarStack style) with opposing horizontal slide + drift. */
export const BarReveal: React.FC<{
  lines: string[];
  barIdx?: number;
  start?: number;
  beatStarts?: number[];
  fontSize?: number;
  fontFamily?: string;
  color?: string;
  barColor?: string;
  barInk?: string;
  align?: 'left' | 'center';
  style?: React.CSSProperties;
}> = ({
  lines,
  barIdx = 0,
  start = 0,
  beatStarts,
  fontSize = 112,
  fontFamily,
  color = '#F7F5F0',
  barColor = '#E10600',
  barInk = '#FFFFFF',
  align = 'center',
  style,
}) => {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: align === 'center' ? 'center' : 'flex-start',
        gap: 14,
        width: '100%',
        ...style,
      }}
    >
      {lines.map((line, i) => {
        const s = beatStarts && beatStarts[i] !== undefined ? beatStarts[i] : start + i * 9;
        const p = at(frame, s, 12, ease.expoOut);
        const barP = at(frame, s, 16, ease.expoOut);
        const fromDir = i % 2 === 0 ? -1 : 1;
        const age = Math.max(0, frame - s - 12);
        const driftPx = (i % 2 === 0 ? 1 : -1) * 18 * (1 - Math.exp(-age / 55));
        const tx = mix(p, fromDir * 140, 0) + driftPx;
        const isBar = i === barIdx;

        return (
          <div
            key={`${line}-${i}`}
            style={{
              position: 'relative',
              display: 'inline-block',
              opacity: frame >= s ? 1 : 0,
              transform: `translateX(${tx.toFixed(2)}px)`,
              maxWidth: '100%',
            }}
          >
            {isBar ? (
              <div
                style={{
                  position: 'absolute',
                  inset: '-8px -32px -6px -32px',
                  backgroundColor: barColor,
                  transformOrigin: 'left center',
                  transform: `scaleX(${barP.toFixed(4)})`,
                  borderRadius: 4,
                  zIndex: 0,
                }}
              />
            ) : null}
            <div
              style={{
                position: 'relative',
                zIndex: 1,
                fontFamily,
                fontSize,
                fontWeight: 900,
                lineHeight: 0.98,
                letterSpacing: -2,
                textTransform: 'uppercase',
                color: isBar ? barInk : color,
                whiteSpace: 'nowrap',
                clipPath: `inset(0 ${((1 - p) * 100).toFixed(2)}% 0 0)`,
              }}
            >
              {line}
            </div>
          </div>
        );
      })}
    </div>
  );
};

/** Mechanical stepped odometer counter (roll="step" keeps digits razor-sharp on every frame). */
export const Odometer: React.FC<{
  value: number;
  from?: number;
  start?: number;
  dur?: number;
  prefix?: string;
  suffix?: string;
  decimals?: number;
  sep?: string;
  style?: React.CSSProperties;
}> = ({
  value,
  from = 0,
  start = 0,
  dur = 32,
  prefix = '',
  suffix = '',
  decimals = 0,
  sep = '.',
  style,
}) => {
  const frame = useCurrentFrame();
  const p = at(frame, start, dur, ease.expoOut);
  const raw = mix(p, from, value);
  const scale = Math.pow(10, decimals);
  const stepped = Math.round(raw * scale) / scale;
  const formatted = fmtPtBr(Object.is(stepped, -0) ? 0 : stepped, decimals, sep);

  return (
    <span style={{ fontVariantNumeric: 'tabular-nums', ...style }}>
      {prefix}
      {formatted}
      {suffix}
    </span>
  );
};

/** Editorial highlighter sweep behind an inline phrase. */
export const Marker: React.FC<{
  start?: number;
  dur?: number;
  color?: string;
  textColor?: string;
  padding?: string;
  children: React.ReactNode;
}> = ({ start = 0, dur = 16, color = '#E5B84B', textColor = '#101216', padding = '2px 10px', children }) => {
  const frame = useCurrentFrame();
  const p = at(frame, start, dur, ease.expoOut);
  return (
    <span style={{ position: 'relative', display: 'inline-block', padding, zIndex: 1 }}>
      <span
        style={{
          position: 'absolute',
          inset: 0,
          backgroundColor: color,
          transformOrigin: 'left center',
          transform: `scaleX(${p.toFixed(4)})`,
          borderRadius: 4,
          zIndex: -1,
        }}
      />
      <span style={{ color: p > 0.35 ? textColor : undefined }}>{children}</span>
    </span>
  );
};

const GLYPHS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#%*+/<>';

/** Fast telemetry glyph decode for short eyebrows/dates (<= 28 chars). */
export const Scramble: React.FC<{
  text: string;
  start?: number;
  per?: number;
  flicker?: number;
  style?: React.CSSProperties;
}> = ({ text, start = 0, per = 0.8, flicker = 6, style }) => {
  const frame = useCurrentFrame();
  const chars = [...text];
  return (
    <span style={{ fontVariantNumeric: 'tabular-nums', ...style }}>
      {chars.map((c, i) => {
        if (c === ' ' || c === '•' || c === '—' || c === ':' || c === '.') return <span key={i}>{c}</span>;
        const vis = frame >= start + i * per;
        const lock = frame >= start + i * per + flicker;
        if (!vis) return <span key={i} style={{ opacity: 0 }}>{c}</span>;
        if (lock) return <span key={i}>{c}</span>;
        const g0 = GLYPHS[Math.floor(rand(i * 31 + Math.floor(frame / 2) * 7) * GLYPHS.length)];
        const g = c !== c.toUpperCase() ? g0.toLowerCase() : g0;
        return (
          <span key={i} style={{ opacity: 0.65 }}>
            {g}
          </span>
        );
      })}
    </span>
  );
};

/** Giant letters acting as a moving window onto a real photograph. */
export const TextWindow: React.FC<{
  text: string;
  src: string;
  reveal?: number;
  zoom?: number;
  panX?: number;
  panY?: number;
  position?: string;
  style?: React.CSSProperties;
}> = ({ text, src, reveal = 1, zoom = 1.15, panX = 0, panY = 0, position = '50% 35%', style }) => {
  const resolved = /^(https?:|data:|file:)/i.test(src) ? src : staticFile(src.replace(/^\/+/, ''));
  return (
    <div
      style={{
        backgroundImage: `url(${resolved})`,
        backgroundSize: `${(zoom * 100).toFixed(1)}% auto`,
        backgroundPosition: `calc(${position.split(' ')[0]} + ${panX.toFixed(1)}px) calc(${position.split(' ')[1] ?? '50%'} + ${panY.toFixed(1)}px)`,
        WebkitBackgroundClip: 'text',
        backgroundClip: 'text',
        color: 'transparent',
        WebkitTextFillColor: 'transparent',
        clipPath: `inset(${mix(clamp(reveal), 100, 0).toFixed(2)}% 0 0 0)`,
        lineHeight: 0.94,
        ...style,
      }}
    >
      {text}
    </div>
  );
};
