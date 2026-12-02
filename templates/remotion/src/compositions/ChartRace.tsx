import React, { useMemo } from 'react';
import {
  AbsoluteFill,
  Easing,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { COLORS, FONTS, SAFE_16X9, TYPE_SCALE } from '../theme';
import { ChartRaceProps } from '../types';

interface InterpolatedRow {
  id: string;
  name: string;
  team?: string;
  value: number;
  rankPos: number;
  highlight: boolean;
  color?: string;
}

export const ChartRace: React.FC<ChartRaceProps> = ({
  title,
  subtitle,
  unit_prefix = 'US$ ',
  unit_suffix = 'M',
  decimals = 1,
  max_bars = 6,
  source_note = 'Fonte: UK Companies House • Relatórios F1',
  keyframes,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const safeKeyframes = useMemo(() => {
    if (!Array.isArray(keyframes) || keyframes.length === 0) {
      return [];
    }
    return keyframes;
  }, [keyframes]);

  const startAnim = Math.min(8, Math.floor(durationInFrames * 0.08));
  const endAnim = Math.max(startAnim + 10, Math.floor(durationInFrames * 0.9));

  const overallProgress = interpolate(frame, [startAnim, endAnim], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const numSegments = Math.max(1, safeKeyframes.length - 1);
  const rawIndex = overallProgress * numSegments;
  const segIndex = Math.min(safeKeyframes.length - 1, Math.floor(rawIndex));
  const nextIndex = Math.min(safeKeyframes.length - 1, segIndex + 1);
  const rawLocalT = segIndex === nextIndex ? 1 : rawIndex - segIndex;
  const easedT = Easing.inOut(Easing.cubic)(Math.max(0, Math.min(1, rawLocalT)));

  const currentPeriodLabel =
    safeKeyframes.length > 0
      ? safeKeyframes[rawLocalT >= 0.5 ? nextIndex : segIndex].label
      : '';

  const rows: InterpolatedRow[] = useMemo(() => {
    if (safeKeyframes.length === 0) return [];
    const kfA = safeKeyframes[segIndex];
    const kfB = safeKeyframes[nextIndex];

    const sortedA = [...kfA.values].sort((a, b) => b.value - a.value);
    const sortedB = [...kfB.values].sort((a, b) => b.value - a.value);

    const rankMapA = new Map<string, number>();
    const mapA = new Map(sortedA.map((v, i) => {
      rankMapA.set(v.id, i);
      return [v.id, v];
    }));

    const rankMapB = new Map<string, number>();
    const mapB = new Map(sortedB.map((v, i) => {
      rankMapB.set(v.id, i);
      return [v.id, v];
    }));

    const allIds = Array.from(new Set([...mapA.keys(), ...mapB.keys()]));

    return allIds
      .map((id) => {
        const a = mapA.get(id);
        const b = mapB.get(id);
        const ref = b || a!;
        const valA = a ? a.value : 0;
        const valB = b ? b.value : valA;
        const rankA = rankMapA.has(id) ? rankMapA.get(id)! : allIds.length;
        const rankB = rankMapB.has(id) ? rankMapB.get(id)! : rankA;

        return {
          id,
          name: ref.name,
          team: ref.team,
          value: valA + (valB - valA) * easedT,
          rankPos: rankA + (rankB - rankA) * easedT,
          highlight: Boolean(b?.highlight ?? a?.highlight),
          color: b?.color ?? a?.color,
        };
      })
      .filter((r) => r.rankPos < max_bars + 0.5);
  }, [safeKeyframes, segIndex, nextIndex, easedT, max_bars]);

  const maxValue = useMemo(() => {
    let m = 1;
    for (const r of rows) {
      if (r.value > m) m = r.value;
    }
    return m * 1.05;
  }, [rows]);

  const headerOpacity = interpolate(frame, [0, 10], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const rowHeight = 104;
  const rowGap = 16;
  const rowStride = rowHeight + rowGap;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COLORS.carbon,
        fontFamily: FONTS.body,
        color: COLORS.white,
        backgroundImage:
          'radial-gradient(circle at 90% 10%, rgba(212, 175, 55, 0.14), transparent 45%), radial-gradient(circle at 10% 90%, rgba(225, 6, 0, 0.09), transparent 40%)',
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
        {/* Header */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'flex-end',
            opacity: headerOpacity,
            borderBottom: `2px solid ${COLORS.border}`,
            paddingBottom: 16,
          }}
        >
          <div style={{ maxWidth: 1300 }}>
            <div
              style={{
                fontFamily: FONTS.display,
                fontSize: 56,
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
                  marginTop: 6,
                }}
              >
                {subtitle}
              </div>
            ) : null}
          </div>

          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: 72,
              fontWeight: 800,
              color: COLORS.gold,
              lineHeight: 1,
              fontVariantNumeric: 'tabular-nums',
              backgroundColor: COLORS.surface,
              border: `2px solid ${COLORS.gold}`,
              padding: '10px 26px',
              borderRadius: 10,
            }}
          >
            {currentPeriodLabel}
          </div>
        </div>

        {/* Animated Bar Race Area */}
        <div
          style={{
            position: 'relative',
            flex: 1,
            marginTop: 24,
            overflow: 'hidden',
          }}
        >
          {rows.map((row) => {
            const topPx = row.rankPos * rowStride;
            const widthPct = Math.max(4, Math.min(100, (row.value / maxValue) * 100));
            const displayRank = Math.round(row.rankPos) + 1;
            const barColor =
              row.color ||
              (row.highlight
                ? COLORS.gold
                : displayRank === 1
                  ? COLORS.red
                  : '#3A4252');

            const isVisible = row.rankPos < max_bars;
            const rowOpacity = isVisible
              ? 1
              : interpolate(row.rankPos, [max_bars, max_bars + 0.5], [1, 0], {
                  extrapolateLeft: 'clamp',
                  extrapolateRight: 'clamp',
                });

            return (
              <div
                key={row.id}
                style={{
                  position: 'absolute',
                  left: 0,
                  right: 0,
                  top: topPx,
                  height: rowHeight,
                  opacity: rowOpacity,
                  display: 'flex',
                  alignItems: 'center',
                  gap: 20,
                  backgroundColor: COLORS.surface,
                  border: `1px solid ${row.highlight ? COLORS.gold : COLORS.border}`,
                  borderRadius: 12,
                  padding: '0 24px',
                }}
              >
                {/* Rank Badge */}
                <div
                  style={{
                    width: 64,
                    fontFamily: FONTS.mono,
                    fontSize: 36,
                    fontWeight: 800,
                    color: row.highlight ? COLORS.gold : COLORS.muted,
                    textAlign: 'center',
                    flexShrink: 0,
                  }}
                >
                  #{displayRank}
                </div>

                {/* Name & Team */}
                <div
                  style={{
                    width: 390,
                    flexShrink: 0,
                    overflow: 'hidden',
                  }}
                >
                  <div
                    style={{
                      fontSize: 36,
                      fontWeight: 800,
                      color: COLORS.white,
                      whiteSpace: 'nowrap',
                      overflow: 'hidden',
                      textOverflow: 'ellipsis',
                      lineHeight: 1.1,
                    }}
                  >
                    {row.name}
                  </div>
                  {row.team ? (
                    <div
                      style={{
                        fontSize: TYPE_SCALE.min1080p,
                        color: COLORS.muted,
                        whiteSpace: 'nowrap',
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        marginTop: 2,
                      }}
                    >
                      {row.team}
                    </div>
                  ) : null}
                </div>

                {/* Bar Track */}
                <div
                  style={{
                    flex: 1,
                    height: 44,
                    backgroundColor: COLORS.carbon,
                    borderRadius: 8,
                    overflow: 'hidden',
                    border: `1px solid ${COLORS.border}`,
                  }}
                >
                  <div
                    style={{
                      width: `${widthPct.toFixed(2)}%`,
                      height: '100%',
                      backgroundColor: barColor,
                      borderRadius: 6,
                    }}
                  />
                </div>

                {/* Value Readout */}
                <div
                  style={{
                    width: 250,
                    textAlign: 'right',
                    fontFamily: FONTS.mono,
                    fontSize: 38,
                    fontWeight: 800,
                    fontVariantNumeric: 'tabular-nums',
                    color: row.highlight ? COLORS.gold : COLORS.white,
                    flexShrink: 0,
                    whiteSpace: 'nowrap',
                  }}
                >
                  {unit_prefix}
                  {row.value.toFixed(decimals)}
                  {unit_suffix}
                </div>
              </div>
            );
          })}
        </div>

        {/* Footer */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            paddingTop: 12,
            borderTop: `1px solid ${COLORS.border}`,
          }}
        >
          <div
            style={{
              fontSize: TYPE_SCALE.min1080p,
              color: COLORS.muted,
            }}
          >
            {source_note}
          </div>

          <div
            style={{
              width: 320,
              height: 10,
              backgroundColor: COLORS.surface,
              borderRadius: 5,
              overflow: 'hidden',
              border: `1px solid ${COLORS.border}`,
            }}
          >
            <div
              style={{
                width: `${Math.round(overallProgress * 100)}%`,
                height: '100%',
                backgroundColor: COLORS.red,
              }}
            />
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
