import React, { useMemo } from 'react';
import {
  AbsoluteFill,
  Easing,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { COLORS, FONTS, SAFE_16X9, TYPE_SCALE } from '../theme';
import {
  NormalizedTelemetryPoint,
  TelemetriaFastF1Props,
  normalizeTelemetryPoints,
  sampleSeriesAtDistance,
} from '../types';

const DEFAULT_DRIVER_COLORS = [COLORS.red, COLORS.gold, COLORS.white];

function buildPolyline(
  points: NormalizedTelemetryPoint[],
  xOf: (d: number) => number,
  yOf: (pt: NormalizedTelemetryPoint) => number
): string {
  return points.map((pt) => `${xOf(pt.distance).toFixed(1)},${yOf(pt).toFixed(1)}`).join(' ');
}

export const TelemetriaFastF1: React.FC<TelemetriaFastF1Props> = ({
  title,
  subtitle,
  event_label = 'GP DA GRÃ-BRETANHA • CLASSIFICAÇÃO',
  source_badge = 'TELEMETRIA REAL',
  delta_callout,
  drivers,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const normalizedDrivers = useMemo(() => {
    return (drivers || []).slice(0, 3).map((drv, idx) => ({
      ...drv,
      color: drv.color || DEFAULT_DRIVER_COLORS[idx % DEFAULT_DRIVER_COLORS.length],
      normalized: normalizeTelemetryPoints(drv.points),
    }));
  }, [drivers]);

  const { minDist, maxDist, maxSpeed } = useMemo(() => {
    let minD = Number.POSITIVE_INFINITY;
    let maxD = Number.NEGATIVE_INFINITY;
    let maxS = 340;
    for (const d of normalizedDrivers) {
      for (const pt of d.normalized) {
        if (pt.distance < minD) minD = pt.distance;
        if (pt.distance > maxD) maxD = pt.distance;
        if (pt.speed > maxS) maxS = pt.speed;
      }
    }
    if (!Number.isFinite(minD) || !Number.isFinite(maxD) || maxD <= minD) {
      minD = 0;
      maxD = 5800;
    }
    return {
      minDist: minD,
      maxDist: maxD,
      maxSpeed: Math.ceil(maxS / 50) * 50,
    };
  }, [normalizedDrivers]);

  const startReveal = Math.min(10, Math.floor(durationInFrames * 0.1));
  const endReveal = Math.max(startReveal + 10, Math.floor(durationInFrames * 0.88));

  const progress = interpolate(frame, [startReveal, endReveal], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.cubic),
  });

  const headerOpacity = interpolate(frame, [0, 12], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const calloutStart = Math.floor(durationInFrames * 0.55);
  const calloutScale = spring({
    frame: Math.max(0, frame - calloutStart),
    fps,
    config: { damping: 14, stiffness: 160 },
  });
  const calloutOpacity = interpolate(frame, [calloutStart, calloutStart + 10], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const currentDistance = minDist + (maxDist - minDist) * progress;

  // Chart geometry inside safe box (1728 x 972)
  const chartWidth = SAFE_16X9.safe_box.width;
  const padLeft = 112;
  const padRight = 36;
  const plotW = chartWidth - padLeft - padRight;

  const speedH = 380;
  const speedPadTop = 28;
  const speedPadBottom = 48;
  const speedPlotH = speedH - speedPadTop - speedPadBottom;

  const throttleH = 186;
  const throttlePadTop = 22;
  const throttlePadBottom = 38;
  const throttlePlotH = throttleH - throttlePadTop - throttlePadBottom;

  const xOf = (d: number) =>
    padLeft + ((d - minDist) / Math.max(1, maxDist - minDist)) * plotW;
  const yOfSpeed = (s: number) =>
    speedPadTop + (1 - Math.max(0, Math.min(maxSpeed, s)) / maxSpeed) * speedPlotH;
  const yOfThrottle = (t: number) =>
    throttlePadTop + (1 - Math.max(0, Math.min(100, t)) / 100) * throttlePlotH;

  const playheadX = xOf(currentDistance);
  const clipW = Math.max(0, playheadX - padLeft);

  const liveSamples = normalizedDrivers.map((drv) => ({
    driver: drv,
    sample: sampleSeriesAtDistance(drv.normalized, currentDistance),
  }));

  const speedDelta =
    liveSamples.length >= 2
      ? liveSamples[0].sample.speed - liveSamples[1].sample.speed
      : null;

  const speedTicks = [0, 100, 200, 300];
  const distTicks = [minDist, minDist + (maxDist - minDist) * 0.5, maxDist];

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COLORS.carbon,
        fontFamily: FONTS.body,
        color: COLORS.white,
        backgroundImage:
          'radial-gradient(circle at 85% 15%, rgba(225, 6, 0, 0.12), transparent 45%), radial-gradient(circle at 15% 85%, rgba(212, 175, 55, 0.08), transparent 40%)',
      }}
    >
      <div
        style={{
          position: 'absolute',
          left: SAFE_16X9.safe_box.x,
          top: SAFE_16X9.safe_box.y,
          width: SAFE_16X9.safe_box.width,
          height: SAFE_16X9.safe_box.height,
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
        }}
      >
        {/* Top Header */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            opacity: headerOpacity,
            borderBottom: `2px solid ${COLORS.border}`,
            paddingBottom: 14,
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 20 }}>
            <div
              style={{
                backgroundColor: COLORS.red,
                color: COLORS.white,
                fontFamily: FONTS.display,
                fontSize: TYPE_SCALE.min1080p,
                fontWeight: 800,
                padding: '6px 18px',
                borderRadius: 6,
                letterSpacing: 1.5,
                textTransform: 'uppercase',
                whiteSpace: 'nowrap',
              }}
            >
              {source_badge}
            </div>
            <div>
              <div
                style={{
                  fontFamily: FONTS.display,
                  fontSize: 48,
                  fontWeight: 800,
                  lineHeight: 1.05,
                  letterSpacing: 0.5,
                }}
              >
                {title}
              </div>
              {subtitle ? (
                <div
                  style={{
                    fontSize: TYPE_SCALE.min1080p,
                    color: COLORS.muted,
                    marginTop: 4,
                  }}
                >
                  {subtitle}
                </div>
              ) : null}
            </div>
          </div>

          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: TYPE_SCALE.min1080p,
              color: COLORS.muted,
              textAlign: 'right',
              whiteSpace: 'nowrap',
            }}
          >
            {event_label}
          </div>
        </div>

        {/* Driver Readout Cards */}
        <div
          style={{
            display: 'flex',
            gap: 20,
            alignItems: 'stretch',
            marginTop: 14,
          }}
        >
          {liveSamples.map(({ driver, sample }) => (
            <div
              key={driver.code}
              style={{
                flex: 1,
                backgroundColor: COLORS.surface,
                border: `1px solid ${COLORS.border}`,
                borderLeft: `8px solid ${driver.color}`,
                borderRadius: 10,
                padding: '14px 22px',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
              }}
            >
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
                  <span
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: 36,
                      fontWeight: 800,
                      color: driver.color,
                    }}
                  >
                    {driver.code}
                  </span>
                  <span
                    style={{
                      fontSize: 34,
                      fontWeight: 700,
                      color: COLORS.white,
                    }}
                  >
                    {driver.name}
                  </span>
                </div>
                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: 16,
                    marginTop: 8,
                    fontSize: TYPE_SCALE.min1080p,
                    color: COLORS.muted,
                    fontFamily: FONTS.mono,
                  }}
                >
                  {driver.lap_time ? <span>VOLTA {driver.lap_time}</span> : null}
                  <span>ACEL {Math.round(sample.throttle)}%</span>
                </div>
              </div>

              <div style={{ textAlign: 'right' }}>
                <div
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 52,
                    fontWeight: 800,
                    fontVariantNumeric: 'tabular-nums',
                    lineHeight: 1,
                  }}
                >
                  {Math.round(sample.speed)}
                  <span
                    style={{
                      fontSize: TYPE_SCALE.min1080p,
                      color: COLORS.muted,
                      marginLeft: 8,
                    }}
                  >
                    km/h
                  </span>
                </div>
                {/* Live Throttle Bar */}
                <div
                  style={{
                    width: 210,
                    height: 12,
                    backgroundColor: COLORS.carbon,
                    borderRadius: 6,
                    marginTop: 10,
                    marginLeft: 'auto',
                    overflow: 'hidden',
                    border: `1px solid ${COLORS.border}`,
                  }}
                >
                  <div
                    style={{
                      width: `${Math.round(sample.throttle)}%`,
                      height: '100%',
                      backgroundColor: driver.color,
                    }}
                  />
                </div>
              </div>
            </div>
          ))}

          {speedDelta !== null ? (
            <div
              style={{
                width: 260,
                backgroundColor: COLORS.surface,
                border: `1px solid ${COLORS.border}`,
                borderRadius: 10,
                padding: '14px 20px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'center',
                alignItems: 'center',
              }}
            >
              <div
                style={{
                  fontSize: TYPE_SCALE.min1080p,
                  color: COLORS.muted,
                  fontWeight: 700,
                }}
              >
                DELTA VEL.
              </div>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 44,
                  fontWeight: 800,
                  fontVariantNumeric: 'tabular-nums',
                  color: speedDelta >= 0 ? COLORS.gold : COLORS.white,
                  marginTop: 4,
                }}
              >
                {speedDelta >= 0 ? '+' : ''}
                {Math.round(speedDelta)}
              </div>
            </div>
          ) : null}
        </div>

        {/* Speed Trace SVG Chart */}
        <div
          style={{
            backgroundColor: COLORS.surface,
            border: `1px solid ${COLORS.border}`,
            borderRadius: 12,
            marginTop: 14,
            overflow: 'hidden',
          }}
        >
          <svg width={chartWidth} height={speedH}>
            <defs>
              <clipPath id="speed-reveal-clip">
                <rect x={padLeft} y={0} width={clipW} height={speedH} />
              </clipPath>
            </defs>

            {/* Horizontal Gridlines & Y Labels */}
            {speedTicks.map((tick) => {
              const y = yOfSpeed(tick);
              return (
                <g key={`speed-tick-${tick}`}>
                  <line
                    x1={padLeft}
                    y1={y}
                    x2={chartWidth - padRight}
                    y2={y}
                    stroke={COLORS.border}
                    strokeWidth={1.5}
                    strokeDasharray={tick === 0 ? undefined : '6 6'}
                  />
                  <text
                    x={padLeft - 14}
                    y={y + 10}
                    textAnchor="end"
                    fill={COLORS.muted}
                    fontFamily={FONTS.mono}
                    fontSize={TYPE_SCALE.min1080p}
                  >
                    {tick}
                  </text>
                </g>
              );
            })}

            {/* Distance Axis Labels */}
            {distTicks.map((d, idx) => {
              const x = xOf(d);
              const anchor = idx === 0 ? 'start' : idx === distTicks.length - 1 ? 'end' : 'middle';
              return (
                <text
                  key={`dist-${idx}`}
                  x={x}
                  y={speedH - 10}
                  textAnchor={anchor}
                  fill={COLORS.muted}
                  fontFamily={FONTS.mono}
                  fontSize={TYPE_SCALE.min1080p}
                >
                  {Math.round(d)}m
                </text>
              );
            })}

            {/* Speed Polylines */}
            <g clipPath="url(#speed-reveal-clip)">
              {normalizedDrivers.map((drv) => (
                <polyline
                  key={`speed-line-${drv.code}`}
                  fill="none"
                  stroke={drv.color}
                  strokeWidth={5}
                  strokeLinejoin="round"
                  strokeLinecap="round"
                  points={buildPolyline(drv.normalized, xOf, (pt) => yOfSpeed(pt.speed))}
                />
              ))}
            </g>

            {/* Playhead Cursor */}
            <line
              x1={playheadX}
              y1={speedPadTop}
              x2={playheadX}
              y2={speedH - speedPadBottom}
              stroke={COLORS.white}
              strokeWidth={2.5}
              strokeDasharray="6 4"
              opacity={0.85}
            />

            {/* Live Marker Dots */}
            {liveSamples.map(({ driver, sample }) => (
              <g key={`speed-dot-${driver.code}`}>
                <circle
                  cx={playheadX}
                  cy={yOfSpeed(sample.speed)}
                  r={11}
                  fill={driver.color}
                  opacity={0.28}
                />
                <circle
                  cx={playheadX}
                  cy={yOfSpeed(sample.speed)}
                  r={6.5}
                  fill={driver.color}
                  stroke={COLORS.carbon}
                  strokeWidth={2}
                />
              </g>
            ))}
          </svg>
        </div>

        {/* Throttle Strip SVG Chart */}
        <div
          style={{
            backgroundColor: COLORS.surface,
            border: `1px solid ${COLORS.border}`,
            borderRadius: 12,
            marginTop: 12,
            overflow: 'hidden',
          }}
        >
          <svg width={chartWidth} height={throttleH}>
            <defs>
              <clipPath id="throttle-reveal-clip">
                <rect x={padLeft} y={0} width={clipW} height={throttleH} />
              </clipPath>
            </defs>

            {[0, 50, 100].map((tick) => {
              const y = yOfThrottle(tick);
              return (
                <g key={`thr-tick-${tick}`}>
                  <line
                    x1={padLeft}
                    y1={y}
                    x2={chartWidth - padRight}
                    y2={y}
                    stroke={COLORS.border}
                    strokeWidth={1.5}
                    strokeDasharray={tick === 0 ? undefined : '6 6'}
                  />
                  <text
                    x={padLeft - 14}
                    y={y + 10}
                    textAnchor="end"
                    fill={COLORS.muted}
                    fontFamily={FONTS.mono}
                    fontSize={TYPE_SCALE.min1080p}
                  >
                    {tick}%
                  </text>
                </g>
              );
            })}

            <g clipPath="url(#throttle-reveal-clip)">
              {normalizedDrivers.map((drv) => (
                <polyline
                  key={`thr-line-${drv.code}`}
                  fill="none"
                  stroke={drv.color}
                  strokeWidth={4}
                  strokeLinejoin="round"
                  points={buildPolyline(drv.normalized, xOf, (pt) => yOfThrottle(pt.throttle))}
                />
              ))}
            </g>

            <line
              x1={playheadX}
              y1={throttlePadTop}
              x2={playheadX}
              y2={throttleH - throttlePadBottom}
              stroke={COLORS.white}
              strokeWidth={2}
              strokeDasharray="6 4"
              opacity={0.75}
            />
          </svg>
        </div>

        {/* Footer */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            marginTop: 12,
          }}
        >
          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: TYPE_SCALE.min1080p,
              color: COLORS.muted,
              fontVariantNumeric: 'tabular-nums',
            }}
          >
            DISTÂNCIA: {Math.round(currentDistance)}m / {Math.round(maxDist)}m
          </div>

          {delta_callout ? (
            <div
              style={{
                opacity: calloutOpacity,
                transform: `scale(${0.92 + 0.08 * calloutScale})`,
                backgroundColor: COLORS.carbon,
                border: `2px solid ${COLORS.gold}`,
                color: COLORS.gold,
                fontFamily: FONTS.display,
                fontSize: 36,
                fontWeight: 800,
                padding: '6px 24px',
                borderRadius: 8,
                letterSpacing: 1,
              }}
            >
              {delta_callout}
            </div>
          ) : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};
