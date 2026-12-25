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

| On the chart | What it does |
|---|---|
| Chart title block, engraved lettering | The name and what the app is. "Price in pounds: 0" |
| Pencil line with times | A real passage, 31 miles, leaving Chichester at 10:00 |
| Land | Where the words go, as on a real chart |
| Red box off Calshot | An MPZ at true scale round a 300 m ship |
| Magenta notes | The caution, in the ink charts use for warnings |
| Get the app button | A green buoy that flashes Fl.G.5s, and says so |
| Page from a notebook | The sign-up form, "Crew list" |
| Chart border | A small boat sails down it as you scroll, with your longitude |
| Mug ring, folds, tape | It's been used |

**Things to find:** click two points on the water and a pair of dividers measures the miles. *Red light* turns the page
into a chart table at night, as the app does.

## Rules that keep it from slipping back

- Colours are the chart's: buff land, green drying, blue shallows, white deep water, magenta notes. No brand blue.
- Two typefaces: Archivo for print, a pencil hand for the skipper. The hand only says what a skipper would write.
- Nothing is decoration only: every buoy, depth and time is real, or marked as an example.
- On a phone the chart runs out and you're looking at the chart table, with the form lying on it.
- "Not for navigation" is printed on it.

## To build it (if the owner says yes)

1. Move over the rest of the words: Underway, steering by eye, night mode, what works with no signal, and the questions.
2. Real screenshots from the owner's phone in place of the drawn one.
3. The working form, its error messages, keyboard use, screen readers, reduced motion, and zoomed text.
4. The privacy, thanks and link-preview pages in the same style.
5. Speed: the chart is about 350 KB before compression. Test on an ordinary phone.
6. Fonts come from our own site, so the privacy promise holds. Reword "no web fonts" if it's said anywhere.
7. Credits for EMODnet and OpenStreetMap on the page, as their licences ask.
