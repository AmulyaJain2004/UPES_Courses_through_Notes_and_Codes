# Maintenance page

While the site is rebuilt, Vercel serves this one static page for every URL.

- `public/index.html` is the page.
- `npm run build` copies `public/` to `dist/`, which Vercel serves.
- `vercel.json` sends every path to the page.
