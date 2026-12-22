// Cinetic-VOX V6.0 core motion math (adapted from Leonxlnx/cinetic, MIT).
// Pure deterministic frame math: zero Math.random(), zero shake(), sub-pixel float64.

export type Ease = (t: number) => number;

export const clamp = (v: number, a = 0, b = 1): number => Math.max(a, Math.min(b, v));

export const ease = {
  linear: (t: number) => clamp(t),
  out: (t: number) => {
    const c = clamp(t);
    return 1 - Math.pow(1 - c, 3);
  },
  in: (t: number) => {
    const c = clamp(t);
    return c * c * c;
  },
  inOut: (t: number) => {
    const c = clamp(t);
    return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
  },
  expoOut: (t: number) => {
    const c = clamp(t);
    return c >= 1 ? 1 : 1 - Math.pow(2, -10 * c);
  },
  expoIn: (t: number) => {
    const c = clamp(t);
    return c <= 0 ? 0 : Math.pow(2, 10 * c - 10);
  },
  snap: (t: number) => {
    const c = clamp(t);
    return c >= 1 ? 1 : 1 - Math.pow(1 - c, 4.5);
  },
  glide: (t: number) => {
    const c = clamp(t);
    return c * c * (3 - 2 * c);
  },
} as const;

export const at = (frame: number, start: number, dur: number, curve: Ease = ease.out): number =>
  curve(clamp((frame - start) / Math.max(0.0001, dur)));

export const mix = (p: number, a: number, b: number): number => a + (b - a) * p;

export const logScale = (from: number, to: number, p: number): number => {
  const a = Math.max(1e-3, from);
  const b = Math.max(1e-3, to);
  return a * Math.pow(b / a, clamp(p));
};

export const approach = (frame: number, start: number, halfLife = 6): number =>
  frame <= start ? 0 : 1 - Math.pow(0.5, (frame - start) / Math.max(0.001, halfLife));

// (1 + x) * exp(-x) = 0.5 at x = 1.67834699
const CRIT_HALF = 1.6783469900166608;

/** Critically damped settle from rest — smooth arrival with zero cheap bounce. */
export const settle = (frame: number, start: number, halfLife = 8): number => {
  if (frame <= start) return 0;
  const x = ((frame - start) * CRIT_HALF) / Math.max(0.001, halfLife);
  return 1 - (1 + x) * Math.exp(-x);
};

/** Smooth multi-target follow so mid-move re-aiming bends with zero corner/jerk. */
export const follow = (
  frame: number,
  targets: ReadonlyArray<readonly [number, number]>,
  halfLife = 8,
): number => {
  if (!targets.length) return 0;
  let v = targets[0][1];
  for (let i = 1; i < targets.length; i++) {
    v += (targets[i][1] - targets[i - 1][1]) * settle(frame, targets[i][0], halfLife);
  }
  return v;
};

/** Stepped editorial clock (e.g. 15fps feel on 30fps timeline for hand-drawn ink). */
export const onTwos = (frame: number, n = 2): number => Math.floor(frame / Math.max(1, n)) * Math.max(1, n);

/** Deterministic seeded float in [0, 1). */
export const rand = (seed: number): number => {
  const x = Math.sin(seed * 12.9898 + 78.233) * 43758.5453123;
  return x - Math.floor(x);
};

/** Format number in PT-BR convention (dot thousands, comma decimal). */
export const fmtPtBr = (value: number, decimals = 0, sep = '.'): string => {
  const sign = value < 0 ? '-' : '';
  const fixed = Math.abs(value).toFixed(decimals);
  const [intPart, decPart] = fixed.split('.');
  const withSep = sep ? intPart.replace(/\B(?=(\d{3})+(?!\d))/g, sep) : intPart;
  return decPart !== undefined ? `${sign}${withSep},${decPart}` : `${sign}${withSep}`;
};
