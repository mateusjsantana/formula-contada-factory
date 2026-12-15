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
import {
  computeVoxCamera,
  inertialBounce,
  posterizeFrame,
  wiggle1D,
} from '../vox/voxUtils';

export type EP05V2SceneId =
  | 'v2_tl_01_domenicali_2008'
  | 'v2_tl_02_arrivabene_binotto'
  | 'v2_tl_03_full_18anos_zoomout'
  | 'v2_card_elkann_vasseur'
  | 'v2_card_ecclestone_quote'
  | 'v2_card_horner_whatsapp'
  | 'v2_card_hamilton_vs_horner';

export interface EP05VoxAnimationsV2Props {
  sceneId: EP05V2SceneId;
}

const FONT_HEAD = "'Anton', 'Impact', 'Arial Black', sans-serif";
const FONT_BODY = "'Inter', 'Helvetica Neue', Arial, sans-serif";
const FONT_MONO = "'JetBrains Mono', 'Courier New', monospace";

const VOX_YELLOW = '#F7DF1E';
const FERRARI_RED = '#E10600';
const EMERALD = '#10B981';
const INK = '#0D0E12';
const PAPER_CREAM = '#F4EFE4';

const KraftBg: React.FC<{ dark?: boolean }> = ({ dark = true }) => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const wx = wiggle1D(pf, 13, 5);
  const wy = wiggle1D(pf, 27, 4);
  return (
    <AbsoluteFill style={{ backgroundColor: dark ? '#0F1015' : '#181613', overflow: 'hidden' }}>
      <Img
        src={staticFile(dark ? 'vox_assets/vox_dark_dollar_paper.jpg' : 'vox_assets/vox_kraft_paper_wall.jpg')}
        style={{
          width: '110%',
          height: '110%',
          objectFit: 'cover',
          opacity: dark ? 0.36 : 0.30,
          transform: `translate(${-48 + wx}px, ${-36 + wy}px) scale(1.05)`,
          filter: 'contrast(1.15) saturate(0.6)',
        }}
      />
      <AbsoluteFill
        style={{
          background:
            'radial-gradient(circle at 50% 45%, rgba(16,17,22,0.12) 0%, rgba(8,9,12,0.82) 100%)',
        }}
      />
    </AbsoluteFill>
  );
};

// Reusable VOX Animated Highlight Bar (sweeps left-to-right like a real marker pen)
const VoxHighlight: React.FC<{ startFrame: number; color?: string; children: React.ReactNode }> = ({
  startFrame,
  color = VOX_YELLOW,
  children,
}) => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const w = interpolate(pf, [startFrame, startFrame + 18], [0, 100], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  return (
    <span style={{ position: 'relative', display: 'inline-block', padding: '2px 14px' }}>
      <span
        style={{
          position: 'absolute',
          left: 0,
          top: 4,
          bottom: 4,
          width: `${w}%`,
          backgroundColor: color,
          zIndex: 0,
        }}
      />
      <span style={{ position: 'relative', zIndex: 1, color: w > 45 ? INK : '#FFF' }}>{children}</span>
    </span>
  );
};

// ============================================================================
// TIMELINE ATO 1 (196s-212s): 2008-2014 STEFANO DOMENICALI -> MATTIACCI (8 MESES)
// ============================================================================
const TimelineAct01Domenicali: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pf = posterizeFrame(frame, 18);
  const lineProg = interpolate(pf, [4, 75], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const cardPop = spring({ frame: Math.max(0, pf - 8), fps, config: { damping: 13, stiffness: 150 } });
  const badgePop = spring({ frame: Math.max(0, pf - 26), fps, config: { damping: 12, stiffness: 180 } });
  const cam = computeVoxCamera(pf, 180, 1.0, 1.07, 0, -45, 0, -8);

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <KraftBg dark />
      <AbsoluteFill style={{ transform: `scale(${cam.scale}) translate(${cam.x}px, ${cam.y}px)` }}>
        {/* Header */}
        <div style={{ position: 'absolute', top: 56, left: 90 }}>
          <div style={{ fontFamily: FONT_MONO, fontSize: 24, color: VOX_YELLOW, fontWeight: 900, letterSpacing: 3 }}>
            LINHA DO TEMPO • A PORTA GIRATÓRIA DE MARANELLO
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 72, color: '#FFF', marginTop: 4 }}>
            ATO 1: O ÚLTIMO TÍTULO E A QUEDA (2008–2014)
          </div>
        </div>

        {/* Animated SVG Red Timeline Track */}
        <svg viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          <line x1="120" y1="840" x2="1800" y2="840" stroke="rgba(255,255,255,0.18)" strokeWidth="10" strokeLinecap="round" />
          <line
            x1="120"
            y1="840"
            x2={120 + 1680 * lineProg}
            y2="840"
            stroke={FERRARI_RED}
            strokeWidth="12"
            strokeLinecap="round"
          />
          {/* Node 2008 */}
          <circle cx="280" cy="840" r="22" fill={VOX_YELLOW} stroke={INK} strokeWidth="6" />
          <text x="232" y="905" fill={VOX_YELLOW} fontSize="34" fontFamily="monospace" fontWeight="900">2008</text>
          {/* Node 2014 */}
          <circle cx="1180" cy="840" r={lineProg > 0.6 ? 22 : 0} fill={FERRARI_RED} stroke="#FFF" strokeWidth="6" />
          <text x="1132" y="905" fill="#FFF" fontSize="34" fontFamily="monospace" fontWeight="900" opacity={lineProg > 0.6 ? 1 : 0.2}>2014</text>
          {/* Node Nov 2014 */}
          <circle cx="1580" cy="840" r={lineProg > 0.85 ? 20 : 0} fill="#94A3B8" stroke="#FFF" strokeWidth="5" />
          <text x="1485" y="905" fill="#CBD5E1" fontSize="28" fontFamily="monospace" fontWeight="900" opacity={lineProg > 0.85 ? 1 : 0.2}>NOV 2014</text>
          {/* Connector stem */}
          <line x1="560" y1="760" x2="560" y2="840" stroke={VOX_YELLOW} strokeWidth="6" strokeDasharray="8 6" />
        </svg>

        {/* Domenicali Animated Card */}
        <div
          style={{
            position: 'absolute',
            left: 160,
            top: 235,
            width: 820,
            backgroundColor: PAPER_CREAM,
            padding: 20,
            display: 'flex',
            gap: 28,
            boxShadow: '0 26px 70px rgba(0,0,0,0.8)',
            transform: `scale(${cardPop}) rotate(-1.2deg)`,
          }}
        >
          <Img
            src={staticFile('ep05_assets/stefano_domenicali.jpg')}
            style={{ width: 290, height: 390, objectFit: 'cover', objectPosition: '50% 15%' }}
          />
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
            <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 900, color: FERRARI_RED }}>CHEFE #1 • 2008–2014</div>
            <div style={{ fontFamily: FONT_HEAD, fontSize: 58, color: INK, lineHeight: 0.98, marginTop: 8 }}>
              STEFANO DOMENICALI
            </div>
            <div style={{ fontFamily: FONT_BODY, fontSize: 26, fontWeight: 700, color: '#334155', marginTop: 16, lineHeight: 1.4 }}>
              • Último título de Construtores (2008)<br />
              • 6 anos batendo na trave com Alonso<br />
              • Pediu demissão desgastado em 2014
            </div>
          </div>
        </div>

        {/* Right Callout: Mattiacci 8 months */}
        <div
          style={{
            position: 'absolute',
            right: 110,
            top: 310,
            width: 640,
            backgroundColor: 'rgba(15,17,24,0.94)',
            borderLeft: `10px solid ${FERRARI_RED}`,
            padding: '32px 36px',
            boxShadow: '0 24px 60px rgba(0,0,0,0.75)',
            transform: `translateY(${interpolate(badgePop, [0, 1], [60, 0])}px)`,
            opacity: badgePop,
          }}
        >
          <div style={{ fontFamily: FONT_MONO, fontSize: 24, fontWeight: 900, color: VOX_YELLOW }}>CHEFE #2 • ABR–NOV 2014</div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 60, color: '#FFF', marginTop: 8 }}>APENAS 8 MESES</div>
          <div style={{ fontFamily: FONT_BODY, fontSize: 28, fontWeight: 700, color: '#CBD5E1', marginTop: 14, lineHeight: 1.4 }}>
            Um executivo de carros de rua assumiu no desespero e foi trocado antes do fim do mesmo ano.
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ============================================================================
// TIMELINE ATO 2 (212s-235s): CAMERA SLIDES 2014 -> 2019 ARRIVABENE -> 2022 BINOTTO
// ============================================================================
const TimelineAct02ArrivabeneBinotto: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pf = posterizeFrame(frame, 18);
  const lineProg = interpolate(pf, [4, 110], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const c1 = spring({ frame: Math.max(0, pf - 6), fps, config: { damping: 14, stiffness: 150 } });
  const c2 = spring({ frame: Math.max(0, pf - 48), fps, config: { damping: 14, stiffness: 150 } });
  const stamp1 = spring({ frame: Math.max(0, pf - 32), fps, config: { damping: 11, stiffness: 210 } });
  const stamp2 = spring({ frame: Math.max(0, pf - 78), fps, config: { damping: 11, stiffness: 210 } });
  const cam = computeVoxCamera(pf, 180, 1.02, 1.05, 25, -35, 0, -6);

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <KraftBg dark />
      <AbsoluteFill style={{ transform: `scale(${cam.scale}) translate(${cam.x}px, ${cam.y}px)` }}>
        <div style={{ position: 'absolute', top: 52, left: 90 }}>
          <div style={{ fontFamily: FONT_MONO, fontSize: 24, color: VOX_YELLOW, fontWeight: 900, letterSpacing: 3 }}>
            LINHA DO TEMPO • A GUERRA INTERNA (2014–2022)
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 70, color: '#FFF', marginTop: 4 }}>
            ATO 2: DOIS CHEFES TRITURADOS EM SEQUÊNCIA
          </div>
        </div>

        {/* Continuous Red Timeline */}
        <svg viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          <line x1="120" y1="860" x2="1800" y2="860" stroke="rgba(255,255,255,0.18)" strokeWidth="10" />
          <line x1="120" y1="860" x2={120 + 1680 * lineProg} y2="860" stroke={FERRARI_RED} strokeWidth="12" />
          <circle cx="480" cy="860" r="22" fill={FERRARI_RED} stroke="#FFF" strokeWidth="6" />
          <text x="395" y="925" fill={VOX_YELLOW} fontSize="30" fontFamily="monospace" fontWeight="900">2014–2019</text>
          <circle cx="1420" cy="860" r={lineProg > 0.55 ? 22 : 0} fill={FERRARI_RED} stroke="#FFF" strokeWidth="6" />
          <text x="1335" y="925" fill={VOX_YELLOW} fontSize="30" fontFamily="monospace" fontWeight="900" opacity={lineProg > 0.55 ? 1 : 0.2}>2019–2022</text>
        </svg>

        {/* Card 3: Arrivabene */}
        <div
          style={{
            position: 'absolute',
            left: 100,
            top: 225,
            width: 810,
            backgroundColor: PAPER_CREAM,
            padding: 18,
            display: 'flex',
            gap: 24,
            boxShadow: '0 24px 65px rgba(0,0,0,0.8)',
            transform: `scale(${c1}) rotate(-1.3deg)`,
          }}
        >
          <div style={{ position: 'relative' }}>
            <Img src={staticFile('ep05_assets/maurizio_arrivabene.jpg')} style={{ width: 270, height: 390, objectFit: 'cover', objectPosition: '50% 12%' }} />
            <div style={{ position: 'absolute', bottom: 26, left: 10, right: 10, textAlign: 'center', border: `6px solid ${FERRARI_RED}`, backgroundColor: 'rgba(255,255,255,0.92)', color: FERRARI_RED, fontFamily: FONT_HEAD, fontSize: 36, transform: `rotate(-7deg) scale(${stamp1})` }}>
              DERRUBADO
            </div>
          </div>
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
            <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 900, color: FERRARI_RED }}>CHEFE #3 • 2014–2019</div>
            <div style={{ fontFamily: FONT_HEAD, fontSize: 52, color: INK, lineHeight: 0.98, marginTop: 6 }}>MAURIZIO ARRIVABENE</div>
            <div style={{ fontFamily: FONT_BODY, fontSize: 25, fontWeight: 700, color: '#334155', marginTop: 14, lineHeight: 1.4 }}>
              • 2 vice-campeonatos seguidos (2017/18)<br />
              • Perdeu guerra política interna em 2019
            </div>
          </div>
        </div>

        {/* Card 4: Binotto */}
        <div
          style={{
            position: 'absolute',
            right: 100,
            top: 225,
            width: 810,
            backgroundColor: PAPER_CREAM,
            padding: 18,
            display: 'flex',
            gap: 24,
            boxShadow: '0 24px 65px rgba(0,0,0,0.8)',
            transform: `scale(${c2}) rotate(1.2deg)`,
            opacity: c2,
          }}
        >
          <div style={{ position: 'relative' }}>
            <Img src={staticFile('ep05_assets/mattia_binotto.jpg')} style={{ width: 270, height: 390, objectFit: 'cover', objectPosition: '50% 12%' }} />
            <div style={{ position: 'absolute', bottom: 26, left: 10, right: 10, textAlign: 'center', border: `6px solid ${FERRARI_RED}`, backgroundColor: 'rgba(255,255,255,0.92)', color: FERRARI_RED, fontFamily: FONT_HEAD, fontSize: 36, transform: `rotate(6deg) scale(${stamp2})` }}>
              DEMISSÃO
            </div>
          </div>
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
            <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 900, color: FERRARI_RED }}>CHEFE #4 • 2019–2022</div>
            <div style={{ fontFamily: FONT_HEAD, fontSize: 52, color: INK, lineHeight: 0.98, marginTop: 6 }}>MATTIA BINOTTO</div>
            <div style={{ fontFamily: FONT_BODY, fontSize: 25, fontWeight: 700, color: '#334155', marginTop: 14, lineHeight: 1.4 }}>
              • Carro mais rápido no início de 2022<br />
              • Caiu após erros estratégicos em série
            </div>
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ============================================================================
// TIMELINE ATO 3 (235s-248s): ZOOM-OUT ÉPICO REVELANDO OS 18 ANOS COMPLETOS (2008-2026)
// ============================================================================
const TimelineAct03FullZoomOut: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pf = posterizeFrame(frame, 18);
  const lineProg = interpolate(pf, [2, 55], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const zoom = interpolate(pf, [0, 90], [1.08, 1.0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const nodes = [
    { src: 'ep05_assets/stefano_domenicali.jpg', name: 'DOMENICALI', yrs: '2008–14', tag: 'SAIU' },
    { src: 'ep05_assets/maurizio_arrivabene.jpg', name: 'ARRIVABENE', yrs: '2014–19', tag: 'DERRUBADO' },
    { src: 'ep05_assets/mattia_binotto.jpg', name: 'BINOTTO', yrs: '2019–22', tag: 'DEMISSÃO' },
    { src: 'ep05_assets/frederic_vasseur.jpg', name: 'VASSEUR', yrs: '2023–26', tag: '14 DEZ 2026' },
  ];

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <KraftBg dark />
      <AbsoluteFill style={{ transform: `scale(${zoom})`, padding: '58px 75px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 24 }}>
          <div>
            <div style={{ fontFamily: FONT_MONO, fontSize: 24, color: VOX_YELLOW, fontWeight: 900, letterSpacing: 3 }}>
              LINHA DO TEMPO COMPLETA • MARANELLO
            </div>
            <div style={{ fontFamily: FONT_HEAD, fontSize: 54, color: '#FFF', lineHeight: 1.05, whiteSpace: 'nowrap', marginTop: 4 }}>
              18 ANOS • 6 EXECUTIVOS • 0 TÍTULOS
            </div>
          </div>
          <div style={{ backgroundColor: FERRARI_RED, color: '#FFF', fontFamily: FONT_HEAD, fontSize: 30, padding: '12px 24px', transform: 'rotate(2deg)', whiteSpace: 'nowrap' }}>
            + CEO INTERINO (2026)
          </div>
        </div>

        {/* 4 Portraits lined above animated red timeline */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr 1fr', gap: 28, marginTop: 34 }}>
          {nodes.map((n, i) => {
            const p = spring({ frame: Math.max(0, pf - i * 8), fps, config: { damping: 14, stiffness: 170 } });
            const isLast = i === 3;
            return (
              <div
                key={n.name}
                style={{
                  backgroundColor: PAPER_CREAM,
                  padding: 14,
                  borderTop: `10px solid ${isLast ? VOX_YELLOW : FERRARI_RED}`,
                  boxShadow: '0 22px 55px rgba(0,0,0,0.75)',
                  transform: `translateY(${interpolate(p, [0, 1], [60, 0])}px) rotate(${i % 2 === 0 ? -1.2 : 1.2}deg)`,
                  opacity: p,
                }}
              >
                <Img src={staticFile(n.src)} style={{ width: '100%', height: 390, objectFit: 'cover', objectPosition: '50% 14%', filter: isLast ? 'none' : 'grayscale(45%)' }} />
                <div style={{ fontFamily: FONT_HEAD, fontSize: 38, color: INK, textAlign: 'center', marginTop: 10 }}>{n.name}</div>
                <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 900, color: FERRARI_RED, textAlign: 'center' }}>{n.yrs} • {n.tag}</div>
              </div>
            );
          })}
        </div>

        {/* Continuous Red Timeline Bar below cards */}
        <div style={{ position: 'relative', marginTop: 36, height: 18, backgroundColor: 'rgba(255,255,255,0.16)', borderRadius: 9 }}>
          <div style={{ width: `${lineProg * 100}%`, height: '100%', backgroundColor: FERRARI_RED, borderRadius: 9 }} />
        </div>
        <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 14, fontFamily: FONT_MONO, fontSize: 26, fontWeight: 900, color: VOX_YELLOW }}>
          <span>2008</span>
          <span>2014 (8 MESES)</span>
          <span>2019</span>
          <span>2022</span>
          <span style={{ color: '#FFF', backgroundColor: FERRARI_RED, padding: '2px 14px' }}>14 DEZ 2026</span>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ============================================================================
// PERSONALITY VOX CARDS (ZERO STATIC POLAROIDS!)
// ============================================================================
const CardElkannVasseur: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pf = posterizeFrame(frame, 18);
  const p1 = spring({ frame: pf, fps, config: { damping: 14, stiffness: 160 } });
  const p2 = spring({ frame: Math.max(0, pf - 10), fps, config: { damping: 14, stiffness: 160 } });
  const cam = computeVoxCamera(pf, 120, 1.0, 1.05, 0, -14, 0, -6);

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <KraftBg dark />
      <AbsoluteFill style={{ transform: `scale(${cam.scale}) translate(${cam.x}px, ${cam.y}px)`, padding: '68px 95px' }}>
        <div style={{ fontFamily: FONT_HEAD, fontSize: 68, color: '#FFF', marginBottom: 34 }}>
          <VoxHighlight startFrame={8}>MARANELLO • DESPEDIDA NA FÁBRICA</VoxHighlight>
        </div>
        <div style={{ display: 'flex', gap: 50, alignItems: 'center' }}>
          <div style={{ flex: 1, backgroundColor: PAPER_CREAM, padding: 18, transform: `translateX(${interpolate(p1, [0, 1], [-80, 0])}px) rotate(-1.6deg)`, boxShadow: '0 26px 70px rgba(0,0,0,0.8)' }}>
            <Img src={staticFile('ep05_assets/john_elkann.jpg')} style={{ width: '100%', height: 520, objectFit: 'cover', objectPosition: '50% 14%' }} />
            <div style={{ fontFamily: FONT_HEAD, fontSize: 44, color: INK, textAlign: 'center', marginTop: 14 }}>JOHN ELKANN</div>
            <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 900, color: FERRARI_RED, textAlign: 'center' }}>PRESIDENTE DA FERRARI</div>
          </div>
          <div style={{ flex: 1, backgroundColor: PAPER_CREAM, padding: 18, transform: `translateX(${interpolate(p2, [0, 1], [80, 0])}px) rotate(1.6deg)`, boxShadow: '0 26px 70px rgba(0,0,0,0.8)' }}>
            <Img src={staticFile('ep05_assets/frederic_vasseur.jpg')} style={{ width: '100%', height: 520, objectFit: 'cover', objectPosition: '50% 14%' }} />
            <div style={{ fontFamily: FONT_HEAD, fontSize: 44, color: INK, textAlign: 'center', marginTop: 14 }}>FRÉDÉRIC VASSEUR</div>
            <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 900, color: FERRARI_RED, textAlign: 'center' }}>CHEFE DE EQUIPE • 2023–2026</div>
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const CardEcclestoneQuote: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pf = posterizeFrame(frame, 18);
  const p = spring({ frame: pf, fps, config: { damping: 14, stiffness: 155 } });
  const wx = wiggle1D(pf, 17, 4);

  return (
    <AbsoluteFill>
      <KraftBg dark />
      <div style={{ position: 'absolute', inset: '95px 100px', display: 'flex', gap: 56, alignItems: 'center' }}>
        <div style={{ width: 460, backgroundColor: PAPER_CREAM, padding: 18, transform: `scale(${p}) translateX(${wx}px) rotate(-2deg)`, boxShadow: '0 28px 80px rgba(0,0,0,0.82)' }}>
          <Img src={staticFile('ep05_assets/bernie_ecclestone.jpg')} style={{ width: '100%', height: 520, objectFit: 'cover', objectPosition: '50% 15%' }} />
          <div style={{ fontFamily: FONT_HEAD, fontSize: 44, color: INK, textAlign: 'center', marginTop: 14 }}>BERNIE ECCLESTONE</div>
          <div style={{ fontFamily: FONT_MONO, fontSize: 20, fontWeight: 900, color: FERRARI_RED, textAlign: 'center' }}>EX-CHEFÃO DA FÓRMULA 1</div>
        </div>
        <div style={{ flex: 1 }}>
          <div style={{ fontFamily: FONT_MONO, fontSize: 26, fontWeight: 900, color: VOX_YELLOW, letterSpacing: 3, marginBottom: 18 }}>
            DECLARAÇÃO • 14 DEZEMBRO 2026
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 64, color: '#FFF', lineHeight: 1.15 }}>
            "EU AVISEI VASSEUR QUE A RIVALIDADE ENTRE{' '}
            <VoxHighlight startFrame={14}>HAMILTON E LECLERC</VoxHighlight>{' '}
            MINARIA SUA AUTORIDADE."
          </div>
          <div style={{ marginTop: 32, height: 8, width: 220, backgroundColor: FERRARI_RED }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

const CardHornerWhatsApp: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pf = posterizeFrame(frame, 18);
  const p1 = spring({ frame: pf, fps, config: { damping: 14, stiffness: 160 } });
  const msgPop = spring({ frame: Math.max(0, pf - 16), fps, config: { damping: 12, stiffness: 190 } });
  const ticksOp = interpolate(pf, [40, 48], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill>
      <KraftBg dark />
      <div style={{ position: 'absolute', inset: '88px 100px', display: 'flex', gap: 56, alignItems: 'center' }}>
        <div style={{ width: 470, backgroundColor: PAPER_CREAM, padding: 18, transform: `scale(${p1}) rotate(-1.8deg)`, boxShadow: '0 28px 80px rgba(0,0,0,0.82)' }}>
          <Img src={staticFile('ep05_assets/christian_horner.jpg')} style={{ width: '100%', height: 540, objectFit: 'cover', objectPosition: '50% 15%' }} />
          <div style={{ fontFamily: FONT_HEAD, fontSize: 44, color: INK, textAlign: 'center', marginTop: 14 }}>CHRISTIAN HORNER</div>
          <div style={{ fontFamily: FONT_MONO, fontSize: 20, fontWeight: 900, color: FERRARI_RED, textAlign: 'center' }}>LIVRE NO MERCADO DESDE 2025</div>
        </div>
        <div style={{ flex: 1 }}>
          <div style={{ fontFamily: FONT_MONO, fontSize: 26, fontWeight: 900, color: VOX_YELLOW, letterSpacing: 3 }}>
            2 HORAS APÓS A DEMISSÃO DE VASSEUR
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 72, color: '#FFF', lineHeight: 1.02, marginTop: 10 }}>
            O NOME QUE INCENDIOU A F1
          </div>
          {/* Animated WhatsApp Message Bubble */}
          <div
            style={{
              marginTop: 40,
              backgroundColor: '#075E54',
              borderRadius: 24,
              padding: '32px 40px',
              maxWidth: 780,
              boxShadow: '0 22px 60px rgba(0,0,0,0.75)',
              transform: `scale(${msgPop})`,
              transformOrigin: 'left center',
            }}
          >
            <div style={{ fontFamily: FONT_MONO, fontSize: 22, color: '#A7F3D0', fontWeight: 800 }}>WHATSAPP → CHRISTIAN HORNER</div>
            <div style={{ fontFamily: FONT_BODY, fontSize: 44, fontWeight: 900, color: '#FFF', marginTop: 12 }}>
              "Vai com tudo para a Ferrari!"
            </div>
            <div style={{ display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: 14, marginTop: 14, opacity: ticksOp }}>
              <span style={{ fontFamily: FONT_MONO, fontSize: 22, color: '#CBD5E1' }}>LIDO NA HORA • SEM RESPOSTA</span>
              <span style={{ fontFamily: FONT_BODY, fontSize: 34, fontWeight: 900, color: '#38BDF8' }}>✓✓</span>
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const CardHamiltonVsHorner: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pf = posterizeFrame(frame, 18);
  const s = spring({ frame: pf, fps, config: { damping: 14, stiffness: 165 } });
  const bounce = inertialBounce(frame, 14, 38);

  return (
    <AbsoluteFill>
      <KraftBg dark />
      <div style={{ position: 'absolute', top: 64, left: 0, right: 0, textAlign: 'center' }}>
        <div style={{ fontFamily: FONT_HEAD, fontSize: 70, color: '#FFF' }}>
          <VoxHighlight startFrame={6} color={FERRARI_RED}>BARRIL DE PÓLVORA EM MARANELLO</VoxHighlight>
        </div>
      </div>
      <div style={{ position: 'absolute', top: 215, left: 110, right: 110, display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div style={{ width: 470, backgroundColor: PAPER_CREAM, padding: 16, transform: `translateX(${interpolate(s, [0, 1], [-100, 0])}px) rotate(-2deg)` }}>
          <Img src={staticFile('ep05_assets/lewis_hamilton.jpg')} style={{ width: '100%', height: 500, objectFit: 'cover', objectPosition: '50% 15%' }} />
          <div style={{ fontFamily: FONT_HEAD, fontSize: 44, color: INK, textAlign: 'center', marginTop: 12 }}>LEWIS HAMILTON</div>
        </div>
        <div style={{ fontFamily: FONT_HEAD, fontSize: 132, color: VOX_YELLOW, transform: `scale(${0.7 + 0.3 * bounce})`, textShadow: '0 10px 30px rgba(0,0,0,0.9)' }}>
          VS
        </div>
        <div style={{ width: 470, backgroundColor: PAPER_CREAM, padding: 16, transform: `translateX(${interpolate(s, [0, 1], [100, 0])}px) rotate(2deg)` }}>
          <Img src={staticFile('ep05_assets/christian_horner.jpg')} style={{ width: '100%', height: 500, objectFit: 'cover', objectPosition: '50% 15%' }} />
          <div style={{ fontFamily: FONT_HEAD, fontSize: 44, color: INK, textAlign: 'center', marginTop: 12 }}>CHRISTIAN HORNER</div>
        </div>
      </div>
      <div style={{ position: 'absolute', bottom: 72, left: 0, right: 0, textAlign: 'center', fontFamily: FONT_MONO, fontSize: 28, fontWeight: 900, color: '#E2E8F0' }}>
        ANOS DE GUERRA ABERTA MERCEDES vs RED BULL NA MESMA GARAGEM?
      </div>
    </AbsoluteFill>
  );
};

export const EP05VoxAnimationsV2: React.FC<EP05VoxAnimationsV2Props> = ({ sceneId }) => {
  switch (sceneId) {
    case 'v2_tl_01_domenicali_2008':
      return <TimelineAct01Domenicali />;
    case 'v2_tl_02_arrivabene_binotto':
      return <TimelineAct02ArrivabeneBinotto />;
    case 'v2_tl_03_full_18anos_zoomout':
      return <TimelineAct03FullZoomOut />;
    case 'v2_card_elkann_vasseur':
      return <CardElkannVasseur />;
    case 'v2_card_ecclestone_quote':
      return <CardEcclestoneQuote />;
    case 'v2_card_horner_whatsapp':
      return <CardHornerWhatsApp />;
    case 'v2_card_hamilton_vs_horner':
      return <CardHamiltonVsHorner />;
  }
};
