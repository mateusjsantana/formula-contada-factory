import styleGuide from '../../../brand/style-guide.json';

export const STYLE_GUIDE = styleGuide;

export const COLORS = {
  carbon: styleGuide.colors.background_carbon,
  red: styleGuide.colors.accent_f1_red,
  white: styleGuide.colors.text_primary_white,
  gold: styleGuide.colors.highlight_financial_gold,
  surface: styleGuide.colors.surface_elevated,
  muted: styleGuide.colors.text_muted,
  border: styleGuide.colors.border_subtle,
} as const;

export const FONTS = {
  display: styleGuide.typography.display_font_family,
  body: styleGuide.typography.body_font_family,
  mono: styleGuide.typography.mono_font_family,
} as const;

export const TYPE_SCALE = {
  min1080p: styleGuide.typography.min_font_px_1080p,
  minShortsCaption: styleGuide.typography.min_caption_px_shorts,
  heroNumber: styleGuide.typography.scale_1080p.hero_number_px,
  headline: styleGuide.typography.scale_1080p.headline_px,
  subheadline: styleGuide.typography.scale_1080p.subheadline_px,
  body: styleGuide.typography.scale_1080p.body_px,
  lowerThirdTitle: styleGuide.typography.scale_1080p.lower_third_title_px,
  lowerThirdSubtitle: styleGuide.typography.scale_1080p.lower_third_subtitle_px,
  captionShorts: styleGuide.typography.scale_1080p.caption_shorts_px,
} as const;

export const SAFE_16X9 = styleGuide.safe_zones.master_16x9;
export const SAFE_9X16 = styleGuide.safe_zones.shorts_9x16;

export const VIDEO_FPS = styleGuide.video_defaults.fps;
export const BRAND_NAME = styleGuide.brand_name;
