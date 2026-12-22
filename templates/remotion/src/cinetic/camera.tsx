// Cinetic-VOX 3D camera stage (adapted from Leonxlnx/cinetic, MIT).
// Sub-pixel float64 transforms on preserve-3d stage; zero screen shake.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { ease, logScale, mix, type Ease } from './motion';

export type Cam = {
  x?: number;
  y?: number;
  zoom?: number;
  rx?: number;
  ry?: number;
  rz?: number;
};

export type CamKey = Cam & {
  f: number;
  curve?: Ease;
  cut?: boolean;
  curves?: { pan?: Ease; zoom?: Ease; rot?: Ease };
};

const read = (k: Cam) => ({
  x: k.x ?? 0,
  y: k.y ?? 0,
  zoom: k.zoom ?? 1,
  rx: k.rx ?? 0,
  ry: k.ry ?? 0,
  rz: k.rz ?? 0,
});

export const camAt = (frame: number, keys: CamKey[]) => {
  if (!keys.length) return read({});
  if (frame <= keys[0].f) return read(keys[0]);
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i];
    const b = keys[i + 1];
    if (frame <= b.f) {
      if (b.cut) return read(frame < b.f ? a : b);
      const t = (frame - a.f) / Math.max(1, b.f - a.f);
      const base = b.curve ?? ease.inOut;
      const pp = (b.curves?.pan ?? base)(t);
      const pz = (b.curves?.zoom ?? base)(t);
      const pr = (b.curves?.rot ?? base)(t);
      const A = read(a);
      const B = read(b);
      return {
        x: mix(pp, A.x, B.x),
        y: mix(pp, A.y, B.y),
        zoom: logScale(A.zoom, B.zoom, pz),
        rx: mix(pr, A.rx, B.rx),
        ry: mix(pr, A.ry, B.ry),
        rz: mix(pr, A.rz, B.rz),
      };
    }
  }
  return read(keys[keys.length - 1]);
};

/** Living camera push & subtle angle drift so held shots never freeze like slides. */
export const drift = (frame: number, dur: number, push = 0.035, turn = 0.7) => {
  const p = Math.min(1, Math.max(0, frame / Math.max(1, dur)));
  return {
    zoom: 1 + push * ease.glide(p),
    ry: turn * (p - 0.5),
    rx: turn * 0.4 * (p - 0.5),
  };
};

export const Camera: React.FC<{
  keys?: CamKey[];
  cam?: Cam;
  perspective?: number;
  origin?: string;
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({ keys, cam, perspective = 2200, origin = '50% 50%', style, children }) => {
  const frame = useCurrentFrame();
  const c = cam ? read(cam) : camAt(frame, keys ?? []);
  return (
    <AbsoluteFill style={{ perspective, perspectiveOrigin: '50% 50%', overflow: 'hidden', ...style }}>
      <AbsoluteFill
        style={{
          transformStyle: 'preserve-3d',
          transformOrigin: origin,
          transform: `scale(${c.zoom.toFixed(5)}) rotateX(${c.rx.toFixed(4)}deg) rotateY(${c.ry.toFixed(4)}deg) rotateZ(${c.rz.toFixed(4)}deg) translate3d(${(-c.x).toFixed(2)}px, ${(-c.y).toFixed(2)}px, 0)`,
        }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const At: React.FC<{
  x?: number;
  y?: number;
  z?: number;
  rx?: number;
  ry?: number;
  rz?: number;
  scale?: number;
  anchor?: 'center' | 'topleft';
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({ x = 960, y = 540, z = 0, rx = 0, ry = 0, rz = 0, scale = 1, anchor = 'center', style, children }) => (
  <div
    style={{
      position: 'absolute',
      left: 0,
      top: 0,
      transformStyle: 'preserve-3d',
      transform: `translate(${x.toFixed(2)}px, ${y.toFixed(2)}px) ${anchor === 'center' ? 'translate(-50%, -50%) ' : ''}translateZ(${z.toFixed(2)}px) rotateX(${rx.toFixed(3)}deg) rotateY(${ry.toFixed(3)}deg) rotateZ(${rz.toFixed(3)}deg) scale(${scale.toFixed(4)})`,
      ...style,
    }}
  >
    {children}
  </div>
);
