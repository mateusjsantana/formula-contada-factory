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

export type EP04SceneId =
  | 'h01_vox_paper_7bi'
  | 'h02_cookbook_titlestack_100m'
  | 'h03_vox_nyse_shock'
  | 'h04_vox_dossier_880m'
  | 'h05_cookbook_bigwords_records'
  | 'h06_vox_contract_split'
  | 'h07_cookbook_gridmat_ferrari'
  | 'h08_vox_schumacher_timeline'
  | 'h09_cookbook_imagepop_hollywood'
  | 'h10_vox_garage_unfold'
  | 'h11_cookbook_printcutaway_stevenage'
  | 'h12_vox_cta_climax';

export interface EP04HamiltonVoxProps {
  sceneId: EP04SceneId;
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
  const wx = wiggle1D(pf, 11, 4);
  const wy = wiggle1D(pf, 29, 3);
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
            'radial-gradient(circle at 50% 45%, rgba(16,17,22,0.12) 0%, rgba(8,9,12,0.78) 100%)',
        }}
      />
    </AbsoluteFill>
  );
};

// h01: VOX Paper Tear Hook (+US$ 7 BILHÕES EM 1 DIA)
const Scene01Paper7Bi: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pf = posterizeFrame(frame, 18);
  const tear = spring({ frame: pf, fps, config: { damping: 14, stiffness: 150 } });
  const bounce = inertialBounce(frame, 10, 42);
  const cam = computeVoxCamera(pf, 120, 1.0, 1.07, 0, -18, 0, -10);

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <KraftBg dark />
      <AbsoluteFill
        style={{
          transform: `scale(${cam.scale}) translate(${cam.x}px, ${cam.y}px)`,
          justifyContent: 'center',
          alignItems: 'center',
        }}
      >
        <div
          style={{
            position: 'absolute',
            right: 90,
            top: 90,
            width: 560,
            height: 760,
            backgroundColor: PAPER_CREAM,
            padding: 18,
            boxShadow: '0 26px 70px rgba(0,0,0,0.72)',
            transform: `rotate(${interpolate(tear, [0, 1], [10, 2.5])}deg) translateY(${interpolate(tear, [0, 1], [80, 0])}px)`,
          }}
        >
          <Img
            src={staticFile('ep04_assets/lewis_hamilton.jpg')}
            style={{ width: '100%', height: 640, objectFit: 'cover', objectPosition: '50% 15%' }}
          />
          <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 700, color: INK, marginTop: 14 }}>
            ARQUIVO NYSE • 01 FEV 2024 • FERRARI (RACE)
          </div>
        </div>

        <div
          style={{
            position: 'absolute',
            left: 95,
            top: 210,
            maxWidth: 1040,
            transform: `scale(${0.86 + 0.14 * bounce})`,
          }}
        >
          <div
            style={{
              display: 'inline-block',
              backgroundColor: VOX_YELLOW,
              color: INK,
              fontFamily: FONT_MONO,
              fontWeight: 900,
              fontSize: 30,
              padding: '10px 26px',
              letterSpacing: 3,
              transform: 'rotate(-1.8deg)',
              marginBottom: 24,
            }}
          >
            BOLSA DE NOVA IORQUE • 24 HORAS
          </div>
          <div
            style={{
              fontFamily: FONT_HEAD,
              fontSize: 168,
              lineHeight: 0.94,
              color: '#FFFFFF',
              letterSpacing: 2,
              textShadow: '0 12px 32px rgba(0,0,0,0.85)',
              whiteSpace: 'nowrap',
            }}
          >
            +US$ 7 BILHÕES
          </div>
          <div
            style={{
              marginTop: 22,
              fontFamily: FONT_BODY,
              fontWeight: 800,
              fontSize: 44,
              color: FERRARI_RED,
              backgroundColor: 'rgba(10,11,15,0.84)',
              padding: '14px 28px',
              borderLeft: `10px solid ${FERRARI_RED}`,
              display: 'inline-block',
            }}
          >
            ANTES DE DAR UMA ÚNICA VOLTA NA PISTA
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// h02: Naomi Cookbook /titlestack (US$ 100 MILHÕES — 1º NA HISTÓRIA DA F1)
const Scene02TitleStack100M: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pf = posterizeFrame(frame, 18);
  const s1 = spring({ frame: pf, fps, config: { damping: 15, stiffness: 170 } });
  const s2 = spring({ frame: Math.max(0, pf - 8), fps, config: { damping: 15, stiffness: 170 } });

  return (
    <AbsoluteFill style={{ backgroundColor: '#0E0F14', overflow: 'hidden' }}>
      <KraftBg dark />
      <div
        style={{
          position: 'absolute',
          top: 90,
          left: 0,
          right: 0,
          textAlign: 'center',
          transform: `translateY(${interpolate(s1, [0, 1], [-55, 0])}px)`,
        }}
      >
        <div
          style={{
            display: 'inline-block',
            backgroundColor: FERRARI_RED,
            color: '#FFF',
            fontFamily: FONT_MONO,
            fontSize: 28,
            fontWeight: 800,
            padding: '8px 26px',
            letterSpacing: 3,
            marginBottom: 16,
          }}
        >
          SPORTICO • MARÇO 2026 • MARCO HISTÓRICO
        </div>
        <div
          style={{
            fontFamily: FONT_HEAD,
            fontSize: 112,
            color: VOX_YELLOW,
            letterSpacing: 2,
            whiteSpace: 'nowrap',
            lineHeight: 1.02,
          }}
        >
          US$ 100 MILHÕES / ANO
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          top: 325,
          left: 240,
          right: 240,
          height: 580,
          backgroundColor: PAPER_CREAM,
          padding: 18,
          boxShadow: '0 28px 80px rgba(0,0,0,0.8)',
          transform: `translateY(${interpolate(s2, [0, 1], [110, 0])}px) rotate(-1deg)`,
          display: 'flex',
          gap: 24,
        }}
      >
        <Img
          src={staticFile('ep04_assets/nyse_wall_street.jpg')}
          style={{ width: '58%', height: '100%', objectFit: 'cover' }}
        />
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'center', padding: '12px 16px' }}>
          <div style={{ fontFamily: FONT_MONO, fontSize: 24, fontWeight: 700, color: FERRARI_RED }}>
            1º PILOTO DA HISTÓRIA
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 64, color: INK, lineHeight: 1.0, marginTop: 12 }}>
            PACOTE FERRARI + IMPÉRIO GLOBAL
          </div>
          <div style={{ fontFamily: FONT_BODY, fontSize: 28, fontWeight: 700, color: '#374151', marginTop: 18, lineHeight: 1.35 }}>
            Salário base + bônus + patrocinadores pessoais = recorde absoluto da Fórmula 1.
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// h03: VOX NYSE Stock Surge Chart (US$ 62.4B -> US$ 69.1B+)
const Scene03NyseShock: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const prog = interpolate(pf, [8, 70], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const val = (62.4 + 7.0 * prog).toFixed(1);

  return (
    <AbsoluteFill>
      <KraftBg dark />
      <div style={{ position: 'absolute', top: 75, left: 100, right: 100 }}>
        <div style={{ fontFamily: FONT_MONO, fontSize: 26, color: VOX_YELLOW, fontWeight: 800, letterSpacing: 3 }}>
          FERRARI N.V. (NYSE: RACE) • VALOR DE MERCADO
        </div>
        <div style={{ fontFamily: FONT_HEAD, fontSize: 96, color: '#FFF', marginTop: 8, whiteSpace: 'nowrap' }}>
          DE US$ 62,4 BI PARA US$ {val} BI
        </div>
      </div>

      <svg
        viewBox="0 0 1600 560"
        style={{ position: 'absolute', top: 310, left: 160, width: 1600, height: 560 }}
      >
        <rect x="0" y="0" width="1600" height="560" rx="18" fill="rgba(12,14,20,0.86)" stroke="#334155" strokeWidth="3" />
        {[120, 240, 360, 460].map((y) => (
          <line key={y} x1="80" y1={y} x2="1520" y2={y} stroke="rgba(255,255,255,0.12)" strokeWidth="2" strokeDasharray="8 8" />
        ))}
        <polyline
          fill="none"
          stroke={EMERALD}
          strokeWidth="12"
          strokeLinecap="round"
          strokeLinejoin="round"
          points={`100,440 420,430 680,418 ${680 + 780 * prog},${418 - 310 * prog}`}
        />
        <circle cx={680 + 780 * prog} cy={418 - 310 * prog} r="18" fill={VOX_YELLOW} stroke={INK} strokeWidth="6" />
        <text x="110" y="495" fill="#CBD5E1" fontSize="28" fontFamily="monospace" fontWeight="700">
          31 JAN 2024 • US$ 62,4 BI
        </text>
        <text x="1110" y="95" fill={EMERALD} fontSize="42" fontFamily="Impact, sans-serif" fontWeight="900">
          +10% NO ANÚNCIO
        </text>
      </svg>
    </AbsoluteFill>
  );
};

// h04: VOX Dossier (US$ 880M NA CARREIRA)
const Scene04Dossier880M: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const { fps } = useVideoConfig();
  const pop = spring({ frame: pf, fps, config: { damping: 14, stiffness: 160 } });

  const rows = [
    { k: 'GANHOS ACUMULADOS NA CARREIRA', v: 'US$ 880 MILHÕES+' },
    { k: 'PACOTE ANUAL TOTAL (2025/26)', v: 'US$ 100 MILHÕES' },
    { k: 'PATRIMÔNIO LÍQUIDO ESTIMADO', v: 'R$ 2,5 BILHÕES+' },
  ];

  return (
    <AbsoluteFill>
      <KraftBg />
      <div
        style={{
          position: 'absolute',
          inset: '85px 120px',
          backgroundColor: PAPER_CREAM,
          padding: '48px 60px',
          boxShadow: '0 30px 90px rgba(0,0,0,0.75)',
          transform: `scale(${0.94 + 0.06 * pop}) rotate(-0.6deg)`,
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: `6px solid ${INK}`, paddingBottom: 22 }}>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 78, color: INK, letterSpacing: 2 }}>
            DOSSIÊ FINANCEIRO • LEWIS HAMILTON
          </div>
          <div style={{ backgroundColor: FERRARI_RED, color: '#FFF', fontFamily: FONT_MONO, fontSize: 26, fontWeight: 900, padding: '10px 22px' }}>
            CONFIDENCIAL
          </div>
        </div>

        <div style={{ marginTop: 42, display: 'flex', flexDirection: 'column', gap: 28 }}>
          {rows.map((r, i) => {
            const p = spring({ frame: Math.max(0, pf - i * 10), fps, config: { damping: 16, stiffness: 180 } });
            return (
              <div
                key={r.k}
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  backgroundColor: i === 1 ? VOX_YELLOW : '#E8E0CE',
                  padding: '28px 36px',
                  borderLeft: `12px solid ${i === 1 ? FERRARI_RED : INK}`,
                  transform: `translateX(${interpolate(p, [0, 1], [-80, 0])}px)`,
                  opacity: p,
                }}
              >
                <div style={{ fontFamily: FONT_BODY, fontSize: 32, fontWeight: 800, color: INK }}>{r.k}</div>
                <div style={{ fontFamily: FONT_HEAD, fontSize: 64, color: i === 1 ? FERRARI_RED : INK, whiteSpace: 'nowrap' }}>{r.v}</div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// h05: Naomi Cookbook /bigwords (105 VITÓRIAS • 104 POLES • 202 PÓDIOS)
const Scene05BigWordsRecords: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 12);
  const items = [
    { num: '105', label: 'VITÓRIAS EM GP', color: VOX_YELLOW },
    { num: '104', label: 'POLE POSITIONS', color: '#FFFFFF' },
    { num: '202', label: 'PÓDIOS NA F1', color: FERRARI_RED },
  ];
  return (
    <AbsoluteFill style={{ backgroundColor: '#0B0C10', justifyContent: 'center', alignItems: 'center' }}>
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
              <div style={{ fontFamily: FONT_MONO, fontSize: 32, fontWeight: 800, color: '#E2E8F0', marginTop: 22, letterSpacing: 2 }}>
                {it.label}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// h06: VOX Split Comparison (MERCEDES vs FERRARI — ELKANN & TOTO WOLFF)
const Scene06ContractSplit: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const { fps } = useVideoConfig();
  const s = spring({ frame: pf, fps, config: { damping: 15, stiffness: 160 } });

  return (
    <AbsoluteFill>
      <KraftBg dark />
      <div style={{ position: 'absolute', inset: '75px 90px', display: 'flex', gap: 44 }}>
        <div
          style={{
            flex: 1,
            backgroundColor: 'rgba(18,22,28,0.94)',
            borderTop: '12px solid #00D2BE',
            padding: 36,
            transform: `translateX(${interpolate(s, [0, 1], [-80, 0])}px)`,
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 24 }}>
            <Img
              src={staticFile('ep04_assets/toto_wolff.jpg')}
              style={{ width: 170, height: 210, objectFit: 'cover', objectPosition: '50% 15%', border: '5px solid #00D2BE' }}
            />
            <div>
              <div style={{ fontFamily: FONT_MONO, fontSize: 24, color: '#00D2BE', fontWeight: 800 }}>MERCEDES • TOTO WOLFF</div>
              <div style={{ fontFamily: FONT_HEAD, fontSize: 60, color: '#FFF', lineHeight: 1.0, marginTop: 8 }}>CONTRATO CURTO</div>
            </div>
          </div>
          <div style={{ marginTop: 42, fontFamily: FONT_BODY, fontSize: 34, color: '#CBD5E1', lineHeight: 1.55, fontWeight: 700 }}>
            • Apenas 1 ano + opção<br />
            • Recusou papel de embaixador vitalício<br />
            • Foco na próxima geração da academia
          </div>
        </div>

        <div
          style={{
            flex: 1,
            backgroundColor: 'rgba(26,12,14,0.94)',
            borderTop: `12px solid ${FERRARI_RED}`,
            padding: 36,
            transform: `translateX(${interpolate(s, [0, 1], [80, 0])}px)`,
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 24 }}>
            <Img
              src={staticFile('ep04_assets/john_elkann.jpg')}
              style={{ width: 170, height: 210, objectFit: 'cover', objectPosition: '50% 15%', border: `5px solid ${VOX_YELLOW}` }}
            />
            <div>
              <div style={{ fontFamily: FONT_MONO, fontSize: 24, color: VOX_YELLOW, fontWeight: 800 }}>FERRARI • JOHN ELKANN</div>
              <div style={{ fontFamily: FONT_HEAD, fontSize: 60, color: '#FFF', lineHeight: 1.0, marginTop: 8 }}>PROJETO DE IMPÉRIO</div>
            </div>
          </div>
          <div style={{ marginTop: 42, fontFamily: FONT_BODY, fontSize: 34, color: '#F8FAFC', lineHeight: 1.55, fontWeight: 700 }}>
            • ~US$ 70M / ano na pista<br />
            • Apoio milionário à Mission 44 (Exor)<br />
            • Liberdade total para marcas globais
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// h07: Naomi Cookbook /gridmat (MARANELLO • FIORANO • DUPLA 2025)
const Scene07GridMatFerrari: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const tiles = [
    { src: 'ep04_assets/lewis_hamilton.jpg', cap: 'LEWIS HAMILTON #44', pos: '50% 15%' },
    { src: 'ep04_assets/charles_leclerc.jpg', cap: 'CHARLES LECLERC #16', pos: '50% 15%' },
    { src: 'ep04_assets/frederic_vasseur.jpg', cap: 'FRÉDÉRIC VASSEUR', pos: '50% 15%' },
    { src: 'ep04_assets/ferrari_maranello.jpg', cap: 'MARANELLO • ITÁLIA', pos: '50% 50%' },
  ];
  return (
    <AbsoluteFill style={{ backgroundColor: PAPER_CREAM, padding: 54 }}>
      <div style={{ fontFamily: FONT_HEAD, fontSize: 72, color: INK, letterSpacing: 2, marginBottom: 26, display: 'flex', justifyContent: 'space-between' }}>
        <span>OPERAÇÃO MARANELLO • 2025</span>
        <span style={{ backgroundColor: FERRARI_RED, color: '#FFF', padding: '4px 24px', fontSize: 52 }}>SCUDERIA FERRARI</span>
      </div>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr 1fr', gap: 26, flex: 1 }}>
        {tiles.map((t, i) => {
          const op = interpolate(pf, [i * 6, i * 6 + 10], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
          return (
            <div key={t.cap} style={{ backgroundColor: '#FFF', padding: 14, boxShadow: '0 14px 36px rgba(0,0,0,0.22)', opacity: op, display: 'flex', flexDirection: 'column' }}>
              <Img src={staticFile(t.src)} style={{ width: '100%', flex: 1, objectFit: 'cover', objectPosition: t.pos }} />
              <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 900, color: INK, marginTop: 14, textAlign: 'center' }}>{t.cap}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// h08: VOX Historical Timeline (SCHUMACHER 1996-2000 vs HAMILTON 2025)
const Scene08SchumacherTimeline: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const w = interpolate(pf, [6, 65], [0, 100], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill>
      <KraftBg dark />
      <div style={{ position: 'absolute', top: 76, left: 100, right: 100 }}>
        <div style={{ fontFamily: FONT_MONO, fontSize: 28, color: VOX_YELLOW, fontWeight: 800, letterSpacing: 3 }}>
          A REGRA HISTÓRICA DE MARANELLO
        </div>
        <div style={{ fontFamily: FONT_HEAD, fontSize: 76, color: '#FFF', marginTop: 6, whiteSpace: 'nowrap' }}>
          SCHUMACHER LEVOU 5 ANOS PARA VENCER
        </div>
      </div>

      <div style={{ position: 'absolute', top: 310, left: 110, right: 110, display: 'flex', alignItems: 'center', gap: 46 }}>
        <div style={{ width: 340, backgroundColor: PAPER_CREAM, padding: 14, transform: 'rotate(-2deg)' }}>
          <Img src={staticFile('ep04_assets/michael_schumacher.jpg')} style={{ width: '100%', height: 390, objectFit: 'cover', objectPosition: '50% 15%' }} />
          <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 900, color: INK, marginTop: 10, textAlign: 'center' }}>1996 • CHEGADA</div>
        </div>

        <div style={{ flex: 1 }}>
          <div style={{ height: 18, backgroundColor: '#1E293B', borderRadius: 9, overflow: 'hidden' }}>
            <div style={{ width: `${w}%`, height: '100%', backgroundColor: FERRARI_RED }} />
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 22, fontFamily: FONT_HEAD, fontSize: 48, color: VOX_YELLOW }}>
            <span>1996</span>
            <span>1998</span>
            <span style={{ color: EMERALD }}>2000 • 1º TÍTULO</span>
          </div>
          <div style={{ marginTop: 32, fontFamily: FONT_BODY, fontSize: 34, color: '#E2E8F0', fontWeight: 700, lineHeight: 1.4 }}>
            Reconstruir a Ferrari nunca foi imediato — mas em 2025, o retorno financeiro veio no Dia 1.
          </div>
        </div>

        <div style={{ width: 420, backgroundColor: PAPER_CREAM, padding: 14, transform: 'rotate(2deg)' }}>
          <Img src={staticFile('ep04_assets/ferrari_f2004.jpg')} style={{ width: '100%', height: 390, objectFit: 'cover' }} />
          <div style={{ fontFamily: FONT_MONO, fontSize: 22, fontWeight: 900, color: INK, marginTop: 10, textAlign: 'center' }}>ERA DOMINANTE FERRARI</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// h09: Naomi Cookbook /imagepop (DAWN APOLLO FILMS • BRAD PITT • FILME F1)
const Scene09ImagePopHollywood: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const { fps } = useVideoConfig();
  const p1 = spring({ frame: pf, fps, config: { damping: 14, stiffness: 170 } });
  const p2 = spring({ frame: Math.max(0, pf - 10), fps, config: { damping: 14, stiffness: 170 } });

  return (
    <AbsoluteFill>
      <KraftBg dark />
      <div style={{ position: 'absolute', top: 72, left: 100 }}>
        <div style={{ backgroundColor: VOX_YELLOW, color: INK, fontFamily: FONT_MONO, fontSize: 28, fontWeight: 900, padding: '8px 22px', display: 'inline-block' }}>
          DAWN APOLLO FILMS • APPLE STUDIOS
        </div>
        <div style={{ fontFamily: FONT_HEAD, fontSize: 78, color: '#FFF', marginTop: 14, whiteSpace: 'nowrap' }}>
          DO PADDOCK DIRETO PARA HOLLYWOOD
        </div>
      </div>

      <div style={{ position: 'absolute', top: 320, left: 120, right: 120, display: 'flex', gap: 46, alignItems: 'center' }}>
        <div style={{ width: 420, backgroundColor: PAPER_CREAM, padding: 16, transform: `scale(${p1}) rotate(-2.5deg)`, boxShadow: '0 24px 60px rgba(0,0,0,0.8)' }}>
          <Img src={staticFile('ep04_assets/brad_pitt.jpg')} style={{ width: '100%', height: 480, objectFit: 'cover', objectPosition: '50% 15%' }} />
          <div style={{ fontFamily: FONT_MONO, fontSize: 24, fontWeight: 900, color: INK, marginTop: 12, textAlign: 'center' }}>BRAD PITT • FILME F1 (2025)</div>
        </div>

        <div style={{ flex: 1, backgroundColor: 'rgba(15,17,24,0.9)', borderLeft: `10px solid ${VOX_YELLOW}`, padding: '44px 48px', transform: `scale(${p2})` }}>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 66, color: VOX_YELLOW, lineHeight: 1.05 }}>
            +US$ 20M A 30M / ANO FORA DA PISTA
          </div>
          <div style={{ fontFamily: FONT_BODY, fontSize: 34, color: '#F1F5F9', fontWeight: 700, marginTop: 26, lineHeight: 1.5 }}>
            • Coprodutor executivo do blockbuster F1<br />
            • Rosto global de moda, luxo e tecnologia<br />
            • Propriedade intelectual muito além do cockpit
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// h10: VOX 3D Garage Unfold (VENDEU TUDO -> SÓ SONHA COM FERRARI F40)
const Scene10GarageUnfold: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 18);
  const { fps } = useVideoConfig();
  const s = spring({ frame: pf, fps, config: { damping: 14, stiffness: 160 } });
  const cars = [
    { src: 'ep04_assets/pagani_zonda.jpg', name: 'PAGANI ZONDA 760 LH', status: 'VENDIDO' },
    { src: 'ep04_assets/mclaren_f1.jpg', name: 'MCLAREN F1 (~US$ 15,6M)', status: 'VENDIDO' },
    { src: 'ep04_assets/ferrari_laferrari.jpg', name: 'FERRARI LAFERRARI', status: 'VENDIDO' },
  ];
  return (
    <AbsoluteFill>
      <KraftBg />
      <div style={{ position: 'absolute', top: 68, left: 95, right: 95, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ fontFamily: FONT_HEAD, fontSize: 88, color: '#FFF', whiteSpace: 'nowrap' }}>
          A GARAGEM DE US$ 30 MILHÕES
        </div>
        <div style={{ backgroundColor: FERRARI_RED, color: '#FFF', fontFamily: FONT_MONO, fontSize: 30, fontWeight: 900, padding: '12px 26px', transform: 'rotate(2deg)' }}>
          SETEMBRO 2025 • ZERADA
        </div>
      </div>

      <div style={{ position: 'absolute', top: 240, left: 95, right: 95, display: 'flex', gap: 32 }}>
        {cars.map((c, i) => (
          <div
            key={c.name}
            style={{
              flex: 1,
              backgroundColor: PAPER_CREAM,
              padding: 14,
              transform: `translateY(${interpolate(s, [0, 1], [60 + i * 25, 0])}px) rotate(${i === 1 ? 0 : i === 0 ? -1.5 : 1.5}deg)`,
              boxShadow: '0 22px 60px rgba(0,0,0,0.7)',
            }}
          >
            <div style={{ position: 'relative' }}>
              <Img src={staticFile(c.src)} style={{ width: '100%', height: 340, objectFit: 'cover', filter: 'grayscale(35%)' }} />
              <div
                style={{
                  position: 'absolute',
                  top: 135,
                  left: 50,
                  right: 50,
                  textAlign: 'center',
                  border: `8px solid ${FERRARI_RED}`,
                  color: FERRARI_RED,
                  backgroundColor: 'rgba(255,255,255,0.88)',
                  fontFamily: FONT_HEAD,
                  fontSize: 54,
                  transform: 'rotate(-8deg)',
                  padding: '4px 0',
                }}
              >
                {c.status}
              </div>
            </div>
            <div style={{ fontFamily: FONT_MONO, fontSize: 24, fontWeight: 900, color: INK, marginTop: 14, textAlign: 'center' }}>{c.name}</div>
          </div>
        ))}
      </div>

      <div style={{ position: 'absolute', bottom: 85, left: 95, right: 95, backgroundColor: VOX_YELLOW, color: INK, padding: '22px 36px', fontFamily: FONT_HEAD, fontSize: 54, textAlign: 'center', letterSpacing: 1 }}>
        ÚNICO CARRO DOS SONHOS HOJE: FERRARI F40 CLÁSSICA
      </div>
    </AbsoluteFill>
  );
};

// h11: Naomi Cookbook /printcutaway 12fps (STEVENAGE -> MARANELLO)
const Scene11PrintCutawayStevenage: React.FC = () => {
  const frame = useCurrentFrame();
  const pf = posterizeFrame(frame, 12);
  const wx = wiggle1D(pf, 7, 5);
  const wy = wiggle1D(pf, 19, 4);

  return (
    <AbsoluteFill style={{ backgroundColor: '#121214' }}>
      <KraftBg />
      <div style={{ position: 'absolute', inset: '90px 110px', display: 'flex', gap: 48, alignItems: 'center' }}>
        <div style={{ flex: 1, backgroundColor: PAPER_CREAM, padding: 18, transform: `translate(${wx}px, ${wy}px) rotate(-1.6deg)`, boxShadow: '0 24px 70px rgba(0,0,0,0.8)' }}>
          <Img src={staticFile('ep04_assets/stevenage.jpg')} style={{ width: '100%', height: 560, objectFit: 'cover', filter: 'contrast(1.15) sepia(25%)' }} />
          <div style={{ fontFamily: FONT_MONO, fontSize: 24, fontWeight: 900, color: INK, marginTop: 14 }}>
            STEVENAGE • INGLATERRA • INÍCIO NO KART
          </div>
        </div>

        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: 28 }}>
          <div style={{ backgroundColor: VOX_YELLOW, color: INK, fontFamily: FONT_HEAD, fontSize: 82, padding: '16px 32px', lineHeight: 0.96 }}>
            DO KART EM STEVENAGE
          </div>
          <div style={{ backgroundColor: FERRARI_RED, color: '#FFF', fontFamily: FONT_HEAD, fontSize: 82, padding: '16px 32px', lineHeight: 0.96 }}>
            AOS US$ 100M NA FERRARI
          </div>
          <div style={{ fontFamily: FONT_BODY, fontSize: 34, color: '#F1F5F9', fontWeight: 700, backgroundColor: 'rgba(10,12,16,0.82)', padding: '24px 30px' }}>
            O maior salto financeiro e esportivo da história moderna da Fórmula 1.
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// h12: VOX Climax & Clean CTA
const Scene12CtaClimax: React.FC = () => {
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
            padding: '64px 84px',
            textAlign: 'center',
            maxWidth: 1520,
            transform: `scale(${0.9 + 0.1 * s})`,
            boxShadow: '0 30px 90px rgba(0,0,0,0.85)',
          }}
        >
          <div style={{ fontFamily: FONT_MONO, fontSize: 30, color: VOX_YELLOW, fontWeight: 900, letterSpacing: 4 }}>
            SOB A VISEIRA • DEBATE NOS COMENTÁRIOS
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 104, color: '#FFFFFF', lineHeight: 1.02, marginTop: 24 }}>
            GOLPE DE MARKETING OU ERRO CARO DEMAIS?
          </div>
          <div style={{ fontFamily: FONT_BODY, fontSize: 38, color: '#CBD5E1', fontWeight: 700, marginTop: 32 }}>
            Inscreva-se no canal para o próximo dossiê milionário da Fórmula 1.
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const EP04HamiltonVox: React.FC<EP04HamiltonVoxProps> = ({ sceneId }) => {
  switch (sceneId) {
    case 'h01_vox_paper_7bi':
      return <Scene01Paper7Bi />;
    case 'h02_cookbook_titlestack_100m':
      return <Scene02TitleStack100M />;
    case 'h03_vox_nyse_shock':
      return <Scene03NyseShock />;
    case 'h04_vox_dossier_880m':
      return <Scene04Dossier880M />;
    case 'h05_cookbook_bigwords_records':
      return <Scene05BigWordsRecords />;
    case 'h06_vox_contract_split':
      return <Scene06ContractSplit />;
    case 'h07_cookbook_gridmat_ferrari':
      return <Scene07GridMatFerrari />;
    case 'h08_vox_schumacher_timeline':
      return <Scene08SchumacherTimeline />;
    case 'h09_cookbook_imagepop_hollywood':
      return <Scene09ImagePopHollywood />;
    case 'h10_vox_garage_unfold':
      return <Scene10GarageUnfold />;
    case 'h11_cookbook_printcutaway_stevenage':
      return <Scene11PrintCutawayStevenage />;
    case 'h12_vox_cta_climax':
      return <Scene12CtaClimax />;
  }
};
