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

export type EP03SceneId =
  | 'v01_hook_76m_ano'
  | 'v02_forbes_custo_ponto'
  | 'v03_monaco_zero_imposto'
  | 'v04_falcon_8x_50m'
  | 'v05_mangusta_unleash_lion'
  | 'v06_garagem_supercarros'
  | 'v07_gt3_team_redline'
  | 'v08_sarno_2012_noir'
  | 'v09_patrimonio_250m'
  | 'v10_outro_cta';

export interface EP03VerstappenProps {
  sceneId: EP03SceneId;
}

const C = {
  obsidian: '#07080A',
  navy: '#0B132B',
  amber: '#D89A4B',
  crimson: '#D92329',
  cream: '#EFE9DC',
  yellow: '#FFD400',
  cyan: '#38BDF8',
};

const clamp = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };

const FilmOverlay: React.FC<{ noir?: boolean }> = ({ noir = true }) => {
  const frame = useCurrentFrame();
  const ox = (frame * 47) % 180;
  const oy = (frame * 31) % 180;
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
          opacity: 0.05,
          mixBlendMode: 'overlay',
          backgroundImage: `url(${staticFile('ep01_hook/grain_tile.png')})`,
          backgroundRepeat: 'repeat',
          backgroundPosition: `${ox}px ${oy}px`,
        }}
      />
    </>
  );
};

const LowerCaption: React.FC<{ text: string; accent?: string; delay?: number }> = ({
  text,
  accent = C.crimson,
  delay = 8,
}) => {
  const frame = useCurrentFrame();
  const op = interpolate(frame, [delay, delay + 10], [0, 1], clamp);
  const y = interpolate(frame, [delay, delay + 12], [18, 0], clamp);
  return (
    <div
      style={{
        position: 'absolute',
        left: 90,
        right: 90,
        bottom: 60,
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
          background: 'rgba(7,8,10,0.82)',
          borderLeft: `6px solid ${accent}`,
          fontFamily: "'Oswald', sans-serif",
          fontWeight: 600,
          fontSize: 40,
          letterSpacing: '0.04em',
          textTransform: 'uppercase',
          color: C.cream,
        }}
      >
        {text}
      </div>
    </div>
  );
};

const TechCallout: React.FC<{ label: string; x?: number; right?: number; y: number; delay?: number }> = ({
  label,
  x,
  right,
  y,
  delay = 14,
}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [delay, delay + 14], [0, 1], clamp);
  if (p <= 0) return null;
  return (
    <div style={{ position: 'absolute', left: x, right, top: y, zIndex: 55, opacity: p }}>
      <div
        style={{
          fontFamily: "'IBM Plex Mono', monospace",
          fontSize: 21,
          fontWeight: 600,
          letterSpacing: '0.1em',
          color: C.cream,
          background: 'rgba(7,8,10,0.84)',
          padding: '8px 18px',
          border: '1px solid rgba(239,233,220,0.32)',
        }}
      >
        {label}
      </div>
    </div>
  );
};

const Polaroid: React.FC<{
  src: string;
  caption: string;
  price: string;
  width: number;
  rotate: number;
  style?: React.CSSProperties;
}> = ({ src, caption, price, width, rotate, style }) => (
  <div
    style={{
      position: 'absolute',
      width,
      padding: '12px 12px 24px 12px',
      background: '#EFE9DC',
      boxShadow: '0 26px 52px rgba(0,0,0,0.86)',
      transform: `rotate(${rotate}deg)`,
      ...style,
    }}
  >
    <Img
      src={staticFile(src)}
      style={{ width: '100%', height: Math.round(width * 0.58), objectFit: 'cover', display: 'block' }}
    />
    <div
      style={{
        marginTop: 10,
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        padding: '0 4px',
      }}
    >
      <span
        style={{
          fontFamily: "'Oswald', sans-serif",
          fontSize: 21,
          fontWeight: 700,
          color: '#111318',
        }}
      >
        {caption}
      </span>
      <span
        style={{
          fontFamily: "'IBM Plex Mono', monospace",
          fontSize: 18,
          fontWeight: 600,
          color: '#B8141B',
        }}
      >
        {price}
      </span>
    </div>
  </div>
);

/* ---- 10 BESPOKE FULL-BLEED EP03 SCENES (ZERO SLICED CUTOUTS) ---- */

const V01Hook: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 13, stiffness: 120 } });
  const z = interpolate(frame, [0, 120], [1.0, 1.05], clamp);
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <Img
        src={staticFile('ep03_verstappen/verstappen_editorial_bg.jpg')}
        style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})` }}
      />
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(90deg, rgba(7,8,10,0.06) 0%, rgba(7,8,10,0.28) 42%, rgba(7,8,10,0.84) 100%)',
        }}
      />
      <div style={{ position: 'absolute', right: 105, top: 155, width: 1040, textAlign: 'right', zIndex: 30 }}>
        <div
          style={{
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: 28,
            color: C.amber,
            letterSpacing: '0.14em',
            marginBottom: 16,
            textShadow: '0 4px 16px rgba(0,0,0,0.9)',
          }}
        >
          O PILOTO MAIS BEM PAGO DA FÓRMULA 1
        </div>
        <div
          style={{
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 148,
            lineHeight: 0.96,
            color: C.yellow,
            transform: `scale(${0.9 + 0.1 * pop})`,
            textShadow: '0 12px 34px rgba(0,0,0,0.9)',
          }}
        >
          US$ 76M
        </div>
        <div
          style={{
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 96,
            lineHeight: 1.02,
            color: C.cream,
            marginTop: 10,
            textShadow: '0 10px 30px rgba(0,0,0,0.9)',
          }}
        >
          R$ 400M / ANO
        </div>
      </div>
      <TechCallout label="[ FORBES 2025 • BASE US$ 65M + BÔNUS US$ 11M ]" right={105} y={760} />
      <LowerCaption text="COMO MAX VERSTAPPEN GASTA UMA FORTUNA DE R$ 400 MILHÕES POR ANO" accent={C.yellow} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const V02ForbesCustoPonto: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const bar1 = spring({ frame: frame - 10, fps, config: { damping: 14, stiffness: 100 } });
  const bar2 = spring({ frame: frame - 22, fps, config: { damping: 14, stiffness: 100 } });
  return (
    <AbsoluteFill
      style={{
        background:
          'radial-gradient(ellipse 85% 75% at 25% 28%, #162347 0%, #0A0E1B 52%, #07080A 100%)',
      }}
    >
      <AbsoluteFill
        style={{
          backgroundImage: 'radial-gradient(rgba(255,212,0,0.09) 1.6px, transparent 1.6px)',
          backgroundSize: '24px 24px',
        }}
      />
      <div style={{ position: 'absolute', left: 110, right: 110, top: 105, zIndex: 30 }}>
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 26, color: C.amber, letterSpacing: '0.14em' }}>
          CUSTO POR PONTO NA TEMPORADA 2025 • FORBES
        </div>
        <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 82, color: C.cream, marginTop: 10 }}>
          QUEM CUSTA MENOS POR PONTO?
        </div>

        {/* Bar 1: Verstappen */}
        <div style={{ marginTop: 64 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 14 }}>
            <span style={{ fontFamily: "'Oswald', sans-serif", fontSize: 40, fontWeight: 700, color: C.yellow }}>
              MAX VERSTAPPEN (RED BULL) • US$ 76M
            </span>
            <span style={{ fontFamily: "'Archivo', sans-serif", fontSize: 44, fontWeight: 900, color: C.yellow }}>
              US$ 180 MIL / PONTO
            </span>
          </div>
          <div style={{ width: '100%', height: 68, background: 'rgba(255,255,255,0.08)', borderRadius: 6 }}>
            <div
              style={{
                width: `${40 * bar1}%`,
                height: '100%',
                background: `linear-gradient(90deg, ${C.yellow}, #F59E0B)`,
                borderRadius: 6,
                boxShadow: '0 0 28px rgba(255,212,0,0.4)',
              }}
            />
          </div>
        </div>

        {/* Bar 2: Hamilton */}
        <div style={{ marginTop: 52 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 14 }}>
            <span style={{ fontFamily: "'Oswald', sans-serif", fontSize: 40, fontWeight: 700, color: C.cream }}>
              LEWIS HAMILTON (FERRARI) • US$ 70,5M
            </span>
            <span style={{ fontFamily: "'Archivo', sans-serif", fontSize: 44, fontWeight: 900, color: C.crimson }}>
              US$ 451 MIL / PONTO
            </span>
          </div>
          <div style={{ width: '100%', height: 68, background: 'rgba(255,255,255,0.08)', borderRadius: 6 }}>
            <div
              style={{
                width: `${96 * bar2}%`,
                height: '100%',
                background: `linear-gradient(90deg, ${C.crimson}, #991B1B)`,
                borderRadius: 6,
                boxShadow: '0 0 28px rgba(217,35,41,0.45)',
              }}
            />
          </div>
        </div>
      </div>
      <TechCallout label="[ CONTRATO RED BULL ATÉ 2028 • MAIOR SALÁRIO DO GRID ]" x={110} y={765} />
      <LowerCaption text="MAIS CARO DO GRID — E AINDA O MELHOR CUSTO-BENEFÍCIO POR PONTO" accent={C.yellow} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const V03MonacoZeroImposto: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 12, stiffness: 120 } });
  const z = interpolate(frame, [0, 120], [1.02, 1.08], clamp);
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <Img
        src={staticFile('ep03_verstappen/06_monaco_fontvieille.jpg')}
        style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})`, filter: 'contrast(1.1) brightness(0.72)' }}
      />
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(180deg, rgba(7,8,10,0.45) 0%, rgba(7,8,10,0.62) 55%, rgba(7,8,10,0.92) 100%)',
        }}
      />
      <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', zIndex: 30, paddingBottom: 60 }}>
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 28, color: C.amber, letterSpacing: '0.18em' }}>
          FONTVIEILLE • PRINCIPADO DE MÔNACO
        </div>
        <div
          style={{
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 220,
            lineHeight: 0.9,
            color: C.yellow,
            transform: `scale(${0.86 + 0.14 * pop})`,
            textShadow: '0 16px 42px rgba(0,0,0,0.92)',
          }}
        >
          0%
        </div>
        <div
          style={{
            marginTop: 14,
            background: 'rgba(7,8,10,0.88)',
            borderLeft: `6px solid ${C.yellow}`,
            padding: '14px 36px',
            fontFamily: "'Plus Jakarta Sans', sans-serif",
            fontWeight: 800,
            fontSize: 38,
            color: C.cream,
          }}
        >
          IMPOSTO DE RENDA PESSOAL • HOLANDA 49,5% → MÔNACO 0%
        </div>
      </div>
      <LowerCaption text="ECONOMIA LEGAL DE DEZENAS DE MILHÕES DE DÓLARES POR ANO" accent={C.yellow} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const V04Falcon8X: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 14, stiffness: 110 } });
  const z = interpolate(frame, [0, 120], [1.0, 1.07], clamp);
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <Img
        src={staticFile('ep03_verstappen/10_falcon_8x_jet.jpg')}
        style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})`, filter: 'contrast(1.12) brightness(0.76)' }}
      />
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(90deg, rgba(7,8,10,0.88) 0%, rgba(7,8,10,0.52) 50%, rgba(7,8,10,0.18) 100%)',
        }}
      />
      <div style={{ position: 'absolute', left: 105, top: 145, width: 960, zIndex: 30 }}>
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 26, color: C.amber, letterSpacing: '0.14em' }}>
          UPGRADE 2025 • MATRÍCULA PH-UTL
        </div>
        <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 104, lineHeight: 0.96, color: C.cream, marginTop: 12 }}>
          FALCON 8X
        </div>
        <div
          style={{
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 142,
            lineHeight: 0.98,
            color: C.yellow,
            marginTop: 8,
            transform: `scale(${0.92 + 0.08 * pop})`,
            transformOrigin: 'left center',
            textShadow: '0 12px 32px rgba(0,0,0,0.9)',
          }}
        >
          US$ 50M
        </div>
        <div style={{ display: 'flex', gap: 18, marginTop: 34, flexWrap: 'wrap' }}>
          {['ALCANCE: 11.945 KM SEM ESCALAS', '3 MOTORES', 'CUSTO: US$ 14 MIL / HORA'].map((chip) => (
            <div
              key={chip}
              style={{
                background: 'rgba(7,8,10,0.86)',
                border: '1px solid rgba(255,212,0,0.45)',
                padding: '12px 22px',
                fontFamily: "'IBM Plex Mono', monospace",
                fontSize: 22,
                fontWeight: 600,
                color: C.cream,
              }}
            >
              {chip}
            </div>
          ))}
        </div>
      </div>
      <LowerCaption text="UM JATO INTERCONTINENTAL DE R$ 270 MILHÕES PARA DORMIR EM CASA" accent={C.yellow} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const V05MangustaYacht: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 14, stiffness: 110 } });
  const z = interpolate(frame, [0, 120], [1.02, 1.08], clamp);
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <Img
        src={staticFile('ep03_verstappen/13_mangusta_yacht.jpg')}
        style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})`, filter: 'contrast(1.1) brightness(0.76)' }}
      />
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(90deg, rgba(7,8,10,0.22) 0%, rgba(7,8,10,0.46) 46%, rgba(7,8,10,0.88) 100%)',
        }}
      />
      <div style={{ position: 'absolute', right: 105, top: 150, width: 980, textAlign: 'right', zIndex: 30 }}>
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 26, color: C.cyan, letterSpacing: '0.14em' }}>
          MANGUSTA GRANSPORT 33 • ENTREGUE EM JAN/2025
        </div>
        <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 92, lineHeight: 0.98, color: C.cream, marginTop: 12 }}>
          UNLEASH THE LION
        </div>
        <div
          style={{
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 152,
            lineHeight: 0.98,
            color: C.yellow,
            marginTop: 10,
            transform: `scale(${0.92 + 0.08 * pop})`,
            transformOrigin: 'right center',
            textShadow: '0 12px 34px rgba(0,0,0,0.9)',
          }}
        >
          US$ 15M
        </div>
        <div
          style={{
            display: 'inline-block',
            marginTop: 26,
            background: 'rgba(7,8,10,0.85)',
            borderRight: `6px solid ${C.cyan}`,
            padding: '12px 26px',
            fontFamily: "'Plus Jakarta Sans', sans-serif",
            fontWeight: 800,
            fontSize: 30,
            color: C.cream,
          }}
        >
          33 METROS • 5 CABINES • VIAREGGIO, ITÁLIA
        </div>
      </div>
      <LowerCaption text="O SUPERIATE DE 33 METROS PERSONALIZADO COM O SÍMBOLO DO LEÃO" accent={C.cyan} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const V06GaragemSupercarros: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const c1 = spring({ frame: frame - 4, fps, config: { damping: 14, stiffness: 110 } });
  const c2 = spring({ frame: frame - 14, fps, config: { damping: 14, stiffness: 110 } });
  const c3 = spring({ frame: frame - 24, fps, config: { damping: 14, stiffness: 110 } });
  return (
    <AbsoluteFill
      style={{
        background:
          'radial-gradient(ellipse 85% 75% at 50% 25%, #2B0D12 0%, #10090B 52%, #07080A 100%)',
      }}
    >
      <div style={{ position: 'absolute', left: 100, right: 100, top: 82, textAlign: 'center', zIndex: 30 }}>
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 25, color: C.amber, letterSpacing: '0.16em' }}>
          ATIVOS DE COLECIONADOR • VALORIZAÇÃO REAL
        </div>
        <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 82, color: C.cream, marginTop: 6 }}>
          A GARAGEM DE MÔNACO
        </div>
      </div>
      <Polaroid
        src="ep03_verstappen/15_aston_martin_valkyrie.jpg"
        caption="ASTON MARTIN VALKYRIE"
        price="US$ 3,0M"
        width={520}
        rotate={-3}
        style={{ left: 95, top: 285, opacity: c1, transform: `translateY(${(1 - c1) * 40}px) rotate(-3deg)`, zIndex: 25 }}
      />
      <Polaroid
        src="ep03_verstappen/16_ferrari_monza_sp2.jpg"
        caption="FERRARI MONZA SP2"
        price="US$ 1,8M"
        width={520}
        rotate={1.5}
        style={{ left: 700, top: 315, opacity: c2, transform: `translateY(${(1 - c2) * 40}px) rotate(1.5deg)`, zIndex: 26 }}
      />
      <Polaroid
        src="ep03_verstappen/17_porsche_911_gt3_rs.jpg"
        caption="PORSCHE 911 GT3 RS"
        price="US$ 300K"
        width={520}
        rotate={3.5}
        style={{ right: 95, top: 285, opacity: c3, transform: `translateY(${(1 - c3) * 40}px) rotate(3.5deg)`, zIndex: 27 }}
      />
      <LowerCaption text="HIPERCARROS DE EDIÇÃO LIMITADA — E UMA FERRARI NA GARAGEM DA RED BULL" accent={C.crimson} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const V07Gt3Redline: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 14, stiffness: 115 } });
  const z = interpolate(frame, [0, 120], [1.0, 1.07], clamp);
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <Img
        src={staticFile('ep03_verstappen/20_gt3_race_car.jpg')}
        style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})`, filter: 'contrast(1.15) brightness(0.68)' }}
      />
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(90deg, rgba(7,8,10,0.86) 0%, rgba(7,8,10,0.48) 54%, rgba(7,8,10,0.16) 100%)',
        }}
      />
      <div style={{ position: 'absolute', left: 105, top: 150, width: 1020, zIndex: 30 }}>
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 26, color: C.amber, letterSpacing: '0.14em' }}>
          O INVESTIMENTO QUE NINGUÉM VÊ
        </div>
        <div
          style={{
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 106,
            lineHeight: 0.96,
            color: C.yellow,
            marginTop: 14,
            transform: `scale(${0.92 + 0.08 * pop})`,
            transformOrigin: 'left center',
            textShadow: '0 10px 30px rgba(0,0,0,0.9)',
          }}
        >
          VERSTAPPEN.COM
          <br />
          RACING
        </div>
        <div
          style={{
            marginTop: 28,
            display: 'inline-block',
            background: 'rgba(7,8,10,0.88)',
            borderLeft: `6px solid ${C.crimson}`,
            padding: '14px 28px',
            fontFamily: "'Plus Jakarta Sans', sans-serif",
            fontWeight: 800,
            fontSize: 34,
            color: C.cream,
          }}
        >
          EQUIPE REAL DE GT3 • TEAM REDLINE (SIM RACING)
        </div>
      </div>
      <LowerCaption text="TRANSFORMANDO TALENTOS DO SIMULADOR EM PILOTOS PROFISSIONAIS" accent={C.crimson} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const V08Sarno2012Noir: React.FC = () => {
  const frame = useCurrentFrame();
  const z = interpolate(frame, [0, 120], [1.02, 1.09], clamp);
  const op = interpolate(frame, [0, 18], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <Img
        src={staticFile('ep03_verstappen/22_karting_race_italy.jpg')}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: `scale(${z})`,
          filter: 'grayscale(92%) sepia(18%) contrast(1.28) brightness(0.54)',
        }}
      />
      <AbsoluteFill
        style={{
          background:
            'radial-gradient(ellipse 68% 68% at 50% 44%, rgba(216,154,75,0.16) 0%, rgba(7,8,10,0.86) 82%)',
        }}
      />
      <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', zIndex: 30, opacity: op, paddingBottom: 55 }}>
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 30, color: C.amber, letterSpacing: '0.2em' }}>
          SARNO, ITÁLIA • 2012
        </div>
        <div
          style={{
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 138,
            color: C.cream,
            lineHeight: 0.98,
            marginTop: 14,
            textShadow: '0 14px 40px rgba(0,0,0,0.95)',
          }}
        >
          14 ANOS
        </div>
        <div
          style={{
            marginTop: 22,
            background: 'rgba(7,8,10,0.88)',
            borderLeft: `6px solid ${C.amber}`,
            padding: '14px 34px',
            fontFamily: "'Oswald', sans-serif",
            fontWeight: 600,
            fontSize: 38,
            letterSpacing: '0.06em',
            color: C.cream,
          }}
        >
          DEIXADO NUM POSTO DE GASOLINA APÓS UMA BATIDA NO KART
        </div>
      </div>
      <LowerCaption text="A INFÂNCIA NA ESTRADA QUE MOLDOU A OBSESSÃO POR EFICIÊNCIA" accent={C.amber} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const V09Patrimonio250M: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 13, stiffness: 115 } });
  const z = interpolate(frame, [0, 120], [1.04, 1.0], clamp);
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <Img
        src={staticFile('ep03_verstappen/verstappen_editorial_bg.jpg')}
        style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})`, filter: 'contrast(1.1) saturate(0.95)' }}
      />
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(90deg, rgba(7,8,10,0.08) 0%, rgba(7,8,10,0.34) 40%, rgba(7,8,10,0.88) 100%)',
        }}
      />
      <div style={{ position: 'absolute', right: 105, top: 145, width: 1040, textAlign: 'right', zIndex: 30 }}>
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 27, color: C.amber, letterSpacing: '0.14em' }}>
          PATRIMÔNIO LÍQUIDO ESTIMADO • AOS 28 ANOS
        </div>
        <div
          style={{
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 132,
            lineHeight: 0.96,
            color: C.yellow,
            marginTop: 14,
            transform: `scale(${0.92 + 0.08 * pop})`,
            textShadow: '0 12px 34px rgba(0,0,0,0.9)',
          }}
        >
          US$ 250M
        </div>
        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 16, marginTop: 32, flexWrap: 'wrap' }}>
          {['FALCON 8X • US$ 50M', 'MANGUSTA 33 • US$ 15M', 'EQUIPE GT3', '0% IMPOSTO MÔNACO'].map((pill) => (
            <div
              key={pill}
              style={{
                background: 'rgba(7,8,10,0.86)',
                border: '1px solid rgba(255,212,0,0.45)',
                padding: '12px 22px',
                fontFamily: "'IBM Plex Mono', monospace",
                fontSize: 22,
                fontWeight: 600,
                color: C.cream,
              }}
            >
              {pill}
            </div>
          ))}
        </div>
      </div>
      <LowerCaption text="MENOS OSTENTAÇÃO, MAIS CONTROLE — O IMPÉRIO SILENCIOSO DE VERSTAPPEN" accent={C.yellow} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const V10OutroCTA: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 14, stiffness: 120 } });
  const z = interpolate(frame, [0, 120], [1.0, 1.05], clamp);
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <Img
        src={staticFile('ep03_verstappen/verstappen_editorial_bg.jpg')}
        style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})`, filter: 'brightness(0.76) contrast(1.12)' }}
      />
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(90deg, rgba(160,18,24,0.22) 0%, rgba(7,8,10,0.52) 44%, rgba(7,8,10,0.90) 100%)',
        }}
      />
      <div style={{ position: 'absolute', right: 105, top: 200, width: 1020, textAlign: 'right', zIndex: 30 }}>
        <div
          style={{
            display: 'inline-block',
            background: C.crimson,
            color: C.cream,
            padding: '10px 26px',
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: 24,
            fontWeight: 600,
            letterSpacing: '0.16em',
          }}
        >
          SOB A VISEIRA • BASTIDORES REAIS DA F1
        </div>
        <div
          style={{
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 112,
            lineHeight: 0.98,
            color: C.cream,
            marginTop: 22,
            transform: `scale(${0.92 + 0.08 * s})`,
            textShadow: '0 10px 30px rgba(0,0,0,0.9)',
          }}
        >
          INSCREVA-SE
        </div>
        <div
          style={{
            fontFamily: "'Plus Jakarta Sans', sans-serif",
            fontWeight: 800,
            fontSize: 36,
            color: C.yellow,
            marginTop: 18,
            textShadow: '0 4px 16px rgba(0,0,0,0.9)',
          }}
        >
          QUAL PILOTO OU BILIONÁRIO DA F1 DEVEMOS INVESTIGAR AGORA?
        </div>
      </div>
      <LowerCaption text="DEIXE NOS COMENTÁRIOS E ATIVE AS NOTIFICAÇÕES • @SOBAVISEIRA" accent={C.crimson} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

export const EP03Verstappen16x9: React.FC<EP03VerstappenProps> = ({ sceneId }) => {
  const renderScene = () => {
    switch (sceneId) {
      case 'v01_hook_76m_ano':
        return <V01Hook />;
      case 'v02_forbes_custo_ponto':
        return <V02ForbesCustoPonto />;
      case 'v03_monaco_zero_imposto':
        return <V03MonacoZeroImposto />;
      case 'v04_falcon_8x_50m':
        return <V04Falcon8X />;
      case 'v05_mangusta_unleash_lion':
        return <V05MangustaYacht />;
      case 'v06_garagem_supercarros':
        return <V06GaragemSupercarros />;
      case 'v07_gt3_team_redline':
        return <V07Gt3Redline />;
      case 'v08_sarno_2012_noir':
        return <V08Sarno2012Noir />;
      case 'v09_patrimonio_250m':
        return <V09Patrimonio250M />;
      case 'v10_outro_cta':
        return <V10OutroCTA />;
      default:
        return <V01Hook />;
    }
  };

  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <style>{FONT_CSS}</style>
      {renderScene()}
    </AbsoluteFill>
  );
};
