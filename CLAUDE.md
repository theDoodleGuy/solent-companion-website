# Solent Companion website: notes for Claude

The website for the Solent Companion Android app (repo `theDoodleGuy/solent-companion-`).
Plain static HTML/CSS for GitHub Pages; keep it that way unless the owner asks otherwise.

- The design is one long chart: read `design/redesign-plan.md` first. `design/website-design.md` is older; only its copy rules hold.
- Write for people new to sailing (owner, 25 Dec 2026, who is new to it too): plain words, and explain any sailing term the
  first time it's used. No in-jokes that need a Day Skipper course.
- Keep it calm: the owner found the first version busy. If something goes on the chart, take something else off.
- Owner's aim (24 Dec 2026): no marketing and no selling. The app is free, simple and useful; the
  site helps sailors find it, trust it and get it. Don't add marketing, growth or monetisation work
  unless the owner asks.
- Copy rules come from the app: never "safe"; alerts are "Advisory"; "an aid, not a navigator";
  use the app's terms (Moving Prohibited Zone (MPZ), height of tide, charted depth, clearance,
  margin, draft, Underway). Every claim must match the shipped app.
- No cookies, analytics or anything from other companies: the privacy page says so. Fonts are our own files.
- Colours are CSS custom properties in `assets/css/site.css`. Sand is only ever land; neighbouring sections never share a colour.
- **The public app has no water depths** (27 Dec 2026), except published ones at tide gates. Never say a route is deep enough.
- No sign-up or testers on the site (owner, 25 Dec 2026). The app is on Google Play (owner, 29 Dec 2026): every "get" button goes to its listing.
- `main` is the live site. Work on a branch and merge only when the owner says so.
- The app has no server, no notices feed and doesn't use UKHO tides. Check the app repo's `CLAUDE.md` before
  describing a feature.
- The owner is not a software engineer: explain in plain English and keep instructions click-by-click.
