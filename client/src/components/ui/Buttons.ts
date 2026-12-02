/**
 * Button looks, as class strings for <a>, <Link> and <button> alike.
 * Accent (gold) is for the one action a page wants most; brand (navy) for the rest.
 */
const BUTTON_BASE =
  "inline-flex min-h-11 shrink-0 items-center justify-center gap-2 px-5 text-[15px] font-semibold tracking-wide hover:brightness-110 disabled:opacity-60";

export const ACCENT_BUTTON = `${BUTTON_BASE} bg-accent-gradient`;
export const BRAND_BUTTON = `${BUTTON_BASE} bg-brand-gradient`;
export const OUTLINE_BUTTON = `${BUTTON_BASE} border border-line-strong bg-surface text-ink hover:bg-surface-muted hover:brightness-100`;
