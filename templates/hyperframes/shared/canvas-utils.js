// Deterministic Canvas-2D helpers for Fórmula Contada HyperFrames blocks.
// Strictly zero Math.random(), Date.now(), performance.now(), or requestAnimationFrame.

import { BRAND } from "./style.js";

export function mulberry32(seed) {
  let a = seed >>> 0;
  return function next() {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function clamp(v, min, max) {
  return Math.max(min, Math.min(max, v));
}

export function lerp(a, b, t) {
  return a + (b - a) * t;
}

export function segmentProgress(t, start, end) {
  if (end <= start) return t >= start ? 1 : 0;
  return clamp((t - start) / (end - start), 0, 1);
}

export function easeOutCubic(x) {
  const c = clamp(x, 0, 1);
  return 1 - Math.pow(1 - c, 3);
}

export function easeInOutCubic(x) {
  const c = clamp(x, 0, 1);
  return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
}

export function easeOutExpo(x) {
  const c = clamp(x, 0, 1);
  return c === 1 ? 1 : 1 - Math.pow(2, -10 * c);
}

export function fontSpec(weight, sizePx, familyKey = "body") {
  const safeSize = Math.max(BRAND.typography.minFontPx, Math.round(sizePx));
  const family = BRAND.typography[familyKey] || BRAND.typography.body;
  return `${weight} ${safeSize}px ${family}`;
}

export function clampToSafeZone(x, y, w = 0, h = 0) {
  const sz = BRAND.safeZone;
  return {
    x: clamp(x, sz.x, Math.max(sz.x, sz.right - w)),
    y: clamp(y, sz.y, Math.max(sz.y, sz.bottom - h)),
  };
}

export function drawRoundedRect(ctx, x, y, w, h, r = 10) {
  const radius = Math.min(r, w / 2, h / 2);
  ctx.beginPath();
  ctx.moveTo(x + radius, y);
  ctx.lineTo(x + w - radius, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + radius);
  ctx.lineTo(x + w, y + h - radius);
  ctx.quadraticCurveTo(x + w, y + h, x + w - radius, y + h);
  ctx.lineTo(x + radius, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - radius);
  ctx.lineTo(x, y + radius);
  ctx.quadraticCurveTo(x, y, x + radius, y);
  ctx.closePath();
}

export function wrapText(ctx, text, maxWidth, maxLines = 4) {
  const words = String(text || "").trim().split(/\s+/).filter(Boolean);
  if (words.length === 0) return [];
  const lines = [];
  let current = words[0];
  for (let i = 1; i < words.length; i++) {
    const candidate = `${current} ${words[i]}`;
    if (ctx.measureText(candidate).width <= maxWidth) {
      current = candidate;
    } else {
      lines.push(current);
      current = words[i];
      if (lines.length >= maxLines - 1) {
        // Pack remaining words onto final line, truncating with ellipsis if needed
        const rest = [current, ...words.slice(i + 1)].join(" ");
        let trimmed = rest;
        while (trimmed.length > 4 && ctx.measureText(trimmed + "…").width > maxWidth) {
          trimmed = trimmed.slice(0, -1).trimEnd();
        }
        lines.push(trimmed === rest ? rest : `${trimmed}…`);
        return lines;
      }
    }
  }
  lines.push(current);
  return lines;
}

export function drawBadge(ctx, text, x, y, options = {}) {
  const {
    bg = BRAND.colors.accentF1Red,
    fg = BRAND.colors.textPrimaryWhite,
    border = null,
    fontPx = 32,
    padX = 22,
    padY = 10,
    radius = 6,
    family = "mono",
    weight = 700,
  } = options;

  ctx.save();
  ctx.font = fontSpec(weight, fontPx, family);
  const label = String(text || "");
  const tw = ctx.measureText(label).width;
  const bw = tw + padX * 2;
  const bh = Math.max(fontPx, BRAND.typography.minFontPx) + padY * 2;

  drawRoundedRect(ctx, x, y, bw, bh, radius);
  ctx.fillStyle = bg;
  ctx.fill();
  if (border) {
    ctx.strokeStyle = border;
    ctx.lineWidth = 2;
    ctx.stroke();
  }

  ctx.fillStyle = fg;
  ctx.textBaseline = "middle";
  ctx.textAlign = "left";
  ctx.fillText(label, x + padX, y + bh / 2 + 1);
  ctx.restore();

  return { width: bw, height: bh };
}

export function drawCarbonBackground(ctx, w, h, t, options = {}) {
  const { accentColor = BRAND.colors.accentF1Red, gridSpacing = 80, seed = 2026 } = options;

  // Base carbon fill
  ctx.fillStyle = BRAND.colors.backgroundCarbon;
  ctx.fillRect(0, 0, w, h);

  // Subtle moving radial telemetry glow (keeps visual atmosphere alive across t)
  const gx = w * (0.25 + 0.12 * Math.sin(t * 0.45));
  const gy = h * (0.3 + 0.08 * Math.cos(t * 0.35));
  const rad = ctx.createRadialGradient(gx, gy, 40, gx, gy, 980);
  rad.addColorStop(0, "rgba(225, 6, 0, 0.10)");
  rad.addColorStop(0.45, "rgba(20, 24, 31, 0.35)");
  rad.addColorStop(1, "rgba(11, 13, 16, 0)");
  ctx.fillStyle = rad;
  ctx.fillRect(0, 0, w, h);

  // Subtle drifting telemetry grid
  ctx.save();
  ctx.strokeStyle = "rgba(38, 44, 54, 0.42)";
  ctx.lineWidth = 1;
  const shiftX = (t * 8) % gridSpacing;
  const shiftY = (t * 4) % gridSpacing;
  ctx.beginPath();
  for (let x = -gridSpacing + shiftX; x <= w; x += gridSpacing) {
    ctx.moveTo(x, 0);
    ctx.lineTo(x, h);
  }
  for (let y = -gridSpacing + shiftY; y <= h; y += gridSpacing) {
    ctx.moveTo(0, y);
    ctx.lineTo(w, y);
  }
  ctx.stroke();

  // Deterministic subtle ambient particles inside safe zone
  const rng = mulberry32(seed);
  for (let i = 0; i < 18; i++) {
    const px = 120 + rng() * (w - 240);
    const py = 90 + rng() * (h - 180);
    const phase = rng() * Math.PI * 2;
    const speed = 0.6 + rng() * 0.8;
    const alpha = 0.08 + 0.08 * Math.sin(t * speed + phase);
    const radius = 1.5 + rng() * 2;
    ctx.fillStyle = i % 5 === 0 ? accentColor : BRAND.colors.textMuted;
    ctx.globalAlpha = clamp(alpha, 0.02, 0.22);
    ctx.beginPath();
    ctx.arc(px + Math.sin(t * 0.4 + phase) * 8, py + Math.cos(t * 0.35 + phase) * 6, radius, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}

export function drawEditorialHeader(ctx, kicker, rightTag, t) {
  const sz = BRAND.safeZone;
  const y = sz.y;
  const barH = 54;

  ctx.save();
  // Pulsing live telemetry dot
  const pulse = 0.65 + 0.35 * Math.sin(t * 3.5);
  ctx.fillStyle = BRAND.colors.accentF1Red;
  ctx.globalAlpha = pulse;
  ctx.beginPath();
  ctx.arc(sz.x + 12, y + 26, 9, 0, Math.PI * 2);
  ctx.fill();
  ctx.globalAlpha = 1;

  // Kicker text (>= 32px)
  ctx.font = fontSpec(700, 32, "mono");
  ctx.fillStyle = BRAND.colors.textMuted;
  ctx.textBaseline = "middle";
  ctx.textAlign = "left";
  ctx.fillText(String(kicker || "FÓRMULA CONTADA").toUpperCase(), sz.x + 34, y + 26);

  // Right tag
  if (rightTag) {
    ctx.textAlign = "right";
    ctx.fillStyle = BRAND.colors.textMuted;
    ctx.fillText(String(rightTag).toUpperCase(), sz.right, y + 26);
  }

  // Thin divider rule with animated red lead segment
  const ruleY = y + barH + 8;
  ctx.fillStyle = BRAND.colors.borderSubtle;
  ctx.fillRect(sz.x, ruleY, sz.width, 2);
  const redW = lerp(120, 320, easeOutCubic(segmentProgress(t, 0, 1.2)));
  ctx.fillStyle = BRAND.colors.accentF1Red;
  ctx.fillRect(sz.x, ruleY - 1, redW, 4);
  ctx.restore();

  return ruleY + 18;
}

export function drawEditorialFooter(ctx, sourceText, t, duration) {
  const sz = BRAND.safeZone;
  const barY = sz.bottom - 52;
  const progress = clamp(duration > 0 ? t / duration : 0, 0, 1);

  ctx.save();
  // Progress track
  ctx.fillStyle = BRAND.colors.borderSubtle;
  ctx.fillRect(sz.x, barY, sz.width, 4);
  ctx.fillStyle = BRAND.colors.accentF1Red;
  ctx.fillRect(sz.x, barY, Math.max(16, sz.width * progress), 4);

  // Glowing playhead dot on progress bar
  const headX = sz.x + sz.width * progress;
  ctx.fillStyle = BRAND.colors.textPrimaryWhite;
  ctx.beginPath();
  ctx.arc(headX, barY + 2, 5, 0, Math.PI * 2);
  ctx.fill();

  // Source text (>= 32px, high contrast)
  ctx.font = fontSpec(600, 32, "mono");
  ctx.fillStyle = BRAND.colors.textMuted;
  ctx.textBaseline = "top";
  ctx.textAlign = "left";
  ctx.fillText(String(sourceText || "FÓRMULA CONTADA · ARQUIVO"), sz.x, barY + 14);

  // Brand signature right
  ctx.textAlign = "right";
  ctx.fillStyle = BRAND.colors.textPrimaryWhite;
  ctx.fillText("FÓRMULA CONTADA", sz.right, barY + 14);
  ctx.restore();
}

export function formatPtBrNumber(value, decimals = 2) {
  const fixed = Number(value).toFixed(decimals);
  const [intPart, decPart] = fixed.split(".");
  const grouped = intPart.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  return decPart !== undefined ? `${grouped},${decPart}` : grouped;
}

export function registerSeekRuntime(renderAt, readyPromise = null) {
  window.addEventListener("hf-seek", (event) => {
    const time = event && event.detail ? Number(event.detail.time) || 0 : 0;
    const run = () => renderAt(time);
    if (readyPromise) {
      const p = Promise.resolve(readyPromise).then(run);
      if (event && event.detail && typeof event.detail.waitUntil === "function") {
        event.detail.waitUntil(p);
      }
    } else {
      const result = run();
      if (result && typeof result.then === "function" && event && event.detail && typeof event.detail.waitUntil === "function") {
        event.detail.waitUntil(result);
      }
    }
  });

  if (readyPromise) {
    Promise.resolve(readyPromise).then(() => renderAt(0));
  } else {
    renderAt(0);
  }
}
