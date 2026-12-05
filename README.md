# dheerajbojwani.com - editing and preview

- `site/` - the website files. **Edit here.** Keeps the same paths as `public_html` on the main server.
- `preview-only/` - copies of two PHP-driven pages, for viewing on Vercel. Do not upload these.
- `build.mjs`, `vercel.json` - build the Vercel preview. Search engines are told not to index it and forms are switched off.

## Daily work

1. Edit files in `site/`.
2. `git add .`
3. `git commit -m "what changed"`
4. `git push`
5. The manager reviews on https://dheerajbojwanicom.vercel.app/

## Not included

- PHP files and `.htaccess` (they stay on the main server; Vercel cannot run PHP).
- The blog (WordPress). `/blog/` on the preview goes to the live blog.

## Going live

Upload only the files that were changed, from `site/` to the same path in `public_html`.
Before uploading a file, compare it with the one on the server so newer changes there are not overwritten.
