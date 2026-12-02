import { useSyncExternalStore } from "react";

function subscribeToNothing(): () => void {
  return () => {};
}

/**
 * False while React hydrates pre-rendered HTML (and during pre-rendering),
 * true afterwards. Use it to show browser-only state, like a search query
 * from the URL, without a hydration mismatch.
 */
export function useIsHydrated(): boolean {
  return useSyncExternalStore(
    subscribeToNothing,
    () => true,
    () => false,
  );
}
