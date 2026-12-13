/**
 * VOX Documentary + Naomi Cookbook — Core Deterministic Animation Utilities
 * Implements Section 6 & Section 7 of VOX_Documentary_Scene_-_Guia_Completo_para_Antigravity__AGY_.md
 * Zero Math.random() — 100% deterministic for flicker-free Remotion renders.
 */
import { interpolate } from 'remotion';

export const clamp = {
  extrapolateLeft: 'clamp' as const,
  extrapolateRight: 'clamp' as const,
};

/** 1. Posterize Time (default 18 fps on 30 fps timeline — authentic Vox tactile cadence) */
export const posterizeFrame = (frame: number, baseFps = 30, targetFps = 18): number =>
  Math.floor((frame / baseFps) * targetFps) * (baseFps / targetFps);

/** 2. Deterministic Wiggle (no Math.random() — organic handheld camera micro-drift) */
export const wiggle1D = (t: number, freq: number, amp: number, seed: number): number =>
  amp *
  (0.65 * Math.sin(t * freq * Math.PI * 2 + seed) +
    0.35 * Math.sin(t * freq * 2.71828 * Math.PI + seed * 1.7));

/** 3. Inertial Bounce (physical cardboard/cutout pop-in overshoot) */
export const inertialBounce = (t: number, amp = 0.08, freq = 2.5, decay = 5.0): number =>
  t <= 0 ? 0 : (amp * Math.sin(freq * t * Math.PI * 2)) / Math.exp(decay * t);

/** Smooth cubic ease-out for snappy editorial entrances */
export const easeOutCubic = (x: number): number => {
  const c = Math.max(0, Math.min(1, x));
  return 1 - Math.pow(1 - c, 3);
};

/** Smooth S-curve for camera dives */
export const easeInOutCubic = (x: number): number => {
  const c = Math.max(0, Math.min(1, x));
  return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
};

/** Multi-stage Vox Camera Rig (cumulative zoom, panX, panY, tiltDeg + deterministic wiggle) */
export interface CameraTransform {
  scale: number;
  tx: number;
  ty: number;
  rotDeg: number;
  transformCss: string;
}

export const computeVoxCamera = (
  pFrame: number,
  totalFrames = 120,
  opts?: {
    zStart?: number;
    zMid?: number;
    zEnd?: number;
    panX?: [number, number];
    panY?: [number, number];
    rotDeg?: [number, number];
    wiggleAmp?: number;
    seed?: number;
  },
): CameraTransform => {
  const {
    zStart = 1.08,
    zMid = 1.02,
    zEnd = 1.06,
    panX = [0, -18],
    panY = [0, -10],
    rotDeg = [0, -0.6],
    wiggleAmp = 4.5,
    seed = 1.3,
  } = opts || {};

  const t = pFrame / 30;
  const mid = totalFrames * 0.48;
  const scale =
    pFrame <= mid
      ? interpolate(pFrame, [0, mid], [zStart, zMid], clamp)
      : interpolate(pFrame, [mid, totalFrames], [zMid, zEnd], clamp);

  const tx = interpolate(pFrame, [0, totalFrames], panX, clamp) + wiggle1D(t, 0.9, wiggleAmp, seed);
  const ty = interpolate(pFrame, [0, totalFrames], panY, clamp) + wiggle1D(t, 1.1, wiggleAmp * 0.75, seed + 4.1);
  const rot =
    interpolate(pFrame, [0, totalFrames], rotDeg, clamp) +
    wiggle1D(t, 0.55, 0.16, seed + 8.7);

  return {
    scale,
    tx,
    ty,
    rotDeg: rot,
    transformCss: `translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0) scale(${scale.toFixed(4)}) rotate(${rot.toFixed(3)}deg)`,
  };
};
