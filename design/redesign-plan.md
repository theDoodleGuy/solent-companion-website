# Redesign plan: the page is a chart

25 December 2026. Built the same day; the owner approved the mock-up.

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
| Pencil line and a small boat | A route from the public app's planner, 32 miles. The boat sails it as you scroll |
| Land | Where the words go |
| Red box off Calshot | An MPZ at true scale round a 300 m ship |
| Green button | Get the app. Plain, with rounded corners: the owner hated the buoy shape and its label |
| Magenta | Only for the caution, as on a chart |
| Below the chart | Solid blocks, in this order: out on the water (deep blue), the caution (white), Google Play (deep blue), Paul (white), questions (pale blue), contact (deep blue) |
| Red light | Turns the page red, as the app does at night. In the header on computers; on phones only beside "Red at night", so the header stays the name and Get the app |

## Rules that keep it from slipping back

- Sand is only ever land on the chart. Sections between are deep water blue, white or pale blue, never two the same in a row.
- The block straight after the chart is deep blue: the chart ends in white water, so white there hides where it stops (29 Dec 2026).
- Two typefaces: Archivo, and a pencil hand for two short notes at most.
- If something's added to the chart, take something else off.
- No depths on the chart (27 Dec 2026): the public app has none, so numbers here would mislead. Never say a route has enough water.
- Turns are marked with the app's own waypoint symbol, from the owner's sketch (28 Dec 2026): a square with a cross running out past it. Buoys are moved out a little so both show.
- `app-passage.webp` is a real screenshot (app repo, `documents/play-store/screenshots/02-passage.png`) in a drawn frame. `design/screens/draw.py` made the old drawing.
- Every buoy and time is real, or marked as an example.
- On a phone, pieces of the chart sit between the words, never under them.

To redraw the chart: `python3 design/chart/build.py <app repo>`. It fits between two marks in `index.html`.

## Still to do

1. New tide figures, if the work in the app repo's `documents/southampton-high-water.md` improves them.
