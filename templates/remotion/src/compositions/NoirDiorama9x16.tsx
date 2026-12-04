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

const FONT_CSS = `
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Oswald:wght@500;600;700&display=swap');
`;

const C = {
  obsidian: '#07080A',
  charcoal: '#11100E',
  amber: '#D89A4B',
  crimson: '#D92329',
  cream: '#EFE9DC',
  paper: '#DDD4C0',
  wood: '#231912',
};

const clamp = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };

/** Subtle 30fps cinema grain + deep noir vignette (fast static PNG tile) */
const NoirFilmOverlay: React.FC = () => {
  const frame = useCurrentFrame();
  const ox = (frame * 53) % 180;
  const oy = (frame * 37) % 180;
  return (
    <>
      <AbsoluteFill
        style={{
          pointerEvents: 'none',
          background:
            'radial-gradient(ellipse 76% 72% at 50% 46%, rgba(0,0,0,0) 38%, rgba(4,5,7,0.72) 86%, rgba(3,4,6,0.95) 100%)',
        }}
      />
      <AbsoluteFill
        style={{
          pointerEvents: 'none',
          opacity: 0.065,
          mixBlendMode: 'overlay',
          backgroundImage: `url(${staticFile('ep01_hook/grain_tile.png')})`,
          backgroundRepeat: 'repeat',
          backgroundPosition: `${ox}px ${oy}px`,
        }}
      />
    </>
  );
};

/** Restrained Ref-01 condensed cinema caption (2-4 words, lower third) */
const NoirCaption: React.FC<{
  lines: string[];
  startFrame: number;
  endFrame: number;
  accentWord?: string;
}> = ({ lines, startFrame, endFrame, accentWord }) => {
  const frame = useCurrentFrame();
  if (frame < startFrame || frame > endFrame) return null;
  const opacity = interpolate(
    frame,
    [startFrame, startFrame + 6, endFrame - 6, endFrame],
    [0, 1, 1, 0],
    clamp
  );
  const y = interpolate(frame, [startFrame, startFrame + 8], [14, 0], clamp);

  return (
    <div
      style={{
        position: 'absolute',
        left: 72,
        right: 72,
        bottom: 190,
        textAlign: 'center',
        opacity,
        transform: `translateY(${y}px)`,
        pointerEvents: 'none',
        zIndex: 60,
      }}
    >
      {lines.map((line, i) => (
        <div
          key={i}
          style={{
            fontFamily: "'Oswald', sans-serif",
            fontWeight: 600,
            fontSize: 54,
            lineHeight: 1.08,
            letterSpacing: '0.03em',
            textTransform: 'uppercase',
            color: accentWord && line.includes(accentWord) ? C.crimson : C.cream,
            textShadow: '0 4px 24px rgba(0,0,0,0.95), 0 2px 6px rgba(0,0,0,0.9)',
          }}
        >
          {line}
        </div>
      ))}
    </div>
  );
};

/** Ref-01 technical monospace bracket callout with 1px white leader line & anchor dot */
const TechnicalCallout: React.FC<{
  label: string;
  x: number;
  y: number;
  lineHeight?: number;
  startFrame: number;
  align?: 'left' | 'center' | 'right';
}> = ({ label, x, y, lineHeight = 80, startFrame, align = 'left' }) => {
  const frame = useCurrentFrame();
  const prog = interpolate(frame, [startFrame, startFrame + 14], [0, 1], clamp);
  if (prog <= 0) return null;

  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        pointerEvents: 'none',
        zIndex: 55,
      }}
    >
      {/* Anchor dot */}
      <div
        style={{
          width: 10,
          height: 10,
          borderRadius: '50%',
          border: '2px solid rgba(239,233,220,0.9)',
          background: C.obsidian,
          transform: `translate(-5px, -5px) scale(${prog})`,
        }}
      />
      {/* 1px vertical leader line */}
      <div
        style={{
          width: 1.5,
          height: lineHeight * prog,
          background: 'rgba(239,233,220,0.75)',
          transform: 'translateX(-0.75px)',
        }}
      />
      {/* Monospace bracket label */}
      <div
        style={{
          marginTop: 8,
          transform:
            align === 'center'
              ? 'translateX(-50%)'
              : align === 'right'
              ? 'translateX(-100%)'
              : 'translateX(-10px)',
          opacity: interpolate(prog, [0.45, 1], [0, 1], clamp),
          fontFamily: "'IBM Plex Mono', monospace",
          fontWeight: 500,
          fontSize: 23,
          letterSpacing: '0.12em',
          color: C.cream,
          whiteSpace: 'nowrap',
          textShadow: '0 2px 12px rgba(0,0,0,0.95)',
        }}
      >
        {label}
      </div>
    </div>
  );
};

/** Studio-feathered chiaroscuro character cutout with live blur (Rack Focus) + rim light */
const NoirCharacter: React.FC<{
  src: string;
  style?: React.CSSProperties;
  blurPx?: number;
  brightness?: number;
  rimColor?: string;
  scaleX?: number;
}> = ({
  src,
  style,
  blurPx = 0,
  brightness = 1,
  rimColor = 'rgba(216,154,75,0.45)',
  scaleX = 1,
}) => {
  const blurStr = blurPx > 0.2 ? ` blur(${blurPx.toFixed(1)}px)` : '';
  return (
    <div
      style={{
        position: 'absolute',
        pointerEvents: 'none',
        ...style,
      }}
    >
      {/* Lightweight radial studio rim backlight (replaces slow double CSS drop-shadow) */}
      <div
        style={{
          position: 'absolute',
          inset: '-6%',
          background: `radial-gradient(ellipse 52% 48% at 50% 38%, ${rimColor} 0%, rgba(0,0,0,0) 70%)`,
          opacity: 0.85,
          pointerEvents: 'none',
        }}
      />
      <Img
        src={staticFile(src)}
        style={{
          width: '100%',
          height: 'auto',
          display: 'block',
          position: 'relative',
          transform: `scaleX(${scaleX})`,
          filter: `grayscale(86%) sepia(14%) contrast(1.22) brightness(${brightness.toFixed(2)})${blurStr}`,
          WebkitMaskImage:
            'linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 74%, rgba(0,0,0,0) 100%)',
          maskImage:
            'linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 74%, rgba(0,0,0,0) 100%)',
        }}
      />
    </div>
  );
};

/** Polaroid archival print with tactile cream border & cast shadow */
const PolaroidPrint: React.FC<{
  src: string;
  caption?: string;
  width: number;
  rotateDeg: number;
  style?: React.CSSProperties;
}> = ({ src, caption, width, rotateDeg, style }) => (
  <div
    style={{
      position: 'absolute',
      width,
      padding: '14px 14px 34px 14px',
      background: '#E8E0CE',
      boxShadow: '0 26px 50px rgba(0,0,0,0.82), 0 4px 12px rgba(0,0,0,0.65)',
      transform: `rotate(${rotateDeg}deg)`,
      ...style,
    }}
  >
    <Img
      src={staticFile(src)}
      style={{
        width: '100%',
        height: Math.round(width * 0.62),
        objectFit: 'cover',
        display: 'block',
        filter: 'contrast(1.12) saturate(0.85)',
      }}
    />
    {caption && (
      <div
        style={{
          marginTop: 10,
          fontFamily: "'IBM Plex Mono', monospace",
          fontSize: 16,
          letterSpacing: '0.08em',
          color: '#2A2520',
          textAlign: 'center',
          fontWeight: 600,
        }}
      >
        {caption}
      </div>
    )}
  </div>
);

/** Warm amber industrial factory window glow (Ref-01 opening & loop signature) */
const IndustrialWindowBg: React.FC<{ opacity?: number }> = ({ opacity = 1 }) => (
  <AbsoluteFill style={{ opacity, background: C.obsidian }}>
    {/* Warm amber window light panel on upper left */}
    <div
      style={{
        position: 'absolute',
        left: -40,
        top: -20,
        width: 560,
        height: 760,
        background:
          'radial-gradient(ellipse at 35% 40%, rgba(232,190,126,0.52) 0%, rgba(168,118,56,0.22) 52%, rgba(7,8,10,0) 78%)',
        filter: 'blur(6px)',
      }}
    />
    {/* Subtle factory window grid mullions */}
    <svg
      width="520"
      height="680"
      style={{ position: 'absolute', left: 0, top: 0, opacity: 0.24 }}
    >
      {[110, 220, 330, 440].map((x) => (
        <line key={x} x1={x} y1={0} x2={x} y2={680} stroke="#07080A" strokeWidth="8" />
      ))}
      {[120, 240, 360, 480, 600].map((y) => (
        <line key={y} x1={0} y1={y} x2={520} y2={y} stroke="#07080A" strokeWidth="8" />
      ))}
    </svg>
  </AbsoluteFill>
);

/* ============================================================================
 * SCENE 1 (0 - 156): Opening Portrait -> 2.5D Wooden Desk Pull-Back w/ Polaroids
 * ========================================================================== */
const Scene1OpeningDesk: React.FC = () => {
  const frame = useCurrentFrame();
  const pullBack = interpolate(frame, [42, 84], [0, 1], clamp);
  const hornerBlur = interpolate(pullBack, [0, 1], [0, 6.5], clamp);
  const hornerScale = interpolate(pullBack, [0, 1], [1.08, 0.72], clamp);
  const hornerY = interpolate(pullBack, [0, 1], [290, 110], clamp);
  const hornerBright = interpolate(pullBack, [0, 1], [1.05, 0.72], clamp);

  const deskY = interpolate(pullBack, [0, 1], [1150, 0], clamp);
  const card1Slide = interpolate(frame, [62, 92], [320, 0], clamp);
  const card2Slide = interpolate(frame, [78, 110], [360, 0], clamp);
  const fadeOut = interpolate(frame, [146, 156], [1, 0], clamp);

  return (
    <AbsoluteFill style={{ background: C.obsidian, opacity: fadeOut }}>
      <IndustrialWindowBg opacity={1} />

      {/* Horner portrait (sharp at 00:00, then recedes into DOF behind desk) */}
      <NoirCharacter
        src="ep01_hook/horner_cutout.png"
        blurPx={hornerBlur}
        brightness={hornerBright}
        rimColor="rgba(216,154,75,0.42)"
        style={{
          left: '50%',
          top: hornerY,
          width: 860,
          transform: `translateX(-50%) scale(${hornerScale})`,
          transformOrigin: 'top center',
          zIndex: 10,
        }}
      />

      {/* 2.5D Perspective Wooden Investigation Desk */}
      <div
        style={{
          position: 'absolute',
          left: -140,
          right: -140,
          bottom: 240,
          height: 720,
          transform: `translateY(${deskY}px) perspective(1100px) rotateX(26deg)`,
          transformOrigin: 'bottom center',
          background:
            'linear-gradient(180deg, #3A2A1E 0%, #241911 42%, #120C08 100%)',
          borderTop: '3px solid rgba(216,154,75,0.38)',
          boxShadow: '0 -30px 90px rgba(0,0,0,0.85)',
          zIndex: 25,
        }}
      >
        {/* Subtle wood grain lines */}
        <svg width="100%" height="100%" style={{ opacity: 0.14 }}>
          {Array.from({ length: 18 }).map((_, i) => (
            <line
              key={i}
              x1={0}
              y1={i * 44}
              x2={1400}
              y2={i * 44 + (i % 2 === 0 ? 12 : -10)}
              stroke="#D89A4B"
              strokeWidth={i % 3 === 0 ? 2 : 1}
            />
          ))}
        </svg>

        {/* Polaroid 1: RB20 */}
        <PolaroidPrint
          src="ep01_hook/rb20_car.jpg"
          caption="RED BULL RB20 • 2024"
          width={450}
          rotateDeg={-6}
          style={{
            left: 195,
            top: 85 + card1Slide,
            opacity: interpolate(frame, [60, 74], [0, 1], clamp),
          }}
        />

        {/* Polaroid 2: Horner Pitwall */}
        <PolaroidPrint
          src="ep01_hook/horner_landscape.jpg"
          caption="MILTON KEYNES • HQ"
          width={430}
          rotateDeg={7}
          style={{
            right: 200,
            top: 165 + card2Slide,
            opacity: interpolate(frame, [76, 92], [0, 1], clamp),
          }}
        />
      </div>

      <NoirCaption lines={['EM 2024', 'CHRISTIAN HORNER']} startFrame={4} endFrame={62} />
      <NoirCaption
        lines={['O CARRO MAIS DOMINANTE', 'DA FÓRMULA 1']}
        startFrame={68}
        endFrame={148}
      />
    </AbsoluteFill>
  );
};

/* ============================================================================
 * SCENE 2 (156 - 300): Giant Crimson 2024 Behind Pérez + Technical Callout
 * ========================================================================== */
const Scene2CrimsonDate: React.FC = () => {
  const frame = useCurrentFrame();
  const local = frame - 156;
  const fadeIn = interpolate(local, [0, 8], [0, 1], clamp);
  const fadeOut = interpolate(local, [134, 144], [1, 0], clamp);
  const camZoom = interpolate(local, [0, 144], [1.0, 1.07], clamp);
  const dateY = interpolate(local, [4, 24], [60, 0], clamp);
  const dateOp = interpolate(local, [4, 22], [0, 1], clamp);

  return (
    <AbsoluteFill
      style={{
        background: 'radial-gradient(circle at 50% 34%, #1A1214 0%, #07080A 72%)',
        opacity: fadeIn * fadeOut,
        transform: `scale(${camZoom})`,
      }}
    >
      {/* Massive crimson 2024 BEHIND Pérez cutout (Z-depth masking) */}
      <div
        style={{
          position: 'absolute',
          top: 230,
          left: 0,
          right: 0,
          textAlign: 'center',
          fontFamily: "'Oswald', sans-serif",
          fontWeight: 700,
          fontSize: 330,
          lineHeight: 0.9,
          letterSpacing: '-0.02em',
          color: C.crimson,
          opacity: dateOp,
          transform: `translateY(${dateY}px)`,
          textShadow: '0 0 65px rgba(217,35,41,0.55), 0 0 18px rgba(217,35,41,0.4)',
          zIndex: 10,
        }}
      >
        2024
      </div>

      {/* Pérez chiaroscuro cutout IN FRONT of 2024 */}
      <NoirCharacter
        src="ep01_hook/perez_cutout.png"
        brightness={1.04}
        rimColor="rgba(217,35,41,0.52)"
        style={{
          left: '50%',
          top: 390,
          width: 820,
          transform: 'translateX(-50%)',
          zIndex: 25,
        }}
      />

      <TechnicalCallout
        label="[ CONTRATO RENOVADO • JUN 2024 ]"
        x={540}
        y={1210}
        lineHeight={78}
        startFrame={184}
        align="center"
      />

      <NoirCaption
        lines={['RENOVOU COM SERGIO PÉREZ']}
        startFrame={164}
        endFrame={226}
      />
      <NoirCaption
        lines={['NO PIOR MOMENTO', 'DA CARREIRA']}
        startFrame={230}
        endFrame={294}
        accentWord="PIOR MOMENTO"
      />
    </AbsoluteFill>
  );
};

/* ============================================================================
 * SCENE 3 (300 - 444): Tilted Cream Engineering Blueprint + Red Warning Ring
 * ========================================================================== */
const Scene3BlueprintGap: React.FC = () => {
  const frame = useCurrentFrame();
  const local = frame - 300;
  const fadeIn = interpolate(local, [0, 8], [0, 1], clamp);
  const fadeOut = interpolate(local, [134, 144], [1, 0], clamp);

  const ringProgress = interpolate(local, [34, 62], [0, 1], clamp);
  const ringPulse = 1 + 0.04 * Math.sin(local * 0.25);
  const sheetPan = interpolate(local, [0, 144], [25, -25], clamp);

  return (
    <AbsoluteFill
      style={{
        background: 'radial-gradient(circle at 50% 45%, #1D1712 0%, #07080A 78%)',
        opacity: fadeIn * fadeOut,
      }}
    >
      {/* Tilted vintage cream blueprint paper (Ref-01 00:13-00:14 signature) */}
      <div
        style={{
          position: 'absolute',
          left: '50%',
          top: '44%',
          width: 960,
          height: 1120,
          transform: `translate(-50%, -50%) translateY(${sheetPan}px) perspective(1100px) rotateX(32deg) rotateZ(-6deg)`,
          background:
            'linear-gradient(155deg, #E8DFCB 0%, #D4C8AE 60%, #B8AA8F 100%)',
          boxShadow: '0 40px 100px rgba(0,0,0,0.92), inset 0 0 80px rgba(40,30,15,0.22)',
          padding: 46,
          boxSizing: 'border-box',
          zIndex: 15,
        }}
      >
        <svg width="100%" height="100%" viewBox="0 0 868 1028">
          {/* Technical blueprint grid */}
          {Array.from({ length: 18 }).map((_, i) => (
            <line
              key={`v-${i}`}
              x1={i * 52}
              y1={0}
              x2={i * 52}
              y2={1028}
              stroke="rgba(30,25,18,0.12)"
              strokeWidth="1"
            />
          ))}
          {Array.from({ length: 20 }).map((_, i) => (
            <line
              key={`h-${i}`}
              x1={0}
              y1={i * 52}
              x2={868}
              y2={i * 52}
              stroke="rgba(30,25,18,0.12)"
              strokeWidth="1"
            />
          ))}

          {/* Blueprint title block */}
          <rect
            x="24"
            y="24"
            width="820"
            height="980"
            fill="none"
            stroke="#1C1814"
            strokeWidth="2.5"
          />
          <text
            x="54"
            y="78"
            fontFamily="IBM Plex Mono, monospace"
            fontSize="22"
            fontWeight="600"
            fill="#1C1814"
            letterSpacing="3"
          >
            FIA 2024 • RED BULL RACING • POINTS TELEMETRY
          </text>
          <line x1="24" y1="102" x2="844" y2="102" stroke="#1C1814" strokeWidth="1.5" />

          {/* Concentric engineering dial 1: Verstappen 437 PTS */}
          <g transform="translate(434, 305)">
            <circle cx="0" cy="0" r="135" fill="none" stroke="#1C1814" strokeWidth="2.5" />
            <circle cx="0" cy="0" r="105" fill="none" stroke="#1C1814" strokeWidth="1.5" strokeDasharray="8 6" />
            <circle cx="0" cy="0" r="70" fill="none" stroke="#1C1814" strokeWidth="2" />
            <line x1="-165" y1="0" x2="165" y2="0" stroke="#1C1814" strokeWidth="1" />
            <line x1="0" y1="-165" x2="0" y2="165" stroke="#1C1814" strokeWidth="1" />
            <text
              x="0"
              y="-14"
              textAnchor="middle"
              fontFamily="Oswald, sans-serif"
              fontSize="54"
              fontWeight="700"
              fill="#1C1814"
            >
              437 PTS
            </text>
            <text
              x="0"
              y="26"
              textAnchor="middle"
              fontFamily="IBM Plex Mono, monospace"
              fontSize="20"
              fontWeight="600"
              fill="#1C1814"
            >
              MAX VERSTAPPEN (1º)
            </text>
          </g>

          {/* Connecting axis lines */}
          <line x1="434" y1="440" x2="434" y2="575" stroke="#1C1814" strokeWidth="2" strokeDasharray="6 6" />

          {/* Concentric engineering dial 2: Sergio Pérez 152 PTS + RED WARNING RING */}
          <g transform="translate(434, 725)">
            <circle cx="0" cy="0" r="135" fill="none" stroke="#1C1814" strokeWidth="2.5" />
            <circle cx="0" cy="0" r="102" fill="none" stroke="#1C1814" strokeWidth="1.5" />
            <circle cx="0" cy="0" r="68" fill="none" stroke="#1C1814" strokeWidth="1.5" strokeDasharray="5 5" />

            {/* Animated crimson warning ring (exact Ref-01 00:14 cue!) */}
            <circle
              cx="0"
              cy="0"
              r={154 * ringPulse}
              fill="none"
              stroke={C.crimson}
              strokeWidth="12"
              strokeDasharray="968"
              strokeDashoffset={968 * (1 - ringProgress)}
              style={{ filter: 'drop-shadow(0 0 14px rgba(217,35,41,0.9))' }}
            />

            <text
              x="0"
              y="-14"
              textAnchor="middle"
              fontFamily="Oswald, sans-serif"
              fontSize="58"
              fontWeight="700"
              fill={C.crimson}
            >
              152 PTS
            </text>
            <text
              x="0"
              y="28"
              textAnchor="middle"
              fontFamily="IBM Plex Mono, monospace"
              fontSize="20"
              fontWeight="600"
              fill="#1C1814"
            >
              SERGIO PÉREZ (8º) • Δ -285
            </text>
          </g>
        </svg>
      </div>

      <TechnicalCallout
        label="[ DÉFICIT: -285 PONTOS ]"
        x={540}
        y={1405}
        lineHeight={54}
        startFrame={342}
        align="center"
      />

      <NoirCaption
        lines={['285 PONTOS ATRÁS', 'DE VERSTAPPEN']}
        startFrame={316}
        endFrame={436}
        accentWord="285 PONTOS"
      />
    </AbsoluteFill>
  );
};

/* ============================================================================
 * SCENE 4 (444 - 648): SIGNATURE REF-01 LIVE 2.5D RACK-FOCUS CONFRONTATION!
 * ========================================================================== */
const Scene4RackFocus: React.FC = () => {
  const frame = useCurrentFrame();
  const local = frame - 444; // 0..204 (6.8s)
  const fadeIn = interpolate(local, [0, 8], [0, 1], clamp);
  const fadeOut = interpolate(local, [194, 204], [1, 0], clamp);

  // Live Rack Focus choreography:
  // 0..56 (14.8-16.7s): Horner SHARP, Pérez BLURRED
  // 56..126 (16.7-18.9s): Rack Focus shifts -> Horner BLURRED, Pérez SHARP
  // 126..204 (18.9-21.6s): Both snap into dramatic crimson-lit focus
  const hornerBlur = interpolate(
    local,
    [0, 48, 66, 118, 136, 204],
    [0, 0, 9.5, 9.5, 0.5, 0.5],
    clamp
  );
  const hornerBright = interpolate(
    local,
    [0, 48, 66, 118, 136, 204],
    [1.12, 1.12, 0.42, 0.42, 1.05, 1.05],
    clamp
  );

  const perezBlur = interpolate(
    local,
    [0, 48, 66, 118, 136, 204],
    [9.0, 9.0, 0, 0, 0.5, 0.5],
    clamp
  );
  const perezBright = interpolate(
    local,
    [0, 48, 66, 118, 136, 204],
    [0.42, 0.42, 1.14, 1.14, 1.08, 1.08],
    clamp
  );

  const neonBlur = interpolate(
    local,
    [0, 48, 66, 118, 136, 204],
    [8.5, 8.5, 2.2, 2.2, 4.0, 4.0],
    clamp
  );
  const camScale = interpolate(local, [0, 204], [1.0, 1.08], clamp);
  const splitGlow = interpolate(local, [126, 148], [0, 1], clamp);

  return (
    <AbsoluteFill
      style={{
        background: 'radial-gradient(ellipse at 65% 24%, #2A0A0D 0%, #07080A 68%)',
        opacity: fadeIn * fadeOut,
        transform: `scale(${camScale})`,
      }}
    >
      {/* Glowing out-of-focus crimson neon sign at top (Ref-01 "Ferrari" neon homage) */}
      <div
        style={{
          position: 'absolute',
          top: 155,
          left: 0,
          right: 0,
          textAlign: 'center',
          fontFamily: "'Oswald', sans-serif",
          fontWeight: 700,
          fontSize: 96,
          letterSpacing: '0.14em',
          color: '#FF3B42',
          filter: `blur(${neonBlur}px)`,
          textShadow:
            '0 0 36px rgba(255,40,48,0.95), 0 0 90px rgba(217,35,41,0.8)',
          opacity: 0.92,
          zIndex: 5,
        }}
      >
        MILTON KEYNES
      </div>

      {/* Subtle shadowy Ricciardo in deep background */}
      <NoirCharacter
        src="ep01_hook/ricciardo_cutout.png"
        blurPx={11}
        brightness={0.26}
        rimColor="rgba(217,35,41,0.22)"
        style={{
          right: -130,
          top: 560,
          width: 480,
          opacity: 0.65,
          zIndex: 8,
        }}
      />

      {/* Midground Right: Sergio Pérez */}
      <NoirCharacter
        src="ep01_hook/perez_cutout.png"
        blurPx={perezBlur}
        brightness={perezBright}
        rimColor="rgba(217,35,41,0.58)"
        style={{
          right: -40,
          top: 430,
          width: 720,
          zIndex: 18,
        }}
      />

      {/* Dramatic crimson split crack glow on "o time rachou" */}
      <div
        style={{
          position: 'absolute',
          left: '48%',
          top: 320,
          width: 4,
          height: 980,
          background:
            'linear-gradient(180deg, rgba(217,35,41,0) 0%, rgba(255,59,66,0.9) 50%, rgba(217,35,41,0) 100%)',
          boxShadow: '0 0 35px rgba(217,35,41,0.95)',
          opacity: splitGlow * 0.78,
          transform: 'rotate(7deg)',
          zIndex: 22,
        }}
      />

      {/* Foreground Left: Christian Horner */}
      <NoirCharacter
        src="ep01_hook/horner_cutout.png"
        blurPx={hornerBlur}
        brightness={hornerBright}
        rimColor="rgba(216,154,75,0.48)"
        style={{
          left: -75,
          top: 590,
          width: 780,
          zIndex: 28,
        }}
      />

      <NoirCaption
        lines={['HORNER BANCOU A APOSTA']}
        startFrame={448}
        endFrame={504}
      />
      <NoirCaption
        lines={['PÉREZ NÃO ENTREGOU']}
        startFrame={508}
        endFrame={566}
        accentWord="NÃO ENTREGOU"
      />
      <NoirCaption
        lines={['NOS BASTIDORES,', 'O TIME RACHOU']}
        startFrame={570}
        endFrame={642}
        accentWord="RACHOU"
      />
    </AbsoluteFill>
  );
};

/* ============================================================================
 * SCENE 5 (648 - 807): Overhead Investigation Desk + Polaroids + Manila Tag
 * ========================================================================== */
const Scene5ManilaTag: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = frame - 648;
  const fadeIn = interpolate(local, [0, 8], [0, 1], clamp);
  const fadeOut = interpolate(local, [149, 159], [1, 0], clamp);

  const rotorSpin = local * 1.1;
  const tagSpring = spring({
    frame: Math.max(0, local - 26),
    fps,
    config: { damping: 11, stiffness: 120 },
  });
  const tagRotate = interpolate(tagSpring, [0, 1], [-28, -9]);
  const tagY = interpolate(tagSpring, [0, 1], [-180, 0]);
  const camPan = interpolate(local, [0, 159], [0, -35], clamp);

  return (
    <AbsoluteFill
      style={{
        background: 'linear-gradient(160deg, #271E16 0%, #15100C 55%, #090807 100%)',
        opacity: fadeIn * fadeOut,
      }}
    >
      <div style={{ position: 'absolute', inset: 0, transform: `translateY(${camPan}px)` }}>
        {/* Mechanical F1 brake rotor / clutch disc centerpiece (Ref-01 00:21-00:27 tactile motif) */}
        <svg
          width="640"
          height="640"
          viewBox="0 0 640 640"
          style={{
            position: 'absolute',
            left: '50%',
            top: 560,
            transform: `translate(-50%, -50%) rotate(${rotorSpin}deg)`,
            opacity: 0.82,
            filter: 'drop-shadow(0 28px 44px rgba(0,0,0,0.85))',
          }}
        >
          <circle cx="320" cy="320" r="285" fill="#2A2622" stroke="#6E655A" strokeWidth="14" />
          <circle cx="320" cy="320" r="235" fill="none" stroke="#4D463E" strokeWidth="26" strokeDasharray="34 14" />
          <circle cx="320" cy="320" r="155" fill="#181512" stroke="#8C7E6A" strokeWidth="8" />
          <circle cx="320" cy="320" r="82" fill="#0B0A09" stroke="#C5B69E" strokeWidth="4" />
          {Array.from({ length: 12 }).map((_, i) => {
            const a = (i * 30 * Math.PI) / 180;
            return (
              <circle
                key={i}
                cx={320 + Math.cos(a) * 192}
                cy={320 + Math.sin(a) * 192}
                r="11"
                fill="#0D0B0A"
              />
            );
          })}
        </svg>

        {/* Polaroid Top-Left: RB20 */}
        <PolaroidPrint
          src="ep01_hook/rb20_car.jpg"
          caption="RED BULL • 3º LUGAR"
          width={470}
          rotateDeg={-8}
          style={{ left: 65, top: 155, zIndex: 15 }}
        />

        {/* Polaroid Bottom-Right: McLaren MCL38 */}
        <PolaroidPrint
          src="ep01_hook/mclaren_mcl38.jpg"
          caption="MCLAREN • CAMPEÃ 2024"
          width={520}
          rotateDeg={5}
          style={{ right: 60, top: 960, zIndex: 20 }}
        />

        {/* Physical Manila Price Tag (Ref-01 "1000" tag at 00:27!) */}
        <div
          style={{
            position: 'absolute',
            left: 190,
            top: 730 + tagY,
            width: 390,
            height: 165,
            background: 'linear-gradient(135deg, #E5D6B5 0%, #CBB78E 100%)',
            boxShadow: '0 24px 50px rgba(0,0,0,0.85)',
            transform: `rotate(${tagRotate}deg)`,
            opacity: interpolate(local, [24, 34], [0, 1], clamp),
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            borderRadius: '8px 18px 18px 8px',
            zIndex: 35,
          }}
        >
          {/* Punch hole + twine ring */}
          <div
            style={{
              position: 'absolute',
              left: 24,
              top: '50%',
              transform: 'translateY(-50%)',
              width: 24,
              height: 24,
              borderRadius: '50%',
              background: '#16110D',
              border: '3px solid #967E58',
            }}
          />
          <div
            style={{
              marginLeft: 32,
              fontFamily: "'Oswald', sans-serif",
              fontWeight: 700,
              fontSize: 78,
              letterSpacing: '0.03em',
              color: C.crimson,
            }}
          >
            US$ 100M
          </div>
        </div>
      </div>

      <TechnicalCallout
        label="[ CONSTRUTORES: 3º LUGAR ]"
        x={230}
        y={1440}
        lineHeight={64}
        startFrame={676}
        align="left"
      />

      <NoirCaption
        lines={['3º NOS CONSTRUTORES']}
        startFrame={654}
        endFrame={724}
        accentWord="3º"
      />
      <NoirCaption
        lines={['PERDEU O TÍTULO', 'PARA A MCLAREN']}
        startFrame={728}
        endFrame={800}
        accentWord="MCLAREN"
      />
    </AbsoluteFill>
  );
};

/* ============================================================================
 * SCENE 6 (807 - 984): Wireframe F1 Blueprint -> Seamless Loop to Horner!
 * ========================================================================== */
const Scene6WireframeLoop: React.FC = () => {
  const frame = useCurrentFrame();
  const local = frame - 807; // 0..177 (5.9s)
  const fadeIn = interpolate(local, [0, 8], [0, 1], clamp);

  // Wireframe phase (0..115) -> Seamless loop transition back to Horner (115..177)
  const loopReveal = interpolate(local, [118, 152], [0, 1], clamp);
  const wireScale = interpolate(local, [0, 130], [0.92, 1.38], clamp);
  const wireOp = interpolate(local, [108, 134], [1, 0], clamp);
  const pulse = 0.65 + 0.35 * Math.sin(local * 0.28);

  return (
    <AbsoluteFill style={{ background: C.obsidian, opacity: fadeIn }}>
      {/* White wireframe top-down F1 chassis schematic (Ref-01 00:56-00:58 signature) */}
      <AbsoluteFill
        style={{
          justifyContent: 'center',
          alignItems: 'center',
          opacity: wireOp,
          transform: `scale(${wireScale})`,
        }}
      >
        <svg width="620" height="1220" viewBox="0 0 620 1220">
          {/* Center centerline */}
          <line
            x1="310"
            y1="40"
            x2="310"
            y2="1180"
            stroke="rgba(239,233,220,0.28)"
            strokeWidth="2"
            strokeDasharray="12 10"
          />
          {/* Front wing */}
          <path
            d="M110 150 L510 150 L495 225 L125 225 Z"
            fill="none"
            stroke={C.cream}
            strokeWidth="4"
          />
          {/* Front wheels */}
          <rect x="85" y="255" width="74" height="150" rx="14" fill="none" stroke={C.cream} strokeWidth="4" />
          <rect x="461" y="255" width="74" height="150" rx="14" fill="none" stroke={C.cream} strokeWidth="4" />
          {/* Nose & Monocoque */}
          <path
            d="M272 120 L348 120 L365 430 L445 500 L435 840 L375 940 L245 940 L185 840 L175 500 L255 430 Z"
            fill="none"
            stroke={C.cream}
            strokeWidth="4.5"
          />
          {/* Rear wheels */}
          <rect x="78" y="830" width="84" height="168" rx="14" fill="none" stroke={C.cream} strokeWidth="4" />
          <rect x="458" y="830" width="84" height="168" rx="14" fill="none" stroke={C.cream} strokeWidth="4" />
          {/* Rear wing */}
          <rect x="165" y="1030" width="290" height="72" rx="6" fill="none" stroke={C.cream} strokeWidth="4" />

          {/* Glowing Crimson Cockpit / Power Unit core */}
          <rect
            x="252"
            y="535"
            width="116"
            height="245"
            rx="24"
            fill={`rgba(217,35,41,${0.22 + pulse * 0.25})`}
            stroke={C.crimson}
            strokeWidth="5"
            style={{ filter: 'drop-shadow(0 0 22px rgba(217,35,41,0.95))' }}
          />
          <circle
            cx="310"
            cy="655"
            r="34"
            fill="none"
            stroke={C.crimson}
            strokeWidth="4"
          />
        </svg>
      </AbsoluteFill>

      {local < 118 && (
        <TechnicalCallout
          label="[ CRISE EM MILTON KEYNES ]"
          x={540}
          y={1460}
          lineHeight={52}
          startFrame={822}
          align="center"
        />
      )}

      {/* Seamless infinite loop return to exact Opening Horner Portrait */}
      {loopReveal > 0 && (
        <AbsoluteFill style={{ opacity: loopReveal }}>
          <IndustrialWindowBg opacity={1} />
          <NoirCharacter
            src="ep01_hook/horner_cutout.png"
            blurPx={0}
            brightness={1.05}
            rimColor="rgba(216,154,75,0.42)"
            style={{
              left: '50%',
              top: 290,
              width: 860,
              transform: 'translateX(-50%) scale(1.08)',
              transformOrigin: 'top center',
            }}
          />
        </AbsoluteFill>
      )}

      <NoirCaption
        lines={['UMA ÚNICA ASSINATURA', 'QUE CUSTOU MILHÕES']}
        startFrame={814}
        endFrame={905}
        accentWord="MILHÕES"
      />
      <NoirCaption
        lines={['A MAIOR CRISE DE', 'MILTON KEYNES']}
        startFrame={910}
        endFrame={974}
        accentWord="MILTON KEYNES"
      />
    </AbsoluteFill>
  );
};

export const NoirDiorama9x16: React.FC = () => {
  const frame = useCurrentFrame();

  return (
    <AbsoluteFill style={{ background: C.obsidian, overflow: 'hidden' }}>
      <style>{FONT_CSS}</style>

      {frame < 156 && <Scene1OpeningDesk />}
      {frame >= 156 && frame < 300 && <Scene2CrimsonDate />}
      {frame >= 300 && frame < 444 && <Scene3BlueprintGap />}
      {frame >= 444 && frame < 648 && <Scene4RackFocus />}
      {frame >= 648 && frame < 807 && <Scene5ManilaTag />}
      {frame >= 807 && <Scene6WireframeLoop />}

      <NoirFilmOverlay />

      {/* Ultra-subtle editorial channel watermark */}
      <div
        style={{
          position: 'absolute',
          top: 64,
          right: 54,
          fontFamily: "'IBM Plex Mono', monospace",
          fontSize: 19,
          letterSpacing: '0.14em',
          color: 'rgba(239,233,220,0.42)',
          pointerEvents: 'none',
          zIndex: 80,
        }}
      >
        SOB A VISEIRA
      </div>
    </AbsoluteFill>
  );
};
