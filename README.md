# Solent Companion website

The website for [Solent Companion](https://github.com/theDoodleGuy/solent-companion-),
an Android companion app for sailing the Solent. Plain HTML and CSS: no build step, no framework,
no cookies, no analytics.

- `index.html`: the home page. The big block between `chart:start` and `chart:end` is the drawn chart; leave it alone and
  edit the words around it.
- `privacy.html`: the privacy policy and disclaimer.
- `assets/`: stylesheet, one small script (the boat and the red light), typefaces and pictures.
- `design/redesign-plan.md`: the idea behind the design, and its rules. `design/website-design.md`: the older plan; its
  copy rules still hold, its look doesn't.
- `design/chart/`: draws the chart from the app's own data: `python3 design/chart/build.py <app repo>`.
- `design/screens/`: draws the picture of the app's screen, until there are real screenshots.

## Look at it on your computer

Open `index.html` in a browser, or for a closer match to the live site:

```bash
python3 -m http.server 8000   # then open http://localhost:8000
```

## Publishing (owner)

- The live site, solentcompanion.com, is whatever is on `main`: merging into it publishes in a minute or two.
- **There's no sign-up form** (owner, 25 Dec 2026). Its Cloudflare Worker, `solent-join`, can be deleted in Cloudflare; a
  copy of its code is in `worker/`.
- **When the app is on Google Play,** follow the note in `index.html` (search for "WHEN THE APP IS LISTED").

## Rules for the copy

The same as the app's: never say "safe", alerts are "advisory", and every claim must match the
shipped app. See `design/website-design.md`, section 3.
