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
import { clamp, posterizeFrame, wiggle1D } from '../vox/voxUtils';

export type EP06SceneId =
  | 'ep06_s01_hook_titlestack'
  | 'ep06_s03_bigwords_450m'
  | 'ep06_s02_andretti_rejection'
  | 'ep06_s04_concorde_split'
  | 'ep06_s05_companies_house'
  | 'ep06_s06_map_bases'
  | 'ep06_s07_drivers_topimages'
  | 'ep06_s08_seq1_grid_zero'
  | 'ep06_s09_seq2_mexico_dnf'
  | 'ep06_s10_purge_topimages'
  | 'ep06_s11_walter_flips'
  | 'ep06_s12b_seq3_paddock_clash'
  | 'ep06_s12_paddock_quotes'
  | 'ep06_s13_doj_letter'
  | 'ep06_s14_climax_cta';

export interface EP06CadillacVoxProps {
  sceneId: EP06SceneId;
}

export const EP06_SCENE_FRAMES: Record<EP06SceneId, number> = {
  ep06_s01_hook_titlestack: Math.round(11.5 * 30),
  ep06_s03_bigwords_450m: Math.round(7.5 * 30),
  ep06_s02_andretti_rejection: Math.round(14.38 * 30),
  ep06_s04_concorde_split: Math.round(21.22 * 30),
  ep06_s05_companies_house: Math.round(36.58 * 30),
  ep06_s06_map_bases: Math.round(21.2 * 30),
  ep06_s07_drivers_topimages: Math.round(25.36 * 30),
  ep06_s08_seq1_grid_zero: Math.round(15.94 * 30),
  ep06_s09_seq2_mexico_dnf: Math.round(11.38 * 30),
  ep06_s10_purge_topimages: Math.round(43.3 * 30),
  ep06_s11_walter_flips: Math.round(24.66 * 30),
  ep06_s12b_seq3_paddock_clash: Math.round(8.52 * 30),
  ep06_s12_paddock_quotes: Math.round(17.34 * 30),
  ep06_s13_doj_letter: Math.round(31.82 * 30),
  ep06_s14_climax_cta: Math.round(19.58 * 30),
};

const FONT_HEAD = "'Impact', 'Arial Black', 'Liberation Sans', sans-serif";
const FONT_BODY = "'Liberation Sans', 'DejaVu Sans', Arial, sans-serif";
const FONT_MONO = "'Liberation Mono', 'DejaVu Sans Mono', monospace";

const CARBON = '#0B0D10';
const RED = '#E10600';
const GOLD = '#D4AF37';
const VOX_YELLOW = '#F7DF1E';
const CREAM = '#F3EDE0';
const INK = '#111318';
const EMERALD = '#10B981';
const BLUE_PEN = '#1D4ED8';

const DarkVoxBg: React.FC<{ accent?: string }> = ({ accent = 'rgba(225,6,0,0.18)' }) => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(circle at 25% 30%, ${accent} 0%, ${CARBON} 62%, #050608 100%)`,
      overflow: 'hidden',
    }}
  >
    <div
      style={{
        position: 'absolute',
        inset: 0,
        opacity: 0.08,
        backgroundImage:
          'linear-gradient(to right, rgba(255,255,255,0.22) 1px, transparent 1px), linear-gradient(to bottom, rgba(255,255,255,0.22) 1px, transparent 1px)',
        backgroundSize: '64px 64px',
      }}
    />
  </AbsoluteFill>
);

const GridPaperBg: React.FC = () => (
  <AbsoluteFill
    style={{
      backgroundColor: CREAM,
      backgroundImage:
        'linear-gradient(to right, rgba(29,78,216,0.12) 1px, transparent 1px), linear-gradient(to bottom, rgba(29,78,216,0.12) 1px, transparent 1px)',
      backgroundSize: '42px 42px',
      overflow: 'hidden',
    }}
  >
    <AbsoluteFill
      style={{
        background: 'radial-gradient(circle at 50% 50%, transparent 55%, rgba(17,19,24,0.22) 100%)',
      }}
    />
  </AbsoluteFill>
);

const TagPill: React.FC<{ text: string; bg?: string; color?: string }> = ({
  text,
  bg = RED,
  color = '#FFFFFF',
}) => (
  <div
    style={{
      display: 'inline-block',
      backgroundColor: bg,
      color,
      fontFamily: FONT_MONO,
      fontSize: 21,
      fontWeight: 800,
      padding: '7px 18px',
      letterSpacing: 3,
      textTransform: 'uppercase',
      whiteSpace: 'nowrap',
    }}
  >
    {text}
  </div>
);

// ============================================================================
// COOKBOOK EFFECT: titlestack (Scene 01)
// Small plain word (left) -> Huge colored word -> Small plain word (right)
// Fixed proportions & equal gaps, no bounce/shadow/outline
// ============================================================================
const Scene01TitleStack: React.FC = () => {
  const frame = useCurrentFrame();
  const showTop = frame >= 0;
  const showBig = frame >= 18;
  const showBottom = frame >= 36;
  const cardScale = interpolate(frame, [0, 345], [1.0, 1.06], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: CREAM, overflow: 'hidden' }}>
      <GridPaperBg />
      <div
        style={{
          position: 'absolute',
          top: 58,
          left: 0,
          right: 0,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
        }}
      >
        <div style={{ width: 1080, display: 'flex', flexDirection: 'column', gap: 10 }}>
          <div
            style={{
              opacity: showTop ? 1 : 0,
              fontFamily: FONT_BODY,
              fontSize: 66,
              fontWeight: 700,
              color: INK,
              textAlign: 'left',
              lineHeight: 1.0,
              letterSpacing: -1,
              whiteSpace: 'nowrap',
            }}
          >
            a conta de
          </div>
          <div
            style={{
              opacity: showBig ? 1 : 0,
              fontFamily: FONT_HEAD,
              fontSize: 184,
              fontWeight: 900,
              color: '#9B111E',
              textAlign: 'center',
              lineHeight: 0.92,
              letterSpacing: 4,
              transform: 'skewX(-6deg)',
              whiteSpace: 'nowrap',
            }}
          >
            US$ 450M
          </div>
          <div
            style={{
              opacity: showBottom ? 1 : 0,
              fontFamily: FONT_BODY,
              fontSize: 66,
              fontWeight: 700,
              color: INK,
              textAlign: 'right',
              lineHeight: 1.0,
              letterSpacing: -1,
              whiteSpace: 'nowrap',
            }}
          >
            na cadillac
          </div>
        </div>

        {/* Rounded card underneath, exact same width as titlestack block */}
        <div
          style={{
            marginTop: 42,
            width: 1080,
            height: 500,
            borderRadius: 28,
            overflow: 'hidden',
            boxShadow: '0 26px 60px rgba(0,0,0,0.28)',
            border: '6px solid #111318',
            backgroundColor: CARBON,
            position: 'relative',
          }}
        >
          <Img
            src={staticFile('ep06_assets/photos/cadillac_2026_track.jpg')}
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              transform: `scale(${cardScale})`,
            }}
          />
          {frame >= 200 && (
            <div
              style={{
                position: 'absolute',
                top: 26,
                right: 26,
                backgroundColor: RED,
                color: '#FFF',
                fontFamily: FONT_HEAD,
                fontSize: 44,
                padding: '10px 26px',
                border: '4px solid #FFF',
                transform: 'rotate(-4deg)',
                letterSpacing: 2,
                whiteSpace: 'nowrap',
              }}
            >
              0 PONTOS
            </div>
          )}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// COOKBOOK EFFECT: bigwords (Scenes 03, 04, 14)
// Huge words timed to speech beats, up to 3 words filling the frame
// ============================================================================
const BigWordsScene: React.FC<{
  screens: { startF: number; topLeft: string; topRight: string; bottom: string; accentBottom?: string }[];
  bgAccent?: string;
}> = ({ screens, bgAccent }) => {
  const frame = useCurrentFrame();
  let active = screens[0];
  for (const s of screens) {
    if (frame >= s.startF) active = s;
  }
  const lf = Math.max(0, frame - active.startF);
  const w1 = lf >= 0;
  const w2 = lf >= 10;
  const w3 = lf >= 22;
  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <DarkVoxBg accent={bgAccent} />
      <div
        style={{
          position: 'absolute',
          inset: 76,
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
        }}
      >
        <div
          style={{
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            gap: 72,
            height: '45%',
          }}
        >
          <div
            style={{
              opacity: w1 ? 1 : 0,
              fontFamily: FONT_HEAD,
              fontSize: 210,
              color: '#F4F5F7',
              lineHeight: 0.9,
              letterSpacing: 2,
              whiteSpace: 'nowrap',
            }}
          >
            {active.topLeft}
          </div>
          <div
            style={{
              opacity: w2 ? 1 : 0,
              fontFamily: FONT_HEAD,
              fontSize: 210,
              color: '#F4F5F7',
              lineHeight: 0.9,
              letterSpacing: 2,
              whiteSpace: 'nowrap',
            }}
          >
            {active.topRight}
          </div>
        </div>
        <div
          style={{
            height: '48%',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            opacity: w3 ? 1 : 0,
          }}
        >
          <div
            style={{
              fontFamily: FONT_HEAD,
              fontSize: active.bottom.length > 12 ? 168 : 240,
              color: active.accentBottom || GOLD,
              lineHeight: 0.9,
              letterSpacing: 4,
              whiteSpace: 'nowrap',
            }}
          >
            {active.bottom}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// Scene 02: Andretti Rejection (titlestack + real portrait + stamp)
// ============================================================================
const Scene02Andretti: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const stampIn = frame >= 60 ? spring({ frame: posterizeFrame(frame - 60, 30, 18), fps, config: { damping: 12, stiffness: 200 } }) : 0;
  const imgScale = interpolate(frame, [0, 430], [1.0, 1.07], clamp);
  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <DarkVoxBg accent="rgba(225,6,0,0.22)" />
      <div style={{ position: 'absolute', top: 56, left: 86, right: 86 }}>
        <TagPill text="JAN 2024 → MAR 2025" bg={RED} />
        <div style={{ fontFamily: FONT_HEAD, fontSize: 78, color: '#F4F5F7', marginTop: 14, whiteSpace: 'nowrap' }}>
          A PORTA FECHADA PARA ANDRETTI
        </div>
      </div>

      <div style={{ position: 'absolute', top: 240, left: 86, width: 520, height: 690, borderRadius: 20, overflow: 'hidden', border: '5px solid #F4F5F7', backgroundColor: '#1A1D24' }}>
        <Img
          src={staticFile('ep06_assets/people/michael_andretti.jpg')}
          style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 10%', transform: `scale(${imgScale})`, filter: 'contrast(1.08)' }}
        />
        {frame >= 60 && (
          <div
            style={{
              position: 'absolute',
              bottom: 64,
              left: 44,
              right: 44,
              textAlign: 'center',
              backgroundColor: 'rgba(225,6,0,0.92)',
              color: '#FFF',
              fontFamily: FONT_HEAD,
              fontSize: 64,
              padding: '10px 0',
              border: '5px solid #FFF',
              transform: `rotate(-7deg) scale(${stampIn})`,
              letterSpacing: 4,
              whiteSpace: 'nowrap',
            }}
          >
            REJEITADO
          </div>
        )}
      </div>

      <div style={{ position: 'absolute', top: 250, left: 680, right: 86, display: 'flex', flexDirection: 'column', gap: 36 }}>
        {[
          { f: 0, date: 'JAN 2024', desc: 'F1 barra a 11ª vaga da equipe Andretti', col: RED },
          { f: 165, date: 'NOV 2024', desc: 'Andretti recua; TWG Global + GM assumem Cadillac', col: GOLD },
          { f: 280, date: '07 MAR 2025', desc: 'Aprovação formal da FIA e da Fórmula 1', col: EMERALD },
        ].map((item, i) => {
          const op = interpolate(frame, [item.f, item.f + 16], [0.45, 1], clamp);
          return (
            <div
              key={i}
              style={{
                opacity: op,
                borderLeft: `8px solid ${item.col}`,
                backgroundColor: 'rgba(255,255,255,0.06)',
                padding: '26px 34px',
                borderRadius: '0 16px 16px 0',
              }}
            >
              <div style={{ fontFamily: FONT_MONO, fontSize: 32, fontWeight: 900, color: item.col, letterSpacing: 2 }}>
                {item.date}
              </div>
              <div style={{ fontFamily: FONT_BODY, fontSize: 38, color: '#F4F5F7', marginTop: 10, fontWeight: 700, lineHeight: 1.25 }}>
                {item.desc}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// COOKBOOK EFFECT: printcutaway (Scenes 05 & 13)
// 12fps halftone/paper collage on pale grid paper + blue pen ring + red key word
// ============================================================================
const Scene05CompaniesHouse: React.FC = () => {
  const frame = useCurrentFrame();
  const pf12 = posterizeFrame(frame, 30, 12);
  const wx = wiggle1D(pf12 / 30, 0.8, 3.0, 7);
  const push = interpolate(frame, [0, 1097], [1.0, 1.035], clamp);

  // Exact Whisper cues: s05 starts at 82.54s
  // 86.88s (f=130): 67% TWG / 30% GM / 3% Towriss
  // 94.18s (f=349): Dan Towriss photo spotlight
  // 101.90s (f=581): UK Companies House -> Mark Walter
  const showTowriss = frame >= 280;
  const showWalter = frame >= 560;
  const ringProg = interpolate(frame, [575, 620], [0, 1], clamp);
  const circ = 2 * Math.PI * 195;

  return (
    <AbsoluteFill style={{ overflow: 'hidden', transform: `scale(${push})` }}>
      <GridPaperBg />
      <div style={{ position: 'absolute', top: 46, left: 82, right: 82, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <TagPill text="ESTIMATIVA IMPRENSA + REGISTRO OFICIAL UK" bg={INK} color={VOX_YELLOW} />
        <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 800, color: BLUE_PEN }}>
          COMPANIES HOUSE · PSC
        </div>
      </div>

      {/* Ownership bar chart */}
      <div style={{ position: 'absolute', top: 132, left: 82, right: 82 }}>
        <div style={{ fontFamily: FONT_HEAD, fontSize: 66, color: INK, letterSpacing: 1, whiteSpace: 'nowrap' }}>
          QUEM MANDA DE VERDADE NA <span style={{ color: RED }}>CADILLAC?</span>
        </div>
        <div style={{ display: 'flex', height: 84, marginTop: 22, borderRadius: 12, overflow: 'hidden', border: `4px solid ${INK}` }}>
          <div style={{ width: `${interpolate(frame, [120, 165], [0, 67], clamp)}%`, backgroundColor: RED, color: '#FFF', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT_HEAD, fontSize: 38, whiteSpace: 'nowrap' }}>
            TWG ~67%
          </div>
          <div style={{ width: `${interpolate(frame, [145, 190], [0, 30], clamp)}%`, backgroundColor: INK, color: GOLD, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT_HEAD, fontSize: 34, whiteSpace: 'nowrap' }}>
            GM ~30%
          </div>
          <div style={{ width: `${interpolate(frame, [170, 205], [0, 3], clamp)}%`, backgroundColor: BLUE_PEN }} />
        </div>
        <div style={{ fontFamily: FONT_MONO, fontSize: 22, color: INK, marginTop: 10, fontWeight: 700 }}>
          Fonte estimada: The Race / Sportico · Dan Towriss ≈ 3% · Direitos de veto da GM não são públicos
        </div>
      </div>

      {/* Halftone B&W portraits with blue pen ring on Mark Walter */}
      <div style={{ position: 'absolute', top: 385, left: 82, right: 82, bottom: 70, display: 'flex', gap: 70, alignItems: 'center', justifyContent: 'center' }}>
        {/* Mark Walter */}
        <div style={{ position: 'relative', width: 420, height: 500, transform: `translateX(${wx}px)` }}>
          <div style={{ width: '100%', height: '100%', borderRadius: 18, overflow: 'hidden', border: `5px solid ${INK}`, backgroundColor: '#222', boxShadow: '12px 14px 0 rgba(17,19,24,0.85)' }}>
            <Img
              src={staticFile('ep06_assets/people/mark_walter.jpg')}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                objectPosition: '50% 0%',
                filter: showWalter ? 'grayscale(100%) contrast(1.35)' : 'grayscale(100%) contrast(1.1) opacity(0.55)',
              }}
            />
          </div>
          {showWalter && (
            <svg width="480" height="540" style={{ position: 'absolute', top: -20, left: -30, pointerEvents: 'none' }}>
              <circle
                cx="240"
                cy="240"
                r="195"
                fill="none"
                stroke={BLUE_PEN}
                strokeWidth="10"
                strokeLinecap="round"
                strokeDasharray={circ}
                strokeDashoffset={circ * (1 - ringProg)}
              />
            </svg>
          )}
          <div style={{ position: 'absolute', bottom: 10, left: 18, right: 18, backgroundColor: showWalter ? RED : INK, color: '#FFF', padding: '10px 18px', fontFamily: FONT_HEAD, fontSize: 32, textAlign: 'center', whiteSpace: 'nowrap', borderRadius: 8 }}>
            MARK WALTER · PSC
          </div>
        </div>

        {/* Dan Towriss */}
        <div style={{ position: 'relative', width: 520, height: 420, transform: `translateX(${-wx}px)` }}>
          <div style={{ width: '100%', height: '100%', borderRadius: 18, overflow: 'hidden', border: `5px solid ${INK}`, backgroundColor: '#222', boxShadow: '12px 14px 0 rgba(17,19,24,0.85)' }}>
            <Img
              src={staticFile('ep06_assets/people/dan_towriss.jpg')}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                objectPosition: '50% 0%',
                filter: showTowriss ? 'grayscale(100%) contrast(1.3)' : 'grayscale(100%) contrast(1.05) opacity(0.45)',
              }}
            />
          </div>
          <div style={{ position: 'absolute', bottom: 10, left: 26, right: 26, backgroundColor: INK, color: VOX_YELLOW, padding: '10px 18px', fontFamily: FONT_HEAD, fontSize: 32, textAlign: 'center', whiteSpace: 'nowrap', borderRadius: 8 }}>
            DAN TOWRISS · CEO TWG
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// Scene 06: VOX Map Bases (Silverstone ↔ Fishers IN ↔ Concord NC $150M)
// ============================================================================
const Scene06MapBases: React.FC = () => {
  const frame = useCurrentFrame();
  const line1 = interpolate(frame, [20, 80], [0, 1], clamp);
  const line2 = interpolate(frame, [160, 220], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <DarkVoxBg accent="rgba(212,175,55,0.16)" />
      <div style={{ position: 'absolute', top: 52, left: 86, right: 86 }}>
        <TagPill text="OPERAÇÃO EM 2 CONTINENTES" bg={GOLD} color={INK} />
        <div style={{ fontFamily: FONT_HEAD, fontSize: 72, color: '#F4F5F7', marginTop: 12, whiteSpace: 'nowrap' }}>
          MAIS DE <span style={{ color: GOLD }}>US$ 600 MILHÕES</span> ANTES DA LARGADA
        </div>
      </div>

      {/* Connecting SVG arcs */}
      <svg width="1920" height="1080" style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
        <path
          d="M 410 470 Q 960 270 1510 470"
          fill="none"
          stroke={GOLD}
          strokeWidth="6"
          strokeDasharray="1200"
          strokeDashoffset={1200 * (1 - line1)}
        />
        <path
          d="M 410 530 Q 960 720 1510 530"
          fill="none"
          stroke={RED}
          strokeWidth="6"
          strokeDasharray="1200"
          strokeDashoffset={1200 * (1 - line2)}
        />
      </svg>

      {/* 3 Base Cards */}
      <div style={{ position: 'absolute', top: 380, left: 86, right: 86, display: 'flex', justifyContent: 'space-between', gap: 36 }}>
        {[
          { tag: 'REINO UNIDO', title: 'SILVERSTONE', sub: 'Base europeia de chassi e operações F1', col: '#F4F5F7', delay: 0 },
          { tag: 'INDIANA, EUA', title: 'FISHERS HQ', sub: 'Sede americana TWG / Cadillac F1', col: GOLD, delay: 90 },
          { tag: 'CAROLINA DO NORTE', title: 'CONCORD', sub: 'Fábrica de motor GM (~US$ 150M est.)', col: RED, delay: 200 },
        ].map((b, i) => (
          <div
            key={i}
            style={{
              flex: 1,
              backgroundColor: 'rgba(20,24,31,0.92)',
              border: `4px solid ${b.col}`,
              borderRadius: 18,
              padding: '34px 32px',
              opacity: interpolate(frame, [b.delay, b.delay + 18], [0.2, 1], clamp),
            }}
          >
            <div style={{ fontFamily: FONT_MONO, fontSize: 22, color: b.col, letterSpacing: 2, fontWeight: 800 }}>
              {b.tag}
            </div>
            <div style={{ fontFamily: FONT_HEAD, fontSize: 54, color: '#FFF', marginTop: 12, whiteSpace: 'nowrap' }}>
              {b.title}
            </div>
            <div style={{ fontFamily: FONT_BODY, fontSize: 32, color: '#CBD5E1', marginTop: 14, lineHeight: 1.3 }}>
              {b.sub}
            </div>
          </div>
        ))}
      </div>

      {/* Bottom Engine Timeline Bar */}
      <div style={{ position: 'absolute', bottom: 84, left: 86, right: 86, display: 'flex', gap: 20, alignItems: 'center' }}>
        <div style={{ flex: 1, backgroundColor: RED, color: '#FFF', padding: '20px 24px', borderRadius: 14, fontFamily: FONT_HEAD, fontSize: 34, textAlign: 'center', whiteSpace: 'nowrap' }}>
          2026–2028 · MOTOR FERRARI (CLIENTE)
        </div>
        <div style={{ fontFamily: FONT_HEAD, fontSize: 48, color: GOLD }}>→</div>
        <div style={{ flex: 1, backgroundColor: EMERALD, color: INK, padding: '20px 24px', borderRadius: 14, fontFamily: FONT_HEAD, fontSize: 34, textAlign: 'center', whiteSpace: 'nowrap' }}>
          2029 · MOTOR GM (EX-2028)
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// COOKBOOK EFFECT: topimages (Scenes 07, 10, 12)
// 2–4 real portraits across the top band + clean 2-line mono/editorial title
// ============================================================================
const TopImagesStrip: React.FC<{
  images: { src: string; label: string; badge?: string; badgeColor?: string; revealF?: number }[];
  smallLine: string;
  bigLine: string;
  subLine?: string;
  accent?: string;
}> = ({ images, smallLine, bigLine, subLine, accent = GOLD }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ backgroundColor: CARBON, overflow: 'hidden' }}>
      <div style={{ position: 'absolute', top: 0, left: 0, right: 0, height: 520, display: 'flex', gap: 8, backgroundColor: '#050608', padding: 8 }}>
        {images.map((im, i) => {
          const active = frame >= (im.revealF ?? 0);
          return (
            <div key={i} style={{ flex: 1, position: 'relative', overflow: 'hidden', borderRadius: 12, backgroundColor: '#101218' }}>
              {/* Blurred zoomed ambient backdrop */}
              <Img
                src={staticFile(im.src)}
                style={{
                  position: 'absolute',
                  inset: 0,
                  width: '100%',
                  height: '100%',
                  objectFit: 'cover',
                  objectPosition: 'center center',
                  filter: active ? 'blur(26px) brightness(0.32) saturate(0.8)' : 'grayscale(100%) blur(26px) brightness(0.22)',
                  transform: 'scale(1.18)',
                }}
              />
              {/* Full uncropped foreground portrait — ZERO face/cap/chin crop */}
              <Img
                src={staticFile(im.src)}
                style={{
                  position: 'relative',
                  width: '100%',
                  height: 'calc(100% - 62px)',
                  objectFit: 'contain',
                  objectPosition: 'center bottom',
                  paddingTop: 14,
                  boxSizing: 'border-box',
                  filter: active ? 'contrast(1.06)' : 'grayscale(100%) brightness(0.55)',
                  zIndex: 2,
                }}
              />
              <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: 78, background: 'linear-gradient(to top, rgba(11,13,16,0.96) 0%, rgba(11,13,16,0.65) 70%, transparent 100%)', zIndex: 3 }} />
              {im.badge && active && (
                <div style={{ position: 'absolute', top: 18, right: 18, backgroundColor: im.badgeColor || RED, color: '#FFF', fontFamily: FONT_MONO, fontSize: 22, fontWeight: 900, padding: '6px 14px', letterSpacing: 1, zIndex: 4, borderRadius: 6 }}>
                  {im.badge}
                </div>
              )}
              <div style={{ position: 'absolute', bottom: 12, left: 16, right: 16, backgroundColor: 'rgba(11,13,16,0.92)', border: '1px solid rgba(255,255,255,0.16)', padding: '6px 14px', borderRadius: 6, fontFamily: FONT_MONO, fontSize: 23, fontWeight: 900, color: active ? VOX_YELLOW : '#CBD5E1', letterSpacing: 1, whiteSpace: 'nowrap', textAlign: 'center', zIndex: 4 }}>
                {im.label}
              </div>
            </div>
          );
        })}
      </div>

      {/* Crisp 2-line mono title in bottom half */}
      <div style={{ position: 'absolute', top: 585, left: 90, right: 90, bottom: 70, display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', textAlign: 'center' }}>
        <div style={{ fontFamily: FONT_MONO, fontSize: 36, fontWeight: 700, color: accent, letterSpacing: 6, textTransform: 'uppercase', whiteSpace: 'nowrap' }}>
          {smallLine}
        </div>
        <div style={{ fontFamily: FONT_HEAD, fontSize: bigLine.length > 26 ? 78 : 96, color: '#F4F5F7', marginTop: 18, letterSpacing: 2, lineHeight: 1.0, whiteSpace: 'nowrap' }}>
          {bigLine}
        </div>
        {subLine && (
          <div style={{ fontFamily: FONT_BODY, fontSize: 34, color: '#CBD5E1', marginTop: 28, fontWeight: 600, maxWidth: 1640 }}>
            {subLine}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// V5.3 PhotoSequenceScene (3 Blocks — 3 real press photos + flash + TOP-RIGHT credit)
// ============================================================================
interface PhotoBeat {
  src: string;
  caption: string;
  credit: string;
  angle: number;
  startFrame: number;
}

const PhotoSequenceScene: React.FC<{
  badge: string;
  headline: string;
  beats: PhotoBeat[];
}> = ({ badge, headline, beats }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  let activeIdx = 0;
  for (let i = 0; i < beats.length; i++) {
    if (frame >= beats[i].startFrame) activeIdx = i;
  }
  const active = beats[activeIdx];
  const localF = Math.max(0, frame - active.startFrame);
  const flashOp = interpolate(localF, [0, 3, 9], [0.7, 0.28, 0], clamp);
  const zoom = interpolate(localF, [0, 180], [1.0, 1.06], clamp);
  const enter = spring({ frame: Math.max(0, posterizeFrame(localF, 30, 18)), fps, config: { damping: 14, stiffness: 170 } });

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <DarkVoxBg accent="rgba(225,6,0,0.20)" />

      {/* Top header: Badge + Headline on LEFT, Press Credit on TOP-RIGHT (zero overlap!) */}
      <div style={{ position: 'absolute', top: 40, left: 82, right: 82, display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 32, zIndex: 10 }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 18 }}>
            <TagPill text={badge} bg={RED} />
            <div style={{ display: 'flex', gap: 8 }}>
              {beats.map((_, i) => (
                <div key={i} style={{ width: i === activeIdx ? 46 : 16, height: 10, borderRadius: 5, backgroundColor: i === activeIdx ? VOX_YELLOW : 'rgba(255,255,255,0.28)' }} />
              ))}
            </div>
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 52, color: '#FFF', marginTop: 10, letterSpacing: 1, whiteSpace: 'nowrap' }}>
            {headline}
          </div>
        </div>
        <div
          style={{
            backgroundColor: 'rgba(11,13,16,0.94)',
            border: '2px solid rgba(247,223,30,0.75)',
            padding: '10px 20px',
            borderRadius: 8,
            fontFamily: FONT_MONO,
            fontSize: 24,
            fontWeight: 800,
            color: '#FFFFFF',
            textAlign: 'right',
            whiteSpace: 'nowrap',
            flexShrink: 0,
          }}
        >
          Crédito: {active.credit}
        </div>
      </div>

      {/* Centered real editorial photo card */}
      <div style={{ position: 'absolute', top: 195, left: 160, right: 160, bottom: 130, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div
          style={{
            width: '100%',
            height: '100%',
            borderRadius: 18,
            overflow: 'hidden',
            border: '6px solid #F4F5F7',
            boxShadow: '0 28px 80px rgba(0,0,0,0.65)',
            transform: `scale(${0.96 + 0.04 * enter}) rotate(${active.angle}deg)`,
            backgroundColor: '#111',
            position: 'relative',
          }}
        >
          <Img
            src={staticFile(active.src)}
            style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${zoom})` }}
          />
          <AbsoluteFill style={{ backgroundColor: '#FFF', opacity: flashOp, pointerEvents: 'none' }} />
        </div>
      </div>

      {/* Editorial caption tag below card (NOT a subtitle!) */}
      <div style={{ position: 'absolute', bottom: 44, left: 82, right: 82, textAlign: 'center' }}>
        <span style={{ display: 'inline-block', backgroundColor: VOX_YELLOW, color: INK, fontFamily: FONT_MONO, fontSize: 26, fontWeight: 900, padding: '8px 26px', borderRadius: 6, whiteSpace: 'nowrap' }}>
          {active.caption}
        </span>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// Scene 11: Mark Walter Flips & $3B vs Mercedes $6B Comparison
// ============================================================================
const Scene11WalterFlips: React.FC = () => {
  const frame = useCurrentFrame();
  const bars = [
    { label: 'LA LAKERS (VENDIDO)', val: 'US$ 12,5 BI', pct: 100, col: EMERALD, f: 15 },
    { label: 'MERCEDES F1 (BENCHMARK 5%)', val: 'US$ 6,0 BI', pct: 52, col: '#94A3B8', f: 180 },
    { label: 'CADILLAC F1 (RUMOR VENDA)', val: 'US$ 3,0 BI?', pct: 30, col: GOLD, f: 65 },
    { label: 'LA SPARKS (À VENDA EST.)', val: 'US$ 700M', pct: 14, col: RED, f: 120 },
  ];
  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <DarkVoxBg accent="rgba(16,185,129,0.16)" />
      <div style={{ position: 'absolute', top: 56, left: 86, right: 86 }}>
        <TagPill text="REPORTADO POR SPORTICO E WSJ (NOV 2026)" bg={GOLD} color={INK} />
        <div style={{ fontFamily: FONT_HEAD, fontSize: 72, color: '#FFF', marginTop: 14, whiteSpace: 'nowrap' }}>
          O MOVIMENTO DE CAIXA DE <span style={{ color: GOLD }}>MARK WALTER</span>
        </div>
      </div>

      <div style={{ position: 'absolute', top: 270, left: 86, right: 86, display: 'flex', flexDirection: 'column', gap: 42 }}>
        {bars.map((b, i) => {
          const w = interpolate(frame, [b.f, b.f + 40], [0, b.pct], clamp);
          return (
            <div key={i}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 10 }}>
                <span style={{ fontFamily: FONT_MONO, fontSize: 28, fontWeight: 800, color: '#E2E8F0' }}>{b.label}</span>
                <span style={{ fontFamily: FONT_HEAD, fontSize: 40, color: b.col }}>{b.val}</span>
              </div>
              <div style={{ width: '100%', height: 52, backgroundColor: 'rgba(255,255,255,0.08)', borderRadius: 10, overflow: 'hidden' }}>
                <div style={{ width: `${w}%`, height: '100%', backgroundColor: b.col, borderRadius: 10 }} />
              </div>
            </div>
          );
        })}
      </div>

      <div style={{ position: 'absolute', bottom: 72, left: 86, right: 86, fontFamily: FONT_MONO, fontSize: 24, color: '#CBD5E1', display: 'flex', justifyContent: 'space-between' }}>
        <span>7 possíveis interessados citados (incl. Fenway Sports Group)</span>
        <span style={{ color: GOLD }}>TWG &amp; Towriss negam processo de venda</span>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// COOKBOOK EFFECT: printcutaway — Scene 13: DOJ Letter (12fps halftone doc)
// ============================================================================
const Scene13DojLetter: React.FC = () => {
  const frame = useCurrentFrame();
  const pf12 = posterizeFrame(frame, 30, 12);
  const wx = wiggle1D(pf12 / 30, 0.7, 2.5, 3);
  const hl1 = interpolate(frame, [420, 480], [0, 100], clamp);
  const hl2 = interpolate(frame, [520, 580], [0, 100], clamp);
  const hl3 = interpolate(frame, [660, 720], [0, 100], clamp);
  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <GridPaperBg />
      <div style={{ position: 'absolute', top: 46, left: 82, right: 82, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <TagPill text="JUSTIÇA DOS EUA · CARTA DE DECLINAÇÃO" bg={INK} color={VOX_YELLOW} />
        <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 900, color: RED }}>
          09 NOV 2026 (DIVULGADA 16 DEZ)
        </div>
      </div>

      {/* Left: DOJ Building halftone photo */}
      <div style={{ position: 'absolute', top: 150, left: 82, width: 520, height: 780, borderRadius: 16, overflow: 'hidden', border: `5px solid ${INK}`, boxShadow: '14px 14px 0 rgba(17,19,24,0.85)', transform: `translateY(${wx}px)` }}>
        <Img
          src={staticFile('ep06_assets/photos/doj_building.jpg')}
          style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(100%) contrast(1.35)' }}
        />
        <div style={{ position: 'absolute', bottom: 0, left: 0, right: 0, backgroundColor: INK, color: '#FFF', padding: '16px 20px', fontFamily: FONT_MONO, fontSize: 22, fontWeight: 800 }}>
          US ATTORNEY · SDNY
        </div>
      </div>

      {/* Right: Highlighted Document Card */}
      <div style={{ position: 'absolute', top: 150, left: 660, right: 82, bottom: 90, backgroundColor: '#FFFDF7', border: `5px solid ${INK}`, boxShadow: '14px 14px 0 rgba(17,19,24,0.85)', padding: '44px 52px', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
        <div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 54, color: INK, borderBottom: `4px solid ${INK}`, paddingBottom: 16, whiteSpace: 'nowrap' }}>
            GROUP 1001 · 3 SEGURADORAS
          </div>
          <div style={{ fontFamily: FONT_MONO, fontSize: 26, color: '#334155', marginTop: 22, fontWeight: 700 }}>
            Delaware Life · Clear Spring Life · Gainbridge Life
          </div>

          <div style={{ marginTop: 48, display: 'flex', flexDirection: 'column', gap: 38 }}>
            <div style={{ position: 'relative', display: 'inline-block', fontFamily: FONT_BODY, fontSize: 38, fontWeight: 800, color: INK, padding: '8px 14px' }}>
              <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: `${hl1}%`, backgroundColor: VOX_YELLOW, zIndex: 0 }} />
              <span style={{ position: 'relative', zIndex: 1 }}>1. Não declara inocência factual</span>
            </div>
            <div style={{ position: 'relative', display: 'inline-block', fontFamily: FONT_BODY, fontSize: 38, fontWeight: 800, color: INK, padding: '8px 14px' }}>
              <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: `${hl2}%`, backgroundColor: VOX_YELLOW, zIndex: 0 }} />
              <span style={{ position: 'relative', zIndex: 1 }}>2. Não garante imunidade futura</span>
            </div>
            <div style={{ position: 'relative', display: 'inline-block', fontFamily: FONT_BODY, fontSize: 38, fontWeight: 800, color: hl3 > 30 ? '#FFF' : INK, padding: '8px 14px' }}>
              <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: `${hl3}%`, backgroundColor: RED, zIndex: 0 }} />
              <span style={{ position: 'relative', zIndex: 1 }}>3. Investigação paralela da SEC ativa</span>
            </div>
          </div>
        </div>

        <div style={{ fontFamily: FONT_MONO, fontSize: 22, color: BLUE_PEN, fontWeight: 800, borderTop: `3px dashed ${INK}`, paddingTop: 18 }}>
          A apuração criminal do DOJ foi encerrada · O escrutínio regulatório continua
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// MAIN ROUTER
// ============================================================================
export const EP06CadillacVox: React.FC<EP06CadillacVoxProps> = ({ sceneId }) => {
  switch (sceneId) {
    case 'ep06_s01_hook_titlestack':
      return <Scene01TitleStack />;

    case 'ep06_s03_bigwords_450m':
      return (
        <BigWordsScene
          bgAccent="rgba(212,175,55,0.22)"
          screens={[
            { startF: 0, topLeft: 'RUMOR', topRight: 'DE', bottom: 'US$ 3 BI?', accentBottom: GOLD },
            { startF: 110, topLeft: 'SONHO', topRight: 'OU', bottom: 'OUTRO JOGO?', accentBottom: RED },
          ]}
        />
      );

    case 'ep06_s02_andretti_rejection':
      return <Scene02Andretti />;

    case 'ep06_s04_concorde_split':
      return (
        <BigWordsScene
          bgAccent="rgba(225,6,0,0.20)"
          screens={[
            { startF: 0, topLeft: 'TAXA', topRight: '2020:', bottom: 'US$ 200M', accentBottom: '#94A3B8' },
            { startF: 210, topLeft: 'SALTOU', topRight: 'PARA', bottom: 'US$ 450M', accentBottom: RED },
            { startF: 430, topLeft: '10 ×', topRight: 'EQUIPES', bottom: 'US$ 45M', accentBottom: GOLD },
          ]}
        />
      );

    case 'ep06_s05_companies_house':
      return <Scene05CompaniesHouse />;

    case 'ep06_s06_map_bases':
      return <Scene06MapBases />;

    case 'ep06_s07_drivers_topimages':
      return (
        <TopImagesStrip
          images={[
            { src: 'ep06_assets/people/sergio_perez.jpg', label: 'SERGIO PÉREZ · 17 VIT. H2H', badge: '17', badgeColor: EMERALD },
            { src: 'ep06_assets/people/valtteri_bottas.jpg', label: 'VALTTERI BOTTAS · 13º CHINA', badge: '5', badgeColor: RED },
          ]}
          smallLine="ESTREIA EM 2026 · DUPLA DE VETERANOS"
          bigLine="0 PONTOS NA TEMPORADA"
          subLine="11º e último lugar nos Construtores · Única equipe zerada do grid"
          accent={RED}
        />
      );

    case 'ep06_s08_seq1_grid_zero':
      return (
        <PhotoSequenceScene
          badge="TEMPORADA ZERADA · 1/3"
          headline="PROBLEMAS DE CONFIABILIDADE EM 2026"
          beats={[
            { src: 'ep06_assets/photos/cadillac_2026_perez_bottas.jpg', caption: 'Estreia da Cadillac na F1 2026 · 0 pontos no campeonato', credit: 'Formula1.com / Cadillac F1', angle: -1.1, startFrame: 0 },
            { src: 'ep06_assets/photos/cadillac_2026_dutch.jpg', caption: 'Superaquecimento, incêndios de freio e falhas hidráulicas', credit: 'Formula1.com / F1 2026', angle: 1.0, startFrame: 155 },
            { src: 'ep06_assets/photos/shanghai_circuit.jpg', caption: 'Melhor chegada do ano: 13º lugar em Xangai', credit: 'Wikimedia Commons', angle: -0.8, startFrame: 315 },
          ]}
        />
      );

    case 'ep06_s09_seq2_mexico_dnf':
      return (
        <PhotoSequenceScene
          badge="INCIDENTES · 2/3"
          headline="MÉXICO 2026 & 10 ABANDONOS DE BOTTAS"
          beats={[
            { src: 'ep06_assets/photos/seq2_mexico_track.jpg', caption: 'Autódromo Hermanos Rodríguez · GP do México', credit: 'Wikimedia Commons', angle: -1.2, startFrame: 0 },
            { src: 'ep06_assets/photos/seq2_mexico_race.jpg', caption: 'Cadillac F1 2026 · 6 abandonos de Bottas até agosto', credit: 'Formula1.com / Cadillac F1', angle: 1.1, startFrame: 115 },
            { src: 'ep06_assets/photos/seq2_f1_pit_crisis.jpg', caption: 'Cadillac F1 2026 · 10 abandonos de Bottas na temporada', credit: 'Formula1.com / Cadillac F1', angle: -0.7, startFrame: 225 },
          ]}
        />
      );

    case 'ep06_s10_purge_topimages':
      return (
        <TopImagesStrip
          images={[
            { src: 'ep06_assets/people/graeme_lowdon.jpg', label: 'GRAEME LOWDON', badge: 'OUT · AGO', badgeColor: RED, revealF: 0 },
            { src: 'ep06_assets/people/marcin_budkowski.jpg', label: 'MARCIN BUDKOWSKI', badge: 'IN · CHEFE', badgeColor: EMERALD, revealF: 105 },
            { src: 'ep06_assets/people/pat_symonds.jpg', label: 'PAT SYMONDS', badge: 'OUT · DEZ', badgeColor: RED, revealF: 520 },
            { src: 'ep06_assets/people/marc_hynes.jpg', label: 'MARC HYNES', badge: 'OUT · DEZ', badgeColor: RED, revealF: 650 },
          ]}
          smallLine="AGOSTO → DEZEMBRO 2026"
          bigLine="3 LÍDERES FORA EM 12 MESES"
          subLine="2027: Craig Skinner (Red Bull) · Eric Blandin (Aston) · Tim Lean"
          accent={RED}
        />
      );

    case 'ep06_s11_walter_flips':
      return <Scene11WalterFlips />;

    case 'ep06_s12b_seq3_paddock_clash':
      return (
        <PhotoSequenceScene
          badge="BASTIDORES · 3/3"
          headline="EMBATE PÚBLICO: CATAR & ABU DHABI"
          beats={[
            { src: 'ep06_assets/photos/seq3_qatar_track.jpg', caption: 'Catar 2026: reação imediata aos rumores de revenda', credit: 'Wikimedia Commons', angle: -1.0, startFrame: 0 },
            { src: 'ep06_assets/photos/seq3_abudhabi_track.jpg', caption: 'Abu Dhabi: pressão da FIA para a GM assumir o controle', credit: 'Wikimedia Commons', angle: 0.9, startFrame: 85 },
            { src: 'ep06_assets/photos/seq3_fia_paddock.jpg', caption: 'Negativa oficial da Cadillac e da TWG Motorsports', credit: 'Wikimedia Commons', angle: -0.6, startFrame: 170 },
          ]}
        />
      );

    case 'ep06_s12_paddock_quotes':
      return (
        <TopImagesStrip
          images={[
            { src: 'ep06_assets/people/toto_wolff.jpg', label: 'TOTO WOLFF · MERCEDES', badge: 'CRÍTICA', badgeColor: RED, revealF: 0 },
            { src: 'ep06_assets/people/zak_brown.jpg', label: 'ZAK BROWN · MCLAREN', badge: 'APOIOU', badgeColor: GOLD, revealF: 40 },
            { src: 'ep06_assets/people/mohammed_ben_sulayem.jpg', label: 'BEN SULAYEM · FIA', badge: 'PRESSÃO GM', badgeColor: BLUE_PEN, revealF: 120 },
          ]}
          smallLine="GP DO CATAR & ABU DHABI 2026"
          bigLine="“ESPETÁCULO SEM SUBSTÂNCIA”"
          subLine="Cadillac rebate: Towriss fala em especulação · Budkowski chama de ruído"
          accent={GOLD}
        />
      );

    case 'ep06_s13_doj_letter':
      return <Scene13DojLetter />;

    case 'ep06_s14_climax_cta':
      return (
        <BigWordsScene
          bgAccent="rgba(16,185,129,0.20)"
          screens={[
            { startF: 0, topLeft: '0', topRight: 'PONTOS', bottom: 'BILIONÁRIA', accentBottom: GOLD },
            { startF: 280, topLeft: '2029', topRight: 'OU', bottom: 'DINHEIRO?', accentBottom: VOX_YELLOW },
          ]}
        />
      );
  }
};
