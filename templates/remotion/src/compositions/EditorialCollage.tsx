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

// Exact palette from video-ref.txt
const BLUE = '#1c33d8';
const CREAM = '#efe9dc';
const DARK = '#0b0d12';
const RED = '#e5262c';
const YELLOW = '#ffd400';

// Distressed number mask SVG (exact feTurbulence recipe from video-ref.txt)
const DISTRESS_SVG = encodeURIComponent(
  `<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.42" numOctaves="4"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  -13 0 0 0 8.9"/></filter><rect width="600" height="600" filter="url(#n)"/></svg>`
);
const DISTRESS_MASK = `url("data:image/svg+xml,${DISTRESS_SVG}")`;

const FONT_DISPLAY = '"Archivo", "Impact", "Liberation Sans", sans-serif';
const FONT_CAPTION = '"Plus Jakarta Sans", "Inter", "Liberation Sans", sans-serif';

interface WordItem {
  w: string;
  s: number;
  e: number;
}

// Helper W() from video-ref.txt — exact Whisper timestamps from voice_fast.wav (23.54s)
function parseWords(spec: string): WordItem[] {
  const tokens = spec.trim().split(/\s+/);
  return tokens.map((tok, idx) => {
    const [w, ts] = tok.split('@');
    const s = parseFloat(ts);
    const next = tokens[idx + 1] ? parseFloat(tokens[idx + 1].split('@')[1]) : s + 0.35;
    return { w: w.replace(/_/g, ' '), s, e: Math.max(s + 0.14, next) };
  });
}

const WORDS = parseWords(
  'O@0.00 que@0.16 Ferruccio@0.32 Lamborghini@0.78 e@1.30 Enzo@1.54 Ferrari@1.80 têm@2.14 em@2.38 comum?@2.54 ' +
    'Em@3.12 1948,@3.22 Ferruccio@4.36 montava@4.62 tratores,@4.98 ' +
    'e@5.44 andava@5.74 de@5.96 Ferrari@6.18 com@6.40 a@6.62 embreagem@6.66 sempre@7.04 patinando.@7.38 ' +
    'Só@8.22 que@8.34 em@8.48 1963,@8.64 ele@9.86 foi@9.96 reclamar@10.14 com@10.54 Enzo,@10.68 ' +
    'e@10.98 ouviu@11.28 pra@11.58 voltar@11.70 pros@12.02 tratores.@12.22 ' +
    'Aí@12.98 contratou@13.14 o@13.64 ex-engenheiro@13.74 da@14.24 Ferrari,@14.42 ' +
    'e@14.70 em@15.08 cinco@15.26 meses,@15.48 lançou@16.14 um@16.34 V12@16.48 em@16.92 Turim.@17.20 ' +
    'Em@17.76 1966,@18.00 veio@19.16 o@19.26 Miura,@19.48 o@19.88 primeiro@19.98 supercarro,@20.32 ' +
    'e@21.16 um@21.28 insulto@21.52 criou@21.92 a@22.18 maior@22.36 rival@22.60 da@22.86 Ferrari.@23.06'
);

// MediaPipe Face Landmarker exact rig coordinates (auto-detected on Colab)
const RIG_FERRUCCIO = {
  mouth_line_y: 0.5716,
  mouth_center_x: 0.7289,
  mouth_width: 0.0891,
  chin_x: 0.7264,
  chin_y: 0.6788,
  mouth_to_chin: 0.1072,
  neck_pivot_x: 0.7264,
  neck_pivot_y: 0.7771,
};

const RIG_ENZO = {
  mouth_line_y: 0.2472,
  mouth_center_x: 0.5878,
  mouth_width: 0.111,
  chin_x: 0.5833,
  chin_y: 0.3008,
  mouth_to_chin: 0.0536,
  neck_pivot_x: 0.5833,
  neck_pivot_y: 0.346,
};

const ASSET = (name: string) => staticFile(`ferrari_lambo/${name}`);

// Whip-pan scene wrapper (chicote: 320px + blur 16px -> 0 in 0.16s easeOutCubic)
const Chicote: React.FC<{
  tAbs: number;
  t0: number;
  skip?: boolean;
  children: React.ReactNode;
}> = ({ tAbs, t0, skip, children }) => {
  const dt = tAbs - t0;
  const p = skip ? 1 : interpolate(dt, [0, 0.16], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const tx = (1 - p) * 320;
  const blur = (1 - p) * 16;
  return (
    <AbsoluteFill
      style={{
        transform: `translateX(${tx}px)`,
        filter: blur > 0.2 ? `blur(${blur}px)` : undefined,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

// Royal Blue background with fine white halftone dots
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

// Cream editorial background (optional grid)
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

// B&W Cutout with halftone dots + automatic talking-chin rig (exact video-ref.txt recipe)
const CutoutRig: React.FC<{
  src: string;
  rig: typeof RIG_FERRUCCIO;
  tAbs: number;
  talking?: boolean;
  silhouette?: boolean;
  style?: React.CSSProperties;
}> = ({ src, rig, tAbs, talking = false, silhouette = false, style }) => {
  const syl = talking ? Math.max(0, Math.sin(tAbs * 6.5 * Math.PI * 2)) * (0.65 + 0.35 * Math.sin(tAbs * 11.3)) : 0;
  const dropPct = syl * rig.mouth_to_chin * 16; // 16% of mouth_to_chin in % of image height
  const headRot = talking ? Math.sin(tAbs * 4.2) * 1.6 : Math.sin(tAbs * 1.6) * 0.6;
  const headNod = talking ? Math.sin(tAbs * 8.4) * 3 : 0;

  const my = rig.mouth_line_y * 100;
  const cx = rig.chin_x * 100;
  const rx = rig.mouth_width * 95;
  const ry = rig.mouth_to_chin * 78;
  const cy = my + rig.mouth_to_chin * 55;

  const bwFilter = silhouette ? 'brightness(0)' : 'grayscale(1) contrast(1.3)';

  return (
    <div
      style={{
        position: 'relative',
        transformOrigin: `${rig.neck_pivot_x * 100}% ${rig.neck_pivot_y * 100}%`,
        transform: `rotate(${headRot}deg) translateY(${headNod}px)`,
        ...style,
      }}
    >
      {/* Base cutout */}
      <Img
        src={src}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'contain',
          filter: bwFilter,
          display: 'block',
        }}
      />

      {/* Talking mouth dark gap + animated chin layer */}
      {talking && !silhouette && (
        <>
          <div
            style={{
              position: 'absolute',
              left: `${(rig.mouth_center_x - rig.mouth_width * 0.4) * 100}%`,
              top: `${my - 0.5}%`,
              width: `${rig.mouth_width * 80}%`,
              height: `${Math.max(0.8, dropPct + 1.2)}%`,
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
                filter: bwFilter,
              }}
            />
          </div>
        </>
      )}

      {/* Halftone dot screen strictly masked inside the cutout */}
      {!silhouette && (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            backgroundImage: 'radial-gradient(circle, rgba(0,0,0,0.55) 38%, transparent 42%)',
            backgroundSize: '7px 7px',
            mixBlendMode: 'multiply',
            opacity: 0.5,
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
  );
};

// Tilted Red or White-Blue Editorial Tag (Etiqueta)
const Tag: React.FC<{
  text: string;
  tAbs: number;
  tEnter: number;
  variant?: 'red' | 'white';
  fontSize?: number;
  rotate?: number;
  style?: React.CSSProperties;
}> = ({ text, tAbs, tEnter, variant = 'red', fontSize = 44, rotate = -1.6, style }) => {
  const dt = tAbs - tEnter;
  if (dt < 0) return null;
  const s = interpolate(dt, [0, 0.16], [0.6, 1], {
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.back(2.2)),
  });
  return (
    <div
      style={{
        display: 'inline-block',
        padding: '10px 26px',
        backgroundColor: variant === 'red' ? RED : '#ffffff',
        color: variant === 'red' ? '#ffffff' : BLUE,
        border: variant === 'white' ? `3px solid ${BLUE}` : 'none',
        fontFamily: FONT_DISPLAY,
        fontWeight: 900,
        fontSize,
        letterSpacing: '0.02em',
        textTransform: 'uppercase',
        transform: `rotate(${rotate}deg) scale(${s})`,
        boxShadow: '0 10px 28px rgba(0,0,0,0.35)',
        whiteSpace: 'nowrap',
        ...style,
      }}
    >
      {text}
    </div>
  );
};

// Giant Distressed Number / Word (Archivo 900 + feTurbulence mask + slam + shake)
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
}> = ({ main, sub, tAbs, tEnter, mainSize = 270, subSize = 105, color = '#ffffff', strokeOnCream = false, style }) => {
  const dt = tAbs - tEnter;
  if (dt < 0) return null;
  const sc = interpolate(dt, [0, 0.18], [1.22, 1], { extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const bl = interpolate(dt, [0, 0.16], [16, 0], { extrapolateRight: 'clamp' });
  const shakeX = dt < 0.18 ? Math.sin(dt * 95) * (1 - dt / 0.18) * 10 : 0;
  const shakeY = dt < 0.18 ? Math.cos(dt * 110) * (1 - dt / 0.18) * 7 : 0;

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
          WebkitTextStroke: strokeOnCream ? `4px ${DARK}` : undefined,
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
            letterSpacing: '0.02em',
            marginTop: 8,
            whiteSpace: 'nowrap',
          }}
        >
          {sub}
        </div>
      )}
    </div>
  );
};

// Word-by-word caption in upper third with chromatic aberration (exact video-ref.txt recipe)
const CaptionsOverlay: React.FC<{
  tAbs: number;
  phraseStart: number;
  phraseEnd: number;
  darkText?: boolean;
}> = ({ tAbs, phraseStart, phraseEnd, darkText = false }) => {
  const phraseWords = WORDS.filter((x) => x.s >= phraseStart - 0.05 && x.s < phraseEnd - 0.05);
  return (
    <div
      style={{
        position: 'absolute',
        top: 195,
        left: 70,
        right: 70,
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'center',
        gap: '10px 18px',
        zIndex: 40,
      }}
    >
      {phraseWords.map((item, i) => {
        const dt = tAbs - item.s;
        if (dt < 0) return null;
        const p = interpolate(dt, [0, 0.2], [0, 1], { extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
        const ty = (1 - p) * 14;
        const blur = (1 - p) * 10;
        return (
          <span
            key={i}
            style={{
              fontFamily: FONT_CAPTION,
              fontWeight: 800,
              fontSize: 66,
              lineHeight: 1.15,
              color: darkText ? DARK : '#ffffff',
              textShadow: darkText
                ? 'none'
                : '-2px 0 rgba(229,38,44,0.75), 2px 0 rgba(0,220,255,0.75), 0 6px 18px rgba(0,0,0,0.65)',
              transform: `translateY(${ty}px)`,
              filter: blur > 0.2 ? `blur(${blur}px)` : undefined,
              opacity: p,
            }}
          >
            {item.w}
          </span>
        );
      })}
    </div>
  );
};

export const EditorialCollage: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  // Determine active scene (9 scenes synced 1:1 to Whisper words!)
  const s1 = t < 3.12;
  const s2 = t >= 3.12 && t < 5.44;
  const s3 = t >= 5.44 && t < 8.22;
  const s4 = t >= 8.22 && t < 10.98;
  const s5 = t >= 10.98 && t < 12.98;
  const s6 = t >= 12.98 && t < 15.08;
  const s7 = t >= 15.08 && t < 17.76;
  const s8 = t >= 17.76 && t < 21.16;
  const s9 = t >= 21.16;

  // Scene 1 camera push on "têm em comum?" (2.14s)
  const camScale1 = interpolate(t, [2.14, 2.5], [1, 1.22], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const camBlur1 = interpolate(t, [2.14, 2.28, 2.48], [0, 8, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Scene 2 blue wall slide (3.55s -> 4.10s)
  const wallLeft2 = interpolate(t, [3.55, 4.10], [100, 14], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic) });
  const wallBlur2 = t > 3.55 && t < 4.10 ? 3 : 0;

  // Scene 3 Ferruccio drops blurred in front of white photo card then turns silhouette
  const dropY3 = interpolate(t, [5.44, 5.85], [-420, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const isSil3 = t >= 6.2;
  const silOp3 = interpolate(t, [6.55, 6.95], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Scene 5 RECUSADO stamp slam at 11.70s ("voltar")
  const stampScale5 = interpolate(t, [11.70, 11.86], [2.2, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.8)) });

  // Scene 8 red underline drawing under MIURA at 19.60s
  const lineW8 = interpolate(t, [19.55, 20.15], [0, 520], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });

  // Scene 9 finale split screen -> Miura flies across at 22.36s ("maior rival")
  const miuraX9 = interpolate(t, [22.25, 23.45], [-950, 1180], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic) });
  const leftExit9 = interpolate(t, [22.35, 22.75], [0, -560], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic) });

  return (
    <AbsoluteFill style={{ backgroundColor: DARK, overflow: 'hidden' }}>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Archivo:wght@900&family=Plus+Jakarta+Sans:wght@800&display=swap');
      `}</style>

      {/* === AUDIO TRACKS (Voice Algenib + Timed SFX) === */}
      <Audio src={ASSET('voice_fast.wav')} volume={1.0} />
      {[3.12, 5.44, 8.22, 10.98, 12.98, 15.08, 17.76, 21.16].map((ts, i) => (
        <Sequence key={`wh-${i}`} from={Math.max(0, Math.round((ts - 0.1) * fps))} durationInFrames={36}>
          <Audio src={ASSET('sfx/whoosh.wav')} volume={0.22} />
        </Sequence>
      ))}
      {[3.75, 6.70, 15.26, 18.00].map((ts, i) => (
        <Sequence key={`imp-${i}`} from={Math.round(ts * fps)} durationInFrames={30}>
          <Audio src={ASSET('sfx/impact.wav')} volume={0.26} />
        </Sequence>
      ))}
      <Sequence from={Math.round(11.70 * fps)} durationInFrames={30}>
        <Audio src={ASSET('sfx/impact.wav')} volume={0.30} />
      </Sequence>
      {[0.32, 1.54, 8.64].map((ts, i) => (
        <Sequence key={`clk-${i}`} from={Math.round(ts * fps)} durationInFrames={18}>
          <Audio src={ASSET('sfx/click.wav')} volume={0.25} />
        </Sequence>
      ))}
      <Sequence from={Math.round(13.14 * fps)} durationInFrames={28}>
        <Audio src={ASSET('sfx/paper.wav')} volume={0.22} />
      </Sequence>

      {/* === CENA 1 (0.00–3.12s): A PERGUNTA === */}
      {s1 && (
        <AbsoluteFill
          style={{
            background: `radial-gradient(ellipse 75% 48% at 50% 10%, rgba(255,255,255,0.22), transparent 65%), ${DARK}`,
            transformOrigin: '35% 62%',
            transform: `scale(${camScale1})`,
            filter: camBlur1 > 0.2 ? `blur(${camBlur1}px)` : undefined,
          }}
        >
          {/* Blue glow behind Ferruccio (left) & Red glow behind Enzo (right) */}
          <div style={{ position: 'absolute', left: -40, top: 680, width: 580, height: 760, borderRadius: '50%', background: BLUE, filter: 'blur(120px)', opacity: 0.65 }} />
          <div style={{ position: 'absolute', right: -40, top: 680, width: 580, height: 760, borderRadius: '50%', background: RED, filter: 'blur(120px)', opacity: 0.60 }} />

          <CutoutRig
            src={ASSET('ferruccio_cutout.png')}
            rig={RIG_FERRUCCIO}
            tAbs={t}
            talking={t >= 0.32 && t < 1.45}
            style={{ position: 'absolute', left: 35, bottom: 260, width: 500, height: 670 }}
          />
          <CutoutRig
            src={ASSET('enzo_cutout.png')}
            rig={RIG_ENZO}
            tAbs={t}
            talking={t >= 1.54 && t < 2.4}
            style={{ position: 'absolute', right: 35, bottom: 230, width: 490, height: 830 }}
          />

          <Tag text="FERRUCCIO" tAbs={t} tEnter={0.32} variant="white" fontSize={40} style={{ position: 'absolute', left: 95, top: 1470 }} />
          <Tag text="ENZO FERRARI" tAbs={t} tEnter={1.54} variant="red" fontSize={40} style={{ position: 'absolute', left: 490, top: 1265 }} />

          {/* Blurred foreground objects (tractor left, Miura right) */}
          <Img src={ASSET('tractor_cutout.png')} style={{ position: 'absolute', left: -120, bottom: -60, width: 440, filter: 'blur(9px) brightness(0.75)', opacity: 0.9 }} />
          <Img src={ASSET('miura_cutout.png')} style={{ position: 'absolute', right: -150, bottom: -30, width: 540, filter: 'blur(8px) brightness(0.8)', opacity: 0.9 }} />

          <div style={{ position: 'absolute', bottom: 48, width: '100%', textAlign: 'center', fontFamily: FONT_CAPTION, fontSize: 22, color: 'rgba(255,255,255,0.5)' }}>
            *fotos de domínio público / Wikimedia Commons
          </div>
          <CaptionsOverlay tAbs={t} phraseStart={0.0} phraseEnd={3.12} />
        </AbsoluteFill>
      )}

      {/* === CENA 2 (3.12–5.44s): DADO DE A (1948 TRATORES) === */}
      {s2 && (
        <Chicote tAbs={t} t0={3.12}>
          <AbsoluteFill>
            <Img
              src={ASSET('tractor_1.jpg')}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                filter: 'grayscale(0.25) contrast(1.1)',
                transform: `scale(${interpolate(t, [3.12, 5.44], [1.02, 1.1], { extrapolateRight: 'clamp' })})`,
              }}
            />
            {/* Royal blue wall sliding from right, leaving left edge of photo visible + photo card below */}
            <div
              style={{
                position: 'absolute',
                top: 0,
                bottom: 0,
                left: `${wallLeft2}%`,
                right: 0,
                backgroundColor: BLUE,
                backgroundImage: 'radial-gradient(circle, rgba(255,255,255,0.16) 1.4px, transparent 1.7px)',
                backgroundSize: '12px 12px',
                filter: wallBlur2 ? `blur(${wallBlur2}px)` : undefined,
                boxShadow: '-24px 0 60px rgba(0,0,0,0.45)',
              }}
            />
            <DistressedBigText
              main="1948"
              sub="TRATORES"
              tAbs={t}
              tEnter={3.72}
              mainSize={310}
              subSize={112}
              style={{ position: 'absolute', top: 610, left: 100, right: 40 }}
            />
            {/* Editorial photo card below number so number never sits on empty blue */}
            <div
              style={{
                position: 'absolute',
                bottom: 180,
                left: 220,
                width: 680,
                height: 390,
                backgroundColor: '#ffffff',
                padding: 14,
                transform: 'rotate(-2deg)',
                boxShadow: '0 22px 50px rgba(0,0,0,0.45)',
              }}
            >
              <Img src={ASSET('tractor_1.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
            </div>
            <CaptionsOverlay tAbs={t} phraseStart={3.12} phraseEnd={5.44} />
          </AbsoluteFill>
        </Chicote>
      )}

      {/* === CENA 3 (5.44–8.22s): DETALHE DE A (FERRARI 250 GT + SILHUETA) === */}
      {s3 && (
        <Chicote tAbs={t} t0={5.44}>
          <BlueHalftoneBg>
            {/* White-bordered Ferrari 250 GT photo card */}
            <div
              style={{
                position: 'absolute',
                top: 940,
                left: 140,
                width: 800,
                height: 500,
                backgroundColor: '#ffffff',
                padding: 16,
                transform: `rotate(1.8deg) scale(${interpolate(t, [5.44, 8.22], [0.98, 1.05], { extrapolateRight: 'clamp' })})`,
                boxShadow: '0 24px 60px rgba(0,0,0,0.45)',
              }}
            >
              <Img src={ASSET('ferrari_250_2.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
            </div>

            {/* Ferruccio drops blurred, turns black silhouette, fades out */}
            <div
              style={{
                position: 'absolute',
                left: 240,
                top: 560,
                width: 600,
                height: 790,
                transform: `translateY(${dropY3}px)`,
                opacity: silOp3,
                filter: t < 5.8 ? 'blur(8px)' : undefined,
              }}
            >
              <CutoutRig src={ASSET('ferruccio_cutout.png')} rig={RIG_FERRUCCIO} tAbs={t} silhouette={isSil3} style={{ width: '100%', height: '100%' }} />
            </div>

            <DistressedBigText
              main="250 GT"
              sub="EMBREAGEM"
              tAbs={t}
              tEnter={6.66}
              mainSize={230}
              subSize={96}
              color={YELLOW}
              style={{ position: 'absolute', top: 520, width: '100%' }}
            />
            <CaptionsOverlay tAbs={t} phraseStart={5.44} phraseEnd={8.22} />
          </BlueHalftoneBg>
        </Chicote>
      )}

      {/* === CENA 4 (8.22–10.98s): A VIRADA DE B (ENZO 1963) === */}
      {s4 && (
        <Chicote tAbs={t} t0={8.22}>
          <AbsoluteFill>
            <Img
              src={ASSET('enzo_1.jpg')}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                filter: 'grayscale(0.75) contrast(1.18) brightness(0.85)',
                transform: `scale(${interpolate(t, [8.22, 10.98], [1.14, 1.02], { extrapolateRight: 'clamp' })})`,
              }}
            />
            <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(to bottom, rgba(11,13,18,0.72) 0%, transparent 40%, rgba(11,13,18,0.65) 100%)' }} />
            <Tag text="1963" tAbs={t} tEnter={8.64} variant="red" fontSize={74} rotate={-2} style={{ position: 'absolute', left: 95, top: 820 }} />
            <Tag text="MARANELLO" tAbs={t} tEnter={9.90} variant="white" fontSize={40} rotate={1.4} style={{ position: 'absolute', left: 95, top: 945 }} />
            <CaptionsOverlay tAbs={t} phraseStart={8.22} phraseEnd={10.98} />
          </AbsoluteFill>
        </Chicote>
      )}

      {/* === CENA 5 (10.98–12.98s): O CONFLITO (ENZO FALANDO + CARIMBO RECUSADO) === */}
      {s5 && (
        <Chicote tAbs={t} t0={10.98}>
          <BlueHalftoneBg>
            {/* Archival document rising behind */}
            <div
              style={{
                position: 'absolute',
                top: interpolate(t, [10.98, 11.45], [1400, 660], { extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) }),
                left: 110,
                width: 860,
                height: 540,
                backgroundColor: CREAM,
                padding: 40,
                transform: 'rotate(-2.2deg)',
                boxShadow: '0 24px 55px rgba(0,0,0,0.45)',
              }}
            >
              <div style={{ fontFamily: FONT_DISPLAY, fontSize: 32, color: DARK, opacity: 0.45 }}>MARANELLO • 1963</div>
              <div style={{ fontFamily: FONT_CAPTION, fontWeight: 800, fontSize: 44, color: DARK, marginTop: 18 }}>
                “Você sabe dirigir um trator, mas nunca vai saber pilotar uma Ferrari.”
              </div>
            </div>

            <CutoutRig
              src={ASSET('enzo_cutout.png')}
              rig={RIG_ENZO}
              tAbs={t}
              talking={true}
              style={{ position: 'absolute', right: 40, bottom: 0, width: 640, height: 1040 }}
            />

            {/* Red Stamp RECUSADO slamming on "voltar" (11.70s) */}
            {t >= 11.70 && (
              <div
                style={{
                  position: 'absolute',
                  top: 780,
                  left: 120,
                  border: `12px solid ${RED}`,
                  padding: '16px 40px',
                  color: RED,
                  fontFamily: FONT_DISPLAY,
                  fontWeight: 900,
                  fontSize: 108,
                  transform: `rotate(-9deg) scale(${stampScale5})`,
                  backgroundColor: 'rgba(239,233,220,0.9)',
                  boxShadow: '0 14px 36px rgba(0,0,0,0.35)',
                }}
              >
                RECUSADO
              </div>
            )}
            <CaptionsOverlay tAbs={t} phraseStart={10.98} phraseEnd={12.98} />
          </BlueHalftoneBg>
        </Chicote>
      )}

      {/* === CENA 6 (12.98–15.08s): A PROVA (FUNDO CREME + DOCUMENTO V12) === */}
      {s6 && (
        <Chicote tAbs={t} t0={12.98}>
          <CreamBg>
            {/* Tilted photo card */}
            <div
              style={{
                position: 'absolute',
                top: 620,
                left: 100,
                width: 840,
                height: 520,
                backgroundColor: '#ffffff',
                padding: 16,
                transform: 'rotate(-3deg)',
                boxShadow: '0 20px 50px rgba(0,0,0,0.22)',
              }}
            >
              <Img src={ASSET('lambo_350_1.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
            </div>

            {/* Document slamming over on "contratou" (13.14s) */}
            <div
              style={{
                position: 'absolute',
                top: interpolate(t, [13.14, 13.45], [1500, 1140], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.4)) }),
                left: 150,
                width: 780,
                backgroundColor: '#ffffff',
                border: `4px solid ${DARK}`,
                padding: '32px 38px',
                transform: 'rotate(2deg)',
                boxShadow: '0 24px 55px rgba(0,0,0,0.28)',
              }}
            >
              <div style={{ fontFamily: FONT_DISPLAY, fontSize: 28, color: RED }}>SANT&apos;AGATA BOLOGNESE • 7 MAI 1963</div>
              <div style={{ fontFamily: FONT_DISPLAY, fontSize: 54, color: DARK, marginTop: 8 }}>GIOTTO BIZZARRINI</div>
              <div style={{ fontFamily: FONT_CAPTION, fontWeight: 800, fontSize: 32, color: '#444', marginTop: 6 }}>
                Ex-engenheiro-chefe da Ferrari → Motor V12 3.5L
              </div>
            </div>
            <CaptionsOverlay tAbs={t} phraseStart={12.98} phraseEnd={15.08} darkText />
          </CreamBg>
        </Chicote>
      )}

      {/* === CENA 7 (15.08–17.76s): O CONTRÁRIO (5 MESES ATRÁS DA CABEÇA DE FERRUCCIO) === */}
      {s7 && (
        <Chicote tAbs={t} t0={15.08}>
          <BlueHalftoneBg>
            {/* Giant word BEHIND Ferruccio's head */}
            <DistressedBigText
              main="5 MESES"
              sub="V12 • TURIM"
              tAbs={t}
              tEnter={15.26}
              mainSize={230}
              subSize={106}
              color={YELLOW}
              style={{ position: 'absolute', top: 820, width: '100%', zIndex: 10 }}
            />
            {/* Giant Ferruccio cutout talking IN FRONT of the text */}
            <CutoutRig
              src={ASSET('ferruccio_cutout.png')}
              rig={RIG_FERRUCCIO}
              tAbs={t}
              talking={true}
              style={{ position: 'absolute', left: 160, bottom: -40, width: 760, height: 1010, zIndex: 20 }}
            />
            <CaptionsOverlay tAbs={t} phraseStart={15.08} phraseEnd={17.76} />
          </BlueHalftoneBg>
        </Chicote>
      )}

      {/* === CENA 8 (17.76–21.16s): O DETALHE (CREME QUADRICULADO + MIURA + RISCO VERMELHO) === */}
      {s8 && (
        <Chicote tAbs={t} t0={17.76}>
          <CreamBg grid>
            <Tag text="1966" tAbs={t} tEnter={18.00} variant="red" fontSize={68} rotate={-2} style={{ position: 'absolute', left: 100, top: 590 }} />
            <DistressedBigText
              main="MIURA"
              tAbs={t}
              tEnter={19.45}
              mainSize={245}
              color={YELLOW}
              strokeOnCream
              style={{ position: 'absolute', top: 685, width: '100%' }}
            />
            {/* Red hand-drawn underline animating under MIURA */}
            <div
              style={{
                position: 'absolute',
                top: 935,
                left: 280,
                width: lineW8,
                height: 16,
                backgroundColor: RED,
                transform: 'rotate(-1.5deg)',
                borderRadius: 8,
              }}
            />
            {/* Miura proof card */}
            <div
              style={{
                position: 'absolute',
                bottom: 200,
                left: 110,
                width: 860,
                height: 520,
                backgroundColor: '#ffffff',
                padding: 16,
                transform: `rotate(1.4deg) scale(${interpolate(t, [17.76, 21.16], [0.97, 1.04], { extrapolateRight: 'clamp' })})`,
                boxShadow: '0 24px 60px rgba(0,0,0,0.28)',
              }}
            >
              <Img src={ASSET('miura_1.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
            </div>
            <CaptionsOverlay tAbs={t} phraseStart={17.76} phraseEnd={21.16} darkText />
          </CreamBg>
        </Chicote>
      )}

      {/* === CENA 9 (21.16–23.60s): O FECHO (TELA DIVIDIDA + MIURA VOANDO) === */}
      {s9 && (
        <Chicote tAbs={t} t0={21.16}>
          <AbsoluteFill>
            {/* Full top royal-blue band (0..440px) so white captions read cleanly over both halves */}
            <div style={{ position: 'absolute', top: 0, left: 0, right: 0, height: 450, backgroundColor: BLUE, zIndex: 30 }} />

            {/* Left half: Cream + Ferruccio (exits left on final beat) */}
            <div
              style={{
                position: 'absolute',
                top: 440,
                bottom: 0,
                left: leftExit9,
                width: 540,
                backgroundColor: CREAM,
                overflow: 'hidden',
              }}
            >
              <Tag text="1963" tAbs={t} tEnter={21.25} variant="red" fontSize={48} style={{ position: 'absolute', left: 50, top: 80 }} />
              <CutoutRig
                src={ASSET('ferruccio_cutout.png')}
                rig={RIG_FERRUCCIO}
                tAbs={t}
                talking={false}
                style={{ position: 'absolute', left: 20, bottom: 90, width: 500, height: 670 }}
              />
            </div>

            {/* Right half: Royal Blue + Enzo (expands full width as left exits) */}
            <div
              style={{
                position: 'absolute',
                top: 440,
                bottom: 0,
                left: 540 + leftExit9,
                right: 0,
                backgroundColor: BLUE,
                backgroundImage: 'radial-gradient(circle, rgba(255,255,255,0.16) 1.4px, transparent 1.7px)',
                backgroundSize: '12px 12px',
                overflow: 'hidden',
              }}
            >
              <Tag text="RIVAL" tAbs={t} tEnter={21.65} variant="red" fontSize={48} style={{ position: 'absolute', left: 60, top: 80 }} />
              <CutoutRig
                src={ASSET('enzo_cutout.png')}
                rig={RIG_ENZO}
                tAbs={t}
                talking={false}
                style={{ position: 'absolute', left: 30, bottom: 60, width: 490, height: 820 }}
              />
            </div>

            {/* Miura cutout flying across the screen on final beat! */}
            <Img
              src={ASSET('miura_cutout.png')}
              style={{
                position: 'absolute',
                bottom: 240,
                left: miuraX9,
                width: 920,
                zIndex: 35,
                filter: 'drop-shadow(0 30px 40px rgba(0,0,0,0.55))',
              }}
            />

            <CaptionsOverlay tAbs={t} phraseStart={21.16} phraseEnd={24.0} />
          </AbsoluteFill>
        </Chicote>
      )}

      {/* Subtle animated vignette overlay */}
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
