import React from 'react';
import {
  AbsoluteFill,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import {
  clamp,
  computeVoxCamera,
  easeInOutCubic,
  easeOutCubic,
  inertialBounce,
  posterizeFrame,
} from '../vox/voxUtils';

const FONT_CSS = `
@import url('https://fonts.googleapis.com/css2?family=Archivo:wght@800;900&family=IBM+Plex+Mono:wght@500;600;700&family=Oswald:wght@500;600;700&family=Playfair+Display:ital,wght@0,700;0,900;1,700&family=Special+Elite&display=swap');
`;

export type EP03VoxSceneId =
  | 'vx01_vox_paper_hook'
  | 'vx02_cookbook_titlestack'
  | 'vx03_vox_forbes_dossier'
  | 'vx04_vox_monaco_map'
  | 'vx05_cookbook_imagepop_brands'
  | 'vx06_cookbook_gridmat_falcon'
  | 'vx07_cookbook_bigwords_flight'
  | 'vx08_vox_mangusta_unfold'
  | 'vx09_cookbook_clipsonwhite_garage'
  | 'vx10_cookbook_slideup_gt3'
  | 'vx11_cookbook_printcutaway_sarno'
  | 'vx12_vox_climax_cta';

export interface EP03VoxProps {
  sceneId: EP03VoxSceneId;
}

const C = {
  obsidian: '#0B0C0E',
  paper: '#F2EFE7',
  cream: '#F6F0E3',
  ink: '#14161A',
  yellow: '#FFE033',
  gold: '#FFC629',
  crimson: '#B8141B',
  redMarker: '#C91D24',
  amber: '#D89A4B',
  matGreen: '#132A23',
};

/** Subtle Kodak B grain + vignette post-overlay (NO lower captions!) */
const VoxPostOverlay: React.FC<{ dark?: boolean }> = ({ dark = true }) => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 30, 18);
  const ox = Math.round((pf * 43) % 180);
  const oy = Math.round((pf * 29) % 180);
  return (
    <>
      <AbsoluteFill
        style={{
          pointerEvents: 'none',
          background: dark
            ? 'radial-gradient(ellipse 80% 78% at 50% 48%, rgba(0,0,0,0) 46%, rgba(6,7,9,0.58) 88%, rgba(4,5,7,0.88) 100%)'
            : 'radial-gradient(ellipse 86% 84% at 50% 50%, rgba(0,0,0,0) 58%, rgba(20,16,10,0.22) 100%)',
        }}
      />
      <AbsoluteFill
        style={{
          pointerEvents: 'none',
          opacity: dark ? 0.065 : 0.045,
          mixBlendMode: 'overlay',
          backgroundImage: `url(${staticFile('ep01_hook/grain_tile.png')})`,
          backgroundRepeat: 'repeat',
          backgroundPosition: `${ox}px ${oy}px`,
        }}
      />
    </>
  );
};

/** Archival Yellow Tag (top-left, anchored outside camera drift — Vox Case File signature) */
const YellowArchivalTag: React.FC<{ label: string; pf: number; delay?: number }> = ({
  label,
  pf,
  delay = 4,
}) => {
  const t = Math.max(0, (pf - delay) / 30);
  const base = easeOutCubic(interpolate(pf, [delay, delay + 10], [0, 1], clamp));
  const sc = base + (base >= 0.99 ? inertialBounce(t - 0.3, 0.06, 2.2, 6.0) : 0);
  if (pf < delay) return null;
  return (
    <div
      style={{
        position: 'absolute',
        left: 68,
        top: 52,
        zIndex: 80,
        transform: `scale(${sc.toFixed(4)}) rotate(-1.2deg)`,
        transformOrigin: 'left top',
        background: C.yellow,
        color: C.ink,
        padding: '10px 22px',
        fontFamily: "'Special Elite', 'IBM Plex Mono', monospace",
        fontSize: 22,
        fontWeight: 700,
        letterSpacing: '0.08em',
        boxShadow: '0 10px 26px rgba(0,0,0,0.36)',
        border: '1px solid rgba(20,22,26,0.18)',
      }}
    >
      {label}
    </div>
  );
};

/** Animated Yellow Highlighter Sweep (exact Vox Guide Section 5: multiply, left-to-right ease-out) */
const HighlighterSweep: React.FC<{
  children: React.ReactNode;
  pf: number;
  start?: number;
  end?: number;
  color?: string;
  darkBg?: boolean;
}> = ({ children, pf, start = 10, end = 34, color = C.yellow, darkBg = false }) => {
  const prog = easeOutCubic(interpolate(pf, [start, end], [0, 1], clamp));
  return (
    <span style={{ position: 'relative', display: 'inline-block', padding: '2px 14px' }}>
      <span
        style={{
          position: 'absolute',
          left: 0,
          top: '6%',
          bottom: '4%',
          width: `${(prog * 100).toFixed(2)}%`,
          background: color,
          mixBlendMode: darkBg ? 'normal' : 'multiply',
          opacity: darkBg ? 0.95 : 0.92,
          transform: 'skewX(-4deg)',
          zIndex: 0,
        }}
      />
      <span style={{ position: 'relative', zIndex: 1 }}>{children}</span>
    </span>
  );
};

/* ============================================================================
   1. VOX PAPER-TEAR + YELLOW HIGHLIGHTER + 3D CARD HOOK (18 fps stepped)
   ============================================================================ */
const Vx01PaperHook: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 30, 18);
  const cam = computeVoxCamera(pf, 120, { zStart: 1.07, zMid: 1.01, zEnd: 1.04, panX: [12, -16], seed: 1.1 });

  const fold = easeOutCubic(interpolate(pf, [6, 34], [0, 1], clamp));
  const foldDeg = interpolate(fold, [0, 1], [-78, 0]);
  const numPop = easeOutCubic(interpolate(pf, [14, 28], [0, 1], clamp)) + inertialBounce(Math.max(0, (pf - 22) / 30), 0.08, 2.5, 5.5);

  return (
    <AbsoluteFill style={{ background: C.obsidian, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: cam.transformCss }}>
        {/* Layer 1: Dark crumpled financial dollar paper (behind torn opening) */}
        <Img
          src={staticFile('vox_assets/vox_dark_dollar_paper.jpg')}
          style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'contrast(1.12)' }}
        />

        {/* Layer 2: Torn archival kraft paper top/bottom bands framing the dark financial cavity */}
        <div
          style={{
            position: 'absolute',
            left: -40,
            right: -40,
            top: -30,
            height: 220,
            backgroundImage: `url(${staticFile('vox_assets/vox_kraft_paper_wall.jpg')})`,
            backgroundSize: 'cover',
            clipPath:
              'polygon(0 0, 100% 0, 100% 78%, 92% 88%, 83% 72%, 72% 92%, 60% 76%, 48% 90%, 35% 74%, 22% 89%, 11% 73%, 0 85%)',
            filter: 'drop-shadow(0 16px 26px rgba(0,0,0,0.65))',
            zIndex: 10,
          }}
        />
        <div
          style={{
            position: 'absolute',
            left: -40,
            right: -40,
            bottom: -30,
            height: 155,
            backgroundImage: `url(${staticFile('vox_assets/vox_kraft_paper_wall.jpg')})`,
            backgroundSize: 'cover',
            clipPath:
              'polygon(0 22%, 12% 8%, 24% 26%, 38% 10%, 52% 28%, 67% 12%, 81% 25%, 94% 9%, 100% 22%, 100% 100%, 0 100%)',
            filter: 'drop-shadow(0 -14px 24px rgba(0,0,0,0.65))',
            zIndex: 10,
          }}
        />

        {/* Layer 3: Left 3D Unfolding Studio Portrait Card of Verstappen */}
        <div
          style={{
            position: 'absolute',
            left: 115,
            top: 230,
            width: 650,
            height: 620,
            perspective: 1400,
            zIndex: 25,
          }}
        >
          <div
            style={{
              width: '100%',
              height: '100%',
              background: C.paper,
              padding: 18,
              boxShadow: '0 32px 64px rgba(0,0,0,0.82)',
              transform: `rotateY(${foldDeg.toFixed(2)}deg) rotate(-1.6deg)`,
              transformOrigin: 'left center',
              opacity: interpolate(pf, [4, 14], [0, 1], clamp),
            }}
          >
            <Img
              src={staticFile('ep03_verstappen/verstappen_editorial_bg.jpg')}
              style={{ width: '100%', height: '86%', objectFit: 'cover', objectPosition: '18% 20%', display: 'block' }}
            />
            <div
              style={{
                marginTop: 14,
                display: 'flex',
                justifyContent: 'space-between',
                fontFamily: "'Special Elite', monospace",
                fontSize: 22,
                color: C.ink,
              }}
            >
              <span>MAX VERSTAPPEN • #1</span>
              <span style={{ color: C.crimson, fontWeight: 700 }}>FORBES 2025</span>
            </div>
          </div>
        </div>

        {/* Layer 4: Right Vox Typewriter + Highlighter + Giant Ransom Figure */}
        <div style={{ position: 'absolute', right: 110, top: 255, width: 960, zIndex: 30 }}>
          <div
            style={{
              fontFamily: "'Special Elite', monospace",
              fontSize: 38,
              color: C.ink,
              marginBottom: 24,
            }}
          >
            <HighlighterSweep pf={pf} start={8} end={30} color={C.yellow} darkBg>
              ONDE VAI CADA MILHÃO NA F1?
            </HighlighterSweep>
          </div>
          <div
            style={{
              fontFamily: "'Archivo', sans-serif",
              fontWeight: 900,
              fontSize: 174,
              lineHeight: 0.92,
              color: C.yellow,
              transform: `scale(${Math.max(0.2, numPop).toFixed(4)})`,
              transformOrigin: 'left center',
              textShadow: '0 14px 36px rgba(0,0,0,0.9)',
            }}
          >
            R$ 400M
          </div>
          <div
            style={{
              fontFamily: "'Playfair Display', serif",
              fontWeight: 900,
              fontStyle: 'italic',
              fontSize: 74,
              color: C.paper,
              marginTop: 14,
              opacity: interpolate(pf, [24, 38], [0, 1], clamp),
              textShadow: '0 8px 24px rgba(0,0,0,0.85)',
            }}
          >
            em uma única temporada.
          </div>
        </div>
      </AbsoluteFill>
      <YellowArchivalTag label="DOSSIÊ F1 • FIG. 01" pf={pf} delay={3} />
      <VoxPostOverlay dark />
    </AbsoluteFill>
  );
};

/* ============================================================================
   2. NAOMI COOKBOOK /titlestack + ROUNDED DOCUMENTARY CARD ON CREAM PAPER
   ============================================================================ */
const Vx02CookbookTitlestack: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 30, 18);
  const cam = computeVoxCamera(pf, 120, { zStart: 1.03, zMid: 1.0, zEnd: 1.03, panX: [0, 10], wiggleAmp: 2.5, seed: 2.2 });

  const l1 = pf >= 4 ? 1 : 0;
  const l2 = pf >= 14 ? 1 : 0;
  const l3 = pf >= 24 ? 1 : 0;
  const cardPop = easeOutCubic(interpolate(pf, [22, 42], [0, 1], clamp));

  return (
    <AbsoluteFill style={{ background: C.cream, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: cam.transformCss }}>
        <Img
          src={staticFile('vox_assets/vox_kraft_paper_wall.jpg')}
          style={{ width: '100%', height: '100%', objectFit: 'cover' }}
        />

        {/* Exact Naomi /titlestack proportions: small left-aligned, HUGE red middle, small right-aligned */}
        <div
          style={{
            position: 'absolute',
            left: '50%',
            top: 72,
            transform: 'translateX(-50%)',
            width: 1180,
            zIndex: 30,
          }}
        >
          <div
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: 40,
              fontWeight: 600,
              color: C.ink,
              textAlign: 'left',
              opacity: l1,
              letterSpacing: '0.02em',
            }}
          >
            patrimônio antes dos 30
          </div>
          <div
            style={{
              fontFamily: "'Archivo', sans-serif",
              fontWeight: 900,
              fontSize: 108,
              lineHeight: 0.98,
              whiteSpace: 'nowrap',
              color: C.crimson,
              textAlign: 'center',
              opacity: l2,
              transform: 'skewX(-6deg)',
              margin: '12px 0',
            }}
          >
            US$ 250 MILHÕES
          </div>
          <div
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: 40,
              fontWeight: 600,
              color: C.ink,
              textAlign: 'right',
              opacity: l3,
            }}
          >
            sem festas. só simulador.
          </div>
        </div>

        {/* Rounded documentary photo card matching exact width of big word */}
        <div
          style={{
            position: 'absolute',
            left: '50%',
            bottom: 68,
            width: 1180,
            height: 560,
            transform: `translateX(-50%) translateY(${((1 - cardPop) * 55).toFixed(1)}px)`,
            opacity: cardPop,
            borderRadius: 28,
            overflow: 'hidden',
            boxShadow: '0 28px 60px rgba(20,16,10,0.28)',
            border: '2px solid rgba(20,22,26,0.12)',
            zIndex: 25,
          }}
        >
          <Img
            src={staticFile('ep03_verstappen/06_monaco_fontvieille.jpg')}
            style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${interpolate(pf, [0, 120], [1.0, 1.07], clamp)})` }}
          />
        </div>
      </AbsoluteFill>
      <VoxPostOverlay dark={false} />
    </AbsoluteFill>
  );
};

/* ============================================================================
   3. VOX PROGRESSIVE BLUR + CONFIDENTIAL FORBES DOSSIER (COST PER POINT)
   ============================================================================ */
const Vx03VoxForbesDossier: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 30, 18);
  const cam = computeVoxCamera(pf, 120, { zStart: 1.05, zMid: 1.0, zEnd: 1.03, panX: [-10, 12], seed: 3.3 });

  // Vox Guide Section 5: progressive background blur (0 -> 7px)
  const bgBlur = interpolate(pf, [8, 34], [0, 7], clamp);
  const sheetY = interpolate(easeOutCubic(interpolate(pf, [6, 30], [0, 1], clamp)), [0, 1], [120, 0]);
  const barVer = easeOutCubic(interpolate(pf, [24, 54], [0, 1], clamp));
  const barHam = easeOutCubic(interpolate(pf, [36, 68], [0, 1], clamp));
  const stampPop = easeOutCubic(interpolate(pf, [56, 66], [0, 1], clamp));

  return (
    <AbsoluteFill style={{ background: C.obsidian, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: cam.transformCss }}>
        {/* Blurred financial paper background */}
        <AbsoluteFill style={{ filter: `blur(${bgBlur.toFixed(1)}px)` }}>
          <Img
            src={staticFile('vox_assets/vox_dark_dollar_paper.jpg')}
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
          />
        </AbsoluteFill>

        {/* Archival Dossier Sheet sliding into foreground */}
        <div
          style={{
            position: 'absolute',
            left: '50%',
            top: '50%',
            width: 1460,
            padding: '58px 72px',
            background: C.paper,
            backgroundImage: `url(${staticFile('vox_assets/vox_kraft_paper_wall.jpg')})`,
            backgroundSize: 'cover',
            boxShadow: '0 40px 80px rgba(0,0,0,0.82)',
            transform: `translate(-50%, -50%) translateY(${sheetY.toFixed(1)}px) rotate(-0.8deg)`,
            zIndex: 30,
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '3px solid #14161A', paddingBottom: 18 }}>
            <span style={{ fontFamily: "'Special Elite', monospace", fontSize: 28, color: C.ink }}>
              RELATÓRIO FINANCEIRO F1 • TEMPORADA 2025
            </span>
            <span
              style={{
                border: `4px solid ${C.crimson}`,
                color: C.crimson,
                padding: '6px 18px',
                fontFamily: "'Archivo', sans-serif",
                fontWeight: 900,
                fontSize: 26,
                letterSpacing: '0.12em',
                transform: `scale(${interpolate(stampPop, [0, 1], [1.45, 1])}) rotate(3deg)`,
                opacity: stampPop,
              }}
            >
              FORBES VERIFICADO
            </span>
          </div>

          <div style={{ fontFamily: "'Playfair Display', serif", fontWeight: 900, fontSize: 64, color: C.ink, marginTop: 26 }}>
            <HighlighterSweep pf={pf} start={16} end={42} color={C.yellow}>
              Custo real por ponto na pista
            </HighlighterSweep>
          </div>

          {/* Verstappen Bar */}
          <div style={{ marginTop: 42 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: "'Oswald', sans-serif", fontSize: 38, fontWeight: 700, color: C.ink }}>
              <span>MAX VERSTAPPEN (RED BULL • US$ 76M)</span>
              <span style={{ color: '#0F6B3E' }}>US$ 180 MIL / PONTO</span>
            </div>
            <div style={{ width: '100%', height: 64, background: 'rgba(20,22,26,0.12)', marginTop: 10 }}>
              <div style={{ width: `${(39 * barVer).toFixed(2)}%`, height: '100%', background: '#0F6B3E' }} />
            </div>
          </div>

          {/* Hamilton Bar */}
          <div style={{ marginTop: 38 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: "'Oswald', sans-serif", fontSize: 38, fontWeight: 700, color: C.ink }}>
              <span>LEWIS HAMILTON (FERRARI • US$ 70,5M)</span>
              <span style={{ color: C.crimson }}>US$ 451 MIL / PONTO</span>
            </div>
            <div style={{ width: '100%', height: 64, background: 'rgba(20,22,26,0.12)', marginTop: 10 }}>
              <div style={{ width: `${(96 * barHam).toFixed(2)}%`, height: '100%', background: C.crimson }} />
            </div>
          </div>

          <div style={{ marginTop: 36, fontFamily: "'IBM Plex Mono', monospace", fontSize: 24, color: '#3F444E' }}>
            BASE US$ 65M + BÔNUS US$ 11M = US$ 76M • CONTRATO RED BULL ATÉ 2028
          </div>
        </div>
      </AbsoluteFill>
      <YellowArchivalTag label="FIG. 02 • CUSTO / PONTO" pf={pf} delay={6} />
      <VoxPostOverlay dark />
    </AbsoluteFill>
  );
};

/* ============================================================================
   4. VOX MONACO TAX COMPARISON (ANIMATED RED MARKER STRIKEOUT + 0% STAMP)
   ============================================================================ */
const Vx04VoxMonacoMap: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 30, 18);
  const cam = computeVoxCamera(pf, 120, { zStart: 1.02, zMid: 1.06, zEnd: 1.09, panX: [0, -20], seed: 4.4 });

  const strike = easeOutCubic(interpolate(pf, [14, 34], [0, 1], clamp));
  const zeroPop = easeOutCubic(interpolate(pf, [28, 44], [0, 1], clamp)) + inertialBounce(Math.max(0, (pf - 36) / 30), 0.1, 2.5, 5.2);

  return (
    <AbsoluteFill style={{ background: C.obsidian, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: cam.transformCss }}>
        <Img
          src={staticFile('ep03_verstappen/06_monaco_fontvieille.jpg')}
          style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'contrast(1.08) saturate(0.82) brightness(0.55)' }}
        />
        <AbsoluteFill
          style={{
            background: 'linear-gradient(135deg, rgba(11,12,14,0.82) 0%, rgba(11,12,14,0.45) 55%, rgba(11,12,14,0.86) 100%)',
          }}
        />

        {/* Side-by-side Vox Archival Cards */}
        <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 68, zIndex: 30 }}>
          {/* Left card: Netherlands 49.5% crossed out with live red marker */}
          <div
            style={{
              position: 'relative',
              width: 560,
              padding: '48px 44px',
              background: C.paper,
              boxShadow: '0 28px 56px rgba(0,0,0,0.72)',
              transform: 'rotate(-2deg)',
              textAlign: 'center',
            }}
          >
            <div style={{ fontFamily: "'Special Elite', monospace", fontSize: 30, color: '#4B5563' }}>HOLANDA (PAÍS NATAL)</div>
            <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 132, color: C.ink, marginTop: 10 }}>49,5%</div>
            <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 22, color: '#4B5563', marginTop: 8 }}>IMPOSTO DE RENDA MÁXIMO</div>
            {/* Animated red marker X over 49,5% */}
            <svg width="560" height="320" style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
              <line
                x1="70" y1="65" x2="490" y2="255"
                stroke={C.redMarker} strokeWidth="16" strokeLinecap="round"
                strokeDasharray="470" strokeDashoffset={(470 * (1 - strike)).toFixed(1)}
              />
              <line
                x1="490" y1="65" x2="70" y2="255"
                stroke={C.redMarker} strokeWidth="16" strokeLinecap="round"
                strokeDasharray="470" strokeDashoffset={(470 * (1 - Math.max(0, strike * 1.4 - 0.4))).toFixed(1)}
              />
            </svg>
          </div>

          {/* Right card: Monaco 0% */}
          <div
            style={{
              width: 660,
              padding: '54px 48px',
              background: C.ink,
              border: `5px solid ${C.yellow}`,
              boxShadow: '0 34px 70px rgba(0,0,0,0.85)',
              transform: `scale(${Math.max(0.4, zeroPop).toFixed(4)}) rotate(1.4deg)`,
              textAlign: 'center',
            }}
          >
            <div style={{ fontFamily: "'Special Elite', monospace", fontSize: 30, color: C.yellow }}>
              FONTVIEILLE • MÔNACO
            </div>
            <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 196, lineHeight: 0.92, color: C.yellow, marginTop: 12 }}>
              0%
            </div>
            <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 24, fontWeight: 700, color: C.paper, marginTop: 14 }}>
              IMPOSTO DE RENDA • ESTRANGEIRO NÃO-FRANCÊS
            </div>
          </div>
        </div>
      </AbsoluteFill>
      <YellowArchivalTag label="RESIDÊNCIA FISCAL • 100% LEGAL" pf={pf} delay={4} />
      <VoxPostOverlay dark />
    </AbsoluteFill>
  );
};

/* ============================================================================
   5. NAOMI COOKBOOK /imagepop — 3 EQUAL-GAP PROOF CARDS ON CREAM PAPER
   ============================================================================ */
const Vx05CookbookImagepopBrands: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 30, 18);
  const cam = computeVoxCamera(pf, 120, { zStart: 1.0, zMid: 1.03, zEnd: 1.05, panX: [0, -12], wiggleAmp: 2.2, seed: 5.1 });

  const cards = [
    { src: 'ep03_verstappen/02_verstappen_rb20.jpg', tag: 'FIG. 03A', title: 'RED BULL ATÉ 2028', sub: 'Cláusulas de desempenho', at: 6 },
    { src: 'ep03_verstappen/08_monaco_gp_track.jpg', tag: 'FIG. 03B', title: 'PARCERIAS GLOBAIS', sub: 'Heineken • EA Sports • TAG Heuer', at: 22 },
    { src: 'ep03_verstappen/25_verstappen_podium.jpg', tag: 'FIG. 03C', title: 'LEGIÃO LARANJA', sub: 'Loja oficial & marca própria', at: 38 },
  ];

  return (
    <AbsoluteFill style={{ background: C.cream, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: cam.transformCss }}>
        <Img src={staticFile('vox_assets/vox_kraft_paper_wall.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />

        <div style={{ position: 'absolute', left: 96, right: 96, top: 86, zIndex: 30 }}>
          <div style={{ fontFamily: "'Playfair Display', serif", fontWeight: 900, fontSize: 66, color: C.ink }}>
            <HighlighterSweep pf={pf} start={4} end={26} color={C.yellow}>
              O império comercial enxuto
            </HighlighterSweep>
          </div>
        </div>

        {/* Equal-gap row of 3 rounded cards popping in on beat */}
        <div
          style={{
            position: 'absolute',
            left: 96,
            right: 96,
            top: 235,
            display: 'flex',
            gap: 44,
            zIndex: 25,
          }}
        >
          {cards.map((c) => {
            const p = easeOutCubic(interpolate(pf, [c.at, c.at + 12], [0, 1], clamp));
            const b = inertialBounce(Math.max(0, (pf - (c.at + 8)) / 30), 0.06, 2.4, 6.0);
            const sc = p + (p >= 0.99 ? b : 0);
            return (
              <div
                key={c.tag}
                style={{
                  flex: 1,
                  background: '#FFFFFF',
                  borderRadius: 24,
                  padding: 18,
                  boxShadow: '0 24px 48px rgba(20,16,10,0.18)',
                  border: '1px solid rgba(20,22,26,0.10)',
                  opacity: p,
                  transform: `scale(${Math.max(0.6, sc).toFixed(4)}) translateY(${((1 - p) * 35).toFixed(1)}px)`,
                }}
              >
                <div style={{ borderRadius: 16, overflow: 'hidden', height: 420 }}>
                  <Img src={staticFile(c.src)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'center top' }} />
                </div>
                <div style={{ marginTop: 20, padding: '0 8px' }}>
                  <div style={{ fontFamily: "'Special Elite', monospace", fontSize: 20, color: C.crimson }}>{c.tag}</div>
                  <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 32, color: C.ink, marginTop: 6 }}>{c.title}</div>
                  <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 21, color: '#4B5563', marginTop: 6 }}>{c.sub}</div>
                </div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
      <VoxPostOverlay dark={false} />
    </AbsoluteFill>
  );
};

/* ============================================================================
   6. NAOMI COOKBOOK /gridmat — CUTTING-MAT ARCHITECTURAL BLUEPRINT (FALCON 8X)
   ============================================================================ */
const Vx06GridmatFalcon: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 30, 18);
  const cam = computeVoxCamera(pf, 120, { zStart: 1.06, zMid: 1.0, zEnd: 1.04, panX: [14, -14], seed: 6.2 });

  const cardPop = easeOutCubic(interpolate(pf, [6, 26], [0, 1], clamp));

  return (
    <AbsoluteFill style={{ background: C.matGreen, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: cam.transformCss }}>
        {/* Authentic Cutting Mat 1cm + 5cm Grid Lines */}
        <AbsoluteFill
          style={{
            backgroundImage:
              'linear-gradient(rgba(239,233,220,0.08) 1px, transparent 1px), linear-gradient(90deg, rgba(239,233,220,0.08) 1px, transparent 1px), linear-gradient(rgba(239,233,220,0.18) 1.5px, transparent 1.5px), linear-gradient(90deg, rgba(239,233,220,0.18) 1.5px, transparent 1.5px)',
            backgroundSize: '36px 36px, 36px 36px, 180px 180px, 180px 180px',
          }}
        />

        {/* Rounded photo card on left */}
        <div
          style={{
            position: 'absolute',
            left: 100,
            top: 175,
            width: 960,
            height: 700,
            borderRadius: 26,
            overflow: 'hidden',
            boxShadow: '0 32px 66px rgba(0,0,0,0.68)',
            border: '3px solid rgba(242,239,231,0.45)',
            opacity: cardPop,
            transform: `translateY(${((1 - cardPop) * 44).toFixed(1)}px)`,
          }}
        >
          <Img
            src={staticFile('ep03_verstappen/10_falcon_8x_jet.jpg')}
            style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${interpolate(pf, [0, 120], [1.0, 1.08], clamp)})` }}
          />
        </div>

        {/* Right Architectural Spec Block */}
        <div style={{ position: 'absolute', right: 95, top: 185, width: 700, zIndex: 30 }}>
          <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 24, color: C.yellow, letterSpacing: '0.16em' }}>
            UPGRADE FEV/2025 • MATRÍCULA PH-UTL
          </div>
          <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 92, lineHeight: 0.95, color: C.paper, marginTop: 14 }}>
            DASSAULT
            <br />
            FALCON 8X
          </div>
          <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 128, color: C.yellow, marginTop: 14 }}>
            US$ 50M
          </div>

          <div style={{ marginTop: 32, display: 'flex', flexDirection: 'column', gap: 16 }}>
            {[
              ['AUTONOMIA', '11.945 KM SEM ESCALAS'],
              ['CONFIGURAÇÃO', '3 TURBINAS INTERCONTINENTAIS'],
              ['OPERAÇÃO', 'US$ 14.000 / HORA DE VOO'],
            ].map(([k, v], i) => {
              const op = interpolate(pf, [22 + i * 10, 32 + i * 10], [0, 1], clamp);
              return (
                <div
                  key={k}
                  style={{
                    opacity: op,
                    borderTop: '1px solid rgba(242,239,231,0.28)',
                    paddingTop: 12,
                    display: 'flex',
                    justifyContent: 'space-between',
                    fontFamily: "'IBM Plex Mono', monospace",
                  }}
                >
                  <span style={{ fontSize: 21, color: '#9CA3AF' }}>{k}</span>
                  <span style={{ fontSize: 23, fontWeight: 700, color: C.paper }}>{v}</span>
                </div>
              );
            })}
          </div>
        </div>
      </AbsoluteFill>
      <YellowArchivalTag label="CUTTING MAT • PH-UTL" pf={pf} delay={4} />
      <VoxPostOverlay dark />
    </AbsoluteFill>
  );
};

/* ============================================================================
   7. NAOMI COOKBOOK /bigwords — HUGE KINETIC IMPACT WORDS (US$ 14 MIL / HORA)
   ============================================================================ */
const Vx07CookbookBigwords: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 30, 18);
  const cam = computeVoxCamera(pf, 120, { zStart: 1.0, zMid: 1.04, zEnd: 1.08, panX: [-8, 8], wiggleAmp: 3.5, seed: 7.7 });

  const w1 = pf >= 6;
  const w2 = pf >= 20;
  const w3 = pf >= 34;

  return (
    <AbsoluteFill style={{ background: C.obsidian, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: cam.transformCss }}>
        <Img
          src={staticFile('vox_assets/vox_dark_dollar_paper.jpg')}
          style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'brightness(0.75) contrast(1.18)' }}
        />

        <div
          style={{
            position: 'absolute',
            inset: 0,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 10,
            zIndex: 30,
          }}
        >
          {w1 && (
            <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 196, lineHeight: 0.92, color: C.yellow, textShadow: '0 14px 36px rgba(0,0,0,0.9)' }}>
              US$ 14 MIL
            </div>
          )}
          {w2 && (
            <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 158, lineHeight: 0.94, color: C.paper, textShadow: '0 14px 36px rgba(0,0,0,0.9)' }}>
              POR HORA DE VOO
            </div>
          )}
          {w3 && (
            <div style={{ marginTop: 26, fontFamily: "'Special Elite', monospace", fontSize: 38, color: C.ink }}>
              <HighlighterSweep pf={pf} start={36} end={58} color={C.yellow} darkBg>
                EUROPA → JAPÃO • EUA • BRASIL SEM ESCALAS
              </HighlighterSweep>
            </div>
          )}
        </div>
      </AbsoluteFill>
      <VoxPostOverlay dark />
    </AbsoluteFill>
  );
};

/* ============================================================================
   8. VOX 3D PAPER UNFOLD (3 HINGED PANELS — SECTION 5 OF VOX GUIDE) — MANGUSTA 33
   ============================================================================ */
const Vx08VoxMangustaUnfold: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 30, 18);
  const cam = computeVoxCamera(pf, 120, { zStart: 1.07, zMid: 1.0, zEnd: 1.04, panX: [10, -10], seed: 8.8 });

  // Exact Vox Guide Section 5 unfold choreography: Left/Right wings (4->36), Center/Top (+9f delay: 13->45)
  const wingProg = easeInOutCubic(interpolate(pf, [4, 36], [0, 1], clamp));
  const topProg = easeInOutCubic(interpolate(pf, [13, 45], [0, 1], clamp));
  const leftRot = interpolate(wingProg, [0, 1], [-86, 0]);
  const rightRot = interpolate(wingProg, [0, 1], [86, 0]);
  const topRot = interpolate(topProg, [0, 1], [84, 0]);

  return (
    <AbsoluteFill style={{ background: C.obsidian, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: cam.transformCss }}>
        <Img src={staticFile('vox_assets/vox_dark_dollar_paper.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'brightness(0.68)' }} />

        {/* 3 Articulated Unfolding Panels of Real Yacht Photo */}
        <div
          style={{
            position: 'absolute',
            left: '50%',
            top: 130,
            transform: 'translateX(-50%)',
            width: 1440,
            height: 620,
            display: 'flex',
            perspective: 1800,
            zIndex: 25,
          }}
        >
          {/* Left Wing */}
          <div
            style={{
              width: '33.33%',
              height: '100%',
              overflow: 'hidden',
              transform: `rotateY(${leftRot.toFixed(2)}deg)`,
              transformOrigin: 'right center',
              border: '4px solid #EFE9DC',
              borderRight: 'none',
              boxShadow: '0 26px 56px rgba(0,0,0,0.75)',
            }}
          >
            <Img src={staticFile('ep03_verstappen/13_mangusta_yacht.jpg')} style={{ width: '300%', height: '100%', objectFit: 'cover', objectPosition: 'left center' }} />
          </div>

          {/* Center Panel (+9f fold in X) */}
          <div
            style={{
              width: '33.34%',
              height: '100%',
              overflow: 'hidden',
              transform: `rotateX(${topRot.toFixed(2)}deg)`,
              transformOrigin: 'center bottom',
              borderTop: '4px solid #EFE9DC',
              borderBottom: '4px solid #EFE9DC',
              boxShadow: '0 26px 56px rgba(0,0,0,0.75)',
            }}
          >
            <Img src={staticFile('ep03_verstappen/13_mangusta_yacht.jpg')} style={{ width: '300%', height: '100%', marginLeft: '-100%', objectFit: 'cover' }} />
          </div>

          {/* Right Wing */}
          <div
            style={{
              width: '33.33%',
              height: '100%',
              overflow: 'hidden',
              transform: `rotateY(${rightRot.toFixed(2)}deg)`,
              transformOrigin: 'left center',
              border: '4px solid #EFE9DC',
              borderLeft: 'none',
              boxShadow: '0 26px 56px rgba(0,0,0,0.75)',
            }}
          >
            <Img src={staticFile('ep03_verstappen/13_mangusta_yacht.jpg')} style={{ width: '300%', height: '100%', marginLeft: '-200%', objectFit: 'cover' }} />
          </div>
        </div>

        {/* Clean Editorial Data Strip Below Unfolded Yacht */}
        <div
          style={{
            position: 'absolute',
            left: 240,
            right: 240,
            bottom: 84,
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'flex-end',
            opacity: interpolate(pf, [28, 44], [0, 1], clamp),
            zIndex: 35,
          }}
        >
          <div>
            <div style={{ fontFamily: "'Special Elite', monospace", fontSize: 28, color: C.yellow }}>
              MANGUSTA GRANSPORT 33 • VIAREGGIO, ITÁLIA
            </div>
            <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 78, color: C.paper, lineHeight: 0.98, marginTop: 6 }}>
              UNLEASH THE LION
            </div>
          </div>
          <div style={{ textAlign: 'right' }}>
            <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 96, color: C.yellow, lineHeight: 0.95 }}>
              US$ 15M
            </div>
            <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 22, color: C.paper, marginTop: 6 }}>
              33 METROS • 5 CABINES • MANUTENÇÃO US$ 1M+/ANO
            </div>
          </div>
        </div>
      </AbsoluteFill>
      <YellowArchivalTag label="ENTREGUE EM JAN/2025" pf={pf} delay={5} />
      <VoxPostOverlay dark />
    </AbsoluteFill>
  );
};

/* ============================================================================
   9. NAOMI COOKBOOK /clipsonwhite — 3 EQUAL-GAP SUPERCAR CARDS ON CREAM PAPER
   ============================================================================ */
const Vx09CookbookClipsOnWhiteGarage: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 30, 18);
  const cam = computeVoxCamera(pf, 120, { zStart: 1.02, zMid: 1.0, zEnd: 1.03, panX: [-8, 8], wiggleAmp: 2.0, seed: 9.1 });

  const cars = [
    { src: 'ep03_verstappen/15_aston_martin_valkyrie.jpg', name: 'ASTON MARTIN VALKYRIE', price: 'US$ 3,0M', note: 'Design: Adrian Newey', at: 4 },
    { src: 'ep03_verstappen/16_ferrari_monza_sp2.jpg', name: 'FERRARI MONZA SP2', price: 'US$ 1,8M', note: 'Edição ultrarrara', at: 18 },
    { src: 'ep03_verstappen/17_porsche_911_gt3_rs.jpg', name: 'PORSCHE 911 GT3 RS', price: 'US$ 300K', note: 'Engenharia pura', at: 32 },
  ];

  return (
    <AbsoluteFill style={{ background: C.cream, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: cam.transformCss }}>
        <Img src={staticFile('vox_assets/vox_kraft_paper_wall.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />

        <div style={{ position: 'absolute', left: 96, right: 96, top: 76, display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', zIndex: 30 }}>
          <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 72, color: C.ink }}>
            A GARAGEM DE MÔNACO
          </div>
          <div style={{ fontFamily: "'Special Elite', monospace", fontSize: 28, color: C.crimson }}>
            <HighlighterSweep pf={pf} start={36} end={58} color={C.yellow}>
              ATIVOS DE COLECIONADOR
            </HighlighterSweep>
          </div>
        </div>

        <div style={{ position: 'absolute', left: 96, right: 96, top: 200, bottom: 90, display: 'flex', gap: 40, zIndex: 25 }}>
          {cars.map((car) => {
            const vis = pf >= car.at;
            const p = easeOutCubic(interpolate(pf, [car.at, car.at + 10], [0, 1], clamp));
            return (
              <div
                key={car.name}
                style={{
                  flex: 1,
                  background: '#FFFFFF',
                  borderRadius: 28,
                  overflow: 'hidden',
                  boxShadow: '0 24px 50px rgba(20,16,10,0.18)',
                  opacity: vis ? p : 0,
                  transform: `translateY(${((1 - p) * 40).toFixed(1)}px)`,
                  display: 'flex',
                  flexDirection: 'column',
                }}
              >
                <div style={{ flex: 1, overflow: 'hidden' }}>
                  <Img src={staticFile(car.src)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                </div>
                <div style={{ padding: '24px 28px', background: '#FFFFFF' }}>
                  <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 30, color: C.ink }}>{car.name}</div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 10 }}>
                    <span style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 21, color: '#4B5563' }}>{car.note}</span>
                    <span style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 34, color: C.crimson }}>{car.price}</span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
      <VoxPostOverlay dark={false} />
    </AbsoluteFill>
  );
};

/* ============================================================================
   10. NAOMI COOKBOOK /slideup — 12fps FILMIC PUSH-UP ARCHIVE CARD (GT3 & SIM)
   ============================================================================ */
const Vx10CookbookSlideupGt3: React.FC = () => {
  const frame = useCurrentFrame();
  // Authentic /slideup stepped 12fps filmic motion!
  const pf = posterizeFrame(frame, 30, 12);
  const bgPush = easeOutCubic(interpolate(pf, [0, 20], [0, 1], clamp));
  const cardSettle = easeOutCubic(interpolate(pf, [4, 48], [0, 1], clamp));

  return (
    <AbsoluteFill style={{ background: C.obsidian, overflow: 'hidden' }}>
      {/* Blurred dimmed full-frame copy rising from bottom */}
      <AbsoluteFill
        style={{
          transform: `translateY(${((1 - bgPush) * 100).toFixed(1)}%) scale(1.08)`,
          filter: 'blur(26px) brightness(0.45)',
        }}
      >
        <Img src={staticFile('ep03_verstappen/20_gt3_race_car.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      </AbsoluteFill>

      {/* Sharp archive card settling slowly in center (ZERO bounce, authentic /slideup!) */}
      <div
        style={{
          position: 'absolute',
          left: '50%',
          top: '50%',
          width: 1360,
          background: C.paper,
          padding: 20,
          borderRadius: 18,
          boxShadow: '0 40px 90px rgba(0,0,0,0.85)',
          transform: `translate(-50%, -50%) translateY(${((1 - cardSettle) * 520).toFixed(1)}px)`,
          zIndex: 30,
        }}
      >
        <div style={{ height: 610, overflow: 'hidden', borderRadius: 10 }}>
          <Img src={staticFile('ep03_verstappen/20_gt3_race_car.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
        </div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '20px 14px 6px 14px' }}>
          <div>
            <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 44, color: C.ink }}>
              VERSTAPPEN.COM RACING
            </div>
            <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 23, color: '#374151', marginTop: 4 }}>
              EQUIPE REAL DE GT3 NA EUROPA • PONTE DIRETA COM A TEAM REDLINE (iRACING)
            </div>
          </div>
          <div style={{ background: C.crimson, color: C.paper, padding: '12px 24px', fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 28 }}>
            OBSESSÃO REAL
          </div>
        </div>
      </div>

      <YellowArchivalTag label="FIG. 04 • CORRIDA 24H" pf={pf} delay={6} />
      <VoxPostOverlay dark />
    </AbsoluteFill>
  );
};

/* ============================================================================
   11. NAOMI COOKBOOK /printcutaway — 12fps HALFTONE DOT-PRINT + LIVE PEN RING
   ============================================================================ */
const Vx11CookbookPrintCutawaySarno: React.FC = () => {
  const frame = useCurrentFrame();
  // Exact Naomi /printcutaway: 12 poses per second!
  const pf = posterizeFrame(frame, 30, 12);
  const cam = computeVoxCamera(pf, 120, { zStart: 1.0, zMid: 1.04, zEnd: 1.07, panX: [0, -10], wiggleAmp: 3.0, seed: 11.1 });

  const ringProg = easeOutCubic(interpolate(pf, [10, 32], [0, 1], clamp));
  const l1 = pf >= 8;
  const l2 = pf >= 20;
  const l3 = pf >= 32;

  return (
    <AbsoluteFill style={{ background: C.paper, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: cam.transformCss }}>
        {/* Pale graph/grid paper background (signature /printcutaway) */}
        <AbsoluteFill
          style={{
            backgroundColor: '#F3EFE6',
            backgroundImage:
              'linear-gradient(rgba(59,91,152,0.14) 1.5px, transparent 1.5px), linear-gradient(90deg, rgba(59,91,152,0.14) 1.5px, transparent 1.5px)',
            backgroundSize: '42px 42px',
          }}
        />

        {/* Left: High-contrast B&W Halftone Dot-Print Archival Photo + Live Hand-Drawn Pen Ring */}
        <div
          style={{
            position: 'absolute',
            left: 95,
            top: 155,
            width: 860,
            height: 760,
            background: '#FFFFFF',
            padding: 18,
            boxShadow: '0 28px 58px rgba(20,16,10,0.28)',
            transform: 'rotate(-1.8deg)',
            zIndex: 20,
          }}
        >
          <div style={{ position: 'relative', width: '100%', height: '88%', overflow: 'hidden' }}>
            <Img
              src={staticFile('ep03_verstappen/22_karting_race_italy.jpg')}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                filter: 'grayscale(100%) contrast(1.65) brightness(1.04)',
              }}
            />
            {/* Halftone dot screen overlay */}
            <AbsoluteFill
              style={{
                backgroundImage: 'radial-gradient(rgba(15,18,24,0.42) 1.6px, transparent 1.6px)',
                backgroundSize: '6px 6px',
                mixBlendMode: 'multiply',
                pointerEvents: 'none',
              }}
            />
            {/* Hand-drawn pen ring circling the kart */}
            <svg width="824" height="640" style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
              <ellipse
                cx="420"
                cy="345"
                rx="225"
                ry="165"
                fill="none"
                stroke="#1D4ED8"
                strokeWidth="12"
                strokeLinecap="round"
                strokeDasharray="1260"
                strokeDashoffset={(1260 * (1 - ringProg)).toFixed(1)}
                transform="rotate(-8 420 345)"
              />
            </svg>
          </div>
          <div style={{ marginTop: 14, fontFamily: "'Special Elite', monospace", fontSize: 25, color: C.ink, display: 'flex', justifyContent: 'space-between' }}>
            <span>SARNO, ITÁLIA • KART MUNDIAL</span>
            <span style={{ color: C.crimson }}>2012</span>
          </div>
        </div>

        {/* Right: Big bold caps landing line-by-line, key line in crimson */}
        <div style={{ position: 'absolute', right: 85, top: 215, width: 830, zIndex: 30 }}>
          {l1 && (
            <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 122, lineHeight: 0.94, color: C.ink }}>
              SARNO, 2012
            </div>
          )}
          {l2 && (
            <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 102, lineHeight: 0.98, color: C.ink, marginTop: 18 }}>
              DEIXADO NUM
            </div>
          )}
          {l3 && (
            <div style={{ fontFamily: "'Archivo', sans-serif", fontWeight: 900, fontSize: 112, lineHeight: 0.96, color: C.crimson, marginTop: 10 }}>
              POSTO DE
              <br />
              GASOLINA.
            </div>
          )}
          <div style={{ marginTop: 32, fontFamily: "'Special Elite', monospace", fontSize: 30, color: '#374151', opacity: interpolate(pf, [36, 48], [0, 1], clamp) }}>
            1 semana inteira sem o pai falar com ele.
          </div>
        </div>
      </AbsoluteFill>
      <YellowArchivalTag label="ARQUIVO • A ORIGEM DA FRIEZA" pf={pf} delay={3} />
      <VoxPostOverlay dark={false} />
    </AbsoluteFill>
  );
};

/* ============================================================================
   12. VOX EDITORIAL CLIMAX + CLEAN OUTRO (ZERO LOWER CAPTION BAR)
   ============================================================================ */
const Vx12VoxClimaxCta: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 30, 18);
  const cam = computeVoxCamera(pf, 120, { zStart: 1.05, zMid: 1.01, zEnd: 1.04, panX: [8, -10], seed: 12.4 });
  const pop = easeOutCubic(interpolate(pf, [8, 24], [0, 1], clamp));

  return (
    <AbsoluteFill style={{ background: C.obsidian, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: cam.transformCss }}>
        <Img
          src={staticFile('ep03_verstappen/verstappen_editorial_bg.jpg')}
          style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'contrast(1.08) brightness(0.84)' }}
        />
        <AbsoluteFill
          style={{
            background: 'linear-gradient(90deg, rgba(11,12,14,0.08) 0%, rgba(11,12,14,0.44) 44%, rgba(11,12,14,0.92) 100%)',
          }}
        />

        <div style={{ position: 'absolute', right: 105, top: 185, width: 1020, textAlign: 'right', zIndex: 30 }}>
          <div style={{ fontFamily: "'Special Elite', monospace", fontSize: 32, color: C.ink, marginBottom: 22 }}>
            <HighlighterSweep pf={pf} start={6} end={28} color={C.yellow} darkBg>
              SOB A VISEIRA • BASTIDORES REAIS DA F1
            </HighlighterSweep>
          </div>
          <div
            style={{
              fontFamily: "'Archivo', sans-serif",
              fontWeight: 900,
              fontSize: 126,
              lineHeight: 0.94,
              color: C.paper,
              opacity: pop,
              transform: `translateY(${((1 - pop) * 30).toFixed(1)}px)`,
              textShadow: '0 14px 36px rgba(0,0,0,0.9)',
            }}
          >
            SIMULADOR
            <br />
            <span style={{ color: C.yellow }}>OU LUXO?</span>
          </div>
          <div style={{ fontFamily: "'Playfair Display', serif", fontWeight: 700, fontStyle: 'italic', fontSize: 42, color: C.paper, marginTop: 28, opacity: interpolate(pf, [24, 40], [0, 1], clamp) }}>
            Comente abaixo e inscreva-se no @SobAViseira.
          </div>
        </div>
      </AbsoluteFill>
      <VoxPostOverlay dark />
    </AbsoluteFill>
  );
};

export const EP03VerstappenVoxV2: React.FC<EP03VoxProps> = ({ sceneId }) => {
  const renderScene = () => {
    switch (sceneId) {
      case 'vx01_vox_paper_hook':
        return <Vx01PaperHook />;
      case 'vx02_cookbook_titlestack':
        return <Vx02CookbookTitlestack />;
      case 'vx03_vox_forbes_dossier':
        return <Vx03VoxForbesDossier />;
      case 'vx04_vox_monaco_map':
        return <Vx04VoxMonacoMap />;
      case 'vx05_cookbook_imagepop_brands':
        return <Vx05CookbookImagepopBrands />;
      case 'vx06_cookbook_gridmat_falcon':
        return <Vx06GridmatFalcon />;
      case 'vx07_cookbook_bigwords_flight':
        return <Vx07CookbookBigwords />;
      case 'vx08_vox_mangusta_unfold':
        return <Vx08VoxMangustaUnfold />;
      case 'vx09_cookbook_clipsonwhite_garage':
        return <Vx09CookbookClipsOnWhiteGarage />;
      case 'vx10_cookbook_slideup_gt3':
        return <Vx10CookbookSlideupGt3 />;
      case 'vx11_cookbook_printcutaway_sarno':
        return <Vx11CookbookPrintCutawaySarno />;
      case 'vx12_vox_climax_cta':
        return <Vx12VoxClimaxCta />;
      default:
        return <Vx01PaperHook />;
    }
  };

  return (
    <AbsoluteFill style={{ background: C.obsidian }}>
      <style>{FONT_CSS}</style>
      {renderScene()}
    </AbsoluteFill>
  );
};
