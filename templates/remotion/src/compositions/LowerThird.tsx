import React from 'react';
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { COLORS, FONTS, SAFE_16X9, TYPE_SCALE } from '../theme';
import { LowerThirdProps } from '../types';

export const LowerThird: React.FC<LowerThirdProps> = ({
  title,
  subtitle,
  tag,
  accent_color = COLORS.red,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const enterFrames = Math.min(18, Math.max(6, Math.floor(durationInFrames * 0.25)));
  const exitFrames = Math.min(16, Math.max(6, Math.floor(durationInFrames * 0.25)));
  const exitStart = Math.max(enterFrames + 4, durationInFrames - exitFrames);

  const enterSpring = spring({
    frame,
    fps,
    config: { damping: 16, stiffness: 150 },
  });

  const exitProgress = interpolate(frame, [exitStart, durationInFrames - 1], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const translateX =
    interpolate(enterSpring, [0, 1], [-120, 0]) +
    interpolate(exitProgress, [0, 1], [0, -140]);

  const opacity =
    interpolate(frame, [0, Math.min(8, enterFrames)], [0, 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    }) *
    interpolate(exitProgress, [0, 1], [1, 0], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });

  const barScaleY = interpolate(frame, [0, Math.min(12, enterFrames)], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: 'transparent',
        fontFamily: FONTS.body,
      }}
    >
      <div
        style={{
          position: 'absolute',
          left: SAFE_16X9.safe_box.x,
          bottom: SAFE_16X9.margin_y + 18,
          maxWidth: SAFE_16X9.safe_box.width - 120,
          transform: `translateX(${translateX.toFixed(1)}px)`,
          opacity,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'flex-start',
          gap: 10,
        }}
      >
        {tag ? (
          <div
            style={{
              backgroundColor: accent_color,
              color: accent_color === COLORS.gold ? COLORS.carbon : COLORS.white,
              fontFamily: FONTS.display,
              fontSize: TYPE_SCALE.min1080p,
              fontWeight: 800,
              padding: '4px 18px',
              borderRadius: 6,
              letterSpacing: 1.5,
              textTransform: 'uppercase',
            }}
          >
            {tag}
          </div>
        ) : null}

        <div
          style={{
            display: 'flex',
            alignItems: 'stretch',
            backgroundColor: 'rgba(11, 13, 16, 0.94)',
            border: `2px solid ${COLORS.border}`,
            borderRadius: 10,
            overflow: 'hidden',
            boxShadow: '0 14px 32px rgba(0, 0, 0, 0.55)',
          }}
        >
          <div
            style={{
              width: 10,
              backgroundColor: accent_color,
              transform: `scaleY(${barScaleY.toFixed(3)})`,
              transformOrigin: 'top',
            }}
          />
          <div
            style={{
              padding: '18px 34px 18px 26px',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'center',
            }}
          >
            <div
              style={{
                fontFamily: FONTS.display,
                fontSize: TYPE_SCALE.lowerThirdTitle,
                fontWeight: 800,
                color: COLORS.white,
                lineHeight: 1.1,
                letterSpacing: 0.4,
              }}
            >
              {title}
            </div>
            <div
              style={{
                fontFamily: FONTS.body,
                fontSize: TYPE_SCALE.lowerThirdSubtitle,
                fontWeight: 500,
                color: COLORS.muted,
                marginTop: 6,
                lineHeight: 1.2,
              }}
            >
              {subtitle}
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
