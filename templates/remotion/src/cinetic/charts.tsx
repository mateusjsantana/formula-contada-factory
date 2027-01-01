// Cinetic-VOX data visualization motion components (bars, donut splits, valuation curves, telemetry HUD).
import React from 'react';
import { Img, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { at, clamp, ease, fmtPtBr, mix, settle } from './motion';
import { Odometer } from './type';
import { LightSweep } from './fx';

const resolveSrc = (src: string): string =>
  /^(https?:|data:|file:)/i.test(src) ? src : staticFile(src.replace(/^\/+/, ''));

export interface BarItem {
  label: string;
  sublabel?: string;
  value: number;
  display_prefix?: string;
  display_suffix?: string;
  decimals?: number;
  color?: string;
  highlight?: boolean;
  avatar_src?: string;
  at_sec?: number;
  badge?: string;
}

/** Animated horizontal or diverging (+/-) bar comparison with circular avatars & live odometer values. */
export const AnimatedBarRace: React.FC<{
  items: BarItem[];
  maxValue?: number;
  diverging?: boolean;
  accentColor?: string;
  displayFont?: string;
  monoFont?: string;
  dark?: boolean;
}> = ({
  items,
  maxValue,
  diverging = false,
  accentColor = '#E10600',
  displayFont,
  monoFont,
  dark = true,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const absMax = maxValue ?? Math.max(1, ...items.map((x) => Math.abs(x.value)));
  const ink = dark ? '#F7F5F0' : '#141413';
  const muted = dark ? '#B8B4AC' : '#55524B';
  const trackBg = dark ? 'rgba(255,255,255,0.08)' : 'rgba(20,20,19,0.08)';
  const rowH = items.length <= 2 ? 124 : items.length === 3 ? 104 : 88;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: items.length <= 2 ? 34 : 24, width: '100%' }}>
      {items.map((item, idx) => {
        const startF = Math.round((item.at_sec ?? idx * 1.1) * fps);
        const enter = settle(frame, startF, 7);
        const grow = settle(frame, startF + 3, 11);
        const pct = Math.min(100, (Math.abs(item.value) / absMax) * 100) * grow;
        const barColor = item.color ?? (item.highlight ? accentColor : dark ? '#64748B' : '#475569');
        const isNeg = item.value < 0;

        return (
          <div
            key={`${item.label}-${idx}`}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 24,
              opacity: frame >= startF - 1 ? enter : 0,
              transform: `translateY(${((1 - enter) * 26).toFixed(2)}px)`,
            }}
          >
            {/* Left identity + optional circular photo avatar */}
            <div style={{ width: 340, display: 'flex', alignItems: 'center', gap: 18, flexShrink: 0 }}>
              {item.avatar_src ? (
                <div
                  style={{
                    width: rowH - 12,
                    height: rowH - 12,
                    borderRadius: '50%',
                    overflow: 'hidden',
                    border: `3px solid ${item.highlight ? barColor : 'rgba(255,255,255,0.22)'}`,
                    flexShrink: 0,
                    backgroundColor: '#1E1E22',
                  }}
                >
                  <Img
                    src={resolveSrc(item.avatar_src)}
                    style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 12%' }}
                  />
                </div>
              ) : null}
              <div style={{ minWidth: 0 }}>
                <div
                  style={{
                    fontFamily: displayFont,
                    fontSize: items.length <= 2 ? 36 : 30,
                    fontWeight: 800,
                    color: item.highlight ? '#FFFFFF' : ink,
                    textTransform: 'uppercase',
                    whiteSpace: 'nowrap',
                    overflow: 'hidden',
                    textOverflow: 'ellipsis',
                  }}
                >
                  {item.label}
                </div>
                {item.sublabel ? (
                  <div style={{ fontFamily: monoFont, fontSize: 19, color: muted, marginTop: 4, whiteSpace: 'nowrap' }}>
                    {item.sublabel}
                  </div>
                ) : null}
              </div>
            </div>

            {/* Bar track */}
            {diverging ? (
              <div
                style={{
                  flex: 1,
                  height: rowH - 18,
                  position: 'relative',
                  backgroundColor: trackBg,
                  borderRadius: 10,
                  overflow: 'hidden',
                }}
              >
                {/* Zero center line */}
                <div
                  style={{
                    position: 'absolute',
                    left: '50%',
                    top: 0,
                    bottom: 0,
                    width: 3,
                    backgroundColor: 'rgba(255,255,255,0.42)',
                    zIndex: 4,
                  }}
                />
                <div
                  style={{
                    position: 'absolute',
                    top: 0,
                    bottom: 0,
                    left: isNeg ? `${(50 - pct * 0.48).toFixed(2)}%` : '50%',
                    width: `${(pct * 0.48).toFixed(2)}%`,
                    backgroundColor: barColor,
                    borderRadius: isNeg ? '8px 0 0 8px' : '0 8px 8px 0',
                  }}
                >
                  {item.highlight ? <LightSweep start={startF + 16} dur={24} opacity={0.28} /> : null}
                </div>
              </div>
            ) : (
              <div
                style={{
                  flex: 1,
                  height: rowH - 20,
                  backgroundColor: trackBg,
                  borderRadius: 10,
                  position: 'relative',
                  overflow: 'hidden',
                }}
              >
                <div
                  style={{
                    height: '100%',
                    width: `${Math.max(item.value !== 0 ? 1.5 : 0, pct).toFixed(2)}%`,
                    backgroundColor: barColor,
                    borderRadius: 10,
                    position: 'relative',
                    overflow: 'hidden',
                    boxShadow: item.highlight ? `0 0 28px ${barColor}55` : undefined,
                  }}
                >
                  {item.highlight ? <LightSweep start={startF + 14} dur={24} opacity={0.30} /> : null}
                </div>
              </div>
            )}

            {/* Right Odometer value + optional shock badge */}
            <div style={{ width: 280, display: 'flex', flexDirection: 'column', alignItems: 'flex-end', flexShrink: 0 }}>
              <Odometer
                value={item.value}
                from={0}
                start={startF + 2}
                dur={28}
                prefix={item.display_prefix ?? ''}
                suffix={item.display_suffix ?? ''}
                decimals={item.decimals ?? 0}
                style={{
                  fontFamily: displayFont,
                  fontSize: items.length <= 2 ? 48 : 40,
                  fontWeight: 900,
                  color: item.highlight ? barColor : ink,
                  whiteSpace: 'nowrap',
                }}
              />
              {item.badge ? (
                <div
                  style={{
                    marginTop: 6,
                    backgroundColor: barColor,
                    color: ['#E5B84B', '#F59E0B', '#FBBF24', '#FACC15', '#60A5FA'].includes(barColor.toUpperCase())
                      ? '#0C0D10'
                      : '#FFFFFF',
                    fontFamily: monoFont,
                    fontSize: 18,
                    fontWeight: 700,
                    padding: '5px 12px',
                    borderRadius: 5,
                    textTransform: 'uppercase',
                    opacity: at(frame, startF + 18, 10, ease.expoOut),
                    transform: `scale(${mix(at(frame, startF + 18, 10, ease.snap), 0.78, 1).toFixed(3)})`,
                  }}
                >
                  {item.badge}
                </div>
              ) : null}
            </div>
          </div>
        );
      })}
    </div>
  );
};

export interface DonutSegment {
  label: string;
  value: number;
  display_value?: string;
  sublabel?: string;
  color: string;
  at_sec?: number;
}

/** Animated SVG ring donut chart with center odometer & beat-synced breakdown cards. */
export const DonutSplit: React.FC<{
  segments: DonutSegment[];
  centerValue: number;
  centerPrefix?: string;
  centerSuffix?: string;
  centerDecimals?: number;
  centerLabel?: string;
  accentColor?: string;
  displayFont?: string;
  monoFont?: string;
  bodyFont?: string;
  cards?: Array<{ title: string; value: string; detail?: string; at_sec?: number; highlight?: boolean }>;
}> = ({
  segments,
  centerValue,
  centerPrefix = '',
  centerSuffix = '%',
  centerDecimals = 0,
  centerLabel = '',
  accentColor = '#E5B84B',
  displayFont,
  monoFont,
  bodyFont,
  cards = [],
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const size = 470;
  const strokeW = 54;
  const r = (size - strokeW) / 2 - 10;
  const circ = 2 * Math.PI * r;
  const total = Math.max(0.001, segments.reduce((s, x) => s + Math.max(0, x.value), 0));

  let offsetFrac = 0;
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 84, width: '100%' }}>
      {/* Left SVG donut */}
      <div style={{ position: 'relative', width: size, height: size, flexShrink: 0 }}>
        <svg width={size} height={size} style={{ transform: 'rotate(-90deg)' }}>
          <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth={strokeW} />
          {segments.map((seg, i) => {
            const frac = Math.max(0, seg.value) / total;
            const startF = Math.round((seg.at_sec ?? i * 0.9) * fps);
            const drawP = at(frame, startF, 26, ease.expoOut);
            const segLen = frac * circ * drawP;
            const dashOffset = -offsetFrac * circ;
            offsetFrac += frac;
            return (
              <circle
                key={`${seg.label}-${i}`}
                cx={size / 2}
                cy={size / 2}
                r={r}
                fill="none"
                stroke={seg.color}
                strokeWidth={strokeW}
                strokeDasharray={`${segLen.toFixed(2)} ${(circ * 2).toFixed(2)}`}
                strokeDashoffset={dashOffset.toFixed(2)}
                strokeLinecap="butt"
              />
            );
          })}
        </svg>
        {/* Center odometer */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'center',
            alignItems: 'center',
            textAlign: 'center',
          }}
        >
          <Odometer
            value={centerValue}
            from={0}
            start={4}
            dur={34}
            prefix={centerPrefix}
            suffix={centerSuffix}
            decimals={centerDecimals}
            style={{
              fontFamily: displayFont,
              fontSize: (() => {
                const sample = `${centerPrefix}${fmtPtBr(centerValue, centerDecimals)}${centerSuffix}`;
                return sample.length >= 6 ? 70 : sample.length >= 5 ? 84 : 108;
              })(),
              fontWeight: 900,
              color: accentColor,
              lineHeight: 0.96,
            }}
          />
          {centerLabel ? (
            <div
              style={{
                fontFamily: monoFont,
                fontSize: 22,
                letterSpacing: 2,
                color: '#D4D0C8',
                marginTop: 10,
                textTransform: 'uppercase',
              }}
            >
              {centerLabel}
            </div>
          ) : null}
        </div>
      </div>

      {/* Right legend + beat breakdown cards */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: 22 }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 16 }}>
          {segments.map((seg, i) => {
            const startF = Math.round((seg.at_sec ?? i * 0.9) * fps);
            const p = settle(frame, startF, 7);
            return (
              <div
                key={`leg-${i}`}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 12,
                  padding: '10px 18px',
                  borderRadius: 8,
                  backgroundColor: 'rgba(255,255,255,0.06)',
                  border: `1px solid ${seg.color}66`,
                  opacity: p,
                  transform: `translateX(${((1 - p) * 28).toFixed(1)}px)`,
                }}
              >
                <div style={{ width: 16, height: 16, borderRadius: 4, backgroundColor: seg.color }} />
                <div style={{ fontFamily: monoFont, fontSize: 20, color: '#F7F5F0', textTransform: 'uppercase' }}>
                  {seg.label}
                  {seg.display_value ? ` • ${seg.display_value}` : ''}
                </div>
              </div>
            );
          })}
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 16, marginTop: 8 }}>
          {cards.map((card, i) => {
            const startF = Math.round((card.at_sec ?? 1.5 + i * 1.6) * fps);
            const p = settle(frame, startF, 7);
            return (
              <div
                key={`card-${i}`}
                style={{
                  position: 'relative',
                  overflow: 'hidden',
                  padding: '20px 28px',
                  borderRadius: 12,
                  backgroundColor: card.highlight ? 'rgba(229,184,75,0.12)' : 'rgba(255,255,255,0.05)',
                  borderLeft: `6px solid ${card.highlight ? accentColor : 'rgba(255,255,255,0.32)'}`,
                  opacity: frame >= startF - 1 ? p : 0,
                  transform: `translateX(${((1 - p) * 44).toFixed(1)}px)`,
                }}
              >
                {card.highlight ? <LightSweep start={startF + 10} dur={22} opacity={0.22} /> : null}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 20 }}>
                  <div style={{ fontFamily: monoFont, fontSize: 21, color: '#D4D0C8', textTransform: 'uppercase' }}>
                    {card.title}
                  </div>
                  <div style={{ fontFamily: displayFont, fontSize: 38, fontWeight: 900, color: card.highlight ? accentColor : '#FFFFFF', whiteSpace: 'nowrap' }}>
                    {card.value}
                  </div>
                </div>
                {card.detail ? (
                  <div style={{ fontFamily: bodyFont, fontSize: 22, color: '#C4C0B8', marginTop: 6 }}>{card.detail}</div>
                ) : null}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export interface CurvePoint {
  year: string;
  value: number;
  label: string;
  at_sec?: number;
  highlight?: boolean;
}

/** Animated valuation growth curve (area + stroke reveal + traveling tip + milestone callouts). */
export const ValuationCurve: React.FC<{
  points: CurvePoint[];
  accentColor?: string;
  displayFont?: string;
  monoFont?: string;
  width?: number;
  height?: number;
}> = ({ points, accentColor = '#E5B84B', displayFont, monoFont, width = 980, height = 490 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (points.length < 2) return null;

  const padL = 56;
  const padR = 72;
  const padT = 76;
  const padB = 72;
  const innerW = width - padL - padR;
  const innerH = height - padT - padB;
  const maxVal = Math.max(1, ...points.map((p) => p.value));

  const coords = points.map((pt, i) => ({
    ...pt,
    cx: padL + (i / (points.length - 1)) * innerW,
    cy: padT + innerH - (pt.value / maxVal) * innerH * 0.92,
  }));

  const lineD = coords.map((c, i) => `${i === 0 ? 'M' : 'L'}${c.cx.toFixed(1)} ${c.cy.toFixed(1)}`).join(' ');
  const areaD = `${lineD} L${coords[coords.length - 1].cx.toFixed(1)} ${(padT + innerH).toFixed(1)} L${coords[0].cx.toFixed(1)} ${(padT + innerH).toFixed(1)} Z`;

  const totalLen = coords
    .slice(1)
    .reduce((s, c, i) => s + Math.hypot(c.cx - coords[i].cx, c.cy - coords[i].cy), 0);

  const lastAt = points[points.length - 1].at_sec ?? 7.0;
  const drawProg = at(frame, 8, Math.max(30, lastAt * fps * 0.95), ease.inOut);
  const shownLen = drawProg * totalLen;

  // Approximate traveler dot position along polyline
  let targetD = shownLen;
  let dotX = coords[0].cx;
  let dotY = coords[0].cy;
  for (let i = 1; i < coords.length; i++) {
    const segLen = Math.hypot(coords[i].cx - coords[i - 1].cx, coords[i].cy - coords[i - 1].cy);
    if (targetD <= segLen || i === coords.length - 1) {
      const f = segLen > 0 ? clamp(targetD / segLen) : 1;
      dotX = mix(f, coords[i - 1].cx, coords[i].cx);
      dotY = mix(f, coords[i - 1].cy, coords[i].cy);
      break;
    }
    targetD -= segLen;
  }

  return (
    <svg width={width} height={height} style={{ overflow: 'visible' }}>
      <defs>
        <linearGradient id="cineticCurveFill" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={accentColor} stopOpacity="0.34" />
          <stop offset="100%" stopColor={accentColor} stopOpacity="0.02" />
        </linearGradient>
        <clipPath id="cineticCurveClip">
          <rect x={0} y={0} width={(padL + innerW * drawProg + 24).toFixed(1)} height={height} />
        </clipPath>
      </defs>

      {/* Reference grid lines */}
      {[0, 0.25, 0.5, 0.75, 1].map((g, i) => {
        const y = padT + innerH * (1 - g);
        return (
          <line
            key={i}
            x1={padL}
            x2={padL + innerW}
            y1={y}
            y2={y}
            stroke="rgba(255,255,255,0.10)"
            strokeDasharray="6 8"
            strokeWidth={1.5}
          />
        );
      })}

      {/* Area fill clipped to progress */}
      <path d={areaD} fill="url(#cineticCurveFill)" clipPath="url(#cineticCurveClip)" />

      {/* Main stroke line */}
      <path
        d={lineD}
        fill="none"
        stroke={accentColor}
        strokeWidth={7}
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeDasharray={`${shownLen.toFixed(1)} ${(totalLen * 2).toFixed(1)}`}
      />

      {/* Active traveling dot */}
      <circle cx={dotX} cy={dotY} r={11} fill="#FFFFFF" stroke={accentColor} strokeWidth={5} />

      {/* Milestone pins + labels */}
      {coords.map((c, i) => {
        const pinStart = Math.round((c.at_sec ?? i * 1.4) * fps);
        const pop = settle(frame, pinStart, 6);
        const threshold = i / (coords.length - 1);
        const visible = drawProg >= threshold - 0.03 || frame >= pinStart;
        if (!visible) return null;
        return (
          <g key={i} opacity={Math.max(0.2, pop)}>
            <circle cx={c.cx} cy={c.cy} r={c.highlight ? 13 : 8} fill={c.highlight ? accentColor : '#F7F5F0'} stroke="#0C0D10" strokeWidth={3} />
            <text
              x={c.cx}
              y={padT + innerH + 38}
              textAnchor="middle"
              fill="#D4D0C8"
              fontFamily={monoFont}
              fontSize={22}
              fontWeight={700}
            >
              {c.year}
            </text>
            <text
              x={c.cx}
              y={c.cy - (c.highlight ? 26 : 18)}
              textAnchor="middle"
              fill={c.highlight ? accentColor : '#FFFFFF'}
              fontFamily={displayFont}
              fontSize={c.highlight ? 32 : 24}
              fontWeight={900}
            >
              {c.label}
            </text>
          </g>
        );
      })}
    </svg>
  );
};

export interface StatTelemetryItem {
  value: number;
  label: string;
  prefix?: string;
  suffix?: string;
  decimals?: number;
  at_sec?: number;
  highlight?: boolean;
}

/** Compact glass F1 telemetry KPI grid with live odometer count-ups (overlays PhotoSequence). */
export const StatTelemetryGrid: React.FC<{
  stats: StatTelemetryItem[];
  accentColor?: string;
  displayFont?: string;
  monoFont?: string;
}> = ({ stats, accentColor = '#E5B84B', displayFont, monoFont }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!stats.length) return null;

  return (
    <div
      style={{
        display: 'grid',
        gridTemplateColumns: `repeat(${Math.min(3, stats.length)}, minmax(0, 1fr))`,
        gap: 20,
        maxWidth: 1120,
      }}
    >
      {stats.slice(0, 6).map((st, i) => {
        const startF = Math.round((st.at_sec ?? i * 0.7) * fps);
        const pop = settle(frame, startF, 6);
        return (
          <div
            key={`${st.label}-${i}`}
            style={{
              backgroundColor: st.highlight ? 'rgba(229,184,75,0.22)' : 'rgba(12,13,16,0.78)',
              border: `1.5px solid ${st.highlight ? accentColor : 'rgba(255,255,255,0.24)'}`,
              borderRadius: 12,
              padding: '18px 24px',
              opacity: frame >= startF - 1 ? pop : 0,
              transform: `translateY(${((1 - pop) * 28).toFixed(1)}px) scale(${mix(pop, 0.92, 1).toFixed(3)})`,
            }}
          >
            <Odometer
              value={st.value}
              from={0}
              start={startF}
              dur={26}
              prefix={st.prefix ?? ''}
              suffix={st.suffix ?? ''}
              decimals={st.decimals ?? 0}
              style={{
                fontFamily: displayFont,
                fontSize: 54,
                fontWeight: 900,
                color: st.highlight ? accentColor : '#FFFFFF',
                lineHeight: 1.0,
              }}
            />
            <div
              style={{
                fontFamily: monoFont,
                fontSize: 19,
                letterSpacing: 1.2,
                color: '#E5E2DC',
                marginTop: 6,
                textTransform: 'uppercase',
              }}
            >
              {st.label}
            </div>
          </div>
        );
      })}
    </div>
  );
};

export { fmtPtBr };
