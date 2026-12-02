import { useState } from "react";

import { useIsHydrated } from "../../hooks/useIsHydrated";
import { BRAND_BUTTON } from "./Buttons";

const CONFIRMATION_MILLISECONDS = 2000;

/** Copies text to the clipboard. Rendered only once JavaScript runs, since it can't work without it. */
export function CopyButton({ text, label }: { text: string; label: string }) {
  const isHydrated = useIsHydrated();
  const [hasCopied, setHasCopied] = useState(false);
  if (!isHydrated) return null;

  const copyText = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setHasCopied(true);
      window.setTimeout(() => setHasCopied(false), CONFIRMATION_MILLISECONDS);
    } catch {
      // Clipboard blocked (insecure context or denied): the download and the visible text still work.
    }
  };

  return (
    <button type="button" onClick={copyText} className={BRAND_BUTTON} aria-live="polite">
      {hasCopied ? "Copied" : label}
    </button>
  );
}
