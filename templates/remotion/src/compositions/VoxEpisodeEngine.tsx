import React from 'react';
import {
  AbsoluteFill,
  Img,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { FONTS } from '../theme';
import { at, clamp, ease, follow, logScale, mix, settle } from '../cinetic/motion';
import { Camera, drift } from '../cinetic/camera';
import { BarReveal, Marker, Odometer, RiseWords, Scramble } from '../cinetic/type';
import { CuttingMat, GhostWord, PaperGrid, TelemetryGrid } from '../cinetic/grounds';
import {
  LightSweep,
  PenMarks,
  PhotoDevelop,
  SceneTransitionWrapper,
  type PenMarkSpec,
  type TransitionKind,
} from '../cinetic/fx';
import {
  AnimatedBarRace,
  DonutSplit,
  StatTelemetryGrid,
  ValuationCurve,
  type BarItem,
  type CurvePoint,
  type DonutSegment,
  type StatTelemetryItem,
} from '../cinetic/charts';

export type VoxTemplateId =
  | 'titlestack'
  | 'bigwords'
  | 'printcutaway'
  | 'topimages'
  | 'photo_sequence'
  | 'card_financeiro'
  | 'timeline'
  | 'bar_compare'
  | 'donut_split'
  | 'growth_curve'
  | 'hero_plate';

export interface VoxImageItem {
  src: string;
  label?: string;
  credit?: string;
  focusY?: number;
  at_sec?: number;
}

export interface VoxTimelineItem {
  year: string;
  title: string;
  detail: string;
  highlight?: boolean;
  at_sec?: number;
}

export interface VoxOdometerSpec {
  value: number;
  from?: number;
  prefix?: string;
  suffix?: string;
  decimals?: number;
  start_sec?: number;
  dur_sec?: number;
}

export interface VoxSubMetric {
  label: string;
  value_text: string;
  value_num: number;
  max_num: number;
  color?: string;
  at_sec?: number;
}

export interface VoxDonutCard {
  title: string;
  value: string;
  detail?: string;
  at_sec?: number;
  highlight?: boolean;
}

export interface VoxInsightPill {
  label: string;
  value: string;
  sublabel?: string;
  color?: string;
  at_sec?: number;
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
  bg_image?: string;
  bg_video?: string;
  bg_video_start_sec?: number;
  bg_video_scrim?: number;
  bg_video_credit?: string;
  ghost_word?: string;
  beat_times_sec?: number[];
  odometer?: VoxOdometerSpec;
  pen_marks?: PenMarkSpec[];
  transition_in?: TransitionKind;
  transition_out?: TransitionKind;
  marker_phrase?: string;
  secondary_badge?: string;
  secondary_badge_at_sec?: number;
  bars?: BarItem[];
  bar_max?: number;
  diverging?: boolean;
  top_badge?: string;
  top_badge_at_sec?: number;
  segments?: DonutSegment[];
  center_value?: number;
  center_prefix?: string;
  center_suffix?: string;
  center_decimals?: number;
  center_label?: string;
  cards?: VoxDonutCard[];
  curve_points?: CurvePoint[];
  insights?: VoxInsightPill[];
  stats?: StatTelemetryItem[];
  sub_metrics?: VoxSubMetric[];
  cta_duel?: boolean;
  cta_prompt?: string;
  cta_at_sec?: number;
  cta_left_sub?: string;
  cta_right_sub?: string;
  hero_layout?: 'headline_bottom' | 'paper_stat_right' | 'portrait_badge_bottom';
  hero_stat?: string;
  hero_stat_value?: number;
  hero_stat_prefix?: string;
  hero_stat_suffix?: string;
  hero_box_text?: string;
  hero_badge?: string;
  hero_badge_at_sec?: number;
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

/** Fullscreen muted real B-roll video backdrop with dark editorial scrim + subtle CC credit tag. */
const VideoBackdrop: React.FC<{
  src: string;
  startSec?: number;
  scrim?: number;
  credit?: string;
  children?: React.ReactNode;
}> = ({ src, startSec = 0, scrim = 0.56, credit, children }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: '#0A0B0E', overflow: 'hidden' }}>
      <OffthreadVideo
        src={resolveAssetSrc(src)}
        startFrom={Math.max(0, Math.round(startSec * fps))}
        muted
        style={{
          position: 'absolute',
          inset: 0,
          width: '100%',
          height: '100%',
          objectFit: 'cover',
        }}
      />
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: `radial-gradient(ellipse 90% 85% at 50% 50%, rgba(10,11,14,${Math.max(0.12, scrim - 0.14).toFixed(2)}) 0%, rgba(10,11,14,${Math.min(0.88, scrim + 0.18).toFixed(2)}) 100%)`,
          pointerEvents: 'none',
        }}
      />
      {credit ? (
        <div
          style={{
            position: 'absolute',
            top: 22,
            right: 28,
            fontFamily: FONTS.mono,
            fontSize: 16,
            letterSpacing: '0.04em',
            color: 'rgba(255,255,255,0.72)',
            backgroundColor: 'rgba(0,0,0,0.45)',
            padding: '5px 12px',
            borderRadius: 4,
            zIndex: 40,
            pointerEvents: 'none',
          }}
        >
          {credit}
        </div>
      ) : null}
      {children}
    </AbsoluteFill>
  );
};

/** 1. TitleStack — Opening/hook with bg parallax, Scramble eyebrow, BarReveal/Odometer hero, PenMarks. */
const TitleStackScene: React.FC<VoxSceneProps> = ({
  eyebrow = 'DOSSIÊ F1',
  title = 'CUSTO REAL',
  subtitle = 'BASTIDORES',
  accent_color = '#E10600',
  bg_mode = 'dark',
  bg_image,
  ghost_word,
  odometer,
  pen_marks = [],
  beat_times_sec = [],
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const d = drift(frame, durationInFrames, 0.05, 0.9);
  const b2 = Math.round((beat_times_sec[1] ?? 1.2) * fps);
  const b3 = Math.round((beat_times_sec[2] ?? 2.6) * fps);
  const isDark = bg_mode === 'dark';
  const ink = isDark ? '#F7F5F0' : '#141413';

  const content = (
    <Camera
      cam={{
        zoom: logScale(1.1, 1.0, at(frame, 0, 26, ease.expoOut)) * d.zoom,
        rx: mix(at(frame, 0, 24, ease.expoOut), 6, 0) + d.rx,
        ry: d.ry,
      }}
    >
      {bg_image ? (
        <AbsoluteFill style={{ opacity: isDark ? 0.24 : 0.14 }}>
          <PhotoDevelop src={bg_image} focusY={0.18} zoomFrom={1.04} zoomTo={1.12} panX={[0, -28]} monochrome />
          <AbsoluteFill
            style={{
              background: isDark
                ? 'linear-gradient(95deg, rgba(12,13,16,0.92) 0%, rgba(12,13,16,0.68) 55%, rgba(12,13,16,0.88) 100%)'
                : 'linear-gradient(95deg, rgba(243,239,230,0.92) 0%, rgba(243,239,230,0.72) 100%)',
            }}
          />
        </AbsoluteFill>
      ) : null}

      <AbsoluteFill style={{ justifyContent: 'center', padding: '0 116px' }}>
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 14,
            fontFamily: FONTS.mono,
            fontSize: 30,
            letterSpacing: 5,
            textTransform: 'uppercase',
            color: isDark ? '#E5B84B' : '#1E40AF',
          }}
        >
          <span
            style={{
              width: 44 * at(frame, 0, 14, ease.expoOut),
              height: 4,
              backgroundColor: accent_color,
              display: 'inline-block',
            }}
          />
          <Scramble text={eyebrow} start={2} per={0.7} flicker={5} />
        </div>

        <div style={{ marginTop: 22 }}>
          {odometer ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
              <Odometer
                value={odometer.value}
                from={odometer.from ?? 0}
                start={Math.round((odometer.start_sec ?? 0.35) * fps)}
                dur={Math.round((odometer.dur_sec ?? 1.2) * fps)}
                prefix={odometer.prefix ?? ''}
                suffix={odometer.suffix ?? ''}
                decimals={odometer.decimals ?? 0}
                style={{
                  fontFamily: FONTS.display,
                  fontSize: 162,
                  fontWeight: 900,
                  lineHeight: 0.96,
                  color: accent_color,
                  letterSpacing: -3,
                  whiteSpace: 'nowrap',
                  textShadow: '0 8px 36px rgba(0,0,0,0.45)',
                }}
              />
              <div
                style={{
                  width: 680 * at(frame, b2 - 6, 18, ease.expoOut),
                  height: 8,
                  backgroundColor: '#E5B84B',
                  borderRadius: 4,
                }}
              />
            </div>
          ) : (
            <BarReveal
              lines={[title]}
              barIdx={0}
              start={6}
              fontSize={138}
              fontFamily={FONTS.display}
              color={ink}
              barColor={accent_color}
              barInk="#FFFFFF"
              align="left"
            />
          )}
        </div>

        <div style={{ marginTop: 32, maxWidth: 1480 }}>
          <RiseWords
            text={subtitle}
            start={b2 > 18 ? 14 : b2}
            gap={2.5}
            dur={14}
            align="left"
            style={{
              fontFamily: FONTS.mono,
              fontSize: 40,
              letterSpacing: 3,
              textTransform: 'uppercase',
              color: ink,
            }}
          />
        </div>

        {title && odometer ? (
          <div style={{ marginTop: 22 }}>
            <RiseWords
              text={title}
              start={b3}
              gap={3}
              dur={14}
              accentColor="#E5B84B"
              style={{
                fontFamily: FONTS.display,
                fontSize: 52,
                fontWeight: 800,
                color: isDark ? '#D4D0C8' : '#2F2E2B',
                letterSpacing: 2,
                textTransform: 'uppercase',
              }}
            />
          </div>
        ) : null}
      </AbsoluteFill>

      <PenMarks marks={pen_marks} defaultColor="#E5B84B" defaultWidth={7} />
    </Camera>
  );

  return isDark ? (
    <TelemetryGrid accentColor={accent_color} ghostWord={ghost_word} fontFamily={FONTS.display}>
      {content}
    </TelemetryGrid>
  ) : (
    <PaperGrid accentColor={accent_color} ghostWord={ghost_word} fontFamily={FONTS.display}>
      {content}
    </PaperGrid>
  );
};

/** 2. BigWords — Kinetic BarReveal + GhostWord + optional CTA split duel (gold vs red). */
const BigWordsScene: React.FC<VoxSceneProps> = ({
  words = ['ZERO', 'RETORNO', 'FINANCEIRO'],
  accent_color = '#E10600',
  bg_mode = 'paper',
  bg_video,
  bg_video_start_sec,
  bg_video_scrim,
  bg_video_credit,
  ghost_word,
  beat_times_sec = [],
  pen_marks = [],
  cta_duel = false,
  cta_prompt = 'COMENTA AQUI EMBAIXO',
  cta_at_sec = 9.0,
  cta_left_sub = 'GESTÃO GENIAL',
  cta_right_sub = 'SALÁRIO INJUSTO',
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const isDark = bg_mode === 'dark' || Boolean(bg_video);
  const ink = isDark ? '#F7F5F0' : '#141413';

  if (cta_duel) {
    const leftAt = Math.round((beat_times_sec[0] ?? 1.8) * fps);
    const rightAt = Math.round((beat_times_sec[1] ?? 5.5) * fps);
    const ctaAt = Math.round(cta_at_sec * fps);
    const pL = settle(frame, leftAt, 7);
    const pR = settle(frame, rightAt, 7);
    const pCta = settle(frame, ctaAt, 6);
    const d = drift(frame, durationInFrames, 0.04, 0.6);

    return (
      <TelemetryGrid accentColor="#E5B84B" ghostWord={ghost_word ?? 'DECIDA'} fontFamily={FONTS.display}>
        <Camera cam={{ zoom: d.zoom, ry: d.ry }}>
          <AbsoluteFill style={{ flexDirection: 'row', alignItems: 'center' }}>
            {/* Left Gold Side */}
            <div
              style={{
                flex: 1,
                height: '100%',
                background: 'linear-gradient(135deg, rgba(229,184,75,0.22) 0%, rgba(12,13,16,0.05) 100%)',
                borderRight: '3px solid rgba(255,255,255,0.14)',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'center',
                alignItems: 'center',
                padding: '0 60px',
                transform: `translateX(${((1 - pL) * -90).toFixed(1)}px)`,
                opacity: Math.max(0.18, pL),
              }}
            >
              <div style={{ fontFamily: FONTS.mono, fontSize: 26, letterSpacing: 4, color: '#E5B84B', marginBottom: 18 }}>
                {cta_left_sub}
              </div>
              <div style={{ fontFamily: FONTS.display, fontSize: 132, fontWeight: 900, color: '#E5B84B', lineHeight: 0.95 }}>
                {words[0] ?? 'GÊNIO'}
              </div>
            </div>

            {/* Center VS medallion */}
            <div
              style={{
                position: 'absolute',
                left: '50%',
                top: '46%',
                transform: `translate(-50%, -50%) scale(${mix(at(frame, 8, 12, ease.snap), 0.5, 1).toFixed(3)})`,
                width: 96,
                height: 96,
                borderRadius: '50%',
                backgroundColor: '#0C0D10',
                border: '4px solid #FFFFFF',
                display: 'flex',
                justifyContent: 'center',
                alignItems: 'center',
                fontFamily: FONTS.mono,
                fontSize: 32,
                fontWeight: 700,
                color: '#FFFFFF',
                zIndex: 10,
              }}
            >
              {words[1] ?? 'OU'}
            </div>

            {/* Right Red Side */}
            <div
              style={{
                flex: 1,
                height: '100%',
                background: 'linear-gradient(225deg, rgba(225,6,0,0.24) 0%, rgba(12,13,16,0.05) 100%)',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'center',
                alignItems: 'center',
                padding: '0 60px',
                transform: `translateX(${((1 - pR) * 90).toFixed(1)}px)`,
                opacity: Math.max(0.18, pR),
              }}
            >
              <div style={{ fontFamily: FONTS.mono, fontSize: 26, letterSpacing: 4, color: '#FF5A52', marginBottom: 18 }}>
                {cta_right_sub}
              </div>
              <div style={{ fontFamily: FONTS.display, fontSize: 122, fontWeight: 900, color: '#FF5A52', lineHeight: 0.95 }}>
                {words[2] ?? 'INJUSTO?'}
              </div>
            </div>
          </AbsoluteFill>

          {/* Bottom CTA pill */}
          <div
            style={{
              position: 'absolute',
              left: '50%',
              bottom: 92,
              transform: `translate(-50%, ${((1 - pCta) * 40).toFixed(1)}px) scale(${mix(pCta, 0.9, 1).toFixed(3)})`,
              opacity: pCta,
              backgroundColor: '#E5B84B',
              color: '#0C0D10',
              fontFamily: FONTS.display,
              fontSize: 38,
              fontWeight: 900,
              letterSpacing: 2,
              padding: '20px 54px',
              borderRadius: 14,
              boxShadow: '0 16px 40px rgba(0,0,0,0.55)',
              overflow: 'hidden',
              whiteSpace: 'nowrap',
            }}
          >
            <LightSweep start={ctaAt + 8} dur={20} opacity={0.35} />
            {cta_prompt}
          </div>
        </Camera>
      </TelemetryGrid>
    );
  }

  const shown = words.slice(0, 3);
  const beatStarts = shown.map((_, i) =>
    beat_times_sec[i] !== undefined
      ? Math.round(beat_times_sec[i] * fps)
      : Math.round((durationInFrames * 0.65 * i) / Math.max(1, shown.length)) + 4,
  );
  const d = drift(frame, durationInFrames, 0.045, 0.65);

  const body = (
    <Camera cam={{ zoom: d.zoom, ry: d.ry, rx: d.rx }}>
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', padding: '0 110px' }}>
        <BarReveal
          lines={shown}
          barIdx={shown.length - 1}
          beatStarts={beatStarts}
          fontSize={shown.some((s) => s.length > 15) ? 92 : 114}
          fontFamily={FONTS.display}
          color={ink}
          barColor={accent_color}
          barInk="#FFFFFF"
          align="center"
        />
      </AbsoluteFill>
      <PenMarks marks={pen_marks} defaultColor={accent_color} defaultWidth={7} />
    </Camera>
  );

  if (bg_video) {
    return (
      <VideoBackdrop src={bg_video} startSec={bg_video_start_sec} scrim={bg_video_scrim ?? 0.48} credit={bg_video_credit}>
        {body}
      </VideoBackdrop>
    );
  }

  return isDark ? (
    <TelemetryGrid accentColor={accent_color} ghostWord={ghost_word ?? shown[0]} fontFamily={FONTS.display}>
      {body}
    </TelemetryGrid>
  ) : (
    <PaperGrid accentColor={accent_color} ghostWord={ghost_word ?? shown[0]} fontFamily={FONTS.display}>
      {body}
    </PaperGrid>
  );
};

/** 3. PrintCutaway — Moving CuttingMat tabletop, Scramble eyebrow, Odometer badge, PhotoDevelop & PenMarks. */
const PrintCutawayScene: React.FC<VoxSceneProps> = ({
  eyebrow = 'DOCUMENTO',
  title = 'CONTRATO',
  subtitle = '',
  metric_value,
  odometer,
  accent_color = '#D92D20',
  images = [],
  source_note,
  marker_phrase,
  secondary_badge,
  secondary_badge_at_sec,
  pen_marks = [],
  beat_times_sec = [],
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const d = drift(frame, durationInFrames, 0.032, 0.45);
  const mainImg = images[0];
  const cardIn = settle(frame, 4, 8);
  const badgeIn = settle(frame, Math.round((beat_times_sec[1] ?? 0.9) * fps), 6);
  const secIn = secondary_badge ? settle(frame, Math.round((secondary_badge_at_sec ?? 5.5) * fps), 7) : 0;

  return (
    <CuttingMat mode="paper" accentColor="#1E40AF">
      <Camera cam={{ zoom: d.zoom, rx: mix(at(frame, 0, 22, ease.expoOut), 4, 0) + d.rx, ry: d.ry }}>
        <AbsoluteFill style={{ padding: '78px 94px', flexDirection: 'row', gap: 58, alignItems: 'center' }}>
          {/* Left editorial dossier column */}
          <div style={{ flex: 1.08, minWidth: 0 }}>
            <div style={{ fontFamily: FONTS.mono, fontSize: 23, letterSpacing: 4, color: '#1E40AF', textTransform: 'uppercase', fontWeight: 700 }}>
              <Scramble text={eyebrow} start={2} per={0.6} flicker={5} />
            </div>

            <div style={{ marginTop: 14 }}>
              <RiseWords
                text={title}
                start={4}
                gap={2.5}
                dur={13}
                style={{
                  fontFamily: FONTS.display,
                  fontSize: 76,
                  fontWeight: 900,
                  lineHeight: 1.02,
                  color: '#141413',
                }}
              />
            </div>

            {odometer || metric_value ? (
              <div
                style={{
                  position: 'relative',
                  display: 'inline-block',
                  marginTop: 26,
                  padding: '12px 26px',
                  backgroundColor: accent_color,
                  color: '#FFFFFF',
                  borderRadius: 6,
                  overflow: 'hidden',
                  boxShadow: '8px 8px 0px rgba(20,20,19,0.22)',
                  opacity: badgeIn,
                  transform: `translateY(${((1 - badgeIn) * 24).toFixed(1)}px) scale(${mix(badgeIn, 0.92, 1).toFixed(3)})`,
                }}
              >
                <LightSweep start={Math.round((beat_times_sec[1] ?? 0.9) * fps) + 8} dur={20} opacity={0.30} />
                {odometer ? (
                  <Odometer
                    value={odometer.value}
                    from={odometer.from ?? 0}
                    start={Math.round((odometer.start_sec ?? 0.9) * fps)}
                    dur={Math.round((odometer.dur_sec ?? 1.1) * fps)}
                    prefix={odometer.prefix ?? ''}
                    suffix={odometer.suffix ?? ''}
                    decimals={odometer.decimals ?? 0}
                    style={{ fontFamily: FONTS.display, fontSize: 60, fontWeight: 900, whiteSpace: 'nowrap' }}
                  />
                ) : (
                  <span style={{ fontFamily: FONTS.display, fontSize: 58, fontWeight: 900, whiteSpace: 'nowrap' }}>
                    {metric_value}
                  </span>
                )}
              </div>
            ) : null}

            {subtitle ? (
              <div style={{ fontFamily: FONTS.body, fontSize: 32, lineHeight: 1.38, marginTop: 26, color: '#262420' }}>
                {marker_phrase && subtitle.includes(marker_phrase) ? (
                  <>
                    {subtitle.split(marker_phrase)[0]}
                    <Marker start={Math.round((beat_times_sec[2] ?? 2.2) * fps)} dur={16} color="#E5B84B" textColor="#141413">
                      {marker_phrase}
                    </Marker>
                    {subtitle.split(marker_phrase).slice(1).join(marker_phrase)}
                  </>
                ) : (
                  subtitle
                )}
              </div>
            ) : null}

            {secondary_badge ? (
              <div
                style={{
                  display: 'inline-block',
                  marginTop: 22,
                  padding: '10px 20px',
                  borderLeft: '6px solid #1E40AF',
                  backgroundColor: 'rgba(20,20,19,0.08)',
                  fontFamily: FONTS.mono,
                  fontSize: 24,
                  fontWeight: 700,
                  color: '#141413',
                  opacity: secIn,
                  transform: `translateX(${((1 - secIn) * -32).toFixed(1)}px)`,
                }}
              >
                {secondary_badge}
              </div>
            ) : null}

            {source_note ? (
              <div style={{ fontFamily: FONTS.mono, fontSize: 20, marginTop: 28, color: '#4A4842', fontWeight: 600 }}>
                {source_note}
              </div>
            ) : null}
          </div>

          {/* Right framed photo developing from monochrome archival print */}
          <div
            style={{
              flex: 0.92,
              height: 760,
              borderRadius: 12,
              overflow: 'hidden',
              position: 'relative',
              border: '6px solid #1E40AF',
              boxShadow: '18px 18px 0px rgba(20,20,19,0.18)',
              backgroundColor: '#1A1A1A',
              opacity: cardIn,
              transform: `translateY(${((1 - cardIn) * 44).toFixed(1)}px) rotate(${mix(cardIn, 3.2, 0.4).toFixed(2)}deg)`,
            }}
          >
            {mainImg?.src ? (
              <PhotoDevelop
                src={mainImg.src}
                focusY={mainImg.focusY ?? 0.25}
                zoomFrom={1.0}
                zoomTo={1.07}
                panX={[0, -18]}
                developFrames={30}
              />
            ) : (
              <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', color: '#F3EFE6', fontFamily: FONTS.mono, fontSize: 26 }}>
                SEM IMAGEM
              </AbsoluteFill>
            )}
            <LightSweep start={14} dur={24} opacity={0.18} />
            {mainImg?.credit ? (
              <div
                style={{
                  position: 'absolute',
                  top: 16,
                  right: 16,
                  backgroundColor: 'rgba(10,12,16,0.82)',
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

        <PenMarks marks={pen_marks} defaultColor="#1E40AF" defaultWidth={6} />
      </Camera>
    </CuttingMat>
  );
};

/** 4. TopImages — Multi-beat active-card spotlight + gentle camera follow + high-contrast scrim. */
const TopImagesScene: React.FC<VoxSceneProps> = ({
  title = 'BASTIDORES',
  subtitle = '',
  images = [],
  bg_mode = 'paper',
  accent_color = '#E10600',
  beat_times_sec = [],
  pen_marks = [],
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const items = images.slice(0, 3);
  const isDark = bg_mode === 'dark';

  // Determine which card is spotlighted at this exact frame
  const beats = items.map((img, i) =>
    Math.round((img.at_sec ?? beat_times_sec[i] ?? (i * durationInFrames) / (items.length * fps)) * fps),
  );
  let activeIdx = 0;
  for (let i = 0; i < beats.length; i++) {
    if (frame >= beats[i]) activeIdx = i;
  }

  // Smooth horizontal camera pan following spotlight card
  const panTargets: Array<[number, number]> =
    items.length === 3
      ? [
          [0, -24],
          [beats[1] ?? 90, 0],
          [beats[2] ?? 180, 24],
        ]
      : [
          [0, -16],
          [beats[1] ?? 90, 16],
        ];
  const camX = follow(frame, panTargets, 14);
  const d = drift(frame, durationInFrames, 0.03, 0.4);
  const lineGrow = at(frame, 8, 24, ease.expoOut);

  const body = (
    <Camera cam={{ x: camX, zoom: d.zoom, rx: d.rx, ry: d.ry }}>
      <AbsoluteFill style={{ padding: '68px 80px', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', gap: 30, height: 610, alignItems: 'stretch' }}>
          {items.map((img, i) => {
            const p = settle(frame, Math.max(0, i * 6), 8);
            const isActive = i === activeIdx;
            const activeBoost = follow(
              frame,
              [
                [0, i === 0 ? 1 : 0],
                ...(beats[i] > 0 ? [[beats[i], 1] as const] : []),
                ...(beats[i + 1] !== undefined ? [[beats[i + 1], 0] as const] : []),
              ],
              7,
            );
            const cardScale = mix(activeBoost, 0.96, 1.03);
            const cardOpacity = p * mix(activeBoost, 0.72, 1.0);

            return (
              <div
                key={`${img.src}-${i}`}
                style={{
                  flex: 1,
                  borderRadius: 12,
                  overflow: 'hidden',
                  position: 'relative',
                  opacity: cardOpacity,
                  transform: `translateY(${((1 - p) * 42).toFixed(1)}px) scale(${cardScale.toFixed(4)})`,
                  boxShadow: isActive
                    ? `0 22px 46px rgba(0,0,0,0.34), 0 0 0 5px ${accent_color}`
                    : '0 14px 28px rgba(0,0,0,0.20)',
                  backgroundColor: '#1E1E1E',
                  zIndex: isActive ? 5 : 1,
                }}
              >
                <PhotoDevelop
                  src={img.src}
                  focusY={img.focusY ?? 0.22}
                  zoomFrom={1.0}
                  zoomTo={1.06}
                  panX={[i % 2 === 0 ? -8 : 8, i % 2 === 0 ? 8 : -8]}
                  developFrames={22}
                />
                {isActive ? <LightSweep start={beats[i]} dur={22} opacity={0.20} /> : null}
                {img.credit ? (
                  <div
                    style={{
                      position: 'absolute',
                      top: 12,
                      right: 12,
                      backgroundColor: 'rgba(0,0,0,0.78)',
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
                      padding: '48px 18px 16px',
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

        <div style={{ position: 'relative', paddingTop: 22 }}>
          <div
            style={{
              position: 'absolute',
              top: 0,
              left: 0,
              height: 5,
              width: `${(lineGrow * 100).toFixed(2)}%`,
              backgroundColor: accent_color,
            }}
          />
          <RiseWords
            text={title}
            start={6}
            gap={2}
            dur={13}
            style={{
              fontFamily: FONTS.mono,
              fontSize: 50,
              fontWeight: 700,
              letterSpacing: 1,
              textTransform: 'uppercase',
              color: isDark ? '#F7F5F0' : '#141413',
            }}
          />
          {subtitle ? (
            <div style={{ fontFamily: FONTS.mono, fontSize: 28, opacity: 0.84, marginTop: 8, color: isDark ? '#D4D0C8' : '#2E2C28' }}>
              {subtitle}
            </div>
          ) : null}
        </div>
      </AbsoluteFill>
      <PenMarks marks={pen_marks} defaultColor={accent_color} defaultWidth={6} />
    </Camera>
  );

  return isDark ? (
    <TelemetryGrid accentColor={accent_color}>{body}</TelemetryGrid>
  ) : (
    <PaperGrid accentColor={accent_color}>{body}</PaperGrid>
  );
};

/** 5. PhotoSequence — Full-bleed action photos with whip cuts, Ken Burns, credits & optional live Telemetry HUD. */
const PhotoSequenceScene: React.FC<VoxSceneProps> = ({
  title = '',
  images = [],
  stats = [],
  accent_color = '#E5B84B',
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const items = images.slice(0, 3);
  const segLen = Math.max(1, Math.floor(durationInFrames / Math.max(1, items.length)));
  let activeIdx = Math.min(items.length - 1, Math.floor(frame / segLen));
  // Honor explicit per-photo at_sec cues when provided
  if (items.some((x) => x.at_sec !== undefined)) {
    activeIdx = 0;
    for (let i = 0; i < items.length; i++) {
      if (frame >= Math.round((items[i].at_sec ?? (i * segLen) / fps) * fps)) activeIdx = i;
    }
  }
  const activeStartF =
    items[activeIdx]?.at_sec !== undefined
      ? Math.round((items[activeIdx].at_sec ?? 0) * fps)
      : activeIdx * segLen;
  const localF = Math.max(0, frame - activeStartF);
  const current = items[activeIdx];
  const nextStart =
    items[activeIdx + 1]?.at_sec !== undefined
      ? Math.round((items[activeIdx + 1].at_sec ?? 0) * fps)
      : (activeIdx + 1) * segLen;
  const activeDur = Math.max(24, nextStart - activeStartF);
  const scale = logScale(1.0, 1.07, clamp(localF / activeDur));
  const panX = mix(clamp(localF / activeDur), activeIdx % 2 === 0 ? -18 : 18, activeIdx % 2 === 0 ? 18 : -18);
  const cutIn = at(localF, 0, 10, ease.expoOut);

  return (
    <AbsoluteFill style={{ backgroundColor: '#0C0D10', overflow: 'hidden' }}>
      {current?.src ? (
        <Img
          src={resolveAssetSrc(current.src)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            objectPosition: `50% ${(current.focusY ?? 0.42) * 100}%`,
            transform: `translate3d(${panX.toFixed(2)}px, 0, 0) scale(${(scale * logScale(1.08, 1.0, cutIn)).toFixed(4)})`,
          }}
        />
      ) : null}

      {/* Editorial readability scrim */}
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(180deg, rgba(8,10,14,0.62) 0%, rgba(8,10,14,0.12) 32%, rgba(8,10,14,0.34) 60%, rgba(8,10,14,0.88) 100%)',
        }}
      />

      {/* Crisp shutter accent bar flash on photo cuts */}
      {localF < 8 ? (
        <div
          style={{
            position: 'absolute',
            top: 0,
            bottom: 0,
            left: `${(cutIn * 100).toFixed(2)}%`,
            width: 8,
            backgroundColor: accent_color,
            opacity: 1 - cutIn,
            zIndex: 25,
          }}
        />
      ) : null}

      {/* Top left sequence pill indicator */}
      <div
        style={{
          position: 'absolute',
          top: 32,
          left: 44,
          display: 'flex',
          alignItems: 'center',
          gap: 10,
          backgroundColor: 'rgba(10,12,16,0.78)',
          padding: '8px 16px',
          borderRadius: 6,
          border: '1px solid rgba(255,255,255,0.2)',
        }}
      >
        {items.map((_, i) => (
          <div
            key={i}
            style={{
              width: i === activeIdx ? 34 : 12,
              height: 6,
              borderRadius: 3,
              backgroundColor: i === activeIdx ? accent_color : 'rgba(255,255,255,0.35)',
            }}
          />
        ))}
        {title ? (
          <span style={{ fontFamily: FONTS.mono, fontSize: 18, color: '#F7F5F0', marginLeft: 8, letterSpacing: 2 }}>
            {title}
          </span>
        ) : null}
      </div>

      {/* Top right mandatory photo credit */}
      {current?.credit ? (
        <div
          style={{
            position: 'absolute',
            top: 32,
            right: 40,
            backgroundColor: 'rgba(10,12,16,0.84)',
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

      {/* Optional live F1 telemetry KPI counters */}
      {stats.length > 0 ? (
        <div style={{ position: 'absolute', left: 64, bottom: 138, right: 64 }}>
          <StatTelemetryGrid
            stats={stats}
            accentColor={accent_color}
            displayFont={FONTS.display}
            monoFont={FONTS.mono}
          />
        </div>
      ) : null}

      {/* Active photo kinetic caption */}
      {(current?.label || title) ? (
        <div style={{ position: 'absolute', left: 64, bottom: 48, right: 64 }}>
          <RiseWords
            key={`ps-cap-${activeIdx}`}
            text={current?.label || title}
            start={activeStartF + 2}
            gap={2}
            dur={12}
            style={{
              fontFamily: FONTS.display,
              fontSize: 48,
              fontWeight: 900,
              color: '#FFFFFF',
              textTransform: 'uppercase',
              textShadow: '0 4px 20px rgba(0,0,0,0.85)',
            }}
          />
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/** 6. CardFinanceiro — 3D tilted dark dossier card with giant Odometer, animated sub_metrics bars & LightSweep. */
const CardFinanceiroScene: React.FC<VoxSceneProps> = ({
  eyebrow = 'BALANÇO FINANCEIRO',
  title = 'INVESTIMENTO',
  metric_value = 'US$ 0M',
  metric_label = '',
  subtitle = '',
  source_note = '',
  accent_color = '#E5B84B',
  odometer,
  sub_metrics = [],
  pen_marks = [],
  ghost_word,
  bg_video,
  bg_video_start_sec,
  bg_video_scrim,
  bg_video_credit,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const enter = settle(frame, 2, 8);
  const d = drift(frame, durationInFrames, 0.032, 0.65);

  const inner = (
      <Camera
        cam={{
          zoom: d.zoom,
          rx: mix(enter, 10, 0) + d.rx,
          ry: mix(enter, -5, 0) + d.ry,
        }}
      >
        <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', padding: '0 100px' }}>
          <div
            style={{
              position: 'relative',
              width: '100%',
              maxWidth: 1560,
              borderRadius: 20,
              padding: '58px 74px',
              backgroundColor: bg_video ? 'rgba(13,14,20,0.72)' : 'rgba(21,22,27,0.92)',
              border: '1px solid rgba(255,255,255,0.20)',
              boxShadow: '0 32px 80px rgba(0,0,0,0.55)',
              overflow: 'hidden',
              opacity: enter,
              transform: `translateY(${((1 - enter) * 48).toFixed(1)}px)`,
            }}
          >
            <LightSweep start={12} dur={24} opacity={0.20} />

            <div style={{ fontFamily: FONTS.mono, fontSize: 25, letterSpacing: 5, color: accent_color, textTransform: 'uppercase', fontWeight: 700 }}>
              <Scramble text={eyebrow} start={2} per={0.6} flicker={5} />
            </div>

            <div style={{ marginTop: 12 }}>
              <RiseWords
                text={title}
                start={5}
                gap={2}
                dur={13}
                style={{ fontFamily: FONTS.display, fontSize: 56, fontWeight: 900, color: '#FFFFFF' }}
              />
            </div>

            <div style={{ display: 'flex', alignItems: 'baseline', gap: 36, marginTop: 18, flexWrap: 'wrap' }}>
              {odometer ? (
                <Odometer
                  value={odometer.value}
                  from={odometer.from ?? 0}
                  start={Math.round((odometer.start_sec ?? 0.4) * fps)}
                  dur={Math.round((odometer.dur_sec ?? 1.2) * fps)}
                  prefix={odometer.prefix ?? ''}
                  suffix={odometer.suffix ?? ''}
                  decimals={odometer.decimals ?? 0}
                  style={{
                    fontFamily: FONTS.display,
                    fontSize: 138,
                    fontWeight: 900,
                    color: accent_color,
                    lineHeight: 0.98,
                    whiteSpace: 'nowrap',
                  }}
                />
              ) : (
                <div style={{ fontFamily: FONTS.display, fontSize: 138, fontWeight: 900, color: accent_color, lineHeight: 0.98, whiteSpace: 'nowrap' }}>
                  {metric_value}
                </div>
              )}
              {metric_label ? (
                <div style={{ fontFamily: FONTS.mono, fontSize: 27, color: '#E2DED6', maxWidth: 680 }}>
                  {metric_label}
                </div>
              ) : null}
            </div>

            {/* Animated sub_metrics bars */}
            {sub_metrics.length > 0 ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 18, marginTop: 34 }}>
                {sub_metrics.map((m, i) => {
                  const sf = Math.round((m.at_sec ?? 1.0 + i * 2.2) * fps);
                  const sp = settle(frame, sf, 9);
                  const pct = Math.min(100, (m.value_num / Math.max(1, m.max_num)) * 100) * sp;
                  const c = m.color ?? accent_color;
                  return (
                    <div key={i} style={{ opacity: frame >= sf - 1 ? sp : 0 }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6 }}>
                        <span style={{ fontFamily: FONTS.mono, fontSize: 22, color: '#E5E2DC', textTransform: 'uppercase' }}>
                          {m.label}
                        </span>
                        <span style={{ fontFamily: FONTS.display, fontSize: 26, fontWeight: 800, color: c }}>
                          {m.value_text}
                        </span>
                      </div>
                      <div style={{ height: 18, borderRadius: 9, backgroundColor: 'rgba(255,255,255,0.09)', overflow: 'hidden' }}>
                        <div style={{ height: '100%', width: `${pct.toFixed(2)}%`, backgroundColor: c, borderRadius: 9 }} />
                      </div>
                    </div>
                  );
                })}
              </div>
            ) : subtitle ? (
              <div style={{ fontFamily: FONTS.body, fontSize: 32, color: '#EAE6DF', marginTop: 26, lineHeight: 1.38 }}>
                {subtitle}
              </div>
            ) : null}

            {source_note ? (
              <div style={{ fontFamily: FONTS.mono, fontSize: 21, color: '#C4C0B8', marginTop: 30, fontWeight: 600 }}>
                {source_note}
              </div>
            ) : null}
          </div>
        </AbsoluteFill>
        <PenMarks marks={pen_marks} defaultColor={accent_color} defaultWidth={6} />
      </Camera>
  );

  if (bg_video) {
    return (
      <VideoBackdrop src={bg_video} startSec={bg_video_start_sec} scrim={bg_video_scrim ?? 0.44} credit={bg_video_credit}>
        {inner}
      </VideoBackdrop>
    );
  }

  return (
    <TelemetryGrid accentColor={accent_color} ghostWord={ghost_word ?? 'BALANÇO'} fontFamily={FONTS.display}>
      {inner}
    </TelemetryGrid>
  );
};

/** 7. Timeline — Animated horizontal track line drawing live left-to-right + camera tracking + elevated highlight. */
const TimelineScene: React.FC<VoxSceneProps> = ({
  title = 'LINHA DO TEMPO',
  timeline = [],
  accent_color = '#E10600',
  bg_mode = 'paper',
  beat_times_sec = [],
  pen_marks = [],
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const items = timeline.slice(0, 4);
  const isDark = bg_mode === 'dark';
  const ink = isDark ? '#F7F5F0' : '#141413';

  const beats = items.map((it, i) =>
    Math.round((it.at_sec ?? beat_times_sec[i] ?? (i * durationInFrames * 0.72) / (items.length * fps)) * fps),
  );
  const lastBeat = beats[beats.length - 1] ?? 120;
  const lineProg = at(frame, 4, Math.max(30, lastBeat + 18), ease.inOut);
  const panX = follow(
    frame,
    items.map((_, i) => [beats[i], mix(i / Math.max(1, items.length - 1), -28, 28)] as const),
    16,
  );
  const d = drift(frame, durationInFrames, 0.03, 0.35);

  const body = (
    <Camera cam={{ x: panX, zoom: d.zoom, ry: d.ry }}>
      <AbsoluteFill style={{ padding: '86px 96px', justifyContent: 'center' }}>
        <div style={{ marginBottom: 56 }}>
          <RiseWords
            text={title}
            start={2}
            gap={2}
            dur={12}
            style={{
              fontFamily: FONTS.display,
              fontSize: 66,
              fontWeight: 900,
              textTransform: 'uppercase',
              color: ink,
            }}
          />
        </div>

        {/* Continuous horizontal SVG track rail + traveling dot */}
        <div style={{ position: 'relative', height: 28, marginBottom: 24 }}>
          <div
            style={{
              position: 'absolute',
              top: 11,
              left: 0,
              right: 0,
              height: 6,
              backgroundColor: isDark ? 'rgba(255,255,255,0.14)' : 'rgba(20,20,19,0.14)',
              borderRadius: 3,
            }}
          />
          <div
            style={{
              position: 'absolute',
              top: 11,
              left: 0,
              width: `${(lineProg * 100).toFixed(2)}%`,
              height: 6,
              backgroundColor: accent_color,
              borderRadius: 3,
            }}
          />
          <div
            style={{
              position: 'absolute',
              top: 2,
              left: `calc(${(lineProg * 100).toFixed(2)}% - 12px)`,
              width: 24,
              height: 24,
              borderRadius: '50%',
              backgroundColor: '#FFFFFF',
              border: `5px solid ${accent_color}`,
            }}
          />
        </div>

        <div style={{ display: 'flex', gap: 36, alignItems: 'stretch' }}>
          {items.map((item, idx) => {
            const sf = beats[idx];
            const p = settle(frame, sf, 7);
            const nextBeat = beats[idx + 1] ?? durationInFrames + 100;
            const isActive = frame >= sf && frame < nextBeat;
            return (
              <div
                key={`${item.year}-${idx}`}
                style={{
                  flex: 1,
                  borderRadius: 12,
                  padding: '28px 26px',
                  backgroundColor: isDark
                    ? item.highlight || isActive
                      ? 'rgba(255,255,255,0.09)'
                      : 'rgba(255,255,255,0.03)'
                    : item.highlight || isActive
                    ? 'rgba(255,255,255,0.86)'
                    : 'rgba(255,255,255,0.45)',
                  borderTop: `8px solid ${item.highlight ? accent_color : isActive ? '#1E40AF' : isDark ? 'rgba(255,255,255,0.28)' : '#141413'}`,
                  boxShadow: isActive ? '0 18px 36px rgba(0,0,0,0.16)' : '0 8px 20px rgba(0,0,0,0.06)',
                  opacity: Math.max(0.22, p),
                  transform: `translateY(${((1 - p) * 32 - (isActive ? 8 : 0)).toFixed(1)}px)`,
                }}
              >
                <div
                  style={{
                    fontFamily: FONTS.display,
                    fontSize: 60,
                    fontWeight: 900,
                    color: item.highlight ? accent_color : ink,
                  }}
                >
                  {item.year}
                </div>
                <div style={{ fontFamily: FONTS.display, fontSize: 31, fontWeight: 800, marginTop: 10, color: ink }}>
                  {item.title}
                </div>
                <div style={{ fontFamily: FONTS.body, fontSize: 26, opacity: 0.88, marginTop: 12, lineHeight: 1.38, color: ink }}>
                  {item.detail}
                </div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
      <PenMarks marks={pen_marks} defaultColor={accent_color} defaultWidth={6} />
    </Camera>
  );

  return isDark ? (
    <TelemetryGrid accentColor={accent_color}>{body}</TelemetryGrid>
  ) : (
    <PaperGrid accentColor={accent_color}>{body}</PaperGrid>
  );
};

/** 8. BarCompare (NEW) — Animated horizontal or diverging (+/-) bar comparison race. */
const BarCompareScene: React.FC<VoxSceneProps> = ({
  eyebrow = 'COMPARATIVO FINANCEIRO',
  title = 'DIFERENÇA DE SALÁRIOS',
  subtitle = '',
  source_note = '',
  bars = [],
  bar_max,
  diverging = false,
  top_badge,
  top_badge_at_sec = 0.6,
  accent_color = '#E5B84B',
  bg_mode = 'dark',
  bg_video,
  bg_video_start_sec,
  bg_video_scrim,
  bg_video_credit,
  ghost_word,
  pen_marks = [],
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const isDark = bg_mode === 'dark';
  const d = drift(frame, durationInFrames, 0.028, 0.45);
  const topIn = top_badge ? settle(frame, Math.round(top_badge_at_sec * fps), 6) : 0;

  const body = (
    <Camera cam={{ zoom: d.zoom, rx: mix(at(frame, 0, 20, ease.expoOut), 4, 0) + d.rx, ry: d.ry }}>
      <AbsoluteFill style={{ padding: '74px 104px', justifyContent: 'space-between' }}>
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 24 }}>
            <div style={{ fontFamily: FONTS.mono, fontSize: 24, letterSpacing: 4, color: accent_color, textTransform: 'uppercase', fontWeight: 700 }}>
              <Scramble text={eyebrow} start={2} per={0.6} flicker={5} />
            </div>
            {top_badge ? (
              <div
                style={{
                  backgroundColor: accent_color,
                  color: '#0C0D10',
                  fontFamily: FONTS.mono,
                  fontSize: 22,
                  fontWeight: 700,
                  padding: '8px 20px',
                  borderRadius: 6,
                  textTransform: 'uppercase',
                  opacity: topIn,
                  transform: `scale(${mix(topIn, 0.85, 1).toFixed(3)})`,
                }}
              >
                {top_badge}
              </div>
            ) : null}
          </div>

          <div style={{ marginTop: 12 }}>
            <RiseWords
              text={title}
              start={4}
              gap={2.5}
              dur={13}
              style={{
                fontFamily: FONTS.display,
                fontSize: 64,
                fontWeight: 900,
                color: isDark ? '#FFFFFF' : '#141413',
              }}
            />
          </div>
          {subtitle ? (
            <div style={{ fontFamily: FONTS.body, fontSize: 28, color: isDark ? '#D4D0C8' : '#3E3C37', marginTop: 10 }}>
              {subtitle}
            </div>
          ) : null}
        </div>

        <div style={{ margin: '18px 0' }}>
          <AnimatedBarRace
            items={bars}
            maxValue={bar_max}
            diverging={diverging}
            accentColor={accent_color}
            displayFont={FONTS.display}
            monoFont={FONTS.mono}
            dark={isDark}
          />
        </div>

        {source_note ? (
          <div style={{ fontFamily: FONTS.mono, fontSize: 21, color: isDark ? '#C4C0B8' : '#4E4B45', fontWeight: 600 }}>
            {source_note}
          </div>
        ) : <div />}
      </AbsoluteFill>
      <PenMarks marks={pen_marks} defaultColor={accent_color} defaultWidth={6} />
    </Camera>
  );

  if (bg_video) {
    return (
      <VideoBackdrop src={bg_video} startSec={bg_video_start_sec} scrim={bg_video_scrim ?? 0.66} credit={bg_video_credit}>
        {body}
      </VideoBackdrop>
    );
  }

  return isDark ? (
    <TelemetryGrid accentColor={accent_color} ghostWord={ghost_word} fontFamily={FONTS.display}>
      {body}
    </TelemetryGrid>
  ) : (
    <PaperGrid accentColor={accent_color} ghostWord={ghost_word} fontFamily={FONTS.display}>
      {body}
    </PaperGrid>
  );
};

/** 9. DonutSplitScene (NEW) — Live animated SVG ring chart with center Odometer & beat cards. */
const DonutSplitScene: React.FC<VoxSceneProps> = ({
  eyebrow = 'DIVISÃO FINANCEIRA',
  title = 'ESTRUTURA',
  source_note = '',
  accent_color = '#E5B84B',
  segments = [],
  center_value = 0,
  center_prefix = '',
  center_suffix = '%',
  center_decimals = 0,
  center_label = '',
  cards = [],
  ghost_word,
  pen_marks = [],
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const d = drift(frame, durationInFrames, 0.032, 0.5);

  return (
    <TelemetryGrid accentColor={accent_color} ghostWord={ghost_word} fontFamily={FONTS.display}>
      <Camera cam={{ zoom: d.zoom, rx: mix(at(frame, 0, 20, ease.expoOut), 5, 0) + d.rx, ry: d.ry }}>
        <AbsoluteFill style={{ padding: '74px 104px', justifyContent: 'space-between' }}>
          <div>
            <div style={{ fontFamily: FONTS.mono, fontSize: 24, letterSpacing: 4, color: accent_color, textTransform: 'uppercase', fontWeight: 700 }}>
              <Scramble text={eyebrow} start={2} per={0.6} flicker={5} />
            </div>
            <div style={{ marginTop: 12 }}>
              <RiseWords
                text={title}
                start={4}
                gap={2.5}
                dur={13}
                style={{ fontFamily: FONTS.display, fontSize: 64, fontWeight: 900, color: '#FFFFFF' }}
              />
            </div>
          </div>

          <DonutSplit
            segments={segments}
            centerValue={center_value}
            centerPrefix={center_prefix}
            centerSuffix={center_suffix}
            centerDecimals={center_decimals}
            centerLabel={center_label}
            accentColor={accent_color}
            displayFont={FONTS.display}
            monoFont={FONTS.mono}
            bodyFont={FONTS.body}
            cards={cards}
          />

          {source_note ? (
            <div style={{ fontFamily: FONTS.mono, fontSize: 21, color: '#C4C0B8', fontWeight: 600 }}>
              {source_note}
            </div>
          ) : <div />}
        </AbsoluteFill>
        <PenMarks marks={pen_marks} defaultColor={accent_color} defaultWidth={6} />
      </Camera>
    </TelemetryGrid>
  );
};

/** 10. GrowthCurveScene (NEW) — Animated valuation curve + giant climax Odometer + insight pills. */
const GrowthCurveScene: React.FC<VoxSceneProps> = ({
  eyebrow = 'VALUATION FORBES',
  title = 'DE £1 A US$ 9,2 BI',
  source_note = '',
  accent_color = '#E5B84B',
  curve_points = [],
  odometer,
  metric_label = '',
  insights = [],
  ghost_word,
  pen_marks = [],
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const d = drift(frame, durationInFrames, 0.032, 0.55);

  return (
    <TelemetryGrid accentColor={accent_color} ghostWord={ghost_word ?? 'BILLIONS'} fontFamily={FONTS.display}>
      <Camera cam={{ zoom: d.zoom, ry: mix(at(frame, 0, durationInFrames, ease.glide), -1.0, 1.0) }}>
        <AbsoluteFill style={{ padding: '68px 88px', justifyContent: 'space-between' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', gap: 36 }}>
            <div>
              <div style={{ fontFamily: FONTS.mono, fontSize: 24, letterSpacing: 4, color: accent_color, textTransform: 'uppercase', fontWeight: 700 }}>
                <Scramble text={eyebrow} start={2} per={0.6} flicker={5} />
              </div>
              <div style={{ marginTop: 10 }}>
                <RiseWords
                  text={title}
                  start={4}
                  gap={2.5}
                  dur={13}
                  style={{ fontFamily: FONTS.display, fontSize: 58, fontWeight: 900, color: '#FFFFFF' }}
                />
              </div>
            </div>

            {odometer ? (
              <div style={{ textAlign: 'right' }}>
                <Odometer
                  value={odometer.value}
                  from={odometer.from ?? 0}
                  start={Math.round((odometer.start_sec ?? 4.5) * fps)}
                  dur={Math.round((odometer.dur_sec ?? 1.8) * fps)}
                  prefix={odometer.prefix ?? ''}
                  suffix={odometer.suffix ?? ''}
                  decimals={odometer.decimals ?? 1}
                  style={{
                    fontFamily: FONTS.display,
                    fontSize: 96,
                    fontWeight: 900,
                    color: accent_color,
                    lineHeight: 0.96,
                    whiteSpace: 'nowrap',
                  }}
                />
                {metric_label ? (
                  <div style={{ fontFamily: FONTS.mono, fontSize: 21, color: '#E2DED6', marginTop: 6 }}>
                    {metric_label}
                  </div>
                ) : null}
              </div>
            ) : null}
          </div>

          <div style={{ display: 'flex', gap: 44, alignItems: 'center', marginTop: 16 }}>
            <div style={{ flex: 1.45, backgroundColor: 'rgba(21,22,27,0.75)', borderRadius: 16, padding: '24px 28px', border: '1px solid rgba(255,255,255,0.12)' }}>
              <ValuationCurve
                points={curve_points}
                accentColor={accent_color}
                displayFont={FONTS.display}
                monoFont={FONTS.mono}
                width={940}
                height={470}
              />
            </div>

            <div style={{ flex: 0.85, display: 'flex', flexDirection: 'column', gap: 20 }}>
              {insights.map((ins, i) => {
                const sf = Math.round((ins.at_sec ?? 6 + i * 2.5) * fps);
                const p = settle(frame, sf, 7);
                const c = ins.color ?? (ins.highlight ? accent_color : '#D4D0C8');
                return (
                  <div
                    key={i}
                    style={{
                      position: 'relative',
                      overflow: 'hidden',
                      padding: '22px 26px',
                      borderRadius: 14,
                      backgroundColor: ins.highlight ? 'rgba(229,184,75,0.13)' : 'rgba(255,255,255,0.06)',
                      borderLeft: `6px solid ${c}`,
                      opacity: frame >= sf - 1 ? p : 0,
                      transform: `translateX(${((1 - p) * 44).toFixed(1)}px)`,
                    }}
                  >
                    {ins.highlight ? <LightSweep start={sf + 10} dur={20} opacity={0.22} /> : null}
                    <div style={{ fontFamily: FONTS.mono, fontSize: 20, color: '#D4D0C8', textTransform: 'uppercase' }}>
                      {ins.label}
                    </div>
                    <div style={{ fontFamily: FONTS.display, fontSize: 44, fontWeight: 900, color: c, marginTop: 4 }}>
                      {ins.value}
                    </div>
                    {ins.sublabel ? (
                      <div style={{ fontFamily: FONTS.body, fontSize: 21, color: '#C4C0B8', marginTop: 4 }}>
                        {ins.sublabel}
                      </div>
                    ) : null}
                  </div>
                );
              })}
            </div>
          </div>

          {source_note ? (
            <div style={{ fontFamily: FONTS.mono, fontSize: 21, color: '#C4C0B8', fontWeight: 600 }}>
              {source_note}
            </div>
          ) : <div />}
        </AbsoluteFill>
        <PenMarks marks={pen_marks} defaultColor={accent_color} defaultWidth={6} />
      </Camera>
    </TelemetryGrid>
  );
};

/** 11. HeroPlate — Full-bleed editorial montage plate (prototype-exact Option A hook & chapter cards). */
const HeroPlateScene: React.FC<VoxSceneProps> = ({
  hero_layout = 'headline_bottom',
  bg_image = '',
  title = '',
  subtitle = '',
  hero_stat = '',
  hero_stat_value,
  hero_stat_prefix = '',
  hero_stat_suffix = '',
  hero_box_text = '',
  hero_badge = '',
  hero_badge_at_sec = 1.1,
  accent_color = '#E10600',
  source_note = '',
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = clamp(frame / Math.max(1, durationInFrames - 1), 0, 1);

  const isPaper = hero_layout === 'paper_stat_right';
  const zoom = isPaper ? mix(t, 1.0, 1.03) : mix(t, 1.0, 1.065);
  const panX = hero_layout === 'headline_bottom' ? mix(t, -10, 10) : 0;
  const panY = hero_layout === 'portrait_badge_bottom' ? mix(t, 0, -8) : 0;

  const headlineIn = settle(frame, 4, 8);
  const ruleIn = at(frame, 6, 18, ease.expoOut);
  const statIn = settle(frame, 4, 8);
  const boxIn = settle(frame, 14, 8);
  const arrowDraw = at(frame, 8, 18, ease.expoOut);
  const badgeF = Math.round(hero_badge_at_sec * fps);
  const badgeIn = settle(frame, badgeF, 7);

  return (
    <AbsoluteFill style={{ backgroundColor: isPaper ? '#F5F2EA' : '#0B0B0D', overflow: 'hidden' }}>
      {bg_image ? (
        <Img
          src={resolveAssetSrc(bg_image)}
          style={{
            position: 'absolute',
            inset: 0,
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            objectPosition: hero_layout === 'portrait_badge_bottom' ? '50% 24%' : '50% 50%',
            transform: `scale(${zoom.toFixed(4)}) translate3d(${panX.toFixed(1)}px, ${panY.toFixed(1)}px, 0)`,
            transformOrigin: isPaper ? '30% 50%' : hero_layout === 'portrait_badge_bottom' ? '50% 34%' : '50% 50%',
          }}
        />
      ) : null}

      {hero_layout === 'headline_bottom' ? (
        <>
          <div
            style={{
              position: 'absolute',
              inset: 0,
              background:
                'linear-gradient(180deg, rgba(10,12,16,0.08) 0%, rgba(10,12,16,0) 38%, rgba(10,12,16,0.46) 72%, rgba(10,12,16,0.78) 100%)',
              pointerEvents: 'none',
            }}
          />
          <div
            style={{
              position: 'absolute',
              left: 80,
              right: 80,
              bottom: 34,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              opacity: headlineIn,
              transform: `translateY(${((1 - headlineIn) * 34).toFixed(1)}px)`,
            }}
          >
            <div
              style={{
                width: Math.round(400 * ruleIn),
                height: 5,
                backgroundColor: 'rgba(255,255,255,0.92)',
                borderRadius: 2,
                marginBottom: 14,
                boxShadow: '0 2px 10px rgba(0,0,0,0.45)',
              }}
            />
            <div
              style={{
                fontFamily: FONTS.display,
                fontSize: 150,
                fontWeight: 900,
                lineHeight: 0.94,
                letterSpacing: '-0.025em',
                color: '#FFFFFF',
                textTransform: 'uppercase',
                textAlign: 'center',
                whiteSpace: 'nowrap',
                textShadow: `0 7px 0 ${accent_color}, 0 18px 42px rgba(0,0,0,0.72)`,
              }}
            >
              {title}
              {subtitle ? ` ${subtitle}` : ''}
            </div>
            <div
              style={{
                width: Math.round(250 * ruleIn),
                height: 5,
                backgroundColor: accent_color,
                borderRadius: 2,
                marginTop: 16,
                boxShadow: '0 2px 12px rgba(0,0,0,0.45)',
              }}
            />
          </div>
          {source_note ? (
            <div
              style={{
                position: 'absolute',
                top: 22,
                right: 28,
                fontFamily: FONTS.mono,
                fontSize: 16,
                letterSpacing: '0.04em',
                color: 'rgba(255,255,255,0.78)',
                backgroundColor: 'rgba(0,0,0,0.48)',
                padding: '5px 12px',
                borderRadius: 4,
              }}
            >
              {source_note}
            </div>
          ) : null}
        </>
      ) : null}

      {hero_layout === 'paper_stat_right' ? (
        <>
          <div
            style={{
              position: 'absolute',
              left: '51%',
              right: '6%',
              top: 0,
              bottom: 0,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            {/* Hand-styled editorial diagonal drop arrow */}
            <svg
              width="126"
              height="126"
              viewBox="0 0 126 126"
              style={{
                alignSelf: 'flex-end',
                marginRight: 92,
                marginBottom: -8,
                overflow: 'visible',
              }}
            >
              <path
                d="M104 20 L34 90"
                fill="none"
                stroke="#B91C1C"
                strokeWidth="12"
                strokeLinecap="round"
                strokeDasharray="100"
                strokeDashoffset={((1 - arrowDraw) * 100).toFixed(1)}
              />
              <path
                d="M32 50 L30 94 L74 92"
                fill="none"
                stroke="#B91C1C"
                strokeWidth="12"
                strokeLinecap="round"
                strokeLinejoin="round"
                opacity={arrowDraw > 0.45 ? 1 : 0}
              />
            </svg>

            <div
              style={{
                fontFamily: FONTS.display,
                fontSize: 232,
                fontWeight: 900,
                lineHeight: 0.92,
                letterSpacing: '-0.035em',
                color: '#B41F24',
                opacity: statIn,
                transform: `scale(${mix(statIn, 0.86, 1).toFixed(3)})`,
                textAlign: 'center',
                whiteSpace: 'nowrap',
              }}
            >
              {typeof hero_stat_value === 'number' ? (
                <Odometer
                  value={hero_stat_value}
                  from={0}
                  prefix={hero_stat_prefix}
                  suffix={hero_stat_suffix}
                  start={4}
                  dur={16}
                  style={{ fontFamily: FONTS.display, color: '#B41F24', fontWeight: 900 }}
                />
              ) : (
                hero_stat || title
              )}
            </div>

            {hero_box_text ? (
              <div
                style={{
                  marginTop: 26,
                  padding: '20px 44px',
                  backgroundColor: '#FFFFFF',
                  border: '5px solid #27272A',
                  borderRadius: 14,
                  fontFamily: FONTS.display,
                  fontSize: 66,
                  fontWeight: 800,
                  letterSpacing: '-0.01em',
                  color: '#18181B',
                  boxShadow: '0 14px 28px rgba(20,20,19,0.10)',
                  opacity: boxIn,
                  transform: `translateY(${((1 - boxIn) * 24).toFixed(1)}px)`,
                  whiteSpace: 'nowrap',
                }}
              >
                {hero_box_text}
              </div>
            ) : null}

            <div
              style={{
                width: Math.round(280 * ruleIn),
                height: 5,
                backgroundColor: 'rgba(20,20,19,0.20)',
                borderRadius: 3,
                marginTop: 34,
              }}
            />

            {source_note ? (
              <div
                style={{
                  marginTop: 18,
                  fontFamily: FONTS.mono,
                  fontSize: 22,
                  fontWeight: 600,
                  color: 'rgba(20,20,19,0.48)',
                  letterSpacing: '0.04em',
                  textTransform: 'uppercase',
                  opacity: boxIn,
                }}
              >
                {source_note}
              </div>
            ) : null}
          </div>
        </>
      ) : null}

      {hero_layout === 'portrait_badge_bottom' ? (
        <>
          <div
            style={{
              position: 'absolute',
              inset: 0,
              background:
                'linear-gradient(180deg, rgba(8,8,10,0.05) 0%, rgba(8,8,10,0) 42%, rgba(8,8,10,0.58) 74%, rgba(8,8,10,0.92) 100%)',
              pointerEvents: 'none',
            }}
          />

          {/* Subtle editorial crosshair frame lockup */}
          <div
            style={{
              position: 'absolute',
              left: '50%',
              bottom: 24,
              transform: `translateX(-50%) translateY(${((1 - headlineIn) * 26).toFixed(1)}px)`,
              padding: '18px 56px 22px 56px',
              border: '1.5px solid rgba(255,255,255,0.20)',
              opacity: headlineIn,
              minWidth: 920,
            }}
          >
            {[
              { top: -18, left: -11 },
              { top: -18, right: -11 },
              { bottom: -18, left: -11 },
              { bottom: -18, right: -11 },
            ].map((pos, i) => (
              <div
                key={i}
                style={{
                  position: 'absolute',
                  ...pos,
                  fontFamily: 'monospace',
                  fontSize: 32,
                  lineHeight: 1,
                  color: 'rgba(255,255,255,0.62)',
                  pointerEvents: 'none',
                }}
              >
                +
              </div>
            ))}

            <div
              style={{
                fontFamily: FONTS.display,
                fontSize: 122,
                fontWeight: 900,
                lineHeight: 0.92,
                letterSpacing: '-0.025em',
                color: '#FFFFFF',
                textTransform: 'uppercase',
                textAlign: 'center',
                textShadow: '0 10px 34px rgba(0,0,0,0.75)',
                whiteSpace: 'nowrap',
              }}
            >
              {title}
            </div>

            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: 32,
                marginTop: 6,
              }}
            >
              <div
                style={{
                  fontFamily: FONTS.display,
                  fontSize: 122,
                  fontWeight: 900,
                  lineHeight: 0.92,
                  letterSpacing: '-0.025em',
                  color: '#FFFFFF',
                  textTransform: 'uppercase',
                  textShadow: '0 10px 34px rgba(0,0,0,0.75)',
                  whiteSpace: 'nowrap',
                }}
              >
                {subtitle}
              </div>

              {hero_badge ? (
                <div
                  style={{
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    opacity: frame >= badgeF - 1 ? badgeIn : 0,
                    transform: `scale(${mix(badgeIn, 0.72, 1).toFixed(3)})`,
                  }}
                >
                  <div
                    style={{
                      backgroundColor: '#FACC15',
                      color: '#111111',
                      fontFamily: FONTS.display,
                      fontSize: 48,
                      fontWeight: 900,
                      letterSpacing: '0.01em',
                      padding: '12px 28px',
                      borderRadius: 6,
                      textTransform: 'uppercase',
                      boxShadow: '0 10px 28px rgba(0,0,0,0.55)',
                      whiteSpace: 'nowrap',
                    }}
                  >
                    {hero_badge}
                  </div>
                  <div
                    style={{
                      width: '86%',
                      height: 4,
                      backgroundColor: 'rgba(255,255,255,0.45)',
                      marginTop: 10,
                    }}
                  />
                </div>
              ) : null}
            </div>
          </div>
        </>
      ) : null}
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
      case 'bar_compare':
        return <BarCompareScene {...props} />;
      case 'donut_split':
        return <DonutSplitScene {...props} />;
      case 'growth_curve':
        return <GrowthCurveScene {...props} />;
      case 'hero_plate':
        return <HeroPlateScene {...props} />;
      default:
        return <TitleStackScene {...props} />;
    }
  };

  const lt = props.lower_third;
  const ltStart = Math.round((lt?.start_offset_sec ?? 0.5) * fps);
  const ltEnd = ltStart + Math.round((lt?.duration_sec ?? 4) * fps);
  const showLt = Boolean(lt?.enabled && frame >= ltStart && frame <= ltEnd);

  return (
    <SceneTransitionWrapper
      transitionIn={props.transition_in ?? 'none'}
      transitionOut={props.transition_out ?? 'none'}
      accentColor={props.accent_color || '#E10600'}
    >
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
    </SceneTransitionWrapper>
  );
};

// Keep GhostWord import referenced for tree-shaking clarity
export { GhostWord, resolveAssetSrc };
