# Solent Companion website: design

> **Older plan.** The look, sections and sign-up below were replaced on 25 December 2026 by `redesign-plan.md`. The copy
> rules still hold.

The plan behind the site, from the product and UX team (Rex, Nova, Pixel, Wren), written from the
app repo's briefs:
`documents/competition-and-niche-opportunities.md`, `documents/design-and-development-plan.md`,
`documents/privacy-policy-draft.md` and `documents/release-and-play-console.md` in
[solent-companion-](https://github.com/theDoodleGuy/solent-companion-).

Date: 2026-10-19, rewritten 2026-12-25 for the app as it is now. Items marked **Owner** need a decision or a detail from you.

**Owner's aim (24 and 25 Dec 2026):** the app is not being sold and there is no marketing plan. It stays
free, simple and useful, and the site's job is to let sailors find it, trust it and get it. If
enough people use it, any extra value worth paying for can be worked out later.

---

## 1. Brief (Rex)

### Objective

Get Solent sailors using a free app. The page shows what the app does for a day's sailing, in the order
the day happens, then takes an email so we can send it.

### The site's three jobs, in order

1. **Sign up testers** for the closed test (now) and then send people to Google Play (later).
2. **Host the privacy policy** at a public URL. Google Play requires one, and the app links to it
   from Settings (`privacy_policy_url`).
3. **Earn trust** with sailors who will be sceptical of a new app touching their safety at sea:
   be specific about the Solent, say plainly what the app does not do, and show the working.

### Audience

Anyone who sails the Solent: owners, new skippers and charterers. They already juggle a wind app, a tide
app and an almanac, so the page has to show that this one saves them time.

### How we'll know it's working

People sign up for the test, then install it from Google Play and keep using it on the water.
Nothing more is tracked.

No analytics on the site: it matches the app's promise (no tracking) and keeps the privacy page
honest. If we need visit counts later, use a cookieless, self-hosted counter and update the
privacy page first.

### What we're deliberately not doing

No marketing plan, no blog, no newsletter, no ads, no social embeds, no cookie banner (nothing
to consent to).
One page plus the privacy page is enough for a closed test.

---

## 2. Sitemap and flows (Nova)

```mermaid
flowchart TD
    Home["/ (home)"] --> Signup["#join: join the closed test"]
    Home --> Privacy["/privacy.html"]
    Home --> Disclaimer["/privacy.html#disclaimer"]
    Signup --> Mail["Email the owner (mailto) or a form, Owner's choice"]
    App["App: Settings > Privacy policy"] --> Privacy
    Play["Google Play listing"] --> Privacy
    Play -.later.-> Home
```

### Home page, top to bottom

| # | Section | What it answers |
|---|---|---|
| 1 | **Hero** | What is it, and is it free? |
| 2 | **At a glance** | Nothing to set up; only the Solent; your position stays on your phone |
| 3 | **What it does** | Today, passage and best start, steering by eye, wind and tide on the map, ships, Underway |
| 4 | **Three cards** | Bars and Hurst, no signal, night mode |
| 5 | **Who made this** | Paul, in his own voice |
| 6 | **The limits** | Measured accuracy and what not to rely on |
| 7 | **Get the app** | How to get it before it's on Google Play, and the form |
| 8 | **Questions** | Cost, chart apps, signal, data, trust, location |

### Interaction rules

- One primary action, repeated: **Join the closed test** (hero, after features, at the end).
  After launch it becomes **Get it on Google Play**.
- Works without JavaScript. The only script toggles the mobile menu, and the page reads fine if
  it doesn't run.
- Mobile first: most visitors arrive from a club WhatsApp group or forum on a phone.
- Every illustration has a text alternative that says what it shows, not "screenshot".
- Accessibility: WCAG 2.2 AA contrast, visible focus rings, a "Skip to content" link, 44 px
  minimum tap targets, respects `prefers-reduced-motion` and `prefers-color-scheme`.

### Getting the app

It's going on Google Play, starting with a closed test (`documents/google-play.md` in the app repo). Until it's
public, the form (sent by the Worker in `worker/join-form.js`) emails the owner, who adds each person to the test and
sends the install link. The page gives no date. Once it's public, swap the form for a Google Play button.

---

## 3. Words (Wren)

Wren writes the copy and checks it against the app's copy deck, so the site and the app use the
same words. Plain and factual: the site describes the app, it doesn't sell it.

### Rules carried over from the app

- **Never "safe"**, "safer", "safety net" or "all clear". Use "advisory", "aid", "keep clear",
  "above / below your margin".
- Use the app's terms exactly: Moving Prohibited Zone (MPZ), height of tide, charted depth,
  clearance, margin, draft, Underway.
- Every claim matches the shipped app. No "real-time" (AIS can be minutes old; say "live, from
  AIS"), no numbers we can't back.
- No exclamation marks. Plain English; sailing terms only where sailors use them.

### Headline and supporting lines

- **H1:** One free app for a day on the Solent.
- **Main action:** Get the app.
- Say "free" about today. Don't promise "free forever".
- Figures come from the app repo: `documents/qa-report-sailor-test-2026-12-24.md` and `CLAUDE.md`. If the
  app changes, change them here.

### SEO metadata

| Page | Title (≤ 60) | Description (≤ 155) |
|---|---|---|
| Home | Solent Companion: ships, MPZs and tide gates for the Solent | A free Android companion for Solent sailors: big ships and their Moving Prohibited Zones, tide gates and local notices. Advisory only. |
| Privacy | Privacy policy and disclaimer · Solent Companion | What Solent Companion stores, what it fetches, and what it never sends. Your position stays on your phone. |

---

## 4. Visual design (Pixel)

The site borrows the app's visual system so the two look like one product: calm,
instrument-like, high contrast. "A good chartplotter, not a lifestyle app."

### Tokens (CSS custom properties in `assets/css/site.css`)

| Token | Light | Dark | From the app |
|---|---|---|---|
| `--surface` | #FFFFFF | #0B1D2A | `surface` |
| `--surface-alt` | #F2F6F9 | #102735 | new: section banding |
| `--text` | #0B1D2A | #E6EEF3 | `on-surface` |
| `--text-muted` | #3D5566 | #A9BBC7 | `on-surface-muted` |
| `--primary` | #0B5CAD | #6CB2F5 | `primary` |
| `--on-primary` | #FFFFFF | #0B1D2A | |
| `--alert` | #C21A1A | #FF6B60 | `status-alert` (MPZ) |
| `--caution` | #B25E00 | #F2A541 | `status-caution` (fast craft) |
| `--ok` | #0F6E4E | #4CC79B | `status-ok` (above margin) |
| `--notice` | #6A3FB0 | #B79CF0 | `notice-area` |
| `--night` | #000000 / #C4241C | same | night mode demo only |

All text pairs meet 4.5:1; large headings meet 3:1 at minimum, and most meet 7:1.

### Type, spacing and shape

- The system font stack: Roboto on Android (the app's family), San Francisco on Apple, Segoe on
  Windows. No web fonts, so no font requests to Google and nothing to declare on the privacy page.
  Tabular figures for every number.
- Fluid scale: body 17–18 px, H2 28–36 px, H1 36–56 px.
- Spacing scale from the app: 4, 8, 12, 16, 24, 32, 48, plus 64 and 96 for sections.
- Radius 16 for cards and the phone frame, 8 for chips. Flat; one soft shadow on the phone
  illustrations only.

### Imagery

- `design/screens/draw.py` draws the app's screens. The coast, buoys, tidal streams, passage, MPZ and ship
  tracks are the app's own results (`passage-example.json`, Cowes to Yarmouth on 5 June 2027 with a 12 kn
  north-westerly). The weather, tide times and ship names are made up, and the page says so.
- To redraw: `python3 draw.py <app repo>`, `node shoot.js`, `python3 save.py`.
- **Owner, later:** real screenshots can replace `assets/img/app-*.webp` at the same size (768 by 1600).

---

## 5. What's left for the site

- [ ] At the Play Store launch: swap the "Join the closed test" actions for the Google Play badge
      and link.
