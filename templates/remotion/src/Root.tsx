import React from 'react';
import { Composition } from 'remotion';
import { SAFE_16X9, SAFE_9X16, VIDEO_FPS } from './theme';
import {
  ChartRaceProps,
  LowerThirdProps,
  Shorts9x16Props,
  TelemetriaFastF1Props,
  calcDurationInFrames,
} from './types';
import { TelemetriaFastF1 } from './compositions/TelemetriaFastF1';
import { ChartRace } from './compositions/ChartRace';
import { LowerThird } from './compositions/LowerThird';
import { Shorts9x16 } from './compositions/Shorts9x16';
import { EditorialCollage } from './compositions/EditorialCollage';
import { HookEP01_16x9 } from './compositions/HookEP01_16x9';
import { NoirDiorama9x16 } from './compositions/NoirDiorama9x16';
import { EP01BrawnGP16x9 } from './compositions/EP01BrawnGP16x9';
import { EP02Stroll16x9 } from './compositions/EP02Stroll16x9';
import { EP03Verstappen16x9 } from './compositions/EP03Verstappen16x9';
import { EP03VerstappenVoxV2 } from './compositions/EP03VerstappenVoxV2';
import { EP04HamiltonVox } from './compositions/EP04HamiltonVox';
import { EP05FerrariVasseurVox } from './compositions/EP05FerrariVasseurVox';
import { EP05VoxAnimationsV2 } from './compositions/EP05VoxAnimationsV2';
import { EP05VoxSyncV3 } from './compositions/EP05VoxSyncV3';
import { EP06CadillacVox, EP06_SCENE_FRAMES } from './compositions/EP06CadillacVox';
import { VoxEpisodeEngine, VoxSceneProps } from './compositions/VoxEpisodeEngine';

const DEFAULT_TELEMETRIA_PROPS: TelemetriaFastF1Props = {
  title: 'VERSTAPPEN vs PÉREZ • TELEMETRIA',
  subtitle: 'Comparativo real de velocidade e acelerador na mesma volta',
  event_label: 'SILVERSTONE 2024 • Q3',
  source_badge: 'OPENF1 / FASTF1',
  delta_callout: '+0.742s NA MESMA VOLTA',
  duration_sec: 14,
  drivers: [
    {
      code: 'VER',
      name: 'Max Verstappen',
      team: 'Red Bull Racing',
      lap_time: '1:25.819',
      points: [
        { Distance: 0, Speed: 288, Throttle: 100 },
        { Distance: 420, Speed: 312, Throttle: 100 },
        { Distance: 780, Speed: 254, Throttle: 82 },
        { Distance: 1120, Speed: 162, Throttle: 35 },
        { Distance: 1500, Speed: 274, Throttle: 100 },
        { Distance: 1960, Speed: 318, Throttle: 100 },
        { Distance: 2350, Speed: 118, Throttle: 12 },
        { Distance: 2740, Speed: 236, Throttle: 96 },
        { Distance: 3180, Speed: 304, Throttle: 100 },
        { Distance: 3620, Speed: 268, Throttle: 88 },
        { Distance: 4050, Speed: 214, Throttle: 68 },
        { Distance: 4520, Speed: 326, Throttle: 100 },
        { Distance: 4980, Speed: 282, Throttle: 95 },
        { Distance: 5420, Speed: 132, Throttle: 25 },
        { Distance: 5891, Speed: 294, Throttle: 100 },
      ],
    },
    {
      code: 'PER',
      name: 'Sergio Pérez',
      team: 'Red Bull Racing',
      lap_time: '1:26.561',
      points: [
        { distance: 0, speed: 284, throttle: 100 },
        { distance: 420, speed: 308, throttle: 100 },
        { distance: 780, speed: 244, throttle: 72 },
        { distance: 1120, speed: 151, throttle: 24 },
        { distance: 1500, speed: 266, throttle: 98 },
        { distance: 1960, speed: 313, throttle: 100 },
        { distance: 2350, speed: 108, throttle: 8 },
        { distance: 2740, speed: 226, throttle: 90 },
        { distance: 3180, speed: 298, throttle: 100 },
        { distance: 3620, speed: 254, throttle: 78 },
        { distance: 4050, speed: 201, throttle: 55 },
        { distance: 4520, speed: 321, throttle: 100 },
        { distance: 4980, speed: 272, throttle: 88 },
        { distance: 5420, speed: 122, throttle: 18 },
        { distance: 5891, speed: 288, throttle: 100 },
      ],
    },
  ],
};

const DEFAULT_CHARTRACE_PROPS: ChartRaceProps = {
  title: 'AS MAIORES MULTAS DE DEMISSÃO DA F1',
  subtitle: 'Valor acumulado estimado de rescisões e acordos contratuais (US$ milhões)',
  unit_prefix: 'US$ ',
  unit_suffix: 'M',
  decimals: 1,
  max_bars: 6,
  source_note: 'Fonte: UK Companies House (Out/2026) • Relatórios Financeiros F1',
  duration_sec: 14,
  keyframes: [
    {
      label: '2023',
      values: [
        { id: 'ricciardo', name: 'Daniel Ricciardo', team: 'McLaren (Buyout)', value: 18.0, highlight: true },
        { id: 'binotto', name: 'Mattia Binotto', team: 'Ferrari', value: 6.5 },
        { id: 'szafnauer', name: 'Otmar Szafnauer', team: 'Alpine', value: 4.2 },
        { id: 'steiner', name: 'Guenther Steiner', team: 'Haas', value: 2.0 },
        { id: 'perez', name: 'Sergio Pérez', team: 'Red Bull Racing', value: 0.0 },
        { id: 'horner', name: 'Christian Horner', team: 'Red Bull Racing', value: 0.0, highlight: true },
      ],
    },
    {
      label: '2024',
      values: [
        { id: 'perez', name: 'Sergio Pérez', team: 'Red Bull Racing', value: 20.0, highlight: true },
        { id: 'ricciardo', name: 'Daniel Ricciardo', team: 'McLaren / VCARB', value: 18.0 },
        { id: 'binotto', name: 'Mattia Binotto', team: 'Ferrari', value: 6.5 },
        { id: 'szafnauer', name: 'Otmar Szafnauer', team: 'Alpine', value: 4.2 },
        { id: 'steiner', name: 'Guenther Steiner', team: 'Haas', value: 3.1 },
        { id: 'horner', name: 'Christian Horner', team: 'Red Bull Racing', value: 0.0, highlight: true },
      ],
    },
    {
      label: '2026',
      values: [
        { id: 'horner', name: 'Christian Horner', team: 'Red Bull (£76,027M)', value: 98.8, highlight: true },
        { id: 'perez', name: 'Sergio Pérez', team: 'Red Bull Racing', value: 20.0 },
        { id: 'ricciardo', name: 'Daniel Ricciardo', team: 'McLaren (Buyout)', value: 18.0 },
        { id: 'binotto', name: 'Mattia Binotto', team: 'Ferrari', value: 6.5 },
        { id: 'szafnauer', name: 'Otmar Szafnauer', team: 'Alpine', value: 4.2 },
        { id: 'steiner', name: 'Guenther Steiner', team: 'Haas', value: 3.1 },
      ],
    },
  ],
};

const DEFAULT_LOWERTHIRD_PROPS: LowerThirdProps = {
  title: 'Christian Horner',
  subtitle: 'Ex-CEO Red Bull Racing • UK Companies House (£76,027M)',
  tag: 'DOCUMENTO OFICIAL',
  duration_sec: 5,
};

const DEFAULT_SHORTS_PROPS: Shorts9x16Props = {
  hook_banner: 'A DEMISSÃO DE R$ 600 MILHÕES NA F1',
  accent_badge: 'BASTIDORES F1',
  media_type: 'none',
  media_metric: 'R$ 600M',
  media_headline: 'Horner, Pérez e Ricciardo: o preço real de demitir na Fórmula 1',
  media_sublabel: 'UK COMPANIES HOUSE • RELATÓRIO OFICIAL',
  watermark: '@SobAViseira',
  caption_font_px: 60,
  caption_window_words: 4,
  duration_sec: 35,
  words: [
    { word: 'Demitir', start: 0.0, end: 0.35, scene_id: 's01_hook' },
    { word: 'na', start: 0.35, end: 0.5, scene_id: 's01_hook' },
    { word: 'Fórmula', start: 0.5, end: 0.85, scene_id: 's01_hook' },
    { word: '1', start: 0.85, end: 1.05, scene_id: 's01_hook' },
    { word: 'pode', start: 1.05, end: 1.35, scene_id: 's01_hook' },
    { word: 'custar', start: 1.35, end: 1.7, scene_id: 's01_hook' },
    { word: '600', start: 1.7, end: 2.05, scene_id: 's01_hook' },
    { word: 'milhões', start: 2.05, end: 2.45, scene_id: 's01_hook' },
    { word: 'de', start: 2.45, end: 2.6, scene_id: 's01_hook' },
    { word: 'reais.', start: 2.6, end: 3.05, scene_id: 's01_hook' },
    { word: 'Só', start: 3.1, end: 3.35, scene_id: 's01_hook' },
    { word: 'Christian', start: 3.35, end: 3.8, scene_id: 's01_hook' },
    { word: 'Horner', start: 3.8, end: 4.2, scene_id: 's01_hook' },
    { word: 'levou', start: 4.2, end: 4.55, scene_id: 's01_hook' },
    { word: '76', start: 4.55, end: 4.9, scene_id: 's01_hook' },
    { word: 'milhões', start: 4.9, end: 5.3, scene_id: 's01_hook' },
    { word: 'de', start: 5.3, end: 5.5, scene_id: 's01_hook' },
    { word: 'libras.', start: 5.5, end: 6.0, scene_id: 's01_hook' },
  ],
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="TelemetriaFastF1"
        component={TelemetriaFastF1}
        durationInFrames={calcDurationInFrames(DEFAULT_TELEMETRIA_PROPS.duration_sec, 14)}
        fps={VIDEO_FPS}
        width={SAFE_16X9.width}
        height={SAFE_16X9.height}
        defaultProps={DEFAULT_TELEMETRIA_PROPS}
        calculateMetadata={({ props }) => ({
          durationInFrames: calcDurationInFrames(props.duration_sec, 14),
          fps: VIDEO_FPS,
        })}
      />

      <Composition
        id="ChartRace"
        component={ChartRace}
        durationInFrames={calcDurationInFrames(DEFAULT_CHARTRACE_PROPS.duration_sec, 14)}
        fps={VIDEO_FPS}
        width={SAFE_16X9.width}
        height={SAFE_16X9.height}
        defaultProps={DEFAULT_CHARTRACE_PROPS}
        calculateMetadata={({ props }) => ({
          durationInFrames: calcDurationInFrames(props.duration_sec, 14),
          fps: VIDEO_FPS,
        })}
      />

      <Composition
        id="LowerThird"
        component={LowerThird}
        durationInFrames={calcDurationInFrames(DEFAULT_LOWERTHIRD_PROPS.duration_sec, 5)}
        fps={VIDEO_FPS}
        width={SAFE_16X9.width}
        height={SAFE_16X9.height}
        defaultProps={DEFAULT_LOWERTHIRD_PROPS}
        calculateMetadata={({ props }) => ({
          durationInFrames: calcDurationInFrames(props.duration_sec, 5),
          fps: VIDEO_FPS,
        })}
      />

      <Composition
        id="Shorts9x16"
        component={Shorts9x16}
        durationInFrames={calcDurationInFrames(DEFAULT_SHORTS_PROPS.duration_sec, 35)}
        fps={VIDEO_FPS}
        width={SAFE_9X16.width}
        height={SAFE_9X16.height}
        defaultProps={DEFAULT_SHORTS_PROPS}
        calculateMetadata={({ props }) => ({
          durationInFrames: calcDurationInFrames(props.duration_sec, 35),
          fps: VIDEO_FPS,
        })}
      />
      <Composition
        id="EditorialCollage"
        component={EditorialCollage}
        durationInFrames={708}
        fps={VIDEO_FPS}
        width={1080}
        height={1920}
      />
      <Composition
        id="HookEP01-16x9"
        component={HookEP01_16x9}
        durationInFrames={1260}
        fps={VIDEO_FPS}
        width={1920}
        height={1080}
      />
      <Composition
        id="NoirDiorama-9x16"
        component={NoirDiorama9x16}
        durationInFrames={984}
        fps={VIDEO_FPS}
        width={1080}
        height={1920}
      />
      <Composition
        id="EP01-BrawnGP-16x9"
        component={EP01BrawnGP16x9}
        durationInFrames={360}
        fps={VIDEO_FPS}
        width={1920}
        height={1080}
        defaultProps={{ sceneId: 's01_hook_noir' as const }}
      />
      <Composition
        id="EP02-Stroll-16x9"
        component={EP02Stroll16x9}
        durationInFrames={120}
        fps={VIDEO_FPS}
        width={1920}
        height={1080}
        defaultProps={{ sceneId: 'e01_hook_80m_32b' as const }}
      />
      <Composition
        id="EP03-Verstappen-16x9"
        component={EP03Verstappen16x9}
        durationInFrames={120}
        fps={VIDEO_FPS}
        width={1920}
        height={1080}
        defaultProps={{ sceneId: 'v01_hook_76m_ano' as const }}
      />
      <Composition
        id="EP03-Verstappen-VOX-V2"
        component={EP03VerstappenVoxV2}
        durationInFrames={120}
        fps={VIDEO_FPS}
        width={1920}
        height={1080}
        defaultProps={{ sceneId: 'vx01_vox_paper_hook' as const }}
      />
      <Composition
        id="EP04-Hamilton-VOX"
        component={EP04HamiltonVox}
        durationInFrames={120}
        fps={VIDEO_FPS}
        width={1920}
        height={1080}
        defaultProps={{ sceneId: 'h01_vox_paper_7bi' as const }}
      />
      <Composition
        id="EP05-Ferrari-VOX"
        component={EP05FerrariVasseurVox}
        durationInFrames={120}
        fps={VIDEO_FPS}
        width={1920}
        height={1080}
        defaultProps={{ sceneId: 'f01_vox_paper_vasseur_out' as const }}
      />
      <Composition
        id="EP05-VOX-V2"
        component={EP05VoxAnimationsV2}
        durationInFrames={180}
        fps={VIDEO_FPS}
        width={1920}
        height={1080}
        defaultProps={{ sceneId: 'v2_tl_01_domenicali_2008' as const }}
      />
      <Composition
        id="EP05-VOX-V3"
        component={EP05VoxSyncV3}
        durationInFrames={555}
        fps={VIDEO_FPS}
        width={1920}
        height={1080}
        defaultProps={{ sceneId: 'v3_seq_mexico_clash' as const }}
        calculateMetadata={({ props }) => {
          const map: Record<string, number> = {
            v3_seq_mexico_clash: 555,
            v3_seq_vegas_clash: 540,
            v3_tl_01_domenicali_sync: 531,
            v3_tl_02_arrivabene_binotto_sync: 660,
          };
          return { durationInFrames: map[props.sceneId] ?? 540 };
        }}
      />
      <Composition
        id="EP06-Cadillac-VOX"
        component={EP06CadillacVox}
        durationInFrames={345}
        fps={VIDEO_FPS}
        width={1920}
        height={1080}
        defaultProps={{ sceneId: 'ep06_s01_hook_titlestack' as const }}
        calculateMetadata={({ props }) => ({
          durationInFrames: EP06_SCENE_FRAMES[props.sceneId] ?? 300,
        })}
      />
      <Composition
        id="VoxEpisodeEngine"
        component={VoxEpisodeEngine as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={300}
        fps={VIDEO_FPS}
        width={SAFE_16X9.width}
        height={SAFE_16X9.height}
        defaultProps={
          {
            scene_id: 's01_sample_titlestack',
            template_id: 'titlestack',
            duration_sec: 10,
            eyebrow: 'SOB A VISEIRA',
            title: 'EP07 DOSSIÊ',
            subtitle: 'DATA-DRIVEN ENGINE',
            bg_mode: 'dark',
            accent_color: '#E10600',
          } satisfies VoxSceneProps
        }
        calculateMetadata={({ props }) => ({
          durationInFrames: calcDurationInFrames(Number(props.duration_sec ?? 10), 10),
          fps: VIDEO_FPS,
        })}
      />
    </>
  );
};
