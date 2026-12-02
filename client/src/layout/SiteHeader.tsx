import { useRef } from "react";
import { Link, NavLink } from "react-router-dom";

import { Icon } from "../components/ui/Icon";
import { REPOSITORY_URL } from "../config/repository";
import { SITE_NAME } from "../config/site";
import { useThemeToggle } from "../hooks/useTheme";

const NAVIGATION_LINKS = [
  { label: "Browse", route: "/" },
  { label: "Resources", route: "/resources" },
  { label: "About", route: "/about" },
  { label: "Contact", route: "/contact" },
] as const;

/** Shared look for header buttons; each use adds its own display utility. */
const HEADER_BUTTON = "h-11 items-center justify-center border border-line bg-surface text-ink hover:bg-surface-muted";

function navigationLinkClass({ isActive }: { isActive: boolean }): string {
  const base = "flex min-h-11 items-center border-b-2 px-3 text-sm";
  return isActive ? `${base} border-accent font-semibold text-ink` : `${base} border-transparent text-ink-muted hover:text-ink`;
}

/** Works without JavaScript too: a native <details> opens and closes the menu. */
function MobileNavigation() {
  const menuRef = useRef<HTMLDetailsElement>(null);
  const closeMenu = () => menuRef.current?.removeAttribute("open");

  return (
    <details ref={menuRef} className="group/menu sm:hidden">
      <summary className={`${HEADER_BUTTON} inline-flex w-11 cursor-pointer`} aria-label="Menu">
        <Icon name="menu" className="group-open/menu:hidden" />
        <Icon name="close" className="hidden group-open/menu:block" />
      </summary>
      <nav aria-label="Main" className="absolute inset-x-0 top-16 flex flex-col border-b border-line bg-surface px-4 py-2">
        {NAVIGATION_LINKS.map((link) => (
          <NavLink key={link.route} to={link.route} end={link.route === "/"} onClick={closeMenu} className={navigationLinkClass}>
            {link.label}
          </NavLink>
        ))}
        <a href={REPOSITORY_URL} target="_blank" rel="noopener noreferrer" className="flex min-h-11 items-center px-3 text-sm text-ink-muted">
          GitHub
        </a>
      </nav>
    </details>
  );
}

export function SiteHeader() {
  const toggleTheme = useThemeToggle();

  return (
    <header className="sticky top-0 z-20 border-b border-line bg-surface">
      <div className="relative mx-auto flex h-16 max-w-5xl items-center justify-between gap-3 px-4 sm:px-6">
        <Link to="/" className="flex items-center gap-2.5">
          <img src="/logo-64.png" alt="" width={32} height={32} className="size-8" />
          <span className="text-lg font-bold tracking-tight">{SITE_NAME}</span>
        </Link>

        <nav aria-label="Main" className="hidden items-center gap-1 sm:flex">
          {NAVIGATION_LINKS.map((link) => (
            <NavLink key={link.route} to={link.route} end={link.route === "/"} className={navigationLinkClass}>
              {link.label}
            </NavLink>
          ))}
        </nav>

        <div className="flex items-center gap-2">
          <a href={REPOSITORY_URL} target="_blank" rel="noopener noreferrer" className={`${HEADER_BUTTON} hidden px-3 text-xs uppercase tracking-wider sm:inline-flex`}>
            GitHub
          </a>
          {/* Both icons are rendered and CSS shows the right one, so server and client markup match. */}
          <button type="button" onClick={toggleTheme} className={`${HEADER_BUTTON} inline-flex w-11`} aria-label="Switch between light and dark theme">
            <Icon name="moon" className="dark:hidden" />
            <Icon name="sun" className="hidden dark:block" />
          </button>
          <MobileNavigation />
        </div>
      </div>
    </header>
  );
}
