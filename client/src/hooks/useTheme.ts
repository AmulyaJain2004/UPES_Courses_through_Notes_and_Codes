import { useCallback } from "react";

export type Theme = "light" | "dark";

const THEME_STORAGE_KEY = "theme";

/**
 * The theme follows the operating system until the visitor picks one; the
 * choice is stored and applied as a `light`/`dark` class on <html> (before
 * first paint, by index.html). Nothing here affects rendering, so the
 * pre-rendered HTML and the hydrated app always match.
 */
function currentTheme(): Theme {
  const rootClasses = document.documentElement.classList;
  if (rootClasses.contains("dark")) return "dark";
  if (rootClasses.contains("light")) return "light";
  return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

function applyTheme(theme: Theme): void {
  const rootClasses = document.documentElement.classList;
  rootClasses.remove("light", "dark");
  rootClasses.add(theme);
  try {
    localStorage.setItem(THEME_STORAGE_KEY, theme);
  } catch {
    // Private mode: the theme still applies for this visit.
  }
}

export function useThemeToggle(): () => void {
  return useCallback(() => applyTheme(currentTheme() === "dark" ? "light" : "dark"), []);
}
