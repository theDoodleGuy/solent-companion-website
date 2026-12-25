# Solent Companion website

The website for [Solent Companion](https://github.com/theDoodleGuy/solent-companion-),
an Android companion app for sailing the Solent. Plain HTML and CSS: no build step, no framework,
no cookies, no analytics.

- `index.html`: the home page (what it does, what it isn't, its limits, get the app, questions).
- `privacy.html`: the privacy policy and disclaimer. 
- `assets/`: stylesheet, one small script for the mobile menu, and pictures of the app's screens
  (drawn by `design/screens/`).
- `design/website-design.md`: the plan behind it.

## Look at it on your computer

Open `index.html` in a browser, or for a closer match to the live site:

```bash
python3 -m http.server 8000   # then open http://localhost:8000
```

## Publishing (owner)

- The live site, solentcompanion.com, is whatever is on `main`: merging into it publishes in a minute or two.
- **Sign-ups** go through the `solent-join` Cloudflare Worker (`worker/join-form.js`) to the owner's email.
  Redeploy it from Cloudflare if that file changes.
- **When the app can be installed,** put the link on the "Get the app" buttons and take the form away.

## Rules for the copy

The same as the app's: never say "safe", alerts are "advisory", and every claim must match the
shipped app. See `design/website-design.md`, section 3.
