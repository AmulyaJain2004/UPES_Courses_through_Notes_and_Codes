import { useState } from "react";
import { Link, NavLink } from "react-router-dom";

import { Icon } from "../components/ui/Icon";
import { REPOSITORY_URL } from "../config/repository";
import { SITE_NAME } from "../config/site";
import { useTheme } from "../hooks/useTheme";

const NAVIGATION_LINKS = [
  { label: "Browse", route: "/" },
  { label: "Resources", route: "/resources" },
  { label: "About", route: "/about" },
  { label: "Contact", route: "/contact" },
] as const;

/** Shared look for header buttons; each use adds its own display utility. */
const HEADER_BUTTON = "h-11 items-center justify-center border border-line bg-surface text-ink hover:bg-surface-muted";

function navigationLinkClass({ isActive }: { isActive: boolean }): string {
  const base = "flex min-h-11 items-center border-b-2 px-3 text-[15px]";
  return isActive ? `${base} border-accent font-semibold text-ink` : `${base} border-transparent text-ink-muted hover:text-ink`;
}

export function SiteHeader() {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const { theme, toggleTheme } = useTheme();
  const closeMenu = () => setIsMenuOpen(false);

  return (
    <header className="sticky top-0 z-20 border-b border-line bg-surface">
      <div className="mx-auto flex h-16 max-w-5xl items-center justify-between gap-3 px-4 sm:px-6">
        <Link to="/" onClick={closeMenu} className="flex items-center gap-2.5">
          <img src="/logo-64.png" alt="" width={32} height={32} className="size-8" />
          <span className="text-xl font-bold tracking-tight">{SITE_NAME}</span>
        </Link>

        <nav aria-label="Main" className="hidden items-center gap-1 sm:flex">
          {NAVIGATION_LINKS.map((link) => (
            <NavLink key={link.route} to={link.route} end={link.route === "/"} className={navigationLinkClass}>
              {link.label}
            </NavLink>
          ))}
        </nav>

        <div className="flex items-center gap-2">
          <a href={REPOSITORY_URL} target="_blank" rel="noopener noreferrer" className={`${HEADER_BUTTON} hidden px-3 font-mono text-xs uppercase tracking-wider sm:inline-flex`}>
            GitHub
          </a>
          <button
            type="button"
            onClick={toggleTheme}
            className={`${HEADER_BUTTON} inline-flex w-11`}
            aria-label={theme === "dark" ? "Switch to light theme" : "Switch to dark theme"}
          >
            <Icon name={theme === "dark" ? "sun" : "moon"} />
          </button>
          <button
            type="button"
            onClick={() => setIsMenuOpen((wasOpen) => !wasOpen)}
            className={`${HEADER_BUTTON} inline-flex w-11 sm:hidden`}
            aria-label={isMenuOpen ? "Close menu" : "Open menu"}
            aria-expanded={isMenuOpen}
            aria-controls="mobile-navigation"
          >
            <Icon name={isMenuOpen ? "close" : "menu"} />
          </button>
        </div>
      </div>

      {isMenuOpen && (
        <nav id="mobile-navigation" aria-label="Main" className="flex flex-col border-t border-line px-4 py-2 sm:hidden">
          {NAVIGATION_LINKS.map((link) => (
            <NavLink key={link.route} to={link.route} end={link.route === "/"} onClick={closeMenu} className={navigationLinkClass}>
              {link.label}
            </NavLink>
          ))}
          <a href={REPOSITORY_URL} target="_blank" rel="noopener noreferrer" className="flex min-h-11 items-center px-3 text-ink-muted">
            GitHub
          </a>
        </nav>
      )}
    </header>
  );
}
