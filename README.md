# Solent Companion website

The website for [Solent Companion](https://github.com/theDoodleGuy/solent-companion-),
an Android companion app for sailing the Solent. Plain HTML and CSS: no build step, no framework,
no cookies, no analytics.

- `index.html`: the home page. The big block between `chart:start` and `chart:end` is the drawn chart; leave it alone and
  edit the words around it.
- `privacy.html`: the privacy policy and disclaimer.
- `assets/`: stylesheet, two small scripts (the boat and the red light; the contact form), typefaces and pictures.
- `design/redesign-plan.md`: the idea behind the design, and its rules. `design/website-design.md`: the older plan; its
  copy rules still hold, its look doesn't.
- `design/chart/`: draws the chart from the app's own data: `python3 design/chart/build.py <app repo>`.
- `design/screens/`: made the old drawing of the app's screen. The site now shows a real screenshot.
- `worker/contact-form.js`: the code that emails messages from the contact form. It runs on Cloudflare, not here.

## Look at it on your computer

Open `index.html` in a browser, or for a closer match to the live site:

```bash
python3 -m http.server 8000   # then open http://localhost:8000
```

## Publishing (owner)

- The live site, solentcompanion.com, is whatever is on `main`: merging into it publishes in a minute or two.
- **The contact form** is sent by a Cloudflare Worker, set up on 29 December 2026 (below).
- **The app is on Google Play.** Its address is in `index.html` in the menu, the top button, the Google Play section and the search-engine details.

## The contact form (owner)

The old sign-up form's Worker, `solent-join`, is reused with new code, so don't delete it. This is set up already; to do it again,
or after changing `worker/contact-form.js`, in the Cloudflare dashboard:

1. Workers & Pages, then `solent-join`, then **Edit code**. Replace everything with `worker/contact-form.js`, then **Deploy**.
2. **Settings**, then **Variables and Secrets**, then **Add**. Type: Secret. Name: `TO`. Value: your own email address. Deploy.
   It must be a verified address in Email Routing. Never put it in this repo, which anyone can read.
3. **Settings**, then **Bindings**: there should still be a "Send email" one named `SEND`.
4. **Settings**, then **Domains & Routes**, then **Add**, then **Custom domain**: `contact.solentcompanion.com`.

## Rules for the copy

The same as the app's: never say "safe", alerts are "advisory", and every claim must match the
shipped app. See `design/website-design.md`, section 3.
