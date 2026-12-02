import React, { useMemo } from 'react';
import {
  AbsoluteFill,
  Img,
  OffthreadVideo,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { COLORS, FONTS, SAFE_9X16, TYPE_SCALE } from '../theme';
import { Shorts9x16Props, WordTimestamp } from '../types';

export const Shorts9x16: React.FC<Shorts9x16Props> = ({
  hook_banner,
  accent_badge = 'BASTIDORES F1',
  media_src,
  media_type = 'none',
  media_headline = 'O preço real de demitir na Fórmula 1',
  media_metric = 'R$ 600M',
  media_sublabel = 'UK COMPANIES HOUSE • DADOS REAIS',
  watermark = '@ApexInsider',
  caption_font_px = TYPE_SCALE.captionShorts,
  caption_window_words = 4,
  words,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const currentTime = frame / fps;
  const effectiveCaptionPx = Math.max(
    TYPE_SCALE.minShortsCaption,
    typeof caption_font_px === 'number' ? caption_font_px : TYPE_SCALE.captionShorts
  );
  const windowSize = Math.max(1, Math.min(6, caption_window_words || 4));

  const wordChunks = useMemo(() => {
    const list: WordTimestamp[][] = [];
    if (!Array.isArray(words) || words.length === 0) return list;
    for (let i = 0; i < words.length; i += windowSize) {
      list.push(words.slice(i, i + windowSize));
    }
    return list;
  }, [words, windowSize]);

  const activeChunk = useMemo(() => {
    if (wordChunks.length === 0) return [];
    // Find chunk whose span covers currentTime
    for (const chunk of wordChunks) {
      const start = chunk[0].start;
      const end = chunk[chunk.length - 1].end;
      if (currentTime >= start && currentTime <= end + 0.15) {
        return chunk;
      }
    }
    // Otherwise pick the nearest preceding chunk, or first chunk if before start
    let chosen = wordChunks[0];
    for (const chunk of wordChunks) {
      if (currentTime >= chunk[0].start) {
        chosen = chunk;
      }
    }
    return chosen;
  }, [wordChunks, currentTime]);

  const progressPct = interpolate(frame, [0, Math.max(1, durationInFrames - 1)], [0, 100], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const kenBurnsScale = interpolate(frame, [0, Math.max(1, durationInFrames - 1)], [1.0, 1.08], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const cardReveal = spring({
    frame,
    fps,
    config: { damping: 16, stiffness: 120 },
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COLORS.carbon,
        fontFamily: FONTS.body,
        color: COLORS.white,
        backgroundImage:
          'radial-gradient(circle at 50% 18%, rgba(225, 6, 0, 0.16), transparent 45%), radial-gradient(circle at 50% 82%, rgba(212, 175, 55, 0.12), transparent 45%)',
      }}
    >
      {/* Safe Zone Container: strictly respects top: 220, bottom: 420, left: 80, right: 140 */}
      <div
        style={{
          position: 'absolute',
          left: SAFE_9X16.safe_box.x,
          top: SAFE_9X16.safe_box.y,
          width: SAFE_9X16.safe_box.width,
          height: SAFE_9X16.safe_box.height,
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
        }}
      >
        {/* Top Row: Badge + Watermark */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <div
            style={{
              backgroundColor: COLORS.red,
              color: COLORS.white,
              fontFamily: FONTS.display,
              fontSize: TYPE_SCALE.min1080p,
              fontWeight: 800,
              padding: '8px 20px',
              borderRadius: 8,
              letterSpacing: 1.5,
              textTransform: 'uppercase',
            }}
          >
            {accent_badge}
          </div>

          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: TYPE_SCALE.min1080p,
              fontWeight: 700,
              color: COLORS.muted,
            }}
          >
            {watermark}
          </div>
        </div>

        {/* Hook Banner */}
        <div
          style={{
            marginTop: 18,
            paddingBottom: 16,
            borderBottom: `4px solid ${COLORS.gold}`,
          }}
        >
          <div
            style={{
              fontFamily: FONTS.display,
              fontSize: 58,
              fontWeight: 800,
              lineHeight: 1.06,
              textTransform: 'uppercase',
              letterSpacing: 0.6,
              color: COLORS.white,
            }}
          >
            {hook_banner}
          </div>
        </div>

        {/* Framed Media Slot (or Editorial Fallback Card) */}
        <div
          style={{
            width: '100%',
            height: 520,
            marginTop: 22,
            borderRadius: 18,
            overflow: 'hidden',
            border: `2px solid ${COLORS.border}`,
            backgroundColor: COLORS.surface,
            position: 'relative',
            transform: `scale(${0.96 + 0.04 * cardReveal})`,
          }}
        >
          {media_type === 'video' && media_src ? (
            <OffthreadVideo
              src={media_src}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
              }}
            />
          ) : media_type === 'image' && media_src ? (
            <Img
              src={media_src}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                transform: `scale(${kenBurnsScale.toFixed(4)})`,
              }}
            />
          ) : (
            <div
              style={{
                width: '100%',
                height: '100%',
                padding: '36px 34px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                backgroundImage:
                  'linear-gradient(135deg, rgba(20, 24, 31, 1) 0%, rgba(11, 13, 16, 1) 100%)',
              }}
            >
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: TYPE_SCALE.min1080p,
                  color: COLORS.muted,
                  letterSpacing: 1,
                }}
              >
                {media_sublabel}
              </div>

              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 108,
                  fontWeight: 800,
                  color: COLORS.gold,
                  lineHeight: 1,
                  fontVariantNumeric: 'tabular-nums',
                  transform: `scale(${(0.95 + 0.05 * kenBurnsScale).toFixed(4)})`,
                  transformOrigin: 'left center',
                }}
              >
                {media_metric}
              </div>

              <div>
                <div
                  style={{
                    fontFamily: FONTS.display,
                    fontSize: 40,
                    fontWeight: 700,
                    color: COLORS.white,
                    lineHeight: 1.15,
                  }}
                >
                  {media_headline}
                </div>
                <div
                  style={{
                    width: '100%',
                    height: 10,
                    backgroundColor: COLORS.carbon,
                    borderRadius: 5,
                    marginTop: 18,
                    overflow: 'hidden',
                  }}
                >
                  <div
                    style={{
                      width: `${progressPct.toFixed(1)}%`,
                      height: '100%',
                      backgroundColor: COLORS.red,
                    }}
                  />
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Word-Level Kinetic Captions */}
        <div
          style={{
            minHeight: 270,
            marginTop: 22,
            display: 'flex',
            flexWrap: 'wrap',
            alignItems: 'center',
            justifyContent: 'center',
            alignContent: 'center',
            gap: 14,
            padding: '18px 14px',
            backgroundColor: 'rgba(20, 24, 31, 0.88)',
            border: `2px solid ${COLORS.border}`,
            borderRadius: 16,
          }}
        >
          {activeChunk.map((item, idx) => {
            const isActive = currentTime >= item.start && currentTime <= item.end;
            const wordPop = isActive
              ? spring({
                  frame: Math.max(0, Math.round((currentTime - item.start) * fps)),
                  fps,
                  config: { damping: 14, stiffness: 220 },
                })
              : 0;

            return (
              <span
                key={`${item.word}-${item.start}-${idx}`}
                style={{
                  fontFamily: FONTS.display,
                  fontSize: effectiveCaptionPx,
                  fontWeight: 800,
                  lineHeight: 1.12,
                  padding: '6px 16px',
                  borderRadius: 10,
                  backgroundColor: isActive ? COLORS.gold : 'transparent',
                  color: isActive ? COLORS.carbon : COLORS.white,
                  transform: isActive ? `scale(${(1 + 0.06 * wordPop).toFixed(3)})` : 'scale(1)',
                  display: 'inline-block',
                  textTransform: 'uppercase',
                }}
              >
                {item.word}
              </span>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};
