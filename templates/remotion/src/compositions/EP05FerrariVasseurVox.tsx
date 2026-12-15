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

export type EP05SceneId =
  | 'f01_vox_paper_vasseur_out'
  | 'f02_cookbook_bigwords_18anos'
  | 'f03_vox_vasseur_record'
  | 'f04_vox_hamilton_vs_leclerc'
  | 'f05_cookbook_gridmat_6chefes'
  | 'f06_vox_todt_vs_modern'
  | 'f07_vox_horner_veto'
  | 'f08_cookbook_imagepop_sucessores'
  | 'f09_cookbook_titlestack_estabilidade'
  | 'f10_vox_cta_ferrari';

export interface EP05FerrariVasseurVoxProps {
  sceneId: EP05SceneId;
}

const FONT_HEAD = "'Anton', 'Impact', 'Arial Black', sans-serif";
const FONT_BODY = "'Inter', 'Helvetica Neue', Arial, sans-serif";
const FONT_MONO = "'JetBrains Mono', 'Courier New', monospace";

const VOX_YELLOW = '#F7DF1E';
const FERRARI_RED = '#E10600';
const EMERALD = '#10B981';
const INK = '#0D0E12';
const PAPER_CREAM = '#F4EFE4';

const KraftBg: React.FC<{ dark?: boolean }> = ({ dark = false }) => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const wx = wiggle1D(pf, 13, 4);
  const wy = wiggle1D(pf, 27, 3);
  return (
    <AbsoluteFill style={{ backgroundColor: dark ? '#101116' : '#181613', overflow: 'hidden' }}>
      <Img
        src={staticFile(dark ? 'vox_assets/vox_dark_dollar_paper.jpg' : 'vox_assets/vox_kraft_paper_wall.jpg')}
        style={{
          width: '108%',
          height: '108%',
          objectFit: 'cover',
          opacity: dark ? 0.34 : 0.30,
          transform: `translate(${-40 + wx}px, ${-30 + wy}px) scale(1.04)`,
          filter: dark ? 'contrast(1.15) saturate(0.65)' : 'contrast(1.08) brightness(0.65)',
        }}
      />
      <AbsoluteFill
        style={{
          background:
            'radial-gradient(circle at 50% 45%, rgba(16,17,22,0.12) 0%, rgba(8,9,12,0.80) 100%)',
        }}
      />
    </AbsoluteFill>
  );
};

// f01: VOX Paper Hook (14 DEZ 2026 — VASSEUR PEDE DEMISSÃO)
const Scene01VasseurOut: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pf = posterizeFrame(frame, 18);
  const tear = spring({ frame: pf, fps, config: { damping: 14, stiffness: 150 } });
  const bounce = inertialBounce(frame, 10, 40);
  const cam = computeVoxCamera(pf, 120, 1.0, 1.06, 0, -14, 0, -8);

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <KraftBg dark />
      <AbsoluteFill style={{ transform: `scale(${cam.scale}) translate(${cam.x}px, ${cam.y}px)` }}>
        <div
          style={{
            position: 'absolute',
            right: 90,
            top: 95,
            width: 540,
            height: 750,
            backgroundColor: PAPER_CREAM,
            padding: 18,
            boxShadow: '0 26px 70px rgba(0,0,0,0.75)',
            transform: `rotate(${interpolate(tear, [0, 1], [10, 2.2])}deg) translateY(${interpolate(tear, [0, 1], [75, 0])}px)`,
          }}
        >
          <Img
            src={staticFile('ep05_assets/frederic_vasseur.jpg')}
            style={{ width: '100%', height: 630, objectFit: 'cover', objectPosition: '50% 15%', filter: 'contrast(1.08) saturate(0.75)' }}
          />
          <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 900, color: INK, marginTop: 14 }}>
            MARANELLO • 14 DEZ 2026 • DEMISSÃO
          </div>
        </div>

        <div style={{ position: 'absolute', left: 95, top: 210, maxWidth: 1080, transform: `scale(${0.86 + 0.14 * bounce})` }}>
          <div
            style={{
              display: 'inline-block',
              backgroundColor: VOX_YELLOW,
              color: INK,
              fontFamily: FONT_MONO,
              fontWeight: 900,
              fontSize: 28,
              padding: '10px 26px',
              letterSpacing: 3,
              transform: 'rotate(-1.6deg)',
              marginBottom: 24,
            }}
          >
            COMUNICADO OFICIAL • SCUDERIA FERRARI
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 138, lineHeight: 0.96, color: '#FFFFFF', letterSpacing: 2, whiteSpace: 'nowrap' }}>
            VASSEUR CAIU
          </div>
          <div
            style={{
              marginTop: 24,
              fontFamily: FONT_BODY,
              fontWeight: 800,
              fontSize: 40,
              color: '#FFF',
              backgroundColor: FERRARI_RED,
              padding: '14px 28px',
              display: 'inline-block',
            }}
          >
            6º CHEFE EM 18 ANOS SEM TÍTULO
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// f02: Naomi Cookbook /bigwords (18 ANOS • 6 CHEFES • 0 TÍTULOS)
const Scene02BigWords18Anos: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 12);
  const items = [
    { num: '18', label: 'ANOS SEM TÍTULO', color: VOX_YELLOW },
    { num: '6', label: 'CHEFES NO COMANDO', color: '#FFFFFF' },
    { num: '0', label: 'TAÇAS DESDE 2008', color: FERRARI_RED },
  ];
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
      <KraftBg dark />
      <div style={{ display: 'flex', gap: 46, zIndex: 2 }}>
        {items.map((it, idx) => {
          const show = pf >= idx * 8;
          return (
            <div
              key={it.label}
              style={{
                width: 500,
                backgroundColor: 'rgba(15,17,24,0.92)',
                borderTop: `12px solid ${it.color}`,
                padding: '54px 36px',
                textAlign: 'center',
                boxShadow: '0 24px 60px rgba(0,0,0,0.8)',
                opacity: show ? 1 : 0,
                transform: `translateY(${show ? 0 : 40}px)`,
              }}
            >
              <div style={{ fontFamily: FONT_HEAD, fontSize: 170, color: it.color, lineHeight: 0.92 }}>{it.num}</div>
              <div style={{ fontFamily: FONT_MONO, fontSize: 30, fontWeight: 800, color: '#E2E8F0', marginTop: 22, letterSpacing: 2 }}>
                {it.label}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// f03: VOX Dossier — Balanço dos 4 anos de Vasseur (2023–2026)
const Scene03VasseurRecord: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const { fps } = useVideoConfig();
  const pop = spring({ frame: pf, fps, config: { damping: 14, stiffness: 160 } });
  const rows = [
    { k: 'VITÓRIAS EM GRANDES PRÊMIOS (2023–2026)', v: '8 VITÓRIAS' },
    { k: 'CONSTRUTORES (2024 E 2026)', v: '2x VICE-CAMPEÃO' },
    { k: 'TÍTULOS MUNDIAIS NA GESTÃO', v: 'ZERO' },
  ];
  return (
    <AbsoluteFill>
      <KraftBg />
      <div
        style={{
          position: 'absolute',
          inset: '85px 110px',
          backgroundColor: PAPER_CREAM,
          padding: '44px 56px',
          boxShadow: '0 30px 90px rgba(0,0,0,0.75)',
          transform: `scale(${0.94 + 0.06 * pop}) rotate(-0.5deg)`,
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: `6px solid ${INK}`, paddingBottom: 20 }}>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 52, color: INK, letterSpacing: 1, whiteSpace: 'nowrap' }}>
            BALANÇO FRÉDÉRIC VASSEUR • 2023–2026
          </div>
          <div style={{ backgroundColor: FERRARI_RED, color: '#FFF', fontFamily: FONT_MONO, fontSize: 24, fontWeight: 900, padding: '10px 20px', whiteSpace: 'nowrap' }}>
            ENCERRADO
          </div>
        </div>
        <div style={{ marginTop: 40, display: 'flex', flexDirection: 'column', gap: 26 }}>
          {rows.map((r, i) => {
            const p = spring({ frame: Math.max(0, pf - i * 10), fps, config: { damping: 16, stiffness: 180 } });
            return (
              <div
                key={r.k}
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  backgroundColor: i === 2 ? '#FEE2E2' : i === 1 ? VOX_YELLOW : '#E8E0CE',
                  padding: '28px 34px',
                  borderLeft: `12px solid ${i === 2 ? FERRARI_RED : INK}`,
                  transform: `translateX(${interpolate(p, [0, 1], [-70, 0])}px)`,
                  opacity: p,
                }}
              >
                <div style={{ fontFamily: FONT_BODY, fontSize: 30, fontWeight: 800, color: INK }}>{r.k}</div>
                <div style={{ fontFamily: FONT_HEAD, fontSize: 60, color: i === 2 ? FERRARI_RED : INK, whiteSpace: 'nowrap' }}>{r.v}</div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// f04: VOX Split Confrontation — HAMILTON (5º, 283 pts) vs LECLERC (6º, 262 pts)
const Scene04HamiltonVsLeclerc: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const { fps } = useVideoConfig();
  const s = spring({ frame: pf, fps, config: { damping: 15, stiffness: 160 } });
  return (
    <AbsoluteFill>
      <KraftBg dark />
      <div style={{ position: 'absolute', top: 56, left: 0, right: 0, textAlign: 'center' }}>
        <div style={{ display: 'inline-block', backgroundColor: FERRARI_RED, color: '#FFF', fontFamily: FONT_MONO, fontSize: 26, fontWeight: 900, padding: '8px 26px', letterSpacing: 3 }}>
          TEMPORADA 2026 • COLISÕES NO MÉXICO E LAS VEGAS
        </div>
      </div>
      <div style={{ position: 'absolute', inset: '145px 95px 85px 95px', display: 'flex', gap: 44 }}>
        <div style={{ flex: 1, backgroundColor: 'rgba(20,22,28,0.94)', borderTop: `12px solid ${VOX_YELLOW}`, padding: 36, transform: `translateX(${interpolate(s, [0, 1], [-70, 0])}px)`, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <Img src={staticFile('ep05_assets/lewis_hamilton.jpg')} style={{ width: 320, height: 380, objectFit: 'cover', objectPosition: '50% 15%', border: `6px solid ${VOX_YELLOW}` }} />
          <div style={{ fontFamily: FONT_HEAD, fontSize: 64, color: '#FFF', marginTop: 22 }}>LEWIS HAMILTON</div>
          <div style={{ fontFamily: FONT_MONO, fontSize: 34, fontWeight: 900, color: VOX_YELLOW, marginTop: 8 }}>5º NO MUNDIAL • 283 PTS</div>
          <div style={{ fontFamily: FONT_BODY, fontSize: 28, color: '#CBD5E1', marginTop: 14, textAlign: 'center' }}>Vitória em Barcelona 2026 • Pole no México</div>
        </div>
        <div style={{ flex: 1, backgroundColor: 'rgba(26,12,14,0.94)', borderTop: `12px solid ${FERRARI_RED}`, padding: 36, transform: `translateX(${interpolate(s, [0, 1], [70, 0])}px)`, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <Img src={staticFile('ep05_assets/charles_leclerc.jpg')} style={{ width: 320, height: 380, objectFit: 'cover', objectPosition: '50% 15%', border: `6px solid ${FERRARI_RED}` }} />
          <div style={{ fontFamily: FONT_HEAD, fontSize: 64, color: '#FFF', marginTop: 22 }}>CHARLES LECLERC</div>
          <div style={{ fontFamily: FONT_MONO, fontSize: 34, fontWeight: 900, color: FERRARI_RED, marginTop: 8 }}>6º NO MUNDIAL • 262 PTS</div>
          <div style={{ fontFamily: FONT_BODY, fontSize: 28, color: '#CBD5E1', marginTop: 14, textAlign: 'center' }}>Punição de 5s no México • Toque em Las Vegas</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// f05: Naomi Cookbook /gridmat — A PORTA GIRATÓRIA DA FERRARI (2008–2026)
const Scene05GridMat6Chefes: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const bosses = [
    { src: 'ep05_assets/stefano_domenicali.jpg', name: 'DOMENICALI', yrs: '2008–2014' },
    { src: 'ep05_assets/maurizio_arrivabene.jpg', name: 'ARRIVABENE', yrs: '2014–2019' },
    { src: 'ep05_assets/mattia_binotto.jpg', name: 'BINOTTO', yrs: '2019–2022' },
    { src: 'ep05_assets/frederic_vasseur.jpg', name: 'VASSEUR', yrs: '2023–2026' },
  ];
  return (
    <AbsoluteFill style={{ backgroundColor: PAPER_CREAM, padding: 50 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <div style={{ fontFamily: FONT_HEAD, fontSize: 66, color: INK, letterSpacing: 1 }}>A PORTA GIRATÓRIA DE MARANELLO</div>
        <div style={{ backgroundColor: FERRARI_RED, color: '#FFF', fontFamily: FONT_MONO, fontSize: 28, fontWeight: 900, padding: '8px 22px' }}>2008 → 2026</div>
      </div>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr 1fr', gap: 24, flex: 1 }}>
        {bosses.map((b, i) => {
          const op = interpolate(pf, [i * 7, i * 7 + 10], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
          return (
            <div key={b.name} style={{ backgroundColor: '#FFF', padding: 14, boxShadow: '0 14px 36px rgba(0,0,0,0.22)', opacity: op, display: 'flex', flexDirection: 'column' }}>
              <Img src={staticFile(b.src)} style={{ width: '100%', flex: 1, objectFit: 'cover', objectPosition: '50% 15%', filter: 'grayscale(30%)' }} />
              <div style={{ fontFamily: FONT_HEAD, fontSize: 36, color: INK, marginTop: 12, textAlign: 'center' }}>{b.name}</div>
              <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 900, color: FERRARI_RED, textAlign: 'center' }}>{b.yrs}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// f06: VOX Timeline — JEAN TODT (14 ANOS = DINASTIA) vs ERA MODERNA
const Scene06TodtVsModern: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const w = interpolate(pf, [6, 65], [0, 100], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill>
      <KraftBg dark />
      <div style={{ position: 'absolute', top: 72, left: 100, right: 100 }}>
        <div style={{ fontFamily: FONT_MONO, fontSize: 26, color: VOX_YELLOW, fontWeight: 800, letterSpacing: 3 }}>
          O ÚNICO MODELO QUE FUNCIONOU EM MARANELLO
        </div>
        <div style={{ fontFamily: FONT_HEAD, fontSize: 62, color: '#FFF', marginTop: 6, whiteSpace: 'nowrap' }}>
          JEAN TODT TEVE 14 ANOS DE PODER ABSOLUTO
        </div>
      </div>
      <div style={{ position: 'absolute', top: 300, left: 110, right: 110, display: 'flex', alignItems: 'center', gap: 46 }}>
        <div style={{ width: 340, backgroundColor: PAPER_CREAM, padding: 14, transform: 'rotate(-2deg)' }}>
          <Img src={staticFile('ep05_assets/jean_todt.jpg')} style={{ width: '100%', height: 390, objectFit: 'cover', objectPosition: '50% 15%' }} />
          <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 900, color: INK, marginTop: 10, textAlign: 'center' }}>JEAN TODT • 1993–2007</div>
        </div>
        <div style={{ flex: 1 }}>
          <div style={{ height: 18, backgroundColor: '#1E293B', borderRadius: 9, overflow: 'hidden' }}>
            <div style={{ width: `${w}%`, height: '100%', backgroundColor: EMERALD }} />
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 22, fontFamily: FONT_HEAD, fontSize: 44, color: VOX_YELLOW }}>
            <span>1993</span>
            <span>2000–2004</span>
            <span style={{ color: EMERALD }}>2007 • ÚLTIMO TÍTULO</span>
          </div>
          <div style={{ marginTop: 32, fontFamily: FONT_BODY, fontSize: 32, color: '#E2E8F0', fontWeight: 700, lineHeight: 1.45 }}>
            Todt blindou a fábrica da política italiana e esperou 5 anos até levantar o primeiro mundial com Schumacher.
          </div>
        </div>
        <div style={{ width: 410, backgroundColor: PAPER_CREAM, padding: 14, transform: 'rotate(2deg)' }}>
          <Img src={staticFile('ep05_assets/ferrari_f2004.jpg')} style={{ width: '100%', height: 390, objectFit: 'cover' }} />
          <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 900, color: INK, marginTop: 10, textAlign: 'center' }}>FERRARI F2004 • ERA TODT</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// f07: VOX Veto — POR QUE A FERRARI DESCARTOU CHRISTIAN HORNER
const Scene07HornerVeto: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const { fps } = useVideoConfig();
  const s = spring({ frame: pf, fps, config: { damping: 14, stiffness: 160 } });
  const stamp = spring({ frame: Math.max(0, pf - 16), fps, config: { damping: 12, stiffness: 200 } });
  return (
    <AbsoluteFill>
      <KraftBg dark />
      <div style={{ position: 'absolute', top: 68, left: 100 }}>
        <div style={{ backgroundColor: VOX_YELLOW, color: INK, fontFamily: FONT_MONO, fontSize: 26, fontWeight: 900, padding: '8px 22px', display: 'inline-block' }}>
          BASTIDORES • MOTORSPORT.COM ITÁLIA
        </div>
        <div style={{ fontFamily: FONT_HEAD, fontSize: 64, color: '#FFF', marginTop: 12, whiteSpace: 'nowrap' }}>
          POR QUE MARANELLO DESCARTOU HORNER
        </div>
      </div>
      <div style={{ position: 'absolute', top: 290, left: 110, right: 110, display: 'flex', gap: 50, alignItems: 'center' }}>
        <div style={{ position: 'relative', width: 420, backgroundColor: PAPER_CREAM, padding: 16, transform: `scale(${s}) rotate(-2deg)` }}>
          <Img src={staticFile('ep05_assets/christian_horner.jpg')} style={{ width: '100%', height: 480, objectFit: 'cover', objectPosition: '50% 15%' }} />
          <div
            style={{
              position: 'absolute',
              top: 195,
              left: 20,
              right: 20,
              textAlign: 'center',
              border: `8px solid ${FERRARI_RED}`,
              color: FERRARI_RED,
              backgroundColor: 'rgba(255,255,255,0.92)',
              fontFamily: FONT_HEAD,
              fontSize: 42,
              transform: `rotate(-8deg) scale(${stamp})`,
              padding: '6px 0',
              whiteSpace: 'nowrap',
            }}
          >
            DESCARTADO
          </div>
          <div style={{ fontFamily: FONT_MONO, fontSize: 24, fontWeight: 900, color: INK, marginTop: 12, textAlign: 'center' }}>CHRISTIAN HORNER</div>
        </div>
        <div style={{ flex: 1, backgroundColor: 'rgba(15,17,24,0.92)', borderLeft: `10px solid ${FERRARI_RED}`, padding: '40px 46px' }}>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 56, color: VOX_YELLOW, lineHeight: 1.05 }}>
            CHOQUE DE PODER COM JOHN ELKANN
          </div>
          <div style={{ fontFamily: FONT_BODY, fontSize: 33, color: '#F1F5F9', fontWeight: 700, marginTop: 26, lineHeight: 1.55 }}>
            • Exige autonomia total e participação societária<br />
            • Cúpula da Ferrari recusa entregar carta branca<br />
            • Histórico explosivo de rivalidade com Hamilton
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// f08: Naomi Cookbook /imagepop — OS CANDIDATOS REAIS (LE MANS 499P + ANDREA STELLA)
const Scene08Sucessores: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const { fps } = useVideoConfig();
  const p1 = spring({ frame: pf, fps, config: { damping: 14, stiffness: 170 } });
  const p2 = spring({ frame: Math.max(0, pf - 10), fps, config: { damping: 14, stiffness: 170 } });
  return (
    <AbsoluteFill>
      <KraftBg />
      <div style={{ position: 'absolute', top: 68, left: 100 }}>
        <div style={{ backgroundColor: FERRARI_RED, color: '#FFF', fontFamily: FONT_MONO, fontSize: 26, fontWeight: 900, padding: '8px 22px', display: 'inline-block' }}>
          QUEM ASSUME ANTES DO BAHREIN 2027?
        </div>
        <div style={{ fontFamily: FONT_HEAD, fontSize: 74, color: '#FFF', marginTop: 12, whiteSpace: 'nowrap' }}>
          OS NOMES NO RADAR DE MARANELLO
        </div>
      </div>
      <div style={{ position: 'absolute', top: 295, left: 100, right: 100, display: 'flex', gap: 40 }}>
        <div style={{ flex: 1, backgroundColor: PAPER_CREAM, padding: 16, transform: `scale(${p1}) rotate(-1.2deg)`, boxShadow: '0 22px 60px rgba(0,0,0,0.75)' }}>
          <Img src={staticFile('ep05_assets/ferrari_499p_lemans.jpg')} style={{ width: '100%', height: 390, objectFit: 'cover' }} />
          <div style={{ fontFamily: FONT_HEAD, fontSize: 44, color: INK, marginTop: 16 }}>SOLUÇÃO INTERNA • WEC</div>
          <div style={{ fontFamily: FONT_BODY, fontSize: 26, fontWeight: 700, color: '#374151', marginTop: 8 }}>
            Liderança da Ferrari tricampeã em Le Mans (2023–2025) ou ex-diretores formados na casa.
          </div>
        </div>
        <div style={{ flex: 1, backgroundColor: PAPER_CREAM, padding: 16, transform: `scale(${p2}) rotate(1.2deg)`, boxShadow: '0 22px 60px rgba(0,0,0,0.75)' }}>
          <Img src={staticFile('ep05_assets/andrea_stella.jpg')} style={{ width: '100%', height: 390, objectFit: 'cover', objectPosition: '50% 15%' }} />
          <div style={{ fontFamily: FONT_HEAD, fontSize: 44, color: INK, marginTop: 16 }}>ANDREA STELLA • MCLAREN</div>
          <div style={{ fontFamily: FONT_BODY, fontSize: 26, fontWeight: 700, color: '#374151', marginTop: 8 }}>
            Ex-Ferrari (2000–2014) e chefe campeão — mas blindado por contrato longo na McLaren.
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// f09: Naomi Cookbook /titlestack — ESTABILIDADE GANHA CAMPEONATOS
const Scene09Estabilidade: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const { fps } = useVideoConfig();
  const s = spring({ frame: pf, fps, config: { damping: 14, stiffness: 160 } });
  const bars = [
    { team: 'RED BULL (HORNER)', yrs: '20 ANOS', w: 96, col: '#3B82F6' },
    { team: 'FERRARI (JEAN TODT)', yrs: '14 ANOS', w: 72, col: EMERALD },
    { team: 'MERCEDES (ERA WOLFF)', yrs: '13+ ANOS', w: 68, col: '#00D2BE' },
    { team: 'FERRARI PÓS-2008 (MÉDIA)', yrs: '3,5 ANOS', w: 20, col: FERRARI_RED },
  ];
  return (
    <AbsoluteFill>
      <KraftBg dark />
      <div style={{ position: 'absolute', top: 75, left: 100, right: 100 }}>
        <div style={{ fontFamily: FONT_MONO, fontSize: 26, color: VOX_YELLOW, fontWeight: 900, letterSpacing: 3 }}>
          A FÓRMULA DAS DINASTIAS NA F1 MODERNA
        </div>
        <div style={{ fontFamily: FONT_HEAD, fontSize: 76, color: '#FFF', marginTop: 8, whiteSpace: 'nowrap' }}>
          ESTABILIDADE vs. PORTA GIRATÓRIA
        </div>
      </div>
      <div style={{ position: 'absolute', top: 295, left: 100, right: 100, display: 'flex', flexDirection: 'column', gap: 34 }}>
        {bars.map((b, i) => {
          const p = spring({ frame: Math.max(0, pf - i * 8), fps, config: { damping: 16, stiffness: 150 } });
          return (
            <div key={b.team} style={{ transform: `scale(${0.96 + 0.04 * s})` }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: FONT_MONO, fontSize: 28, fontWeight: 900, color: '#F8FAFC', marginBottom: 10 }}>
                <span>{b.team}</span>
                <span style={{ color: b.col }}>{b.yrs}</span>
              </div>
              <div style={{ height: 42, backgroundColor: 'rgba(30,41,59,0.85)', borderRadius: 8, overflow: 'hidden' }}>
                <div style={{ width: `${b.w * p}%`, height: '100%', backgroundColor: b.col }} />
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// f10: VOX Climax & Clean CTA
const Scene10CtaFerrari: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const { fps } = useVideoConfig();
  const s = spring({ frame: pf, fps, config: { damping: 14, stiffness: 160 } });
  return (
    <AbsoluteFill>
      <KraftBg dark />
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', padding: 100 }}>
        <div
          style={{
            backgroundColor: 'rgba(12,14,20,0.92)',
            borderTop: `14px solid ${FERRARI_RED}`,
            borderBottom: `10px solid ${VOX_YELLOW}`,
            padding: '62px 80px',
            textAlign: 'center',
            maxWidth: 1520,
            transform: `scale(${0.9 + 0.1 * s})`,
            boxShadow: '0 30px 90px rgba(0,0,0,0.85)',
          }}
        >
          <div style={{ fontFamily: FONT_MONO, fontSize: 28, color: VOX_YELLOW, fontWeight: 900, letterSpacing: 4 }}>
            SOB A VISEIRA • DEBATE NOS COMENTÁRIOS
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 92, color: '#FFFFFF', lineHeight: 1.04, marginTop: 22 }}>
            A FERRARI ERROU AO DESCARTAR HORNER?
          </div>
          <div style={{ fontFamily: FONT_BODY, fontSize: 36, color: '#CBD5E1', fontWeight: 700, marginTop: 30 }}>
            Inscreva-se no canal para o próximo dossiê real da Fórmula 1.
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const EP05FerrariVasseurVox: React.FC<EP05FerrariVasseurVoxProps> = ({ sceneId }) => {
  switch (sceneId) {
    case 'f01_vox_paper_vasseur_out':
      return <Scene01VasseurOut />;
    case 'f02_cookbook_bigwords_18anos':
      return <Scene02BigWords18Anos />;
    case 'f03_vox_vasseur_record':
      return <Scene03VasseurRecord />;
    case 'f04_vox_hamilton_vs_leclerc':
      return <Scene04HamiltonVsLeclerc />;
    case 'f05_cookbook_gridmat_6chefes':
      return <Scene05GridMat6Chefes />;
    case 'f06_vox_todt_vs_modern':
      return <Scene06TodtVsModern />;
    case 'f07_vox_horner_veto':
      return <Scene07HornerVeto />;
    case 'f08_cookbook_imagepop_sucessores':
      return <Scene08Sucessores />;
    case 'f09_cookbook_titlestack_estabilidade':
      return <Scene09Estabilidade />;
    case 'f10_vox_cta_ferrari':
      return <Scene10CtaFerrari />;
  }
};
