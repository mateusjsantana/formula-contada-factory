import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

const BLUE = '#1c33d8';
const CREAM = '#efe9dc';
const DARK = '#0b0d12';
const RED = '#e5262c';
const YELLOW = '#ffd400';

const DISTRESS_SVG = encodeURIComponent(
  `<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.42" numOctaves="4"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  -13 0 0 0 8.9"/></filter><rect width="600" height="600" filter="url(#n)"/></svg>`
);
const DISTRESS_MASK = `url("data:image/svg+xml,${DISTRESS_SVG}")`;

const FONT_DISPLAY = '"Archivo", "Impact", "Liberation Sans", sans-serif';
const FONT_CAPTION = '"Plus Jakarta Sans", "Inter", "Liberation Sans", sans-serif';

const ASSET = (name: string) => staticFile(`ep01_hook/${name}`);
const SFX = (name: string) => staticFile(`ferrari_lambo/sfx/${name}`);

// MediaPipe Face Landmarker rigs (auto-detected on Colab)
const RIG_HORNER = {
  mouth_line_y: 0.4977,
  mouth_center_x: 0.2873,
  mouth_width: 0.1116,
  chin_x: 0.2616,
  chin_y: 0.6062,
  mouth_to_chin: 0.1085,
  neck_pivot_x: 0.2616,
  neck_pivot_y: 0.6992,
};

const RIG_PEREZ = {
  mouth_line_y: 0.4181,
  mouth_center_x: 0.4738,
  mouth_width: 0.1387,
  chin_x: 0.4858,
  chin_y: 0.514,
  mouth_to_chin: 0.0959,
  neck_pivot_x: 0.4858,
  neck_pivot_y: 0.5986,
};

const RIG_RICCIARDO = {
  mouth_line_y: 0.4168,
  mouth_center_x: 0.5663,
  mouth_width: 0.1884,
  chin_x: 0.5531,
  chin_y: 0.5188,
  mouth_to_chin: 0.102,
  neck_pivot_x: 0.5531,
  neck_pivot_y: 0.6071,
};

const Chicote: React.FC<{ tAbs: number; t0: number; children: React.ReactNode }> = ({ tAbs, t0, children }) => {
  const dt = tAbs - t0;
  const p = interpolate(dt, [0, 0.16], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  return (
    <AbsoluteFill
      style={{
        transform: `translateX(${(1 - p) * 340}px)`,
        filter: (1 - p) * 16 > 0.2 ? `blur(${(1 - p) * 16}px)` : undefined,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

const BlueHalftoneBg: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill
    style={{
      backgroundColor: BLUE,
      backgroundImage: 'radial-gradient(circle, rgba(255,255,255,0.16) 1.4px, transparent 1.7px)',
      backgroundSize: '12px 12px',
    }}
  >
    {children}
  </AbsoluteFill>
);

const CreamBg: React.FC<{ grid?: boolean; children?: React.ReactNode }> = ({ grid, children }) => (
  <AbsoluteFill
    style={{
      backgroundColor: CREAM,
      backgroundImage: grid
        ? 'linear-gradient(rgba(11,13,18,0.08) 1px, transparent 1px), linear-gradient(90deg, rgba(11,13,18,0.08) 1px, transparent 1px)'
        : 'radial-gradient(circle, rgba(11,13,18,0.05) 1px, transparent 1.2px)',
      backgroundSize: grid ? '48px 48px' : '14px 14px',
    }}
  >
    {children}
  </AbsoluteFill>
);

const CutoutRig: React.FC<{
  src: string;
  rig: typeof RIG_HORNER;
  tAbs: number;
  talking?: boolean;
  mode?: 'studio' | 'collage';
  rimColor?: string;
  focusAmt?: number; // 0 = dim in penumbra, 1 = full spotlight
  style?: React.CSSProperties;
}> = ({ src, rig, tAbs, talking = false, mode = 'collage', rimColor = '#ffffff', focusAmt = 1, style }) => {
  const syl = talking ? Math.max(0, Math.sin(tAbs * 6.5 * Math.PI * 2)) * (0.65 + 0.35 * Math.sin(tAbs * 11.3)) : 0;
  const dropPct = syl * rig.mouth_to_chin * 16;
  const headRot = talking ? Math.sin(tAbs * 4.0) * 1.5 : Math.sin(tAbs * 1.5) * 0.5;
  const headNod = talking ? Math.sin(tAbs * 8.0) * 3 : 0;

  const my = rig.mouth_line_y * 100;
  const cx = rig.chin_x * 100;
  const rx = rig.mouth_width * 95;
  const ry = rig.mouth_to_chin * 78;
  const cy = my + rig.mouth_to_chin * 55;

  const brightness = mode === 'studio' ? interpolate(focusAmt, [0, 1], [0.46, 1.12]) : 1.02;
  const focusScale = mode === 'studio' ? interpolate(focusAmt, [0, 1], [0.97, 1.04]) : 1.0;

  // Studio mode: soft radial/vertical feather on cut shoulders & bottom so person emerges from shadow
  // Collage mode: tactile white paper-cut edge + cast shadow
  const outerMask =
    mode === 'studio'
      ? 'linear-gradient(to bottom, black 0%, black 66%, transparent 98%), linear-gradient(to right, transparent 0%, black 14%, black 86%, transparent 100%)'
      : undefined;

  const rimFilter =
    mode === 'studio'
      ? `drop-shadow(0 0 ${Math.round(10 + focusAmt * 16)}px ${rimColor}) drop-shadow(0 -4px 12px rgba(255,255,255,${(0.18 + focusAmt * 0.22).toFixed(2)}))`
      : 'drop-shadow(0 0 2px rgba(255,255,255,0.85)) drop-shadow(0 18px 34px rgba(0,0,0,0.48))';

  return (
    <div
      style={{
        position: 'relative',
        transformOrigin: `${rig.neck_pivot_x * 100}% ${rig.neck_pivot_y * 100}%`,
        transform: `scale(${focusScale}) rotate(${headRot}deg) translateY(${headNod}px)`,
        filter: rimFilter,
        ...style,
      }}
    >
      <div
        style={{
          position: 'relative',
          width: '100%',
          height: '100%',
          WebkitMaskImage: outerMask,
          maskImage: outerMask,
          WebkitMaskComposite: mode === 'studio' ? 'source-in' : undefined,
          maskComposite: mode === 'studio' ? 'intersect' : undefined,
        }}
      >
        <Img
          src={src}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'contain',
            filter: `grayscale(1) contrast(1.26) brightness(${brightness.toFixed(2)})`,
            display: 'block',
          }}
        />
        {talking && (
          <>
            <div
              style={{
                position: 'absolute',
                left: `${(rig.mouth_center_x - rig.mouth_width * 0.4) * 100}%`,
                top: `${my - 0.5}%`,
                width: `${rig.mouth_width * 80}%`,
                height: `${Math.max(0.8, dropPct + 1.1)}%`,
                borderRadius: '50%',
                backgroundColor: '#0b0d12',
                opacity: 0.8 * Math.min(1, syl * 1.5),
                filter: 'blur(1.5px)',
              }}
            />
            <div
              style={{
                position: 'absolute',
                inset: 0,
                transform: `translateY(${dropPct}%)`,
                WebkitMaskImage: `linear-gradient(to bottom, transparent ${my}%, black ${my + 3}%), radial-gradient(ellipse ${rx}% ${ry}% at ${cx}% ${cy}%, black 62%, transparent 100%)`,
                maskImage: `linear-gradient(to bottom, transparent ${my}%, black ${my + 3}%), radial-gradient(ellipse ${rx}% ${ry}% at ${cx}% ${cy}%, black 62%, transparent 100%)`,
                WebkitMaskComposite: 'source-in',
                maskComposite: 'intersect',
              }}
            >
              <Img
                src={src}
                style={{
                  width: '100%',
                  height: '100%',
                  objectFit: 'contain',
                  filter: `grayscale(1) contrast(1.26) brightness(${brightness.toFixed(2)})`,
                }}
              />
            </div>
          </>
        )}
        {/* Halftone screen masked strictly inside cutout */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            backgroundImage: 'radial-gradient(circle, rgba(0,0,0,0.55) 38%, transparent 42%)',
            backgroundSize: '7px 7px',
            mixBlendMode: 'multiply',
            opacity: 0.42,
            WebkitMaskImage: `url(${src})`,
            maskImage: `url(${src})`,
            WebkitMaskSize: 'contain',
            maskSize: 'contain',
            WebkitMaskRepeat: 'no-repeat',
            maskRepeat: 'no-repeat',
            WebkitMaskPosition: 'center',
            maskPosition: 'center',
            pointerEvents: 'none',
          }}
        />
        {/* Studio colored light-wrap / rim-tint wash */}
        {mode === 'studio' && (
          <div
            style={{
              position: 'absolute',
              inset: 0,
              background: `radial-gradient(ellipse 90% 80% at 50% 45%, transparent 45%, ${rimColor} 100%)`,
              mixBlendMode: 'screen',
              opacity: 0.16 + focusAmt * 0.22,
              WebkitMaskImage: `url(${src})`,
              maskImage: `url(${src})`,
              WebkitMaskSize: 'contain',
              maskSize: 'contain',
              WebkitMaskRepeat: 'no-repeat',
              maskRepeat: 'no-repeat',
              WebkitMaskPosition: 'center',
              maskPosition: 'center',
              pointerEvents: 'none',
            }}
          />
        )}
      </div>
    </div>
  );
};

const Tag: React.FC<{
  text: string;
  tAbs: number;
  tEnter: number;
  variant?: 'red' | 'white' | 'yellow';
  fontSize?: number;
  rotate?: number;
  style?: React.CSSProperties;
}> = ({ text, tAbs, tEnter, variant = 'red', fontSize = 42, rotate = -1.5, style }) => {
  const dt = tAbs - tEnter;
  if (dt < 0) return null;
  const s = interpolate(dt, [0, 0.16], [0.6, 1], { extrapolateRight: 'clamp', easing: Easing.out(Easing.back(2.2)) });
  const bg = variant === 'red' ? RED : variant === 'yellow' ? YELLOW : '#ffffff';
  const fg = variant === 'red' ? '#ffffff' : variant === 'yellow' ? DARK : BLUE;
  return (
    <div
      style={{
        display: 'inline-block',
        padding: '10px 26px',
        backgroundColor: bg,
        color: fg,
        border: variant === 'white' ? `3px solid ${BLUE}` : 'none',
        fontFamily: FONT_DISPLAY,
        fontWeight: 900,
        fontSize,
        letterSpacing: '0.02em',
        textTransform: 'uppercase',
        transform: `rotate(${rotate}deg) scale(${s})`,
        boxShadow: '0 10px 28px rgba(0,0,0,0.38)',
        whiteSpace: 'nowrap',
        ...style,
      }}
    >
      {text}
    </div>
  );
};

const DistressedBigText: React.FC<{
  main: string;
  sub?: string;
  tAbs: number;
  tEnter: number;
  mainSize?: number;
  subSize?: number;
  color?: string;
  strokeOnCream?: boolean;
  style?: React.CSSProperties;
}> = ({ main, sub, tAbs, tEnter, mainSize = 260, subSize = 90, color = '#ffffff', strokeOnCream = false, style }) => {
  const dt = tAbs - tEnter;
  if (dt < 0) return null;
  const sc = interpolate(dt, [0, 0.18], [1.22, 1], { extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const bl = interpolate(dt, [0, 0.16], [16, 0], { extrapolateRight: 'clamp' });
  const shakeX = dt < 0.18 ? Math.sin(dt * 95) * (1 - dt / 0.18) * 9 : 0;
  const shakeY = dt < 0.18 ? Math.cos(dt * 110) * (1 - dt / 0.18) * 6 : 0;

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        transform: `translate(${shakeX}px, ${shakeY}px) scale(${sc})`,
        filter: bl > 0.2 ? `blur(${bl}px)` : undefined,
        WebkitMaskImage: DISTRESS_MASK,
        maskImage: DISTRESS_MASK,
        WebkitMaskSize: '600px 600px',
        maskSize: '600px 600px',
        ...style,
      }}
    >
      <div
        style={{
          fontFamily: FONT_DISPLAY,
          fontWeight: 900,
          fontSize: mainSize,
          lineHeight: 0.9,
          color,
          WebkitTextStroke: strokeOnCream ? `5px ${DARK}` : undefined,
          textTransform: 'uppercase',
          letterSpacing: '-0.02em',
          whiteSpace: 'nowrap',
        }}
      >
        {main}
      </div>
      {sub && (
        <div
          style={{
            fontFamily: FONT_DISPLAY,
            fontWeight: 900,
            fontSize: subSize,
            lineHeight: 1.0,
            color,
            WebkitTextStroke: strokeOnCream ? `3px ${DARK}` : undefined,
            textTransform: 'uppercase',
            marginTop: 10,
            whiteSpace: 'nowrap',
          }}
        >
          {sub}
        </div>
      )}
    </div>
  );
};

// Kinetic highlight headline for 16:9 (clean, upper-center, zero PPT chrome)
const KineticBanner: React.FC<{ text: string; tAbs: number; tEnter: number; darkText?: boolean }> = ({
  text,
  tAbs,
  tEnter,
  darkText = false,
}) => {
  const dt = tAbs - tEnter;
  if (dt < 0) return null;
  const p = interpolate(dt, [0, 0.22], [0, 1], { extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  return (
    <div
      style={{
        position: 'absolute',
        top: 58,
        left: 110,
        right: 110,
        textAlign: 'center',
        fontFamily: FONT_CAPTION,
        fontWeight: 800,
        fontSize: 54,
        color: darkText ? DARK : '#ffffff',
        textShadow: darkText ? 'none' : '-2px 0 rgba(229,38,44,0.75), 2px 0 rgba(0,220,255,0.75), 0 6px 20px rgba(0,0,0,0.65)',
        transform: `translateY(${(1 - p) * 16}px)`,
        filter: (1 - p) * 10 > 0.2 ? `blur(${(1 - p) * 10}px)` : undefined,
        opacity: p,
        zIndex: 40,
      }}
    >
      {text}
    </div>
  );
};

export const HookEP01_16x9: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  // 7 scenes locked 1:1 to exact Whisper timestamps (41.91s)
  const s1 = t < 4.04;
  const s2 = t >= 4.04 && t < 10.44;
  const s3 = t >= 10.44 && t < 16.46;
  const s4 = t >= 16.46 && t < 24.28;
  const s5 = t >= 24.28 && t < 31.88;
  const s6 = t >= 31.88 && t < 38.62;
  const s7 = t >= 38.62;

  const cam1 = interpolate(t, [3.02, 3.65], [1, 1.18], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const wallLeft3 = interpolate(t, [12.42, 13.05], [100, 34], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic) });
  const lineW4 = interpolate(t, [20.15, 20.85], [0, 680], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const stamp5 = interpolate(t, [30.76, 30.94], [2.2, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.8)) });
  const rb20Fly7 = interpolate(t, [40.40, 41.90], [-1100, 2100], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic) });

  return (
    <AbsoluteFill style={{ backgroundColor: DARK, overflow: 'hidden' }}>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Archivo:wght@900&family=Plus+Jakarta+Sans:wght@800&display=swap');
      `}</style>

      {/* AUDIO: Algenib voice + exact Whisper-aligned SFX */}
      <Audio src={ASSET('hook_algenib.wav')} volume={1.0} />
      {[4.04, 10.44, 16.46, 24.28, 31.88, 38.62].map((ts, i) => (
        <Sequence key={`wh-${i}`} from={Math.round((ts - 0.1) * fps)} durationInFrames={36}>
          <Audio src={SFX('whoosh.wav')} volume={0.22} />
        </Sequence>
      ))}
      {[9.56, 14.36, 20.04, 30.76, 33.46].map((ts, i) => (
        <Sequence key={`imp-${i}`} from={Math.round(ts * fps)} durationInFrames={30}>
          <Audio src={SFX('impact.wav')} volume={0.28} />
        </Sequence>
      ))}
      {[0.68, 1.64, 2.58, 6.50, 36.24].map((ts, i) => (
        <Sequence key={`clk-${i}`} from={Math.round(ts * fps)} durationInFrames={18}>
          <Audio src={SFX('click.wav')} volume={0.25} />
        </Sequence>
      ))}
      {[12.52, 17.80, 26.82].map((ts, i) => (
        <Sequence key={`pap-${i}`} from={Math.round(ts * fps)} durationInFrames={28}>
          <Audio src={SFX('paper.wav')} volume={0.22} />
        </Sequence>
      ))}

      {/* === CENA 1 (0.00–4.04s): ESTÚDIO ESCURO 16:9 — OS 3 PROTAGONISTAS === */}
      {s1 && (() => {
        const allLit = interpolate(t, [3.02, 3.25], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
        const fHorner = Math.max(allLit, interpolate(t, [0.24, 0.45, 1.30, 1.55], [0.15, 1, 1, 0.25], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
        const fPerez = Math.max(allLit, interpolate(t, [1.32, 1.52, 2.15, 2.40], [0.15, 1, 1, 0.25], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
        const fRicciardo = Math.max(allLit, interpolate(t, [2.15, 2.38, 3.05, 3.30], [0.15, 1, 1, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
        return (
          <AbsoluteFill
            style={{
              background: `radial-gradient(ellipse 68% 58% at 50% 8%, rgba(255,255,255,0.22), transparent 65%), ${DARK}`,
              transformOrigin: '50% 58%',
              transform: `scale(${cam1})`,
            }}
          >
            <div style={{ position: 'absolute', left: 120, top: 240, width: 540, height: 660, borderRadius: '50%', background: RED, filter: 'blur(135px)', opacity: 0.28 + fHorner * 0.40 }} />
            <div style={{ position: 'absolute', left: 690, top: 220, width: 540, height: 660, borderRadius: '50%', background: BLUE, filter: 'blur(135px)', opacity: 0.30 + fPerez * 0.45 }} />
            <div style={{ position: 'absolute', right: 120, top: 240, width: 540, height: 660, borderRadius: '50%', background: YELLOW, filter: 'blur(135px)', opacity: 0.16 + fRicciardo * 0.28 }} />

            <CutoutRig src={ASSET('horner_cutout.png')} rig={RIG_HORNER} tAbs={t} talking={t >= 0.24 && t < 1.3} mode="studio" rimColor={RED} focusAmt={fHorner} style={{ position: 'absolute', left: 140, bottom: -20, width: 540, height: 780 }} />
            <CutoutRig src={ASSET('perez_cutout.png')} rig={RIG_PEREZ} tAbs={t} talking={t >= 1.36 && t < 2.1} mode="studio" rimColor={BLUE} focusAmt={fPerez} style={{ position: 'absolute', left: 685, bottom: -20, width: 550, height: 780 }} />
            <CutoutRig src={ASSET('ricciardo_cutout.png')} rig={RIG_RICCIARDO} tAbs={t} talking={t >= 2.18 && t < 3.0} mode="studio" rimColor={YELLOW} focusAmt={fRicciardo} style={{ position: 'absolute', right: 140, bottom: -20, width: 540, height: 780 }} />

            {/* Studio floor shadow/mist blending all 3 busts seamlessly into the dark stage */}
            <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: 290, background: 'linear-gradient(to top, rgba(11,13,18,0.96) 10%, rgba(11,13,18,0.55) 55%, transparent 100%)', pointerEvents: 'none', zIndex: 25 }} />
            {/* Overhead volumetric spotlight cone passing OVER cutouts to unify the lens */}
            <div style={{ position: 'absolute', inset: 0, background: 'radial-gradient(ellipse 60% 45% at 50% 0%, rgba(255,255,255,0.16), transparent 72%)', mixBlendMode: 'screen', pointerEvents: 'none', zIndex: 28 }} />

            <Tag text="CHRISTIAN HORNER" tAbs={t} tEnter={0.68} variant="red" fontSize={36} style={{ position: 'absolute', left: 190, bottom: 130, zIndex: 32 }} />
            <Tag text="SERGIO PÉREZ" tAbs={t} tEnter={1.64} variant="white" fontSize={36} style={{ position: 'absolute', left: 785, bottom: 165, zIndex: 32 }} />
            <Tag text="DANIEL RICCIARDO" tAbs={t} tEnter={2.58} variant="yellow" fontSize={36} style={{ position: 'absolute', right: 170, bottom: 130, zIndex: 32 }} />

            <Img src={ASSET('rb20_cutout.png')} style={{ position: 'absolute', left: -140, bottom: -110, width: 620, filter: 'blur(9px) brightness(0.75)', opacity: 0.88, zIndex: 34 }} />
            <KineticBanner text="O QUE ELES TÊM EM COMUM?" tAbs={t} tEnter={0.05} />
          </AbsoluteFill>
        );
      })()}

      {/* === CENA 2 (4.04–10.44s): STORYTELLING FOTOGRÁFICO LISO + CARIMBO DEMISSÕES === */}
      {s2 && (
        <Chicote tAbs={t} t0={4.04}>
          <AbsoluteFill>
            <Img
              src={ASSET(t < 7.56 ? 'rb20_car.jpg' : 'horner_landscape.jpg')}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                filter: t < 7.56 ? 'contrast(1.1) saturate(1.05)' : 'grayscale(0.65) contrast(1.18) brightness(0.8)',
                transform: `scale(${interpolate(t, [4.04, 10.44], [1.02, 1.1], { extrapolateRight: 'clamp' })})`,
              }}
            />
            <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(to bottom, rgba(11,13,18,0.68) 0%, transparent 35%, rgba(11,13,18,0.72) 100%)' }} />
            <Tag text="RED BULL • 2024" tAbs={t} tEnter={6.50} variant="red" fontSize={54} style={{ position: 'absolute', left: 110, bottom: 140 }} />
            {t >= 9.56 && (
              <div
                style={{
                  position: 'absolute',
                  top: 360,
                  left: 150,
                  border: `12px solid ${RED}`,
                  padding: '20px 56px',
                  color: RED,
                  fontFamily: FONT_DISPLAY,
                  fontWeight: 900,
                  fontSize: 120,
                  transform: `rotate(-7deg) scale(${interpolate(t, [9.56, 9.72], [2.1, 1], { extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.8)) })})`,
                  backgroundColor: 'rgba(239,233,220,0.92)',
                  boxShadow: '0 22px 50px rgba(0,0,0,0.5)',
                }}
              >
                DEMISSÕES
              </div>
            )}
            <KineticBanner
              text={t < 7.56 ? 'A RED BULL PERDEU OS CONSTRUTORES EM 2024...' : '...MAS NINGUÉM VIU O PREÇO DAS DEMISSÕES.'}
              tAbs={t}
              tEnter={4.15}
            />
          </AbsoluteFill>
        </Chicote>
      )}

      {/* === CENA 3 (10.44–16.46s): PAREDE AZUL ROYAL + £76M GASTO === */}
      {s3 && (
        <Chicote tAbs={t} t0={10.44}>
          <AbsoluteFill>
            <Img
              src={ASSET('horner_landscape.jpg')}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                filter: 'grayscale(0.5) contrast(1.1)',
                transform: `scale(${interpolate(t, [10.44, 16.46], [1.0, 1.07], { extrapolateRight: 'clamp' })})`,
              }}
            />
            <div
              style={{
                position: 'absolute',
                top: 0,
                bottom: 0,
                left: `${wallLeft3}%`,
                right: 0,
                backgroundColor: BLUE,
                backgroundImage: 'radial-gradient(circle, rgba(255,255,255,0.16) 1.4px, transparent 1.7px)',
                backgroundSize: '12px 12px',
                boxShadow: '-24px 0 60px rgba(0,0,0,0.5)',
              }}
            />
            {/* Tilted official UK Companies House card */}
            {t >= 12.52 && (
              <div
                style={{
                  position: 'absolute',
                  left: 120,
                  bottom: 130,
                  width: 640,
                  backgroundColor: CREAM,
                  border: `4px solid ${DARK}`,
                  padding: '28px 34px',
                  transform: 'rotate(-2.2deg)',
                  boxShadow: '0 24px 55px rgba(0,0,0,0.45)',
                }}
              >
                <div style={{ fontFamily: FONT_DISPLAY, fontSize: 28, color: RED }}>UK COMPANIES HOUSE • BALANÇO OFICIAL</div>
                <div style={{ fontFamily: FONT_CAPTION, fontWeight: 800, fontSize: 34, color: DARK, marginTop: 10 }}>
                  Rescisão de contrato — Christian Horner (Red Bull Racing + Grupo)
                </div>
              </div>
            )}
            <DistressedBigText
              main="£76M"
              sub="DE LIBRAS"
              tAbs={t}
              tEnter={14.36}
              mainSize={300}
              subSize={96}
              color={YELLOW}
              style={{ position: 'absolute', top: 270, left: 740, right: 80 }}
            />
            <KineticBanner text="SÓ PARA ENCERRAR UM CONTRATO:" tAbs={t} tEnter={10.55} />
          </AbsoluteFill>
        </Chicote>
      )}

      {/* === CENA 4 (16.46–24.28s): FUNDO CREME QUADRICULADO + 3 CARTÕES + R$ 600M === */}
      {s4 && (
        <Chicote tAbs={t} t0={16.46}>
          <CreamBg grid>
            {/* 3 tilted proof cards across the bottom */}
            <div style={{ position: 'absolute', bottom: 85, left: 100, right: 100, display: 'flex', justifyContent: 'space-between', gap: 36 }}>
              {[
                { name: 'HORNER', val: '£76,03M', img: 'horner_cutout.png', rot: -2.5, enter: 16.6 },
                { name: 'PÉREZ', val: 'US$ 20M', img: 'perez_cutout.png', rot: 1.4, enter: 17.98 },
                { name: 'RICCIARDO', val: 'US$ 18M', img: 'ricciardo_cutout.png', rot: -1.8, enter: 18.40 },
              ].map((c, idx) => (
                <div
                  key={idx}
                  style={{
                    flex: 1,
                    backgroundColor: '#ffffff',
                    border: `4px solid ${DARK}`,
                    padding: 20,
                    transform: `rotate(${c.rot}deg) translateY(${t >= c.enter ? 0 : 420}px)`,
                    transition: 'transform 0.25s ease-out',
                    boxShadow: '0 20px 44px rgba(0,0,0,0.2)',
                    display: 'flex',
                    alignItems: 'center',
                    gap: 20,
                    height: 250,
                  }}
                >
                  <Img src={ASSET(c.img)} style={{ width: 150, height: 210, objectFit: 'contain', filter: 'grayscale(1) contrast(1.25)' }} />
                  <div>
                    <div style={{ fontFamily: FONT_DISPLAY, fontSize: 34, color: RED }}>{c.name}</div>
                    <div style={{ fontFamily: FONT_DISPLAY, fontSize: 58, color: DARK }}>{c.val}</div>
                  </div>
                </div>
              ))}
            </div>

            <DistressedBigText
              main="R$ 600M"
              sub="ZERO PEÇAS NA PISTA"
              tAbs={t}
              tEnter={20.04}
              mainSize={240}
              subSize={64}
              color={YELLOW}
              strokeOnCream
              style={{ position: 'absolute', top: 205, width: '100%' }}
            />
            <div
              style={{
                position: 'absolute',
                top: 528,
                left: 620,
                width: lineW4,
                height: 16,
                backgroundColor: RED,
                transform: 'rotate(-1.2deg)',
                borderRadius: 8,
              }}
            />
            <KineticBanner text="SOMANDO AS TRÊS DEMISSÕES:" tAbs={t} tEnter={16.55} darkText />
          </CreamBg>
        </Chicote>
      )}

      {/* === CENA 5 (24.28–31.88s): SPLIT SCREEN 16:9 — TETO US$ 135M VS FORA DO TETO === */}
      {s5 && (
        <Chicote tAbs={t} t0={24.28}>
          <AbsoluteFill>
            {/* Left half: Cream + McLaren MCL38 + US$ 135M */}
            <div style={{ position: 'absolute', top: 0, bottom: 0, left: 0, width: 960, backgroundColor: CREAM, overflow: 'hidden' }}>
              <Tag text="TETO DE GASTOS FIA" tAbs={t} tEnter={25.14} variant="red" fontSize={40} style={{ position: 'absolute', left: 90, top: 185 }} />
              <DistressedBigText
                main="US$ 135M"
                sub="CADA PARAFUSO TRAVADO"
                tAbs={t}
                tEnter={27.08}
                mainSize={170}
                subSize={46}
                color={DARK}
                style={{ position: 'absolute', top: 270, left: 60, right: 60 }}
              />
              <div style={{ position: 'absolute', bottom: 85, left: 90, width: 780, height: 420, backgroundColor: '#ffffff', padding: 14, transform: 'rotate(-1.6deg)', boxShadow: '0 22px 50px rgba(0,0,0,0.22)' }}>
                <Img src={ASSET('mclaren_mcl38.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
              </div>
            </div>

            {/* Right half: Royal Blue + Horner talking + FORA DO TETO stamp */}
            <div
              style={{
                position: 'absolute',
                top: 0,
                bottom: 0,
                left: 960,
                right: 0,
                backgroundColor: BLUE,
                backgroundImage: 'radial-gradient(circle, rgba(255,255,255,0.16) 1.4px, transparent 1.7px)',
                backgroundSize: '12px 12px',
                overflow: 'hidden',
              }}
            >
              <CutoutRig src={ASSET('horner_cutout.png')} rig={RIG_HORNER} tAbs={t} talking={t >= 28.90} style={{ position: 'absolute', left: 160, bottom: -30, width: 650, height: 900 }} />
              {t >= 30.76 && (
                <div
                  style={{
                    position: 'absolute',
                    top: 115,
                    left: 110,
                    border: `12px solid ${RED}`,
                    padding: '18px 42px',
                    color: RED,
                    fontFamily: FONT_DISPLAY,
                    fontWeight: 900,
                    fontSize: 88,
                    transform: `rotate(-8deg) scale(${stamp5})`,
                    backgroundColor: 'rgba(239,233,220,0.94)',
                    boxShadow: '0 20px 44px rgba(0,0,0,0.45)',
                  }}
                >
                  FORA DO TETO
                </div>
              )}
            </div>
          </AbsoluteFill>
        </Chicote>
      )}

      {/* === CENA 6 (31.88–38.62s): O CONTRÁRIO — 285 PTS ATRÁS DA CABEÇA DE PÉREZ === */}
      {s6 && (
        <Chicote tAbs={t} t0={31.88}>
          <BlueHalftoneBg>
            <DistressedBigText
              main="285 PTS"
              sub="DE PREJUÍZO NA PISTA"
              tAbs={t}
              tEnter={33.46}
              mainSize={340}
              subSize={92}
              color={YELLOW}
              style={{ position: 'absolute', top: 190, width: '100%', zIndex: 10 }}
            />
            <CutoutRig
              src={ASSET('perez_cutout.png')}
              rig={RIG_PEREZ}
              tAbs={t}
              talking={true}
              style={{ position: 'absolute', left: 600, bottom: -60, width: 720, height: 900, zIndex: 20 }}
            />
            <Tag text="IMPÉRIO DE 20 ANOS" tAbs={t} tEnter={36.24} variant="red" fontSize={46} style={{ position: 'absolute', left: 110, bottom: 130, zIndex: 30 }} />
            <Tag text="MILTON KEYNES" tAbs={t} tEnter={37.64} variant="white" fontSize={42} style={{ position: 'absolute', right: 110, bottom: 130, zIndex: 30 }} />
            <KineticBanner text="COMO ISSO DERRUBOU UM IMPÉRIO?" tAbs={t} tEnter={32.0} />
          </BlueHalftoneBg>
        </Chicote>
      )}

      {/* === CENA 7 (38.62–42.00s): VIRADA PRO ATO 1 + RB20 VOANDO === */}
      {s7 && (
        <Chicote tAbs={t} t0={38.62}>
          <AbsoluteFill
            style={{
              background: `radial-gradient(ellipse 68% 58% at 50% 10%, rgba(255,255,255,0.22), transparent 65%), ${DARK}`,
            }}
          >
            <div style={{ position: 'absolute', left: 160, top: 200, width: 640, height: 640, borderRadius: '50%', background: RED, filter: 'blur(140px)', opacity: 0.55 }} />
            <CutoutRig src={ASSET('horner_cutout.png')} rig={RIG_HORNER} tAbs={t} talking={true} mode="studio" rimColor={RED} focusAmt={1} style={{ position: 'absolute', left: 180, bottom: -40, width: 640, height: 880 }} />
            <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: 260, background: 'linear-gradient(to top, rgba(11,13,18,0.96) 10%, transparent 100%)', pointerEvents: 'none', zIndex: 25 }} />
            <Tag text="CAPÍTULO 01 • O CHEQUE" tAbs={t} tEnter={38.80} variant="red" fontSize={44} style={{ position: 'absolute', left: 860, top: 280, zIndex: 30 }} />
            <DistressedBigText
              main="£76,03M"
              sub="O CHEQUE MAIS CARO DA F1"
              tAbs={t}
              tEnter={39.70}
              mainSize={210}
              subSize={58}
              color={YELLOW}
              style={{ position: 'absolute', left: 840, top: 370, right: 80, zIndex: 30 }}
            />
            <Img
              src={ASSET('rb20_cutout.png')}
              style={{
                position: 'absolute',
                bottom: 50,
                left: rb20Fly7,
                width: 980,
                zIndex: 35,
                filter: 'drop-shadow(0 30px 40px rgba(0,0,0,0.6))',
              }}
            />
          </AbsoluteFill>
        </Chicote>
      )}

      {/* Subtle animated 30fps film grain unifying background and cutouts under one camera lens */}
      <AbsoluteFill
        style={{
          backgroundImage: `url("data:image/svg+xml,${encodeURIComponent(
            `<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'><filter id='g'><feTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' seed='${frame % 12}'/></filter><rect width='240' height='240' filter='url(%23g)' opacity='0.55'/></svg>`
          )}")`,
          mixBlendMode: 'overlay',
          opacity: 0.14,
          pointerEvents: 'none',
          zIndex: 48,
        }}
      />

      <AbsoluteFill
        style={{
          background: 'radial-gradient(ellipse at center, transparent 58%, rgba(0,0,0,0.42) 100%)',
          pointerEvents: 'none',
          zIndex: 50,
        }}
      />
    </AbsoluteFill>
  );
};
