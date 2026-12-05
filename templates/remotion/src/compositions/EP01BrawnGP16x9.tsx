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
@import url('https://fonts.googleapis.com/css2?family=Archivo:wght@800;900&family=IBM+Plex+Mono:wght@500;600&family=Oswald:wght@500;600;700&family=Plus+Jakarta+Sans:wght@700;800&display=swap');
`;

export type EP01SceneId =
  | 's01_hook_noir'
  | 's02_turn_collage'
  | 's03_honda_2008'
  | 's04_buyout_1pound'
  | 's05_diffuser_blueprint'
  | 's06_barcelona_shock'
  | 's07_fia_rackfocus'
  | 's08_button_6of7'
  | 's09_barrichello_100'
  | 's10_interlagos_rackfocus'
  | 's11_payoff_110m'
  | 's12_outro_cta';

export interface EP01BrawnProps {
  sceneId: EP01SceneId;
}

const C = {
  obsidian: '#07080A',
  amber: '#D89A4B',
  crimson: '#D92329',
  cream: '#EFE9DC',
  royal: '#1C33D8',
  yellow: '#FFD400',
  green: '#009C3B',
};

const clamp = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };

/** Fast static PNG film grain + noir vignette */
const FilmOverlay: React.FC<{ noir?: boolean }> = ({ noir = true }) => {
  const frame = useCurrentFrame();
  const ox = (frame * 53) % 180;
  const oy = (frame * 37) % 180;
  return (
    <>
      <AbsoluteFill
        style={{
          pointerEvents: 'none',
          background: noir
            ? 'radial-gradient(ellipse 78% 76% at 50% 48%, rgba(0,0,0,0) 42%, rgba(4,5,7,0.72) 88%, rgba(3,4,6,0.95) 100%)'
            : 'radial-gradient(ellipse 84% 84% at 50% 50%, rgba(0,0,0,0) 58%, rgba(4,5,7,0.45) 100%)',
        }}
      />
      <AbsoluteFill
        style={{
          pointerEvents: 'none',
          opacity: 0.055,
          mixBlendMode: 'overlay',
          backgroundImage: `url(${staticFile('ep01_hook/grain_tile.png')})`,
          backgroundRepeat: 'repeat',
          backgroundPosition: `${ox}px ${oy}px`,
        }}
      />
    </>
  );
};

/** Restrained cinema lower-third title bar (16:9) */
const LowerCaption: React.FC<{ text: string; accent?: string; delay?: number }> = ({
  text,
  accent,
  delay = 8,
}) => {
  const frame = useCurrentFrame();
  const op = interpolate(frame, [delay, delay + 10], [0, 1], clamp);
  const y = interpolate(frame, [delay, delay + 12], [18, 0], clamp);
  return (
    <div
      style={{
        position: 'absolute',
        left: 96,
        right: 96,
        bottom: 68,
        textAlign: 'center',
        opacity: op,
        transform: `translateY(${y}px)`,
        zIndex: 60,
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          display: 'inline-block',
          padding: '10px 28px',
          background: 'rgba(7,8,10,0.72)',
          borderLeft: `5px solid ${accent || C.crimson}`,
          fontFamily: "'Oswald', sans-serif",
          fontWeight: 600,
          fontSize: 44,
          letterSpacing: '0.04em',
          textTransform: 'uppercase',
          color: C.cream,
          textShadow: '0 3px 16px rgba(0,0,0,0.9)',
        }}
      >
        {text}
      </div>
    </div>
  );
};

/** Technical monospace bracket callout */
const TechCallout: React.FC<{
  label: string;
  x: number;
  y: number;
  delay?: number;
}> = ({ label, x, y, delay = 18 }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [delay, delay + 16], [0, 1], clamp);
  if (p <= 0) return null;
  return (
    <div style={{ position: 'absolute', left: x, top: y, zIndex: 55, pointerEvents: 'none' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
        <div
          style={{
            width: 11,
            height: 11,
            borderRadius: '50%',
            border: '2px solid #EFE9DC',
            background: C.obsidian,
            transform: `scale(${p})`,
          }}
        />
        <div style={{ width: 64 * p, height: 1.5, background: 'rgba(239,233,220,0.8)' }} />
        <div
          style={{
            opacity: interpolate(p, [0.45, 1], [0, 1], clamp),
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: 22,
            fontWeight: 600,
            letterSpacing: '0.1em',
            color: C.cream,
            background: 'rgba(7,8,10,0.75)',
            padding: '6px 14px',
            border: '1px solid rgba(239,233,220,0.28)',
          }}
        >
          {label}
        </div>
      </div>
    </div>
  );
};

/** Studio-feathered cutout with optional Noir grading & live Rack Focus blur */
const StudioCutout: React.FC<{
  src: string;
  style?: React.CSSProperties;
  noir?: boolean;
  blurPx?: number;
  brightness?: number;
  rimColor?: string;
}> = ({
  src,
  style,
  noir = true,
  blurPx = 0,
  brightness = 1.04,
  rimColor = 'rgba(216,154,75,0.45)',
}) => {
  const blurStr = blurPx > 0.2 ? ` blur(${blurPx.toFixed(1)}px)` : '';
  const filter = noir
    ? `grayscale(84%) sepia(14%) contrast(1.2) brightness(${brightness.toFixed(2)})${blurStr}`
    : `grayscale(100%) contrast(1.24) brightness(${brightness.toFixed(2)})${blurStr}`;
  return (
    <div style={{ position: 'absolute', pointerEvents: 'none', ...style }}>
      <div
        style={{
          position: 'absolute',
          inset: '-8%',
          background: `radial-gradient(ellipse 52% 48% at 50% 42%, ${rimColor} 0%, rgba(0,0,0,0) 70%)`,
          opacity: 0.88,
        }}
      />
      <Img
        src={staticFile(src)}
        style={{
          width: '100%',
          height: 'auto',
          display: 'block',
          position: 'relative',
          filter,
          WebkitMaskImage:
            'linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 76%, rgba(0,0,0,0) 100%)',
          maskImage:
            'linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 76%, rgba(0,0,0,0) 100%)',
        }}
      />
    </div>
  );
};

const Polaroid: React.FC<{
  src: string;
  caption: string;
  width: number;
  rotate: number;
  style?: React.CSSProperties;
}> = ({ src, caption, width, rotate, style }) => (
  <div
    style={{
      position: 'absolute',
      width,
      padding: '12px 12px 30px 12px',
      background: '#E8E0CE',
      boxShadow: '0 24px 48px rgba(0,0,0,0.82)',
      transform: `rotate(${rotate}deg)`,
      ...style,
    }}
  >
    <Img
      src={staticFile(src)}
      style={{
        width: '100%',
        height: Math.round(width * 0.6),
        objectFit: 'cover',
        display: 'block',
        filter: 'contrast(1.1) saturate(0.9)',
      }}
    />
    <div
      style={{
        marginTop: 8,
        fontFamily: "'IBM Plex Mono', monospace",
        fontSize: 15,
        fontWeight: 600,
        color: '#201B17',
        textAlign: 'center',
      }}
    >
      {caption}
    </div>
  </div>
);

/** F1 Red + Carbon Black editorial studio halftone background */
const F1RedCarbonBg: React.FC = () => (
  <AbsoluteFill
    style={{
      background:
        'radial-gradient(ellipse 85% 75% at 28% 30%, #B8141B 0%, #52090D 46%, #0B0809 100%)',
    }}
  >
    <AbsoluteFill
      style={{
        backgroundImage: 'radial-gradient(rgba(255,255,255,0.11) 1.8px, transparent 1.8px)',
        backgroundSize: '22px 22px',
        opacity: 0.7,
      }}
    />
  </AbsoluteFill>
);

/* ---- 12 BESPOKE ESTILO C HERO SET-PIECES ---- */

const S01HookNoir: React.FC = () => {
  const frame = useCurrentFrame();
  const pull = interpolate(frame, [45, 110], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      {/* Warm factory window glow */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: 0,
          width: 780,
          height: 820,
          background:
            'radial-gradient(ellipse at 30% 35%, rgba(232,190,126,0.45) 0%, rgba(168,118,56,0.16) 55%, rgba(7,8,10,0) 80%)',
        }}
      />
      <StudioCutout
        src="ep01_brawn/ross_brawn_cutout.png"
        blurPx={interpolate(pull, [0, 1], [0, 5.5])}
        brightness={interpolate(pull, [0, 1], [1.08, 0.72])}
        style={{
          left: interpolate(pull, [0, 1], [540, 220]),
          top: interpolate(pull, [0, 1], [70, 50]),
          width: interpolate(pull, [0, 1], [780, 580]),
          zIndex: 10,
        }}
      />
      {/* 2.5D Wooden Desk sliding in */}
      <div
        style={{
          position: 'absolute',
          left: -120,
          right: -120,
          bottom: -40,
          height: 520,
          transform: `translateY(${interpolate(pull, [0, 1], [560, 0])}px) perspective(1100px) rotateX(24deg)`,
          transformOrigin: 'bottom center',
          background: 'linear-gradient(180deg, #3A2A1E 0%, #221710 50%, #110B07 100%)',
          borderTop: '3px solid rgba(216,154,75,0.42)',
          zIndex: 25,
        }}
      >
        <Polaroid
          src="ep01_brawn/brawn_bgp001_1.jpg"
          caption="BRAWN BGP 001 • 2009"
          width={420}
          rotate={-5}
          style={{ left: 320, top: 65 }}
        />
        <div
          style={{
            position: 'absolute',
            right: 340,
            top: 90,
            width: 390,
            height: 220,
            background: '#E8DFCB',
            padding: 24,
            transform: 'rotate(4deg)',
            boxShadow: '0 22px 44px rgba(0,0,0,0.82)',
          }}
        >
          <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 16, color: '#24201C' }}>
            MANAGEMENT BUYOUT • MAR 2009
          </div>
          <div
            style={{
              marginTop: 18,
              border: `6px solid ${C.crimson}`,
              color: C.crimson,
              fontFamily: "'Archivo', sans-serif",
              fontWeight: 900,
              fontSize: 78,
              textAlign: 'center',
              transform: 'rotate(-5deg)',
            }}
          >
            £1,00
          </div>
        </div>
      </div>
      <LowerCaption text="A EQUIPE DE £1 QUE QUEBROU A FÓRMULA 1" />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const S02TurnCollage: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 12, stiffness: 140 } });
  return (
    <AbsoluteFill>
      <F1RedCarbonBg />
      <div
        style={{
          position: 'absolute',
          left: 80,
          top: 72,
          fontFamily: "'Archivo', sans-serif",
          fontWeight: 900,
          fontSize: 164,
          color: C.yellow,
          letterSpacing: '-0.03em',
          transform: `scale(${0.85 + 0.15 * pop})`,
          textShadow: '0 10px 30px rgba(0,0,0,0.45)',
        }}
      >
        £1 → £110M
      </div>
      <div
        style={{
          position: 'absolute',
          left: 86,
          top: 260,
          background: C.crimson,
          color: C.cream,
          padding: '10px 22px',
          fontFamily: "'Plus Jakarta Sans', sans-serif",
          fontWeight: 800,
          fontSize: 32,
          letterSpacing: '0.04em',
        }}
      >
        EM APENAS 10 MESES • TEMPORADA 2009
      </div>
      <StudioCutout
        src="ep01_brawn/ross_brawn_cutout.png"
        noir={false}
        rimColor="rgba(255,212,0,0.5)"
        style={{ left: 90, bottom: -20, width: 470, zIndex: 20 }}
      />
      <StudioCutout
        src="ep01_brawn/jenson_button_cutout.png"
        noir={false}
        rimColor="rgba(239,233,220,0.5)"
        style={{ left: 660, bottom: -20, width: 460, zIndex: 22 }}
      />
      <StudioCutout
        src="ep01_brawn/rubens_barrichello_cutout.png"
        noir={false}
        rimColor="rgba(0,156,59,0.65)"
        style={{ right: 80, bottom: -20, width: 470, zIndex: 24 }}
      />
      <LowerCaption text="BRAWN • BUTTON • BARRICHELLO" accent={C.yellow} />
      <FilmOverlay noir={false} />
    </AbsoluteFill>
  );
};

const S03Honda2008: React.FC = () => {
  const frame = useCurrentFrame();
  const zoom = interpolate(frame, [0, 360], [1.0, 1.07], clamp);
  return (
    <AbsoluteFill
      style={{
        background: 'radial-gradient(circle at 48% 36%, #1D1214 0%, #07080A 72%)',
        transform: `scale(${zoom})`,
      }}
    >
      <div
        style={{
          position: 'absolute',
          top: 85,
          left: 0,
          right: 0,
          textAlign: 'center',
          fontFamily: "'Oswald', sans-serif",
          fontWeight: 700,
          fontSize: 390,
          lineHeight: 0.9,
          color: C.crimson,
          textShadow: '0 0 80px rgba(217,35,41,0.55)',
          zIndex: 8,
        }}
      >
        2008
      </div>
      <StudioCutout
        src="ep01_brawn/ross_brawn_cutout.png"
        rimColor="rgba(217,35,41,0.52)"
        style={{ left: 260, top: 220, width: 650, zIndex: 20 }}
      />
      <Polaroid
        src="ep01_brawn/honda_2008.jpg"
        caption="HONDA RA108 • SAÍDA DA F1"
        width={480}
        rotate={5}
        style={{ right: 150, top: 360, zIndex: 24 }}
      />
      <TechCallout label="[ 700 FUNCIONÁRIOS EM RISCO • BRACKLEY ]" x={960} y={240} delay={24} />
      <LowerCaption text="DEZEMBRO DE 2008: A HONDA ABANDONA A F1" />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const S04Buyout1Pound: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const spin = frame * 0.9;
  const tagSpr = spring({ frame: Math.max(0, frame - 20), fps, config: { damping: 11, stiffness: 120 } });
  return (
    <AbsoluteFill style={{ background: 'linear-gradient(155deg, #281E15 0%, #140F0B 55%, #080706 100%)' }}>
      <svg
        width="680"
        height="680"
        viewBox="0 0 680 680"
        style={{
          position: 'absolute',
          left: '50%',
          top: '48%',
          transform: `translate(-50%, -50%) rotate(${spin}deg)`,
          opacity: 0.72,
        }}
      >
        <circle cx="340" cy="340" r="300" fill="#28231E" stroke="#70665A" strokeWidth="14" />
        <circle cx="340" cy="340" r="245" fill="none" stroke="#4D453D" strokeWidth="28" strokeDasharray="36 14" />
        <circle cx="340" cy="340" r="145" fill="#15120F" stroke="#9C8D77" strokeWidth="7" />
      </svg>
      <Polaroid src="ep01_brawn/honda_2008.jpg" caption="CHASSI HONDA • 2008" width={460} rotate={-7} style={{ left: 130, top: 130 }} />
      <Polaroid src="ep01_brawn/brawn_bgp001_2.jpg" caption="MOTOR MERCEDES V8 ADAPTADO" width={480} rotate={6} style={{ right: 130, top: 470 }} />
      {/* Swinging Manila Tag */}
      <div
        style={{
          position: 'absolute',
          left: 730,
          top: 330 + interpolate(tagSpr, [0, 1], [-180, 0]),
          width: 440,
          height: 180,
          background: 'linear-gradient(135deg, #E5D6B5 0%, #CBB78E 100%)',
          boxShadow: '0 26px 56px rgba(0,0,0,0.85)',
          transform: `rotate(${interpolate(tagSpr, [0, 1], [-24, -7])}deg)`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          borderRadius: '10px 20px 20px 10px',
          zIndex: 35,
        }}
      >
        <div
          style={{
            position: 'absolute',
            left: 26,
            width: 24,
            height: 24,
            borderRadius: '50%',
            background: '#16110D',
            border: '3px solid #967E58',
          }}
        />
        <div style={{ marginLeft: 28, fontFamily: "'Oswald', sans-serif", fontWeight: 700, fontSize: 92, color: C.crimson }}>
          £1 LIBRA
        </div>
      </div>
      <TechCallout label="[ MARÇO 2009 • MANAGEMENT BUYOUT ]" x={160} y={760} delay={28} />
      <LowerCaption text="COMPRADA POR £1 — ADAPTADA PARA MOTOR MERCEDES V8" />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const S05DiffuserBlueprint: React.FC = () => {
  const frame = useCurrentFrame();
  const ringProg = interpolate(frame, [30, 80], [0, 1], clamp);
  const pulse = 1 + 0.04 * Math.sin(frame * 0.25);
  return (
    <AbsoluteFill style={{ background: 'radial-gradient(circle at 50% 48%, #1C1611 0%, #07080A 78%)' }}>
      <div
        style={{
          position: 'absolute',
          left: '50%',
          top: '46%',
          width: 1380,
          height: 760,
          transform: `translate(-50%, -50%) perspective(1200px) rotateX(22deg) rotateZ(-3deg)`,
          background: 'linear-gradient(155deg, #E8DFCB 0%, #D4C8AE 60%, #B8AA8F 100%)',
          boxShadow: '0 40px 100px rgba(0,0,0,0.92)',
          padding: 36,
        }}
      >
        <svg width="100%" height="100%" viewBox="0 0 1308 688">
          {Array.from({ length: 26 }).map((_, i) => (
            <line key={`v${i}`} x1={i * 52} y1={0} x2={i * 52} y2={688} stroke="rgba(28,24,20,0.12)" />
          ))}
          {Array.from({ length: 14 }).map((_, i) => (
            <line key={`h${i}`} x1={0} y1={i * 52} x2={1308} y2={i * 52} stroke="rgba(28,24,20,0.12)" />
          ))}
          <rect x="18" y="18" width="1272" height="652" fill="none" stroke="#1C1814" strokeWidth="3" />
          <text x="48" y="68" fontFamily="IBM Plex Mono, monospace" fontSize="24" fontWeight="600" fill="#1C1814" letterSpacing="3">
            FIA 2009 TECHNICAL REGULATIONS • ART. 3.12.5 • DOUBLE DIFFUSER SCHEMATIC
          </text>
          <line x1="18" y1="88" x2="1290" y2="88" stroke="#1C1814" strokeWidth="2" />
          {/* Side profile floor + lower diffuser + upper hidden channel */}
          <path d="M120 460 L820 460 L1080 355 L1080 415 L840 485 L120 485 Z" fill="none" stroke="#1C1814" strokeWidth="4" />
          {/* Upper 2nd deck hidden channel */}
          <path
            d="M720 455 L920 315 L1120 265 L1120 335 L910 385 L760 455 Z"
            fill="rgba(217,35,41,0.22)"
            stroke={C.crimson}
            strokeWidth="4.5"
          />
          {/* Airflow arrows */}
          <path d="M180 495 L790 495 L1050 385" fill="none" stroke="#1C1814" strokeWidth="3" strokeDasharray="12 8" />
          <path d="M740 445 L940 335 L1145 295" fill="none" stroke={C.crimson} strokeWidth="5" strokeDasharray="14 8" />
          <text x="150" y="340" fontFamily="Oswald, sans-serif" fontSize="42" fontWeight="700" fill="#1C1814">
            ASSOALHO PADRÃO FIA
          </text>
          <text x="760" y="195" fontFamily="Oswald, sans-serif" fontSize="48" fontWeight="700" fill={C.crimson}>
            2º CANAL OCULTO (DIFUSOR DUPLO)
          </text>
          {/* Animated crimson warning ring */}
          <circle
            cx="960"
            cy="345"
            r={138 * pulse}
            fill="none"
            stroke={C.crimson}
            strokeWidth="12"
            strokeDasharray="868"
            strokeDashoffset={868 * (1 - ringProg)}
          />
        </svg>
      </div>
      <TechCallout label="[ BRECHA DE 2 LINHAS • +DOWNFORCE BRUTAL ]" x={120} y={130} delay={28} />
      <LowerCaption text="A BRECHA DO DIFUSOR DUPLO NO REGULAMENTO DE 2009" />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const S06BarcelonaShock: React.FC = () => {
  const frame = useCurrentFrame();
  const barW = interpolate(frame, [20, 75], [0, 1], clamp);
  return (
    <AbsoluteFill
      style={{
        background: C.cream,
        backgroundImage:
          'linear-gradient(rgba(11,13,18,0.08) 1px, transparent 1px), linear-gradient(90deg, rgba(11,13,18,0.08) 1px, transparent 1px)',
        backgroundSize: '42px 42px',
      }}
    >
      <div
        style={{
          position: 'absolute',
          left: 90,
          top: 72,
          background: C.obsidian,
          color: C.yellow,
          padding: '12px 26px',
          fontFamily: "'Archivo', sans-serif",
          fontWeight: 900,
          fontSize: 44,
        }}
      >
        TESTES DE BARCELONA • MARÇO 2009
      </div>
      <Polaroid
        src="ep01_brawn/brawn_bgp001_2.jpg"
        caption="BARRICHELLO • BARCELONA 2009"
        width={760}
        rotate={3}
        style={{
          right: 90,
          top: 210,
          zIndex: 20,
        }}
      />
      <div style={{ position: 'absolute', left: 90, top: 240, width: 780 }}>
        <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 108, color: C.obsidian, lineHeight: 0.95 }}>
          -1.0s POR VOLTA
        </div>
        <div style={{ marginTop: 18, fontFamily: "'Plus Jakarta Sans', sans-serif", fontWeight: 800, fontSize: 30, color: '#2A2D36' }}>
          RIVAIS ACHARAM QUE ERA BLEFE SEM COMBUSTÍVEL
        </div>
        <div style={{ marginTop: 42 }}>
          <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 22, fontWeight: 600, color: C.obsidian }}>
            BRAWN BGP 001 (MERCEDES V8)
          </div>
          <div style={{ marginTop: 8, height: 34, width: 720 * barW, background: C.royal }} />
          <div style={{ marginTop: 24, fontFamily: "'IBM Plex Mono', monospace", fontSize: 22, fontWeight: 600, color: C.obsidian }}>
            FERRARI / MCLAREN / RED BULL (PRÉ-DIFUSOR)
          </div>
          <div style={{ marginTop: 8, height: 34, width: 510 * barW, background: C.crimson }} />
        </div>
      </div>
      <LowerCaption text="O PADDOCK EM CHOQUE NA PRÉ-TEMPORADA" accent={C.royal} />
      <FilmOverlay noir={false} />
    </AbsoluteFill>
  );
};

const S07FiaRackFocus: React.FC = () => {
  const frame = useCurrentFrame();
  const brawnBlur = interpolate(frame, [0, 40, 58, 100, 118, 150], [0, 0, 8.5, 8.5, 0.5, 0.5], clamp);
  const brawnBright = interpolate(frame, [0, 40, 58, 100, 118, 150], [1.1, 1.1, 0.45, 0.45, 1.06, 1.06], clamp);
  const rbBlur = interpolate(frame, [0, 40, 58, 100, 118, 150], [8.0, 8.0, 0, 0, 0.5, 0.5], clamp);
  const rbBright = interpolate(frame, [0, 40, 58, 100, 118, 150], [0.45, 0.45, 1.12, 1.12, 1.05, 1.05], clamp);
  const stampPop = interpolate(frame, [104, 122], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 18%, #2D0A0E 0%, #07080A 68%)' }}>
      {/* Glowing crimson neon sign */}
      <div
        style={{
          position: 'absolute',
          top: 56,
          left: 0,
          right: 0,
          textAlign: 'center',
          fontFamily: "'Oswald', sans-serif",
          fontWeight: 700,
          fontSize: 108,
          letterSpacing: '0.16em',
          color: '#FF3B42',
          filter: 'blur(3px)',
          textShadow: '0 0 42px rgba(255,40,48,0.95)',
        }}
      >
        PARIS • TRIBUNAL DA FIA
      </div>
      <StudioCutout
        src="ep01_brawn/ross_brawn_cutout.png"
        blurPx={brawnBlur}
        brightness={brawnBright}
        rimColor="rgba(216,154,75,0.5)"
        style={{ left: 160, top: 200, width: 640, zIndex: 24 }}
      />
      <Polaroid
        src="ep01_brawn/redbull_rb5.jpg"
        caption="PROTESTO: FERRARI • RED BULL • RENAULT"
        width={620}
        rotate={4}
        style={{
          right: 170,
          top: 290,
          filter: rbBlur > 0.2 ? `blur(${rbBlur.toFixed(1)}px) brightness(${rbBright.toFixed(2)})` : `brightness(${rbBright.toFixed(2)})`,
          zIndex: 18,
        }}
      />
      {/* 15 ABRIL 2009 LEGAL STAMP */}
      <div
        style={{
          position: 'absolute',
          left: '50%',
          top: 430,
          transform: `translate(-50%, -50%) scale(${0.6 + 0.4 * stampPop}) rotate(-8deg)`,
          opacity: stampPop,
          border: `10px solid ${C.green}`,
          background: 'rgba(7,8,10,0.86)',
          padding: '18px 46px',
          fontFamily: "'Archivo', sans-serif",
          fontWeight: 900,
          fontSize: 82,
          color: '#2BE06E',
          zIndex: 45,
        }}
      >
        100% LEGAL
      </div>
      <TechCallout label="[ 15 ABRIL 2009 • CORTE DE APELAÇÃO DA FIA ]" x={110} y={840} delay={24} />
      <LowerCaption text="A FIA BATE O MARTELO: O DIFUSOR DUPLO É LEGAL" accent="#2BE06E" />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const S08Button6of7: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 12, stiffness: 130 } });
  return (
    <AbsoluteFill>
      <F1RedCarbonBg />
      <StudioCutout
        src="ep01_brawn/jenson_button_cutout.png"
        noir={false}
        rimColor="rgba(255,212,0,0.6)"
        style={{ left: 110, bottom: -20, width: 640, zIndex: 20 }}
      />
      <div style={{ position: 'absolute', right: 110, top: 150, width: 980, textAlign: 'right' }}>
        <div
          style={{
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 230,
            lineHeight: 0.9,
            color: C.yellow,
            transform: `scale(${0.86 + 0.14 * s})`,
            textShadow: '0 14px 36px rgba(0,0,0,0.45)',
          }}
        >
          6 DE 7
        </div>
        <div
          style={{
            marginTop: 22,
            display: 'inline-block',
            background: C.obsidian,
            color: C.cream,
            padding: '14px 30px',
            fontFamily: "'Plus Jakarta Sans', sans-serif",
            fontWeight: 800,
            fontSize: 38,
          }}
        >
          VITÓRIAS DE JENSON BUTTON NO INÍCIO DE 2009
        </div>
      </div>
      <LowerCaption text="DOMÍNIO ABSOLUTO ENQUANTO AS GIGANTES CORRIAM ATRÁS" accent={C.yellow} />
      <FilmOverlay noir={false} />
    </AbsoluteFill>
  );
};

const S09Barrichello100: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 12, stiffness: 130 } });
  return (
    <AbsoluteFill style={{ background: '#071E12' }}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'radial-gradient(ellipse at 30% 45%, rgba(0,156,59,0.55) 0%, rgba(28,51,216,0.22) 55%, rgba(7,8,10,0.95) 100%)',
        }}
      />
      <StudioCutout
        src="ep01_brawn/rubens_barrichello_cutout.png"
        noir={false}
        rimColor="rgba(255,212,0,0.65)"
        style={{ left: 120, bottom: -20, width: 650, zIndex: 20 }}
      />
      <div style={{ position: 'absolute', right: 110, top: 135, width: 1020, textAlign: 'right' }}>
        <div
          style={{
            display: 'inline-block',
            background: C.yellow,
            color: C.obsidian,
            padding: '8px 22px',
            fontFamily: "'IBM Plex Mono', monospace",
            fontWeight: 600,
            fontSize: 26,
          }}
        >
          VALÊNCIA & MONZA • 2009
        </div>
        <div
          style={{
            marginTop: 16,
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 175,
            lineHeight: 0.92,
            color: C.cream,
            transform: `scale(${0.86 + 0.14 * s})`,
          }}
        >
          100ª VITÓRIA
        </div>
        <div
          style={{
            marginTop: 18,
            fontFamily: "'Oswald', sans-serif",
            fontWeight: 700,
            fontSize: 56,
            color: C.yellow,
            letterSpacing: '0.04em',
          }}
        >
          DO BRASIL NA HISTÓRIA DA FÓRMULA 1
        </div>
      </div>
      <LowerCaption text="RUBENS BARRICHELLO SALVA A BRAWN GP NO MOMENTO CRÍTICO" accent={C.yellow} />
      <FilmOverlay noir={false} />
    </AbsoluteFill>
  );
};

const S10InterlagosRackFocus: React.FC = () => {
  const frame = useCurrentFrame();
  const rubBlur = interpolate(frame, [0, 42, 60, 102, 120, 150], [0, 0, 8.0, 8.0, 0.5, 0.5], clamp);
  const rubBright = interpolate(frame, [0, 42, 60, 102, 120, 150], [1.1, 1.1, 0.45, 0.45, 1.05, 1.05], clamp);
  const butBlur = interpolate(frame, [0, 42, 60, 102, 120, 150], [8.0, 8.0, 0, 0, 0.5, 0.5], clamp);
  const butBright = interpolate(frame, [0, 42, 60, 102, 120, 150], [0.45, 0.45, 1.12, 1.12, 1.06, 1.06], clamp);
  return (
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 25%, #162230 0%, #07080A 72%)' }}>
      <Img
        src={staticFile('ep01_brawn/interlagos_2009.jpg')}
        style={{
          position: 'absolute',
          left: '50%',
          top: '48%',
          width: 960,
          transform: 'translate(-50%, -50%)',
          opacity: 0.22,
          filter: 'invert(0)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          top: 52,
          left: 0,
          right: 0,
          textAlign: 'center',
          fontFamily: "'Oswald', sans-serif",
          fontWeight: 700,
          fontSize: 98,
          letterSpacing: '0.16em',
          color: C.yellow,
          textShadow: '0 0 38px rgba(255,212,0,0.65)',
        }}
      >
        INTERLAGOS • 18 OUT 2009
      </div>
      <StudioCutout
        src="ep01_brawn/rubens_barrichello_cutout.png"
        blurPx={rubBlur}
        brightness={rubBright}
        rimColor="rgba(0,156,59,0.6)"
        style={{ left: 150, top: 210, width: 600, zIndex: 24 }}
      />
      <StudioCutout
        src="ep01_brawn/jenson_button_cutout.png"
        blurPx={butBlur}
        brightness={butBright}
        rimColor="rgba(255,212,0,0.55)"
        style={{ right: 150, top: 210, width: 600, zIndex: 22 }}
      />
      <TechCallout label="[ POLE: BARRICHELLO • TÍTULO: BUTTON (14º → 5º) ]" x={120} y={835} delay={24} />
      <LowerCaption text="OS DOIS TÍTULOS MUNDIAIS SELADOS NO ASFALTO DE INTERLAGOS" accent={C.yellow} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const S11Payoff110m: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: Math.max(0, frame - 24), fps, config: { damping: 11, stiffness: 120 } });
  return (
    <AbsoluteFill style={{ background: 'linear-gradient(155deg, #241B14 0%, #110D0A 60%, #07080A 100%)' }}>
      <Polaroid src="ep01_brawn/brawn_bgp001_1.jpg" caption="MAR 2009 • £1 LIBRA" width={470} rotate={-6} style={{ left: 120, top: 140 }} />
      <Polaroid src="ep01_brawn/mercedes_w01.jpg" caption="NOV 2009 • MERCEDES GP (£110M)" width={520} rotate={5} style={{ right: 120, top: 430 }} />
      <div
        style={{
          position: 'absolute',
          left: 690,
          top: 175,
          transform: `scale(${0.8 + 0.2 * s})`,
          zIndex: 35,
        }}
      >
        <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 138, color: C.yellow, lineHeight: 0.95 }}>
          £1 → £110M
        </div>
        <div
          style={{
            marginTop: 22,
            display: 'inline-block',
            border: `7px solid ${C.crimson}`,
            background: 'rgba(7,8,10,0.85)',
            padding: '12px 30px',
            fontFamily: "'Oswald', sans-serif",
            fontWeight: 700,
            fontSize: 54,
            color: C.crimson,
            transform: 'rotate(-4deg)',
          }}
        >
          100% DE TÍTULOS NA HISTÓRIA DA F1
        </div>
      </div>
      <TechCallout label="[ 8 VITÓRIAS • 172 PONTOS • £98,5M DE LUCRO ]" x={120} y={810} delay={30} />
      <LowerCaption text="16 NOV 2009: A MERCEDES COMPRA 75,1% POR £110 MILHÕES" accent={C.yellow} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const S12OutroCta: React.FC = () => {
  const frame = useCurrentFrame();
  const pulse = 0.65 + 0.35 * Math.sin(frame * 0.22);
  return (
    <AbsoluteFill style={{ background: C.obsidian, justifyContent: 'center', alignItems: 'center' }}>
      <div style={{ textAlign: 'center', maxWidth: 1380, zIndex: 20 }}>
        <div
          style={{
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: 28,
            letterSpacing: '0.2em',
            color: C.yellow,
            marginBottom: 24,
          }}
        >
          SOB A VISEIRA • EPISÓDIO 01
        </div>
        <div
          style={{
            fontFamily: "'Oswald', sans-serif",
            fontWeight: 700,
            fontSize: 92,
            lineHeight: 1.06,
            color: C.cream,
            textTransform: 'uppercase',
          }}
        >
          QUAL BASTIDOR PROIBIDO DA F1 VOCÊ QUER VER NO PRÓXIMO VÍDEO?
        </div>
        <div
          style={{
            marginTop: 44,
            display: 'inline-block',
            padding: '18px 46px',
            border: `4px solid ${C.crimson}`,
            background: `rgba(217,35,41,${0.18 + 0.14 * pulse})`,
            fontFamily: "'Plus Jakarta Sans', sans-serif",
            fontWeight: 800,
            fontSize: 36,
            color: C.cream,
          }}
        >
          COMENTE ABAIXO — O MAIS VOTADO VIRA DOCUMENTÁRIO
        </div>
      </div>
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

export const EP01BrawnGP16x9: React.FC<EP01BrawnProps> = ({ sceneId }) => {
  return (
    <AbsoluteFill style={{ background: C.obsidian, overflow: 'hidden' }}>
      <style>{FONT_CSS}</style>
      {sceneId === 's01_hook_noir' && <S01HookNoir />}
      {sceneId === 's02_turn_collage' && <S02TurnCollage />}
      {sceneId === 's03_honda_2008' && <S03Honda2008 />}
      {sceneId === 's04_buyout_1pound' && <S04Buyout1Pound />}
      {sceneId === 's05_diffuser_blueprint' && <S05DiffuserBlueprint />}
      {sceneId === 's06_barcelona_shock' && <S06BarcelonaShock />}
      {sceneId === 's07_fia_rackfocus' && <S07FiaRackFocus />}
      {sceneId === 's08_button_6of7' && <S08Button6of7 />}
      {sceneId === 's09_barrichello_100' && <S09Barrichello100 />}
      {sceneId === 's10_interlagos_rackfocus' && <S10InterlagosRackFocus />}
      {sceneId === 's11_payoff_110m' && <S11Payoff110m />}
      {sceneId === 's12_outro_cta' && <S12OutroCta />}
      <div
        style={{
          position: 'absolute',
          top: 34,
          right: 48,
          fontFamily: "'IBM Plex Mono', monospace",
          fontSize: 18,
          letterSpacing: '0.16em',
          color: 'rgba(239,233,220,0.45)',
          zIndex: 80,
        }}
      >
        SOB A VISEIRA
      </div>
    </AbsoluteFill>
  );
};
