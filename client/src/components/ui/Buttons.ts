/**
 * Button looks, as class strings for <a>, <Link> and <button> alike.
 * Accent (gold) is for the one action a page wants most; brand (navy) for the rest.
 */
const BUTTON_BASE =
  "inline-flex min-h-11 shrink-0 items-center justify-center gap-2 px-5 text-sm font-semibold tracking-wide hover:brightness-110 disabled:opacity-60";

export const ACCENT_BUTTON = `${BUTTON_BASE} bg-accent-gradient`;
export const BRAND_BUTTON = `${BUTTON_BASE} bg-brand-gradient`;
export const OUTLINE_BUTTON = `${BUTTON_BASE} border border-line-strong bg-surface text-ink hover:bg-surface-muted hover:brightness-100`;

/** Outlined link for use on the navy hero panels. */
export const HERO_LINK =
  "inline-flex min-h-10 items-center gap-1.5 border border-white/30 px-3 text-xs uppercase tracking-wider hover:bg-white/10";
