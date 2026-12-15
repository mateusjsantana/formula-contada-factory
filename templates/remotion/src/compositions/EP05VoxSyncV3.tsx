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
  posterizeFrame,
  wiggle1D,
} from '../vox/voxUtils';

export type EP05V3SceneId =
  | 'v3_seq_mexico_clash'
  | 'v3_seq_vegas_clash'
  | 'v3_tl_01_domenicali_sync'
  | 'v3_tl_02_arrivabene_binotto_sync';

export interface EP05VoxSyncV3Props {
  sceneId: EP05V3SceneId;
}

const FONT_HEAD = "'Anton', 'Impact', 'Arial Black', sans-serif";
const FONT_BODY = "'Inter', 'Helvetica Neue', Arial, sans-serif";
const FONT_MONO = "'JetBrains Mono', 'Courier New', monospace";

const VOX_YELLOW = '#F7DF1E';
const FERRARI_RED = '#E10600';
const INK = '#0D0E12';
const PAPER_CREAM = '#F4EFE4';

const DarkBg: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const wx = wiggle1D(pf, 11, 4);
  const wy = wiggle1D(pf, 23, 3);
  return (
    <AbsoluteFill style={{ backgroundColor: '#0A0B0E', overflow: 'hidden' }}>
      <Img
        src={staticFile('vox_assets/vox_dark_dollar_paper.jpg')}
        style={{
          width: '108%',
          height: '108%',
          objectFit: 'cover',
          opacity: 0.28,
          transform: `translate(${-40 + wx}px, ${-30 + wy}px) scale(1.04)`,
          filter: 'contrast(1.2) saturate(0.4)',
        }}
      />
      <AbsoluteFill
        style={{
          background: 'radial-gradient(circle at 50% 45%, rgba(10,11,14,0.15) 0%, rgba(5,6,8,0.88) 100%)',
        }}
      />
    </AbsoluteFill>
  );
};

// ============================================================================
// PHOTO SEQUENCE ENGINE (PREMISSA PERMANENTE: 3 FOTOS REAIS + FLASH + CRÉDITO)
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
  const pf = posterizeFrame(frame, 18);

  // Determine active photo index
  let activeIdx = 0;
  for (let i = 0; i < beats.length; i++) {
    if (frame >= beats[i].startFrame) activeIdx = i;
  }
  const active = beats[activeIdx];
  const localF = Math.max(0, frame - active.startFrame);
  const flashOp = interpolate(localF, [0, 3, 9], [0.75, 0.35, 0], { extrapolateRight: 'clamp' });
  const zoom = interpolate(localF, [0, 180], [1.0, 1.07], { extrapolateRight: 'clamp' });
  const enter = spring({ frame: Math.max(0, posterizeFrame(localF, 18)), fps, config: { damping: 14, stiffness: 170 } });

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <DarkBg />

      {/* Top VOX Editorial Header */}
      <div style={{ position: 'absolute', top: 44, left: 86, right: 86, display: 'flex', justifyContent: 'space-between', alignItems: 'center', zIndex: 5 }}>
        <div>
          <div style={{ display: 'inline-block', backgroundColor: FERRARI_RED, color: '#FFF', fontFamily: FONT_MONO, fontSize: 21, fontWeight: 900, padding: '6px 18px', letterSpacing: 3 }}>
            {badge}
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 50, color: '#FFF', marginTop: 10, letterSpacing: 1, whiteSpace: 'nowrap' }}>
            {headline}
          </div>
        </div>
        {/* Sequence indicator 1/3, 2/3, 3/3 */}
        <div style={{ display: 'flex', gap: 12 }}>
          {beats.map((_, i) => (
            <div
              key={i}
              style={{
                width: i === activeIdx ? 64 : 22,
                height: 12,
                borderRadius: 6,
                backgroundColor: i === activeIdx ? VOX_YELLOW : 'rgba(255,255,255,0.28)',
              }}
            />
          ))}
        </div>
      </div>

      {/* Main Framed Real Press Photo on Black Background */}
      <div
        style={{
          position: 'absolute',
          top: 204,
          left: 140,
          right: 140,
          bottom: 98,
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
        }}
      >
        <div
          style={{
            width: '100%',
            height: '100%',
            backgroundColor: '#111318',
            border: `4px solid ${activeIdx === 0 ? VOX_YELLOW : FERRARI_RED}`,
            padding: 14,
            boxShadow: '0 32px 90px rgba(0,0,0,0.92)',
            transform: `scale(${0.93 + 0.07 * enter}) rotate(${active.angle}deg)`,
            overflow: 'hidden',
            position: 'relative',
          }}
        >
          <div style={{ width: '100%', height: '100%', overflow: 'hidden', position: 'relative' }}>
            <Img
              src={staticFile(active.src)}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                objectPosition: '50% 25%',
                transform: `scale(${zoom})`,
              }}
            />
            {/* Photographer / Press Credit — Clean Top-Right Corner (ZERO collision with bottom caption!) */}
            <div
              style={{
                position: 'absolute',
                right: 20,
                top: 20,
                backgroundColor: 'rgba(0,0,0,0.78)',
                padding: '7px 15px',
                borderRadius: 6,
                fontFamily: FONT_MONO,
                fontSize: 16,
                fontWeight: 700,
                color: '#E2E8F0',
              }}
            >
              {active.credit}
            </div>
            {/* Editorial Caption Pill — Compact & Crisp Bottom-Left */}
            <div
              style={{
                position: 'absolute',
                left: 22,
                bottom: 22,
                maxWidth: '72%',
                backgroundColor: 'rgba(10,11,15,0.90)',
                borderLeft: `7px solid ${VOX_YELLOW}`,
                padding: '11px 22px',
              }}
            >
              <div style={{ fontFamily: FONT_HEAD, fontSize: 28, color: '#FFF', letterSpacing: 1, whiteSpace: 'nowrap' }}>
                {active.caption}
              </div>
            </div>
          </div>
          {/* Camera Shutter Flash */}
          <AbsoluteFill style={{ backgroundColor: '#FFF', opacity: flashOp, pointerEvents: 'none' }} />
        </div>
      </div>

      {/* Bottom Filmstrip Thumbnails of all 3 photos */}
      <div style={{ position: 'absolute', bottom: 26, left: 0, right: 0, textAlign: 'center', fontFamily: FONT_MONO, fontSize: 20, color: '#94A3B8', letterSpacing: 2 }}>
        REGISTRO EDITORIAL • SEQUÊNCIA {activeIdx + 1} DE {beats.length} • TEMPORADA F1 2026
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// MEXICO GP 2026 CLASH SEQUENCE (104.5s -> 123.0s = 555 frames @ 30fps)
// ============================================================================
const SceneMexicoClash: React.FC = () => (
  <PhotoSequenceScene
    badge="GP DA CIDADE DO MÉXICO 2026 • VOLTA 1 • CURVA 4"
    headline="O PRIMEIRO ESTOPIM: HAMILTON vs. LECLERC"
    beats={[
      {
        src: 'ep05_assets/mex_hub.jpg',
        caption: 'HAMILTON NA POLE • LECLERC ATACA POR FORA NA CURVA 4',
        credit: 'Foto: Formula 1 / Imprensa Oficial',
        angle: -0.6,
        startFrame: 0,
      },
      {
        src: 'ep05_assets/mex_f1.jpg',
        caption: 'PUNIÇÃO DE 5 SEGUNDOS PARA LECLERC • DOBRADINHA PERDIDA',
        credit: 'Foto: Formula 1 / GP do México 2026',
        angle: 0.7,
        startFrame: 185,
      },
      {
        src: 'ep05_assets/veg_f1.jpg',
        caption: 'CLIMA TENSO NA GARAGEM APÓS O CONFRONTO NA PISTA',
        credit: 'Foto: Formula 1 / Imprensa Oficial',
        angle: -0.5,
        startFrame: 375,
      },
    ]}
  />
);

// ============================================================================
// LAS VEGAS GP 2026 CLASH SEQUENCE (125.0s -> 143.0s = 540 frames @ 30fps)
// ============================================================================
const SceneVegasClash: React.FC = () => (
  <PhotoSequenceScene
    badge="GP DE LAS VEGAS 2026 • VOLTA 37 • CURVA 7"
    headline="O GOLPE DE MISERICÓRDIA: COLISÃO EM LAS VEGAS"
    beats={[
      {
        src: 'ep05_assets/veg_gp.jpg',
        caption: 'TOQUE RODA COM RODA • HAMILTON RODA E CAI PARA 10º',
        credit: 'Imagem: F1 / Grande Prêmio (Las Vegas 2026)',
        angle: 0.6,
        startFrame: 0,
      },
      {
        src: 'ep05_assets/veg_sw.jpg',
        caption: 'LECLERC PUNIDO EM 10 SEGUNDOS PELOS COMISSÁRIOS DA FIA',
        credit: 'Foto: Speedweek / GP de Las Vegas 2026',
        angle: -0.7,
        startFrame: 195,
      },
      {
        src: 'ep05_assets/veg_cna.jpg',
        caption: 'VASSEUR PERDE A CALMA: "INACEITÁVEL E FALTA DE RESPEITO"',
        credit: 'Foto: Reuters / Imprensa Internacional',
        angle: 0.5,
        startFrame: 360,
      },
    ]}
  />
);

// ============================================================================
// SYNCED TIMELINE ACT 1 (195.8s -> 213.5s = 531 frames)
// 196.5s (frame 21): Domenicali | 208.5s (frame 381): "oito meses" (Mattiacci)!
// ============================================================================
const TimelineAct01Sync: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pf = posterizeFrame(frame, 18);
  const lineProg = interpolate(pf, [10, 420], [0.15, 1.0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const cardPop = spring({ frame: Math.max(0, pf - 12), fps, config: { damping: 14, stiffness: 150 } });
  // Mattiacci card ONLY pops at frame 355 (~11.8s into clip = 207.6s, exact moment narrator mentions "executivo de carros de rua / 8 meses"!)
  const mattiPop = spring({ frame: Math.max(0, pf - 355), fps, config: { damping: 13, stiffness: 170 } });
  const cam = computeVoxCamera(pf, 531, 1.0, 1.05, 10, -28, 0, -6);

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <DarkBg />
      <AbsoluteFill style={{ transform: `scale(${cam.scale}) translate(${cam.x}px, ${cam.y}px)` }}>
        <div style={{ position: 'absolute', top: 56, left: 90 }}>
          <div style={{ fontFamily: FONT_MONO, fontSize: 24, color: VOX_YELLOW, fontWeight: 900, letterSpacing: 3 }}>
            LINHA DO TEMPO • A PORTA GIRATÓRIA DE MARANELLO
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 70, color: '#FFF', marginTop: 4 }}>
            ATO 1: O ÚLTIMO TÍTULO E A QUEDA (2008–2014)
          </div>
        </div>

        <svg viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          <line x1="120" y1="840" x2="1800" y2="840" stroke="rgba(255,255,255,0.18)" strokeWidth="10" strokeLinecap="round" />
          <line x1="120" y1="840" x2={120 + 1680 * lineProg} y2="840" stroke={FERRARI_RED} strokeWidth="12" strokeLinecap="round" />
          <circle cx="280" cy="840" r="22" fill={VOX_YELLOW} stroke={INK} strokeWidth="6" />
          <text x="232" y="905" fill={VOX_YELLOW} fontSize="34" fontFamily="monospace" fontWeight="900">2008</text>
          <circle cx="1180" cy="840" r={pf > 240 ? 22 : 0} fill={FERRARI_RED} stroke="#FFF" strokeWidth="6" />
          <text x="1132" y="905" fill="#FFF" fontSize="34" fontFamily="monospace" fontWeight="900" opacity={pf > 240 ? 1 : 0.2}>2014</text>
          <circle cx="1580" cy="840" r={pf > 355 ? 20 : 0} fill="#94A3B8" stroke="#FFF" strokeWidth="5" />
          <text x="1485" y="905" fill="#CBD5E1" fontSize="28" fontFamily="monospace" fontWeight="900" opacity={pf > 355 ? 1 : 0.2}>NOV 2014</text>
        </svg>

        <div
          style={{
            position: 'absolute',
            left: 140,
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
          <Img src={staticFile('ep05_assets/stefano_domenicali.jpg')} style={{ width: 290, height: 390, objectFit: 'cover', objectPosition: '50% 15%' }} />
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
            <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 900, color: FERRARI_RED }}>CHEFE #1 • 2008–2014</div>
            <div style={{ fontFamily: FONT_HEAD, fontSize: 56, color: INK, lineHeight: 0.98, marginTop: 8 }}>STEFANO DOMENICALI</div>
            <div style={{ fontFamily: FONT_BODY, fontSize: 26, fontWeight: 700, color: '#334155', marginTop: 16, lineHeight: 1.4 }}>
              • Último título de Construtores (2008)<br />
              • 6 anos batendo na trave<br />
              • Saiu desgastado em 2014
            </div>
          </div>
        </div>

        <div
          style={{
            position: 'absolute',
            right: 110,
            top: 300,
            width: 640,
            backgroundColor: 'rgba(15,17,24,0.95)',
            borderLeft: `10px solid ${FERRARI_RED}`,
            padding: '32px 36px',
            boxShadow: '0 24px 60px rgba(0,0,0,0.75)',
            transform: `translateY(${interpolate(mattiPop, [0, 1], [65, 0])}px)`,
            opacity: mattiPop,
          }}
        >
          <div style={{ fontFamily: FONT_MONO, fontSize: 24, fontWeight: 900, color: VOX_YELLOW }}>CHEFE #2 • ABR–NOV 2014</div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 60, color: '#FFF', marginTop: 8 }}>APENAS 8 MESES</div>
          <div style={{ fontFamily: FONT_BODY, fontSize: 28, fontWeight: 700, color: '#CBD5E1', marginTop: 14, lineHeight: 1.4 }}>
            Executivo de carros de rua assumiu no desespero e foi trocado no mesmo ano.
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ============================================================================
// SYNCED TIMELINE ACT 2 (213.5s -> 235.5s = 660 frames)
// 214.28s (frame 23): Arrivabene | 224.12s (frame 318): Mattia Binotto!
// ============================================================================
const TimelineAct02Sync: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pf = posterizeFrame(frame, 18);
  const lineProg = interpolate(pf, [10, 480], [0.1, 1.0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const c1 = spring({ frame: Math.max(0, pf - 12), fps, config: { damping: 14, stiffness: 150 } });
  const stamp1 = spring({ frame: Math.max(0, pf - 165), fps, config: { damping: 11, stiffness: 210 } });
  // Binotto ONLY enters at frame 305 (~10.1s into clip = 223.6s, exact moment narrator says "Mattia Binotto" at 224.12s!)
  const c2 = spring({ frame: Math.max(0, pf - 305), fps, config: { damping: 14, stiffness: 150 } });
  const stamp2 = spring({ frame: Math.max(0, pf - 495), fps, config: { damping: 11, stiffness: 210 } });
  const cam = computeVoxCamera(pf, 660, 1.01, 1.04, 18, -24, 0, -4);

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <DarkBg />
      <AbsoluteFill style={{ transform: `scale(${cam.scale}) translate(${cam.x}px, ${cam.y}px)` }}>
        <div style={{ position: 'absolute', top: 52, left: 90 }}>
          <div style={{ fontFamily: FONT_MONO, fontSize: 24, color: VOX_YELLOW, fontWeight: 900, letterSpacing: 3 }}>
            LINHA DO TEMPO • A GUERRA INTERNA (2014–2022)
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 70, color: '#FFF', marginTop: 4 }}>
            ATO 2: DOIS CHEFES TRITURADOS EM SEQUÊNCIA
          </div>
        </div>

        <svg viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
          <line x1="120" y1="860" x2="1800" y2="860" stroke="rgba(255,255,255,0.18)" strokeWidth="10" />
          <line x1="120" y1="860" x2={120 + 1680 * lineProg} y2="860" stroke={FERRARI_RED} strokeWidth="12" />
          <circle cx="480" cy="860" r="22" fill={FERRARI_RED} stroke="#FFF" strokeWidth="6" />
          <text x="395" y="925" fill={VOX_YELLOW} fontSize="30" fontFamily="monospace" fontWeight="900">2014–2019</text>
          <circle cx="1420" cy="860" r={pf > 305 ? 22 : 0} fill={FERRARI_RED} stroke="#FFF" strokeWidth="6" />
          <text x="1335" y="925" fill={VOX_YELLOW} fontSize="30" fontFamily="monospace" fontWeight="900" opacity={pf > 305 ? 1 : 0.2}>2019–2022</text>
        </svg>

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
              • Derrubado em guerra política interna
            </div>
          </div>
        </div>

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

export const EP05VoxSyncV3: React.FC<EP05VoxSyncV3Props> = ({ sceneId }) => {
  switch (sceneId) {
    case 'v3_seq_mexico_clash':
      return <SceneMexicoClash />;
    case 'v3_seq_vegas_clash':
      return <SceneVegasClash />;
    case 'v3_tl_01_domenicali_sync':
      return <TimelineAct01Sync />;
    case 'v3_tl_02_arrivabene_binotto_sync':
      return <TimelineAct02Sync />;
  }
};
