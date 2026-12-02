import { Link } from "react-router-dom";

import type { Breadcrumb } from "../../content/types";
import { Icon } from "../ui/Icon";

/** Breadcrumb trail for the navy hero panels; always starts at "Browse". */
export function Breadcrumbs({ crumbs }: { crumbs: Breadcrumb[] }) {
  const trail = [{ label: "Browse", route: "/" }, ...crumbs];
  return (
    <nav aria-label="Breadcrumb">
      <ol className="flex flex-wrap items-center gap-1 text-xs uppercase tracking-wider opacity-80">
        {trail.map((crumb, index) => (
          <li key={crumb.route} className="flex items-center gap-1">
            {index > 0 && <Icon name="chevronRight" size={12} className="opacity-60" />}
            <Link to={crumb.route} className="hover:underline">
              {crumb.label}
            </Link>
          </li>
        ))}
      </ol>
    </nav>
  );
}
