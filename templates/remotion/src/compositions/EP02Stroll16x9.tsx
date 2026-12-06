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

export type EP02SceneId =
  | 'e01_hook_80m_32b'
  | 'e02_fashion_fortune'
  | 'e03_faith_yacht_stats'
  | 'e04_lance_80m_bill'
  | 'e05_force_india_90m'
  | 'e06_aston_martin_182m'
  | 'e07_silverstone_accounts'
  | 'e08_adrian_newey_30m'
  | 'e09_valuation_32b'
  | 'e10_outro_cta';

export interface EP02StrollProps {
  sceneId: EP02SceneId;
}

const C = {
  obsidian: '#07080A',
  amber: '#D89A4B',
  crimson: '#D92329',
  cream: '#EFE9DC',
  yellow: '#FFD400',
  brg: '#006F62',      // Aston Martin British Racing Green
  lime: '#CEDC00',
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

const AstonGreenNoirBg: React.FC = () => (
  <AbsoluteFill
    style={{
      background:
        'radial-gradient(ellipse 85% 75% at 32% 35%, #00594F 0%, #032B26 48%, #07080A 100%)',
    }}
  >
    <AbsoluteFill
      style={{
        backgroundImage: 'radial-gradient(rgba(206,220,0,0.10) 1.6px, transparent 1.6px)',
        backgroundSize: '24px 24px',
        opacity: 0.65,
      }}
    />
  </AbsoluteFill>
);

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
        bottom: 64,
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
          background: 'rgba(7,8,10,0.78)',
          borderLeft: `6px solid ${accent}`,
          fontFamily: "'Oswald', sans-serif",
          fontWeight: 600,
          fontSize: 42,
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

const TechCallout: React.FC<{ label: string; x: number; y: number; delay?: number }> = ({
  label,
  x,
  y,
  delay = 14,
}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [delay, delay + 14], [0, 1], clamp);
  if (p <= 0) return null;
  return (
    <div style={{ position: 'absolute', left: x, top: y, zIndex: 55, opacity: p }}>
      <div
        style={{
          fontFamily: "'IBM Plex Mono', monospace",
          fontSize: 21,
          fontWeight: 600,
          letterSpacing: '0.1em',
          color: C.cream,
          background: 'rgba(7,8,10,0.82)',
          padding: '7px 16px',
          border: '1px solid rgba(239,233,220,0.32)',
        }}
      >
        {label}
      </div>
    </div>
  );
};

const StudioCutout: React.FC<{
  src: string;
  style?: React.CSSProperties;
  noir?: boolean;
  rimColor?: string;
}> = ({ src, style, noir = true, rimColor = 'rgba(216,154,75,0.48)' }) => (
  <div style={{ position: 'absolute', pointerEvents: 'none', ...style }}>
    <div
      style={{
        position: 'absolute',
        inset: '-8%',
        background: `radial-gradient(ellipse 52% 48% at 50% 42%, ${rimColor} 0%, rgba(0,0,0,0) 70%)`,
        opacity: 0.9,
      }}
    />
    <Img
      src={staticFile(src)}
      style={{
        width: '100%',
        height: 'auto',
        display: 'block',
        position: 'relative',
        filter: noir
          ? 'grayscale(78%) sepia(12%) contrast(1.18) brightness(1.06)'
          : 'contrast(1.12) saturate(0.85) brightness(1.04)',
        WebkitMaskImage:
          'linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 76%, rgba(0,0,0,0) 100%)',
        maskImage:
          'linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 76%, rgba(0,0,0,0) 100%)',
      }}
    />
  </div>
);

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
      padding: '12px 12px 28px 12px',
      background: '#E8E0CE',
      boxShadow: '0 24px 48px rgba(0,0,0,0.82)',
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

/* ---- 10 BESPOKE EP02 SCENES ---- */

const E01Hook: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 13, stiffness: 120 } });
  const z = interpolate(frame, [0, 120], [1.0, 1.05], clamp);
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <Img
        src={staticFile('ep02_stroll/lawrence_editorial_bg.jpg')}
        style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})` }}
      />
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(90deg, rgba(7,8,10,0.08) 0%, rgba(7,8,10,0.28) 42%, rgba(7,8,10,0.78) 100%)',
        }}
      />
      <div style={{ position: 'absolute', right: 110, top: 155, width: 1020, textAlign: 'right', zIndex: 30 }}>
        <div
          style={{
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: 28,
            color: C.amber,
            letterSpacing: '0.14em',
            marginBottom: 18,
            textShadow: '0 4px 16px rgba(0,0,0,0.9)',
          }}
        >
          DA APOSTA AO IMPÉRIO BILIONÁRIO
        </div>
        <div
          style={{
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 136,
            lineHeight: 0.96,
            color: C.cream,
            transform: `scale(${0.9 + 0.1 * pop})`,
            textShadow: '0 10px 30px rgba(0,0,0,0.85)',
          }}
        >
          US$ 80M <span style={{ color: C.yellow }}>→</span>
        </div>
        <div
          style={{
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 164,
            lineHeight: 0.96,
            color: C.yellow,
            marginTop: 8,
            textShadow: '0 12px 34px rgba(0,0,0,0.9)',
          }}
        >
          US$ 3,2 BI
        </div>
      </div>
      <TechCallout label="[ BALANÇOS OFICIAIS • UK COMPANIES HOUSE & FORBES ]" x={980} y={760} />
      <LowerCaption text="QUANTO LAWRENCE STROLL REALMENTE GASTOU — E LUCROU — NA F1?" accent={C.yellow} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const E02FashionFortune: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 14, stiffness: 120 } });
  const z = interpolate(frame, [0, 120], [1.04, 1.0], clamp);
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <Img
        src={staticFile('ep02_stroll/lawrence_editorial_bg.jpg')}
        style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})`, filter: 'contrast(1.08) saturate(1.1)' }}
      />
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(90deg, rgba(140,14,20,0.18) 0%, rgba(7,8,10,0.42) 45%, rgba(7,8,10,0.84) 100%)',
        }}
      />
      <div style={{ position: 'absolute', right: 110, top: 135, width: 1020, textAlign: 'right', zIndex: 30 }}>
        <div
          style={{
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 158,
            lineHeight: 0.95,
            color: C.yellow,
            transform: `scale(${0.9 + 0.1 * s})`,
            textShadow: '0 10px 30px rgba(0,0,0,0.9)',
          }}
        >
          US$ 3,8 BI
        </div>
        <div
          style={{
            marginTop: 22,
            display: 'inline-block',
            background: 'rgba(7,8,10,0.88)',
            borderLeft: `6px solid ${C.crimson}`,
            color: C.cream,
            padding: '14px 28px',
            fontFamily: "'Plus Jakarta Sans', sans-serif",
            fontWeight: 800,
            fontSize: 34,
          }}
        >
          TOMMY HILFIGER • MICHAEL KORS • ASTON MARTIN
        </div>
      </div>
      <Polaroid src="ep02_stroll/06_ferrari_250_gto.jpg" caption="FERRARI 250 GTO" width={360} rotate={-4} style={{ right: 490, bottom: 185, zIndex: 25 }} />
      <Polaroid src="ep02_stroll/07_faith_superyacht.jpg" caption="SUPERYACHT FAITH" width={360} rotate={4} style={{ right: 110, bottom: 185, zIndex: 26 }} />
      <LowerCaption text="A ORIGEM DA FORTUNA BILIONÁRIA NA MODA GLOBAL" accent={C.yellow} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const E03FaithYacht: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 14, stiffness: 120 } });
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <Polaroid src="ep02_stroll/07_faith_superyacht.jpg" caption="FEADSHIP FAITH • 80 METROS (2025)" width={760} rotate={-2.5} style={{ left: 95, top: 155, zIndex: 20 }} />
      <div style={{ position: 'absolute', right: 105, top: 190, width: 840, textAlign: 'right', zIndex: 30 }}>
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 28, color: C.amber }}>SUPERYACHT FAITH</div>
        <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 136, color: C.yellow, lineHeight: 0.98, marginTop: 14, transform: `scale(${0.92 + 0.08 * s})` }}>
          US$ 200M
        </div>
        <div style={{ marginTop: 26, fontFamily: "'Plus Jakarta Sans', sans-serif", fontWeight: 800, fontSize: 38, color: C.cream, background: 'rgba(217,35,41,0.88)', display: 'inline-block', padding: '12px 26px' }}>
          MANUTENÇÃO: US$ 20M / ANO
        </div>
      </div>
      <TechCallout label="[ ANTERIOR DE 97M VENDIDO PARA MICHAEL LATIFI ]" x={980} y={720} />
      <LowerCaption text="LUXO EXTREMO: O SUPERIATE DE US$ 200 MILHÕES" accent={C.amber} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const E04Lance80m: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 13, stiffness: 125 } });
  const z = interpolate(frame, [0, 120], [1.0, 1.05], clamp);
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <Img
        src={staticFile('ep02_stroll/lance_editorial_bg.jpg')}
        style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})` }}
      />
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(90deg, rgba(7,8,10,0.06) 0%, rgba(7,8,10,0.34) 44%, rgba(7,8,10,0.82) 100%)',
        }}
      />
      <div style={{ position: 'absolute', right: 105, top: 155, width: 980, textAlign: 'right', zIndex: 30 }}>
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 28, color: C.cream, textShadow: '0 4px 16px rgba(0,0,0,0.9)' }}>
          INVESTIMENTO NA BASE + WILLIAMS (2017–2018)
        </div>
        <div
          style={{
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 185,
            color: C.yellow,
            lineHeight: 0.92,
            marginTop: 14,
            transform: `scale(${0.88 + 0.12 * s})`,
            textShadow: '0 12px 34px rgba(0,0,0,0.9)',
          }}
        >
          US$ 80M
        </div>
        <div
          style={{
            marginTop: 24,
            display: 'inline-block',
            background: 'rgba(7,8,10,0.88)',
            borderLeft: `6px solid ${C.crimson}`,
            color: C.cream,
            padding: '14px 30px',
            fontFamily: "'Plus Jakarta Sans', sans-serif",
            fontWeight: 800,
            fontSize: 34,
          }}
        >
          PREMA F3 • TESTES PRIVADOS • ESTREIA AOS 18 ANOS
        </div>
      </div>
      <LowerCaption text="A CONTA MILIONÁRIA PARA COLOCAR LANCE STROLL NO GRID" accent={C.yellow} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const E05ForceIndia90m: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const stamp = spring({ frame: Math.max(0, frame - 18), fps, config: { damping: 11, stiffness: 160 } });
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <div
        style={{
          position: 'absolute',
          left: 80,
          top: 60,
          fontFamily: "'Archivo', sans-serif",
          fontWeight: 900,
          fontSize: 260,
          color: 'rgba(217,35,41,0.22)',
          letterSpacing: '-0.04em',
        }}
      >
        2018
      </div>
      <Polaroid src="ep02_stroll/11_force_india_2018.jpg" caption="FORCE INDIA • ADMINISTRAÇÃO JUDICIAL" width={720} rotate={-3} style={{ left: 100, top: 230, zIndex: 20 }} />
      <div style={{ position: 'absolute', right: 110, top: 200, width: 840, textAlign: 'right', zIndex: 30 }}>
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 28, color: C.amber }}>AGOSTO DE 2018 • CONSÓRCIO STROLL</div>
        <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 168, color: C.cream, lineHeight: 0.94, marginTop: 12 }}>
          £90M
        </div>
        <div
          style={{
            marginTop: 24,
            display: 'inline-block',
            border: `6px solid ${C.crimson}`,
            background: 'rgba(7,8,10,0.9)',
            color: C.yellow,
            padding: '12px 28px',
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 34,
            transform: `scale(${0.7 + 0.3 * stamp}) rotate(-3deg)`,
            opacity: stamp,
          }}
        >
          6 MESES ANTES DE DRIVE TO SURVIVE
        </div>
      </div>
      <LowerCaption text="TIMING CIRÚRGICO: COMPRA DA FORCE INDIA ANTES DA NETFLIX" accent={C.crimson} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const E06AstonMartin182m: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 14, stiffness: 120 } });
  return (
    <AbsoluteFill>
      <AstonGreenNoirBg />
      <Polaroid src="ep02_stroll/16_aston_martin_amr21.jpg" caption="REBRANDING ASTON MARTIN F1 (2021)" width={700} rotate={2.5} style={{ right: 100, top: 210, zIndex: 20 }} />
      <div style={{ position: 'absolute', left: 100, top: 185, width: 920, zIndex: 30 }}>
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 28, color: C.lime }}>JANEIRO DE 2020 • CONSÓRCIO YEW TREE</div>
        <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 170, color: C.cream, lineHeight: 0.92, marginTop: 12, transform: `scale(${0.9 + 0.1 * s})` }}>
          £182M
        </div>
        <div style={{ marginTop: 22, display: 'inline-block', background: C.obsidian, color: C.lime, padding: '14px 28px', fontFamily: "'Plus Jakarta Sans', sans-serif", fontWeight: 800, fontSize: 36 }}>
          CONTROLE DA MONTADORA ASTON MARTIN
        </div>
      </div>
      <LowerCaption text="STROLL ASSUME A ASTON MARTIN E REBATIZA A EQUIPE DE F1" accent={C.lime} />
      <FilmOverlay noir={false} />
    </AbsoluteFill>
  );
};

const E07SilverstoneAccounts: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 13, stiffness: 120 } });
  return (
    <AbsoluteFill>
      <F1RedCarbonBg />
      <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', paddingBottom: 70 }}>
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 28, color: C.cream, letterSpacing: '0.12em', marginBottom: 32 }}>
          BALANÇO OFICIAL • UK COMPANIES HOUSE (2025)
        </div>
        <div style={{ display: 'flex', gap: 56, transform: `scale(${0.92 + 0.08 * s})` }}>
          {[
            { big: '£200M+', sub: 'FÁBRICA SILVERSTONE' },
            { big: '996', sub: 'FUNCIONÁRIOS' },
            { big: '£344M', sub: 'RECEITA ANUAL' },
          ].map((item) => (
            <div
              key={item.sub}
              style={{
                background: 'rgba(7,8,10,0.84)',
                borderTop: `8px solid ${C.yellow}`,
                padding: '38px 46px',
                textAlign: 'center',
                minWidth: 460,
              }}
            >
              <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 112, color: C.yellow, lineHeight: 1 }}>{item.big}</div>
              <div style={{ fontFamily: "'Plus Jakarta Sans', sans-serif", fontWeight: 800, fontSize: 28, color: C.cream, marginTop: 18 }}>{item.sub}</div>
            </div>
          ))}
        </div>
      </div>
      <LowerCaption text="ESCALA INDUSTRIAL: CAMPUS DE £200M E RECEITA DE £344M" accent={C.yellow} />
      <FilmOverlay noir={false} />
    </AbsoluteFill>
  );
};

const E08AdrianNewey: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const stamp = spring({ frame: Math.max(0, frame - 16), fps, config: { damping: 11, stiffness: 150 } });
  return (
    <AbsoluteFill>
      <AstonGreenNoirBg />
      <StudioCutout
        src="ep02_stroll/adrian_newey_cutout.png"
        noir={false}
        rimColor="rgba(206,220,0,0.52)"
        style={{ left: 100, bottom: 0, width: 640, zIndex: 20 }}
      />
      <div style={{ position: 'absolute', right: 110, top: 155, width: 980, textAlign: 'right', zIndex: 30 }}>
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 28, color: C.lime }}>ADRIAN NEWEY • ASTON MARTIN (2025)</div>
        <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 156, color: C.yellow, lineHeight: 0.94, marginTop: 14 }}>
          £30M / ANO
        </div>
        <div
          style={{
            marginTop: 26,
            display: 'inline-block',
            border: `8px solid ${C.lime}`,
            background: 'rgba(7,8,10,0.88)',
            color: C.lime,
            padding: '14px 36px',
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 44,
            transform: `scale(${0.7 + 0.3 * stamp}) rotate(-4deg)`,
            opacity: stamp,
          }}
        >
          SÓCIO TÉCNICO DA EQUIPE
        </div>
      </div>
      <LowerCaption text="A CARTADA FINAL: O MAIOR PROJETISTA DA HISTÓRIA DA F1" accent={C.lime} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const E09Valuation32b: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 13, stiffness: 120 } });
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: 'radial-gradient(ellipse at 50% 42%, rgba(255,212,0,0.22) 0%, rgba(0,111,98,0.16) 45%, rgba(7,8,10,0.98) 88%)',
        }}
      />
      <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', paddingBottom: 75 }}>
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 28, color: C.amber, letterSpacing: '0.14em' }}>
          A MATEMÁTICA REAL FORA DA PISTA
        </div>
        <div
          style={{
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 132,
            color: C.cream,
            marginTop: 20,
            transform: `scale(${0.92 + 0.08 * s})`,
          }}
        >
          £90M <span style={{ color: C.yellow }}>→</span> <span style={{ color: C.yellow }}>US$ 3,2 BILHÕES</span>
        </div>
        <div style={{ display: 'flex', gap: 40, marginTop: 36 }}>
          <div style={{ background: 'rgba(217,35,41,0.9)', padding: '16px 34px', fontFamily: "'Plus Jakarta Sans', sans-serif", fontWeight: 800, fontSize: 34, color: C.cream }}>
            £632M LEVANTADOS EM CAIXA (2024)
          </div>
          <div style={{ background: 'rgba(0,111,98,0.92)', padding: '16px 34px', fontFamily: "'Plus Jakarta Sans', sans-serif", fontWeight: 800, fontSize: 34, color: C.yellow }}>
            FORTUNA STROLL: US$ 2,4B → US$ 3,8B
          </div>
        </div>
      </div>
      <LowerCaption text="A PIADA DO PADDOCK VIROU +US$ 1,4 BILHÃO DE VALORIZAÇÃO" accent={C.yellow} />
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

const E10OutroCta: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 14, stiffness: 120 } });
  const z = interpolate(frame, [0, 120], [1.0, 1.04], clamp);
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <Img
        src={staticFile('ep02_stroll/lawrence_editorial_bg.jpg')}
        style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})`, filter: 'brightness(0.85)' }}
      />
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(90deg, rgba(7,8,10,0.12) 0%, rgba(7,8,10,0.52) 45%, rgba(7,8,10,0.88) 100%)',
        }}
      />
      <div style={{ position: 'absolute', right: 110, top: 210, width: 980, textAlign: 'right', zIndex: 35 }}>
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 28, color: C.yellow, letterSpacing: '0.18em', marginBottom: 20 }}>
          SOB A VISEIRA • FÓRMULA 1
        </div>
        <div
          style={{
            fontFamily: "'Archivo', sans-serif",
            fontWeight: 900,
            fontSize: 82,
            color: C.cream,
            lineHeight: 1.04,
            transform: `scale(${0.92 + 0.08 * s})`,
            textShadow: '0 10px 28px rgba(0,0,0,0.9)',
          }}
        >
          ASTON MARTIN VAI SER CAMPEÃ COM NEWEY?
        </div>
        <div style={{ marginTop: 36, display: 'inline-block', background: C.crimson, color: C.cream, padding: '16px 40px', fontFamily: "'Plus Jakarta Sans', sans-serif", fontWeight: 800, fontSize: 34 }}>
          COMENTE E INSCREVA-SE NO CANAL
        </div>
      </div>
      <FilmOverlay noir />
    </AbsoluteFill>
  );
};

export const EP02Stroll16x9: React.FC<EP02StrollProps> = ({ sceneId }) => {
  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <style>{FONT_CSS}</style>
      {sceneId === 'e01_hook_80m_32b' && <E01Hook />}
      {sceneId === 'e02_fashion_fortune' && <E02FashionFortune />}
      {sceneId === 'e03_faith_yacht_stats' && <E03FaithYacht />}
      {sceneId === 'e04_lance_80m_bill' && <E04Lance80m />}
      {sceneId === 'e05_force_india_90m' && <E05ForceIndia90m />}
      {sceneId === 'e06_aston_martin_182m' && <E06AstonMartin182m />}
      {sceneId === 'e07_silverstone_accounts' && <E07SilverstoneAccounts />}
      {sceneId === 'e08_adrian_newey_30m' && <E08AdrianNewey />}
      {sceneId === 'e09_valuation_32b' && <E09Valuation32b />}
      {sceneId === 'e10_outro_cta' && <E10OutroCta />}
    </AbsoluteFill>
  );
};
