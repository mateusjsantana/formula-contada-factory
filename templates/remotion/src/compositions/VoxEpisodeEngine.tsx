import React from 'react';
import {
  AbsoluteFill,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { COLORS, FONTS } from '../theme';
import { clamp, easeOutCubic } from '../vox/voxUtils';

export type VoxTemplateId =
  | 'titlestack'
  | 'bigwords'
  | 'printcutaway'
  | 'topimages'
  | 'photo_sequence'
  | 'card_financeiro'
  | 'timeline';

export interface VoxImageItem {
  src: string;
  label?: string;
  credit?: string;
  focusY?: number;
}

export interface VoxTimelineItem {
  year: string;
  title: string;
  detail: string;
  highlight?: boolean;
}

export interface VoxSceneProps {
  scene_id: string;
  template_id: VoxTemplateId;
  duration_sec?: number;
  title?: string;
  subtitle?: string;
  eyebrow?: string;
  accent_color?: string;
  words?: string[];
  metric_value?: string;
  metric_label?: string;
  source_note?: string;
  images?: VoxImageItem[];
  timeline?: VoxTimelineItem[];
  bg_mode?: 'paper' | 'dark' | 'grid';
  lower_third?: {
    enabled: boolean;
    title: string;
    subtitle: string;
    start_offset_sec?: number;
    duration_sec?: number;
  };
}

const resolveAssetSrc = (src: string): string => {
  if (!src) return '';
  if (/^(https?:|data:|file:)/i.test(src)) return src;
  return staticFile(src.replace(/^\/+/, ''));
};

const BG_STYLES: Record<string, React.CSSProperties> = {
  paper: {
    backgroundColor: '#F3EFE6',
    color: '#141413',
  },
  dark: {
    backgroundColor: COLORS.carbon || '#0F0F10',
    color: '#F7F5F0',
  },
  grid: {
    backgroundColor: '#F2EEE5',
    color: '#141413',
    backgroundImage:
      'linear-gradient(rgba(20,20,19,0.08) 1px, transparent 1px), linear-gradient(90deg, rgba(20,20,19,0.08) 1px, transparent 1px)',
    backgroundSize: '48px 48px',
  },
};

const TitleStackScene: React.FC<VoxSceneProps> = ({
  eyebrow = 'DOSSIÊ F1',
  title = 'CUSTO REAL',
  subtitle = 'BASTIDORES',
  accent_color = '#E10600',
  bg_mode = 'dark',
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p1 = spring({ frame, fps, config: { damping: 16, stiffness: 120 } });
  const p2 = spring({ frame: frame - 6, fps, config: { damping: 14, stiffness: 110 } });
  const p3 = spring({ frame: frame - 12, fps, config: { damping: 18, stiffness: 120 } });

  return (
    <AbsoluteFill style={{ ...BG_STYLES[bg_mode], justifyContent: 'center', padding: '0 110px' }}>
      <div
        style={{
          fontFamily: FONTS.mono,
          fontSize: 36,
          letterSpacing: 6,
          textTransform: 'uppercase',
          opacity: p1,
          transform: `translateY(${interpolate(p1, [0, 1], [24, 0], clamp)}px)`,
        }}
      >
        {eyebrow}
      </div>
      <div
        style={{
          fontFamily: FONTS.display,
          fontSize: 168,
          lineHeight: 0.96,
          fontWeight: 900,
          textTransform: 'uppercase',
          color: accent_color,
          marginTop: 18,
          opacity: p2,
          transform: `scale(${interpolate(p2, [0, 1], [0.94, 1], clamp)})`,
          transformOrigin: 'left center',
          whiteSpace: 'nowrap',
        }}
      >
        {title}
      </div>
      <div
        style={{
          fontFamily: FONTS.mono,
          fontSize: 44,
          letterSpacing: 4,
          textTransform: 'uppercase',
          textAlign: 'right',
          marginTop: 22,
          opacity: p3,
          transform: `translateX(${interpolate(p3, [0, 1], [36, 0], clamp)}px)`,
        }}
      >
        {subtitle}
      </div>
    </AbsoluteFill>
  );
};

const BigWordsScene: React.FC<VoxSceneProps> = ({
  words = ['ZERO', 'RETORNO', 'FINANCEIRO'],
  accent_color = '#E10600',
  bg_mode = 'paper',
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const shown = words.slice(0, 3);
  const step = Math.max(12, Math.floor((durationInFrames * 0.72) / Math.max(1, shown.length)));

  return (
    <AbsoluteFill
      style={{
        ...BG_STYLES[bg_mode],
        justifyContent: 'center',
        alignItems: 'center',
        padding: '0 96px',
        gap: 18,
      }}
    >
      {shown.map((w, idx) => {
        const local = Math.max(0, frame - idx * step);
        const prog = easeOutCubic(local / 12);
        const isLast = idx === shown.length - 1;
        return (
          <div
            key={`${w}-${idx}`}
            style={{
              fontFamily: FONTS.display,
              fontSize: shown.length === 1 ? 180 : 128,
              fontWeight: 900,
              lineHeight: 0.95,
              textTransform: 'uppercase',
              letterSpacing: -2,
              color: isLast ? accent_color : BG_STYLES[bg_mode].color,
              opacity: prog,
              transform: `translateY(${interpolate(prog, [0, 1], [28, 0], clamp)}px)`,
              whiteSpace: 'nowrap',
            }}
          >
            {w}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const PrintCutawayScene: React.FC<VoxSceneProps> = ({
  eyebrow = 'DOCUMENTO',
  title = 'CONTRATO',
  subtitle = '',
  metric_value,
  accent_color = '#D92D20',
  images = [],
  source_note,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const reveal = easeOutCubic(frame / 18);
  const zoom = interpolate(frame, [0, durationInFrames], [1.0, 1.035], clamp);
  const mainImg = images[0];

  return (
    <AbsoluteFill style={{ ...BG_STYLES.grid, padding: '80px 96px', flexDirection: 'row', gap: 56, alignItems: 'center' }}>
      <div style={{ flex: 1.1, opacity: reveal, transform: `translateY(${interpolate(reveal, [0, 1], [20, 0], clamp)}px)` }}>
        <div style={{ fontFamily: FONTS.mono, fontSize: 24, letterSpacing: 4, color: '#1E40AF', textTransform: 'uppercase' }}>
          {eyebrow}
        </div>
        <div
          style={{
            fontFamily: FONTS.display,
            fontSize: 78,
            fontWeight: 900,
            lineHeight: 1.04,
            marginTop: 14,
            color: '#141413',
          }}
        >
          {title}
        </div>
        {metric_value ? (
          <div
            style={{
              display: 'inline-block',
              marginTop: 22,
              padding: '8px 22px',
              backgroundColor: accent_color,
              color: '#FFFFFF',
              fontFamily: FONTS.display,
              fontSize: 58,
              fontWeight: 900,
              whiteSpace: 'nowrap',
            }}
          >
            {metric_value}
          </div>
        ) : null}
        {subtitle ? (
          <div style={{ fontFamily: FONTS.body, fontSize: 32, lineHeight: 1.35, marginTop: 22, color: '#2F2E2B' }}>
            {subtitle}
          </div>
        ) : null}
        {source_note ? (
          <div style={{ fontFamily: FONTS.mono, fontSize: 20, marginTop: 28, color: '#5A5852' }}>
            {source_note}
          </div>
        ) : null}
      </div>

      <div
        style={{
          flex: 0.9,
          height: 760,
          borderRadius: 12,
          overflow: 'hidden',
          position: 'relative',
          border: '6px solid #1E40AF',
          boxShadow: '16px 16px 0px rgba(20,20,19,0.16)',
          backgroundColor: '#1A1A1A',
        }}
      >
        {mainImg?.src ? (
          <Img
            src={resolveAssetSrc(mainImg.src)}
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              objectPosition: `50% ${(mainImg.focusY ?? 0.35) * 100}%`,
              filter: 'grayscale(100%) contrast(1.12)',
              transform: `scale(${zoom})`,
            }}
          />
        ) : (
          <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', color: '#F3EFE6', fontFamily: FONTS.mono, fontSize: 26 }}>
            SEM IMAGEM
          </AbsoluteFill>
        )}
        {mainImg?.credit ? (
          <div
            style={{
              position: 'absolute',
              top: 16,
              right: 16,
              backgroundColor: 'rgba(15,15,16,0.78)',
              color: '#F3EFE6',
              fontFamily: FONTS.mono,
              fontSize: 18,
              padding: '6px 12px',
              borderRadius: 4,
            }}
          >
            {mainImg.credit}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

const TopImagesScene: React.FC<VoxSceneProps> = ({
  title = 'BASTIDORES',
  subtitle = '',
  images = [],
  bg_mode = 'paper',
  accent_color = '#E10600',
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const items = images.slice(0, 3);

  return (
    <AbsoluteFill style={{ ...BG_STYLES[bg_mode], padding: '68px 80px', justifyContent: 'space-between' }}>
      <div style={{ display: 'flex', gap: 28, height: 590 }}>
        {items.map((img, i) => {
          const p = spring({ frame: frame - i * 8, fps, config: { damping: 16, stiffness: 110 } });
          return (
            <div
              key={`${img.src}-${i}`}
              style={{
                flex: 1,
                borderRadius: 10,
                overflow: 'hidden',
                position: 'relative',
                opacity: p,
                transform: `translateY(${interpolate(p, [0, 1], [34, 0], clamp)}px)`,
                boxShadow: '0 14px 32px rgba(0,0,0,0.22)',
                backgroundColor: '#1E1E1E',
              }}
            >
              <Img
                src={resolveAssetSrc(img.src)}
                style={{
                  width: '100%',
                  height: '100%',
                  objectFit: 'cover',
                  objectPosition: `50% ${(img.focusY ?? 0.25) * 100}%`,
                }}
              />
              {img.credit ? (
                <div
                  style={{
                    position: 'absolute',
                    top: 12,
                    right: 12,
                    backgroundColor: 'rgba(0,0,0,0.72)',
                    color: '#FFFFFF',
                    fontFamily: FONTS.mono,
                    fontSize: 16,
                    padding: '4px 10px',
                    borderRadius: 4,
                  }}
                >
                  {img.credit}
                </div>
              ) : null}
              {img.label ? (
                <div
                  style={{
                    position: 'absolute',
                    bottom: 0,
                    left: 0,
                    right: 0,
                    padding: '44px 18px 16px',
                    background:
                      'linear-gradient(to top, rgba(10,12,16,0.96) 0%, rgba(10,12,16,0.88) 58%, rgba(10,12,16,0) 100%)',
                    color: '#FFFFFF',
                    fontFamily: FONTS.mono,
                    fontSize: 23,
                    fontWeight: 700,
                    letterSpacing: 0.5,
                    textTransform: 'uppercase',
                    textShadow: '0 2px 6px rgba(0,0,0,0.9)',
                  }}
                >
                  {img.label}
                </div>
              ) : null}
            </div>
          );
        })}
      </div>

      <div style={{ borderTop: `4px solid ${accent_color}`, paddingTop: 22 }}>
        <div
          style={{
            fontFamily: FONTS.mono,
            fontSize: 54,
            fontWeight: 700,
            letterSpacing: 1,
            textTransform: 'uppercase',
            whiteSpace: 'nowrap',
            overflow: 'hidden',
            textOverflow: 'ellipsis',
          }}
        >
          {title}
        </div>
        {subtitle ? (
          <div style={{ fontFamily: FONTS.mono, fontSize: 30, opacity: 0.78, marginTop: 8 }}>
            {subtitle}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

const PhotoSequenceScene: React.FC<VoxSceneProps> = ({
  title = '',
  images = [],
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const items = images.slice(0, 3);
  const segLen = Math.max(1, Math.floor(durationInFrames / Math.max(1, items.length)));
  const activeIdx = Math.min(items.length - 1, Math.floor(frame / segLen));
  const localFrame = frame - activeIdx * segLen;
  const current = items[activeIdx];
  const flashOpacity = localFrame < 6 ? interpolate(localFrame, [0, 6], [0.45, 0], clamp) : 0;
  const scale = interpolate(localFrame, [0, segLen], [1.0, 1.045], clamp);

  return (
    <AbsoluteFill style={{ ...BG_STYLES.dark, justifyContent: 'center', alignItems: 'center' }}>
      {current?.src ? (
        <Img
          src={resolveAssetSrc(current.src)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            objectPosition: `50% ${(current.focusY ?? 0.4) * 100}%`,
            transform: `scale(${scale})`,
          }}
        />
      ) : null}
      <AbsoluteFill
        style={{
          background: 'linear-gradient(180deg, rgba(0,0,0,0.52) 0%, rgba(0,0,0,0.08) 30%, rgba(0,0,0,0.68) 100%)',
        }}
      />
      {flashOpacity > 0 ? (
        <AbsoluteFill style={{ backgroundColor: '#FFFFFF', opacity: flashOpacity }} />
      ) : null}
      {current?.credit ? (
        <div
          style={{
            position: 'absolute',
            top: 32,
            right: 40,
            backgroundColor: 'rgba(10,10,11,0.82)',
            color: '#F7F5F0',
            fontFamily: FONTS.mono,
            fontSize: 22,
            padding: '8px 16px',
            borderRadius: 6,
            border: '1px solid rgba(255,255,255,0.2)',
          }}
        >
          {current.credit}
        </div>
      ) : null}
      {(current?.label || title) ? (
        <div
          style={{
            position: 'absolute',
            left: 64,
            bottom: 52,
            right: 64,
            fontFamily: FONTS.display,
            fontSize: 48,
            fontWeight: 800,
            color: '#FFFFFF',
            textTransform: 'uppercase',
            textShadow: '0 4px 20px rgba(0,0,0,0.75)',
            whiteSpace: 'nowrap',
          }}
        >
          {current?.label || title}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

const CardFinanceiroScene: React.FC<VoxSceneProps> = ({
  eyebrow = 'BALANÇO FINANCEIRO',
  title = 'INVESTIMENTO',
  metric_value = 'US$ 0M',
  metric_label = '',
  subtitle = '',
  source_note = '',
  accent_color = '#E5B84B',
}) => {
  const frame = useCurrentFrame();
  const prog = easeOutCubic(frame / 18);

  return (
    <AbsoluteFill style={{ ...BG_STYLES.dark, justifyContent: 'center', alignItems: 'center', padding: '0 120px' }}>
      <div
        style={{
          width: '100%',
          maxWidth: 1480,
          borderRadius: 18,
          padding: '72px 84px',
          backgroundColor: '#171719',
          border: '1px solid rgba(255,255,255,0.14)',
          boxShadow: '0 30px 70px rgba(0,0,0,0.45)',
          opacity: prog,
          transform: `translateY(${interpolate(prog, [0, 1], [28, 0], clamp)}px)`,
        }}
      >
        <div style={{ fontFamily: FONTS.mono, fontSize: 26, letterSpacing: 5, color: accent_color, textTransform: 'uppercase' }}>
          {eyebrow}
        </div>
        <div style={{ fontFamily: FONTS.display, fontSize: 58, fontWeight: 800, marginTop: 14, color: '#FFFFFF', whiteSpace: 'nowrap' }}>
          {title}
        </div>
        <div style={{ fontFamily: FONTS.display, fontSize: 152, fontWeight: 900, color: accent_color, lineHeight: 1.0, marginTop: 24, whiteSpace: 'nowrap' }}>
          {metric_value}
        </div>
        {metric_label ? (
          <div style={{ fontFamily: FONTS.mono, fontSize: 30, color: '#D4D0C8', marginTop: 12 }}>
            {metric_label}
          </div>
        ) : null}
        {subtitle ? (
          <div style={{ fontFamily: FONTS.body, fontSize: 32, color: '#EAE6DF', marginTop: 28, lineHeight: 1.35 }}>
            {subtitle}
          </div>
        ) : null}
        {source_note ? (
          <div style={{ fontFamily: FONTS.mono, fontSize: 20, color: '#9A968D', marginTop: 32 }}>
            {source_note}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

const TimelineScene: React.FC<VoxSceneProps> = ({
  title = 'LINHA DO TEMPO',
  timeline = [],
  accent_color = '#E10600',
  bg_mode = 'paper',
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const items = timeline.slice(0, 4);

  return (
    <AbsoluteFill style={{ ...BG_STYLES[bg_mode], padding: '90px 100px', justifyContent: 'center' }}>
      <div style={{ fontFamily: FONTS.display, fontSize: 64, fontWeight: 900, textTransform: 'uppercase', marginBottom: 60 }}>
        {title}
      </div>
      <div style={{ display: 'flex', gap: 36, alignItems: 'stretch' }}>
        {items.map((item, idx) => {
          const p = spring({ frame: frame - idx * 14, fps, config: { damping: 16, stiffness: 110 } });
          return (
            <div
              key={`${item.year}-${idx}`}
              style={{
                flex: 1,
                borderTop: `8px solid ${item.highlight ? accent_color : '#141413'}`,
                paddingTop: 22,
                opacity: p,
                transform: `translateY(${interpolate(p, [0, 1], [26, 0], clamp)}px)`,
              }}
            >
              <div style={{ fontFamily: FONTS.display, fontSize: 56, fontWeight: 900, color: item.highlight ? accent_color : undefined }}>
                {item.year}
              </div>
              <div style={{ fontFamily: FONTS.display, fontSize: 30, fontWeight: 700, marginTop: 10 }}>
                {item.title}
              </div>
              <div style={{ fontFamily: FONTS.body, fontSize: 24, opacity: 0.84, marginTop: 10, lineHeight: 1.35 }}>
                {item.detail}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const VoxEpisodeEngine: React.FC<VoxSceneProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const renderBody = () => {
    switch (props.template_id) {
      case 'titlestack':
        return <TitleStackScene {...props} />;
      case 'bigwords':
        return <BigWordsScene {...props} />;
      case 'printcutaway':
        return <PrintCutawayScene {...props} />;
      case 'topimages':
        return <TopImagesScene {...props} />;
      case 'photo_sequence':
        return <PhotoSequenceScene {...props} />;
      case 'card_financeiro':
        return <CardFinanceiroScene {...props} />;
      case 'timeline':
        return <TimelineScene {...props} />;
      default:
        return <TitleStackScene {...props} />;
    }
  };

  const lt = props.lower_third;
  const ltStart = Math.round((lt?.start_offset_sec ?? 0.5) * fps);
  const ltEnd = ltStart + Math.round((lt?.duration_sec ?? 4) * fps);
  const showLt = Boolean(lt?.enabled && frame >= ltStart && frame <= ltEnd);

  return (
    <AbsoluteFill>
      {renderBody()}
      {showLt && lt ? (
        <div
          style={{
            position: 'absolute',
            left: 64,
            bottom: 48,
            backgroundColor: 'rgba(15,15,16,0.9)',
            borderLeft: `6px solid ${props.accent_color || '#E10600'}`,
            padding: '14px 24px',
            color: '#FFFFFF',
          }}
        >
          <div style={{ fontFamily: FONTS.display, fontSize: 30, fontWeight: 800, whiteSpace: 'nowrap' }}>
            {lt.title}
          </div>
          <div style={{ fontFamily: FONTS.mono, fontSize: 20, opacity: 0.85, marginTop: 4 }}>
            {lt.subtitle}
          </div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
