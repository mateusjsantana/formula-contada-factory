import { VIDEO_FPS } from './theme';

export interface TelemetryPointInput {
  distance?: number;
  Distance?: number;
  speed?: number;
  Speed?: number;
  throttle?: number;
  Throttle?: number;
  brake?: number | boolean;
  Brake?: number | boolean;
  gear?: number;
  nGear?: number;
}

export interface NormalizedTelemetryPoint {
  distance: number;
  speed: number;
  throttle: number;
  brake: number;
  gear?: number;
}

export interface TelemetryDriverSeries {
  code: string;
  name: string;
  team?: string;
  color?: string;
  lap_time?: string;
  gap_label?: string;
  points: TelemetryPointInput[];
}

export type TelemetriaFastF1Props = {
  title: string;
  subtitle?: string;
  event_label?: string;
  source_badge?: string;
  delta_callout?: string;
  duration_sec?: number;
  drivers: TelemetryDriverSeries[];
};

export interface ChartRaceEntry {
  id: string;
  name: string;
  team?: string;
  value: number;
  highlight?: boolean;
  color?: string;
}

export interface ChartRaceKeyframe {
  label: string;
  values: ChartRaceEntry[];
}

export type ChartRaceProps = {
  title: string;
  subtitle?: string;
  unit_prefix?: string;
  unit_suffix?: string;
  decimals?: number;
  max_bars?: number;
  source_note?: string;
  duration_sec?: number;
  keyframes: ChartRaceKeyframe[];
};

export type LowerThirdProps = {
  title: string;
  subtitle: string;
  tag?: string;
  accent_color?: string;
  duration_sec?: number;
};

export interface WordTimestamp {
  word: string;
  start: number;
  end: number;
  scene_id?: string;
}

export type Shorts9x16Props = {
  hook_banner: string;
  accent_badge?: string;
  media_src?: string;
  media_type?: 'video' | 'image' | 'none';
  media_headline?: string;
  media_metric?: string;
  media_sublabel?: string;
  watermark?: string;
  caption_font_px?: number;
  caption_window_words?: number;
  duration_sec?: number;
  words: WordTimestamp[];
};

export function normalizeTelemetryPoints(
  points: TelemetryPointInput[]
): NormalizedTelemetryPoint[] {
  if (!Array.isArray(points) || points.length === 0) {
    return [];
  }

  return points
    .map((pt, idx) => {
      const distance =
        typeof pt.distance === 'number'
          ? pt.distance
          : typeof pt.Distance === 'number'
            ? pt.Distance
            : idx * 100;
      const speed =
        typeof pt.speed === 'number'
          ? pt.speed
          : typeof pt.Speed === 'number'
            ? pt.Speed
            : 0;
      const rawThrottle =
        typeof pt.throttle === 'number'
          ? pt.throttle
          : typeof pt.Throttle === 'number'
            ? pt.Throttle
            : 0;
      const throttle = Math.max(0, Math.min(100, rawThrottle));
      const rawBrake = pt.brake !== undefined ? pt.brake : pt.Brake;
      const brake =
        typeof rawBrake === 'boolean'
          ? rawBrake
            ? 100
            : 0
          : typeof rawBrake === 'number'
            ? Math.max(0, Math.min(100, rawBrake <= 1 ? rawBrake * 100 : rawBrake))
            : 0;
      const gear =
        typeof pt.gear === 'number'
          ? pt.gear
          : typeof pt.nGear === 'number'
            ? pt.nGear
            : undefined;

      return { distance, speed, throttle, brake, gear };
    })
    .sort((a, b) => a.distance - b.distance);
}

export function sampleSeriesAtDistance(
  points: NormalizedTelemetryPoint[],
  targetDistance: number
): NormalizedTelemetryPoint {
  if (points.length === 0) {
    return { distance: targetDistance, speed: 0, throttle: 0, brake: 0 };
  }
  if (targetDistance <= points[0].distance) {
    return points[0];
  }
  const last = points[points.length - 1];
  if (targetDistance >= last.distance) {
    return last;
  }

  for (let i = 0; i < points.length - 1; i++) {
    const a = points[i];
    const b = points[i + 1];
    if (targetDistance >= a.distance && targetDistance <= b.distance) {
      const span = b.distance - a.distance;
      const t = span > 0 ? (targetDistance - a.distance) / span : 0;
      return {
        distance: targetDistance,
        speed: a.speed + (b.speed - a.speed) * t,
        throttle: a.throttle + (b.throttle - a.throttle) * t,
        brake: a.brake + (b.brake - a.brake) * t,
        gear: t < 0.5 ? a.gear : b.gear,
      };
    }
  }
  return last;
}

export function calcDurationInFrames(
  durationSec: number | undefined,
  defaultSec: number
): number {
  const sec =
    typeof durationSec === 'number' && Number.isFinite(durationSec) && durationSec > 0
      ? durationSec
      : defaultSec;
  return Math.max(1, Math.round(sec * VIDEO_FPS));
}
