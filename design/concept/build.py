"""Builds the redesign mock-up: python3 build.py <app repo>. Reads voyage.json, which the app's planner worked out."""
import json, math, sys
from pathlib import Path
from chart import APP, HERE, W, H, XY, region, soundings, coast, smooth, KY
V = json.loads((HERE / "voyage.json").read_text())
MARKS = json.loads((APP / "content/seamarks.json").read_text())["seamarks"]
INK, MAG = "#1c1a17", "#a8157d"
p = lambda la, lo: XY(la, lo)

# Boxes where words go: no soundings or buoys printed under them.
CLEAR = [(690, 60, 1700, 860)]
free = lambda x, y: not any(a < x < c and b < y < d for a, b, c, d in CLEAR)

buoys, at = "", []
for m in sorted(MARKS, key=lambda m: not m["lights"]):
    if m["kind"] != "BUOY" or not m["name"] or m["category"] not in ("PORT", "STARBOARD", "NORTH", "SOUTH", "EAST", "WEST"): continue
    x, y = p(m["lat"], m["lon"])
    if not (20 < x < W - 20 and 20 < y < H - 20) or not free(x, y) or any(math.hypot(x - a, y - b) < 52 for a, b in at): continue
    at.append((x, y)); c = m["category"]
    shape = {"PORT": '<path d="M-4 0V-11H5V0Z" fill="#d3222a"/>', "STARBOARD": '<path d="M-6 0L1 -13L7 0Z" fill="#1c8a43"/>'}.get(c)
    if not shape:
        a, b = {"NORTH": "uu", "SOUTH": "dd", "EAST": "ud", "WEST": "du"}[c]
        t = lambda k, y0: f"M-3 {y0}h6l-3 -5z" if k == "u" else f"M-3 {y0-5}h6l-3 5z"
        shape = f'<path d="M-3 0L-1.5 -12H1.5L3 0Z" fill="#f2c200"/><path d="{t(a,-20)}{t(b,-14)}" fill="{INK}"/>'
    light = m["lights"][0] if m["lights"] else None
    flare = '<path d="M2 -10C10 -14 20 -26 24 -34C16 -30 6 -22 2 -10Z" fill="#c2189b" stroke="none"/>' if light else ""
    buoys += f'<g transform="translate({x:.0f} {y:.0f})">{flare}{shape}<circle r="2" fill="#fff"/><text x="10" y="10">{m["name"].title() if m["name"].isupper() else m["name"]}</text></g>'

NOTES = [(480, 440, 780, 530), (280, 1780, 700, 1870), (480, 3360, 800, 3440), (1420, 1030, 1700, 1170), (1080, 4080, 1420, 4340), (1040, 1090, 1440, 1490)]
clear = lambda x, y: free(x, y) and not any(a < x < c and b < y < d for a, b, c, d in NOTES) and not any(-22 < x - a < 105 and -30 < y - b < 24 for a, b in at)
snd = "".join(s for x, y, s in soundings() if clear(x, y))

pts = [p(*w["at"]) for w in V["wp"]]
del pts[-1]
line = "M" + "L".join("%.0f %.0f" % q for q in pts)
times = [V["best"]["start"]] + [l["end"] for l in V["best"]["legs"]]
fix = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="11"/><circle cx="{x:.0f}" cy="{y:.0f}" r="1.6" fill="#3a3a44"/>' for (x, y), w in list(zip(pts, V["wp"]))[4:-1:2])
hand = lambda x, y, t, r=0, s=44, a="start": f'<text transform="translate({x} {y}) rotate({r})" font-size="{s}" text-anchor="{a}">{t}</text>'
ft = "".join(hand(pts[i][0] + 18, pts[i][1] - 10, times[i], -4, 36) for i in (5, 6, 8, 12, 14, 16))

def rose(cx, cy, r):
    o = f'<g transform="translate({cx} {cy}) rotate(-90)" fill="none" stroke="{MAG}" stroke-width="1"><circle r="{r}"/><circle r="{r-14}"/><circle r="{r*.62:.0f}"/>'
    for d in range(0, 360, 2):
        l = 14 if d % 10 == 0 else 7; a = math.radians(d); s, c = math.sin(a), -math.cos(a)
        o += f'<path d="M{s*r:.1f} {c*r:.1f}L{s*(r-l):.1f} {c*(r-l):.1f}"/>'
        if d % 30 == 0: o += f'<text transform="rotate({d}) translate(0 {-r-8})" text-anchor="middle" fill="{MAG}" stroke="none" font-size="17">{d:03d}°</text>'
    return o + f'<path d="M0 {-r+18}L7 -20L0 -{r*.2:.0f}L-7 -20Z" fill="{MAG}"/><path d="M0 {r-20}V20M{-r+20} 0H-20M{r-20} 0H20"/><path d="M0 -14l4 10 11 0-9 7 4 11-10-7-10 7 4-11-9-7 11 0z" fill="{MAG}" stroke="none"/></g>'

ship = V["ships"][0]; poly = lambda g: "M" + "L".join("%.1f %.1f" % p(*q) for q in g) + "Z"
sx, sy = p(*ship["at"])
L = 300 / 111320 * KY * 1.15
# The chart's own turn: north is left, so a true course is drawn 90 degrees less.
hull = f'<g transform="translate({sx:.0f} {sy:.0f}) rotate({ship["cog"]-90})"><path d="M0 {-L:.1f}q4.5 6 4.5 11V2H-4.5V{-L+11:.1f}q0 -5 4.5 -11Z" fill="{INK}"/></g>'
names = [(50.7985, -1.090, "PORTSMOUTH", 30), (50.800, -1.150, "GOSPORT", 24), (50.7480, -1.299, "COWES", 26), (50.7265, -1.160, "RYDE", 26), (50.690, -1.095, "BEMBRIDGE", 20), (50.6985, -1.518, "YARMOUTH", 24), (50.7680, -1.536, "LYMINGTON", 24), (50.7936, -0.9897, "HAYLING", 20)]
nm = "".join(f'<text x="{p(a,b)[0]:.0f}" y="{p(a,b)[1]:.0f}" font-size="{s}">{t}</text>' for a, b, t, s in names)
water = "".join(f'<text transform="translate({x} {y}) rotate({r})" font-size="{s}">{t}</text>' for x, y, r, s, t in ((640, 1560, 97, 40, "Spithead"), (560, 3170, 62, 40, "The West Solent"), (470, 1230, 80, 24, "Horse and Dean Sand"), (1180, 4395, 42, 26, "Needles Channel"), (1010, 4640, 44, 22, "The Shingles")))
svg = f'''<svg id="c" viewBox="0 0 {W} {H}" aria-hidden="true"><path d="{region(smooth, 10)}" fill="#d8ebf5"/><path d="{region(smooth, 5)}" fill="#a5d0e8"/><path d="{region(smooth, 0)}" fill="#a9c49c"/>
<g class="s" font-size="13.5" text-anchor="middle">{snd}</g><path d="{region(coast, .5)}" fill="#efcd82" stroke="{INK}" stroke-width="1.2"/>
<g class="nm" text-anchor="middle">{nm}</g><g class="wt" text-anchor="middle">{water}</g>{rose(1240, 1290, 170)}
<g class="b" stroke="{INK}" stroke-width=".8">{buoys}</g>
<path d="{poly(ship["pad"])}" fill="none" stroke="{MAG}" stroke-dasharray="4 3"/><path d="{poly(ship["mpz"])}" fill="#c21a1a" fill-opacity=".28" stroke="#c21a1a" stroke-width="2"/>{hull}
<g class="pen" fill="none" stroke="#3a3a44"><path d="{line}" stroke-width="3.2"/><path d="{line}" stroke-width="1.2" transform="translate(1.5 1)" opacity=".5"/>{fix}</g>
<g class="hand">{ft}{hand(500, 508, "off we go, 10:00", -5, 46)}{hand(290, 1850, "tide goes west, ride it", -3, 42)}{hand(490, 3430, "put the kettle on", -5, 42)}{hand(1110, 4120, "Hurst! goes like a train", 38, 40)}</g>
<g id="div" fill="none" stroke="{INK}" stroke-width="2.5"></g></svg>'''

HTML = (HERE / "page.html").read_text().replace("<!--CHART-->", svg)
(HERE / "index.html").write_text(HTML)
print(len(HTML) // 1024, "KB", "ship at", round(sx), round(sy))
