"""Draws the chart into index.html, between its chart:start and chart:end marks: python3 build.py <app repo>.
The passage is voyage.json, which the app's own planner worked out. Needs numpy."""
import json, math, sys
from pathlib import Path
from chart import APP, HERE, W, H, XY, region, coast, smooth, KY
V = json.loads((HERE / "voyage.json").read_text())
MARKS = json.loads((APP / "content/seamarks.json").read_text())["seamarks"]
INK, MAG = "#1d2a35", "#8a0e65"
p = lambda la, lo: XY(la, lo)

pts = [p(*w["at"]) for w in V["wp"]][:-1]
times = [V["best"]["start"]] + [l["end"] for l in V["best"]["legs"]]
ship = V["ships"][0]; poly = lambda g: "M" + "L".join("%.1f %.1f" % p(*q) for q in g) + "Z"
sx, sy = p(*ship["at"])

# Only the buoys the passage turns at, well apart, so there's room to look at the water.
buoys, at = "", []
for q, w in zip(pts, V["wp"]):
    if not w.get("mark"): continue
    m = min(MARKS, key=lambda m: math.hypot(*(a - b for a, b in zip(p(m["lat"], m["lon"]), q))) if m["name"] and m["category"] in ("PORT", "STARBOARD", "NORTH", "SOUTH", "EAST", "WEST") else 9e9)
    x, y = p(m["lat"], m["lon"])
    if any(math.hypot(x - a, y - b) < 190 for a, b in at): continue
    at.append((x, y)); c = m["category"]
    shape = {"PORT": '<path d="M-5 0V-15H6V0Z" fill="#d3222a"/>', "STARBOARD": '<path d="M-8 0L1 -18L9 0Z" fill="#16803c"/>'}.get(c)
    if not shape:
        a, b = {"NORTH": "uu", "SOUTH": "dd", "EAST": "ud", "WEST": "du"}[c]
        t = lambda k, y0: f"M-4 {y0}h8l-4 -7z" if k == "u" else f"M-4 {y0-7}h8l-4 7z"
        shape = f'<path d="M-4 0L-2 -16H2L4 0Z" fill="#f2c200"/><path d="{t(a,-27)}{t(b,-18)}" fill="{INK}"/>'
    n = (m["name"].title() if m["name"].isupper() else m["name"]).replace("Gunard", "Gurnard")
    # Moved out from the turn, so the waypoint symbol and the buoy can both be seen.
    dx, dy = x - q[0], y - q[1]; d = math.hypot(dx, dy); out = 34 + max(0, dy / d) * (8 if c in ("PORT", "STARBOARD") else 34)
    x, y = q[0] + dx * out / d, q[1] + dy * out / d
    # The name goes on the side away from the line; Eastoke's line runs level, so its name goes below.
    where = 'y="34" text-anchor="middle"' if n == "Eastoke" else 'x="-16" y="1" text-anchor="end"' if q[0] > x else 'x="16" y="1"'
    buoys += f'<g transform="translate({x:.0f} {y:.0f})">{shape}<text {where}>{n}</text></g>'

# The app's own waypoint symbol (WaypointSymbol.kt), from the owner's sketch: a square, and a cross that runs out past it.
A, Q = 17, 17 * .52
cross = f"M{-A} 0H{A}M0 {-A}V{A}M{-Q:.1f} {-Q:.1f}H{Q:.1f}V{Q:.1f}H{-Q:.1f}Z"
way = "".join(f'<use href="#wp" x="{x:.0f}" y="{y:.0f}"/>' for x, y in pts)
line = "M" + "L".join("%.0f %.0f" % q for q in pts)
hand = lambda x, y, t, r=0, s=46: f'<text transform="translate({x} {y}) rotate({r})" font-size="{s}">{t}</text>'
L = 300 / 111320 * KY * 1.15
hull = f'<g transform="translate({sx:.0f} {sy:.0f}) rotate({ship["cog"]-90})"><path d="M0 {-L:.1f}q4.5 6 4.5 11V2H-4.5V{-L+11:.1f}q0 -5 4.5 -11Z" fill="{INK}"/></g>'
names = [(50.7985, -1.090, "Portsmouth"), (50.7450, -1.309, "Cowes"), (50.7265, -1.163, "Ryde"), (50.6985, -1.518, "Yarmouth"), (50.7680, -1.536, "Lymington"), (50.7936, -0.9897, "Hayling")]
nm = "".join(f'<text x="{p(a,b)[0]:.0f}" y="{p(a,b)[1]:.0f}">{t}</text>' for a, b, t in names)
north = f'<g transform="translate(1500 1250)" fill="none" stroke="{INK}" stroke-width="2"><circle r="58"/><path d="M58 0H-100"/><path d="M-100 0l34 -12v24z" fill="{INK}"/><text x="-122" y="9" text-anchor="end" font-size="26" stroke="none">N</text></g>'
chart = f'''<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><g id="wp" fill="none" stroke-linecap="round"><path d="{cross}" stroke="#fff" stroke-width="6.5"/><path d="M{-Q:.1f} {-Q:.1f}h{2*Q:.1f}v{2*Q:.1f}h{-2*Q:.1f}z" fill="#fff"/><path d="{cross}" stroke="#3a3a44" stroke-width="2.5"/></g><g id="ch"><rect width="{W}" height="{H}" fill="#fff"/><path d="{region(smooth, 10)}" fill="#e6f3f9"/><path d="{region(smooth, 5)}" fill="#c6e3f1"/><path d="{region(smooth, 0)}" fill="#cfdcc0"/>
<path d="{region(coast, .5)}" fill="#f5e2b3" stroke="#8d7c50" stroke-width="1.3"/>
<g class="nm" text-anchor="middle">{nm}</g>{north}<g stroke="{INK}" stroke-width=".8" class="b">{buoys}</g>
<path d="{poly(ship["mpz"])}" fill="#d3222a" fill-opacity=".2" stroke="#d3222a" stroke-width="2"/>{hull}
<path d="{line}" fill="none" stroke="#3a3a44" stroke-width="3.4" stroke-linejoin="round" stroke-linecap="round" id="track"/>{way}
<g class="hand">{hand(470, 500, "off we go, 10:00", -5)}{hand(1130, 4110, "Hurst! goes like a train", 38, 44)}</g></g></defs></svg>'''

PAGE = HERE.parent.parent / "index.html"
page = PAGE.read_text()
start, end = page.index("-->", page.index("<!-- chart:start")) + 3, page.index("<!-- chart:end")
PAGE.write_text(page[:start] + "\n" + chart + "\n" + page[end:])
print(len(chart) // 1024, "KB; ship at", round(sx), round(sy), "; buoys", len(at))
