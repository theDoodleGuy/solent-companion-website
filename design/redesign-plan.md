# Redesign plan: the page is a chart

25 December 2026. A proposal: the live site hasn't changed. Mock-up: `concept/index.html`.

## The idea

The whole website is one long chart of the Solent, turned so that west is down. You scroll from Chichester to the
Needles along a pencilled passage, and each part of the app is explained where you'd use it. Sailors have spent hours
bent over a chart like this. Nobody else's app site looks like it, because nobody else's app is only the Solent.

It's drawn from the app's own data: depths, coast, buoys, and a passage its planner worked out. So the page is also proof
that the app works.

## What goes

The big headline beside a phone, rows of picture-and-text, three cards, icons, rounded boxes, the FAQ accordion, the
blue buttons. That's the template look.

## What replaces it

Second version, made calmer after the owner found the first "a bit busy". It dropped the folds, mug ring, notebook paper,
ruler border, compass rose, dividers and most of the buoys and soundings.

| On the page | What it does |
|---|---|
| The chart | Pale, with only the buoys the passage turns at |
| Pencil line and a small boat | A real passage, 31 miles. The boat sails it as you scroll |
| Land | Where the words go |
| Red box off Calshot | An MPZ at true scale round a 300 m ship |
| Green buoy button | Opens Google Play. Flashes Fl.G.5s, and says so |
| Magenta | Only for the caution, as on a chart |
| Below the chart | Deep blue, white and pale blue: Google Play, Paul, questions |
| Red light | Turns the page red, as the app does at night |

## Rules that keep it from slipping back

- Sand is only ever land on the chart. Sections between are deep water blue, white or pale blue, never two the same in a row.
- Two typefaces: Archivo, and a pencil hand for two short notes at most.
- If something's added to the chart, take something else off.
- Every buoy, depth and time is real, or marked as an example.
- On a phone, pieces of the chart sit between the words, never under them.

To rebuild the mock-up: `python3 words.py && python3 build.py <app repo>`. Edit `words.html`, not `index.html`.

## To build it (if the owner says yes)

1. Settle the wording with the owner.
2. Real screenshots from the owner's phone in place of the drawn one.
3. The Google Play link, once the app is listed. The sign-up form, thank-you page and Cloudflare Worker go (owner,
   25 December). Keyboard use, screen readers, reduced motion, and zoomed text.
4. The privacy page and link preview in the same style.
5. Speed: the chart is about 290 KB before compression. Test on an ordinary phone.
6. Fonts come from our own site, so the privacy promise holds. Reword "no web fonts" if it's said anywhere.
7. Credits for EMODnet and OpenStreetMap on the page, as their licences ask.
