# Solent Companion website: notes for Claude

The website for the Solent Companion Android app (repo `theDoodleGuy/solent-companion-`).
Plain static HTML/CSS for GitHub Pages; keep it that way unless the owner asks otherwise.

- Plan: `design/website-design.md` (brief, sitemap, copy rules, visual tokens).
- Owner's aim (24 Dec 2026): no marketing and no selling. The app is free, simple and useful; the
  site helps sailors find it, trust it and get it. Don't add marketing, growth or monetisation work
  unless the owner asks.
- Copy rules come from the app: never "safe"; alerts are "Advisory"; "an aid, not a navigator";
  use the app's terms (Moving Prohibited Zone (MPZ), height of tide, charted depth, clearance,
  margin, draft, Underway). Every claim must match the shipped app.
- No cookies, analytics, web fonts or third-party scripts: the privacy page says so.
- Colours are CSS custom properties in `assets/css/site.css`, matching the app's design tokens.
- `main` is the live site. Work on a branch and merge only when the owner says so.
- The app has no server, no notices feed and doesn't use UKHO tides. Check the app repo's `CLAUDE.md` before
  describing a feature.
- The owner is not a software engineer: explain in plain English and keep instructions click-by-click.
