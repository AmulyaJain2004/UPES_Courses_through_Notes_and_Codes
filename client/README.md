# Vercel build

Vercel's project points at this folder. It holds no site code of its own:

- `npm run build` runs `build.mjs`, which renders every public page of the
  Django site in `../web` to static HTML in `dist/` (`manage.py build_static_site`).
- `vercel.json` forwards `/contact/` and `/search/` to the Django server on
  Render, so they stay on the same domain, and sets the security headers.

To try it locally: `npm run build`, then serve `dist/` with any static server.
