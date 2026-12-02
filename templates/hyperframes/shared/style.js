// Brand tokens mirrored directly from /home/antigravity/f1-channel-factory/brand/style-guide.json
// Uses HyperFrames-bundled font families (Oswald, Inter, JetBrains Mono) with Linux fallbacks.

export const BRAND = Object.freeze({
  brandName: "Fórmula Contada",
  width: 1920,
  height: 1080,
  fps: 30,
  colors: Object.freeze({
    backgroundCarbon: "#0B0D10",
    accentF1Red: "#E10600",
    textPrimaryWhite: "#F4F5F7",
    highlightFinancialGold: "#D4AF37",
    surfaceElevated: "#14181F",
    textMuted: "#A8B0BC",
    borderSubtle: "#262C36",
  }),
  safeZone: Object.freeze({
    x: 96,
    y: 54,
    width: 1728,
    height: 972,
    right: 1824,
    bottom: 1026,
  }),
  typography: Object.freeze({
    display: '"Oswald", "Inter", "Liberation Sans", sans-serif',
    body: '"Inter", "Liberation Sans", sans-serif',
    mono: '"JetBrains Mono", "Liberation Mono", monospace',
    minFontPx: 32,
    scale: Object.freeze({
      heroNumber: 112,
      headline: 64,
      subheadline: 42,
      body: 34,
      label: 32,
    }),
  }),
  motion: Object.freeze({
    kenBurnsZoomRange: [1.0, 1.08],
    transitionMs: 350,
  }),
});

export default BRAND;
