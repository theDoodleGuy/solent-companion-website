"""Draws the website's app pictures. Real: the coast, buoys, tidal streams, planned passage, MPZ and
keep-clear tracks, all worked out by the app's own code (passage-example.json) and content files.
Made up: the weather, tide times and ships. Writes HTML to out/; shoot.js turns it into images.

    python3 draw.py ../../../Solent-companion- && NODE_PATH=$(npm root -g) node shoot.js
"""
import json, math, re, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
APP = Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "../../../Solent-companion-")
EX = json.loads((HERE / "passage-example.json").read_text())
MARKS = json.loads((APP / "content/seamarks.json").read_text())["seamarks"]

INK, MUTED, BLUE, LINE, RAISED = "#0B1D2A", "#3D5566", "#0B5CAD", "#D3DDE5", "#EEF3F7"
ALERT, CAUTION, TIDE = "#C21A1A", "#B25E00", "#00696B"
SEA, LAND = "#A9CDE0", "#EFEDE2"

# --- coast, from the app's depth grid -------------------------------------------------------------
ROWS, COLS, PER = 336, 912, 960.0
grid = np.frombuffer((APP / "personal/depths.bin").read_bytes(), np.uint8).reshape(ROWS, COLS)
wet = (grid > 0).astype(float)
wet = np.pad(wet, 1, mode="edge")
for _ in range(2):
    p = np.pad(wet, 1, mode="edge")
    wet = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 4 * wet) / 8
land = np.pad(1 - wet[1:-1, 1:-1], 1, constant_values=0)


def coast():
    """Closed outlines of the land, as (lat, lon), by marching squares."""
    seg = {}
    H, L = land.shape
    for r in range(H - 1):
        for c in np.nonzero((np.minimum(np.minimum(land[r, :-1], land[r, 1:]), np.minimum(land[r + 1, :-1], land[r + 1, 1:])) < 0.5)
                            & (np.maximum(np.maximum(land[r, :-1], land[r, 1:]), np.maximum(land[r + 1, :-1], land[r + 1, 1:])) >= 0.5))[0]:
            a, b, d, e = land[r, c], land[r, c + 1], land[r + 1, c + 1], land[r + 1, c]
            f = lambda x, y: (0.5 - x) / (y - x)
            T, R, B, K = ("h", r, c), ("v", r, c + 1), ("h", r + 1, c), ("v", r, c)
            code = (a >= .5) * 8 + (b >= .5) * 4 + (d >= .5) * 2 + (e >= .5)
            for s, t in {1: [(K, B)], 2: [(B, R)], 3: [(K, R)], 4: [(R, T)], 5: [(K, T), (R, B)], 6: [(B, T)], 7: [(K, T)],
                         8: [(T, K)], 9: [(T, B)], 10: [(T, R), (B, K)], 11: [(T, R)], 12: [(R, K)], 13: [(R, B)], 14: [(B, K)]}[int(code)]:
                seg[s] = t
    def xy(k):
        kind, r, c = k
        if kind == "h":
            a, b = land[r, c], land[r, c + 1]; r, c = r, c + (0.5 - a) / (b - a)
        else:
            a, b = land[r, c], land[r + 1, c]; r, c = r + (0.5 - a) / (b - a), c
        return 50.95 - (r - 0.5) / PER, -1.75 + (c - 0.5) / PER
    loops = []
    while seg:
        k = start = next(iter(seg)); pts = []
        while k in seg:
            pts.append(xy(k)); k = seg.pop(k)
        if len(pts) > 12:
            loops.append(pts)
    return loops


COAST = coast()


class View:
    def __init__(self, west, south, east, w, h=None, north=None):
        self.w, self.west = w, west
        self.k = w / (east - west)
        self.ky = self.k / math.cos(math.radians(50.77))
        self.h = h or (north - south) * self.ky
        self.north = south + self.h / self.ky

    def __call__(self, lat, lon):
        return (lon - self.west) * self.k, (self.north - lat) * self.ky

    def path(self, pts, close=True):
        return "M" + "L".join("%.1f %.1f" % self(*p) for p in pts) + ("Z" if close else "")

    def sees(self, lat, lon, m=8):
        x, y = self(lat, lon)
        return -m < x < self.w + m and -m < y < self.h + m

    def base(self):
        d = "".join(self.path(l) for l in COAST if any(self.sees(*p, 60) for p in l))
        return f'<rect width="{self.w}" height="{self.h}" fill="{SEA}"/><path d="{d}" fill="{LAND}" fill-rule="evenodd" stroke="#C9C6B4" stroke-width=".8"/>'


def mark(m, x, y, s=1.0):
    cat, o = m["category"] or "", 'stroke="#1A1A1A" stroke-width="1"'
    if m["kind"] != "BUOY":
        return ""
    g = ""
    if cat == "PORT":
        g = f'<rect x="-4.5" y="-4.5" width="9" height="9" fill="#D1202F" {o}/>'
    elif cat == "STARBOARD":
        g = f'<path d="M0-6L5.5 4.5H-5.5Z" fill="#1E8C3A" {o}/>'
    elif cat in ("NORTH", "SOUTH", "EAST", "WEST"):
        u, d = "M0{0}l3.4 5h-6.8Z", "M0{0}l3.4-5h-6.8Z"
        a, b = {"NORTH": (u, u), "SOUTH": (d, d), "EAST": (u, d), "WEST": (d, u)}[cat]
        off = lambda t, up, dn: t.format(up if t is u else dn)
        top = f'<path d="{off(a, -19, -14)}{off(b, -13, -8)}" fill="#1A1A1A" stroke="#fff" stroke-width=".6"/>'
        bands = {"NORTH": ("#1A1A1A", "#F2C200", None), "SOUTH": ("#F2C200", "#1A1A1A", None),
                 "EAST": ("#1A1A1A", "#F2C200", "#1A1A1A"), "WEST": ("#F2C200", "#1A1A1A", "#F2C200")}[cat]
        n = 2 if bands[2] is None else 3
        body = "".join(f'<rect x="-3.5" y="{-6 + i * 13 / n:.1f}" width="7" height="{13 / n:.1f}" fill="{bands[i]}"/>' for i in range(n))
        g = top + body + f'<rect x="-3.5" y="-6" width="7" height="13" fill="none" {o}/>'
    elif cat == "SPECIAL":
        g = f'<circle r="3.6" fill="#F2C200" {o}/><path d="M-2.6-10l5.2 5m0-5l-5.2 5" stroke="#1A1A1A" stroke-width="1.6"/>'
    if g and m["lights"]:
        g += '<path d="M4 -4L11 -11" stroke="#C2189B" stroke-width="2.4" stroke-linecap="round"/>'
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({s})">{g}</g>' if g else ""


def marks(v, named_only=False, skip_special=True, s=.9, gap=0, keep=(), avoid=()):
    out, at = "", list(avoid)
    order = sorted(MARKS, key=lambda m: (m["name"] not in keep, not m["name"], m["category"] == "SPECIAL"))
    for m in order:
        if not v.sees(m["lat"], m["lon"]) or (named_only and not m["name"]) or (skip_special and m["category"] == "SPECIAL"):
            continue
        x, y = v(m["lat"], m["lon"])
        if gap and any(math.hypot(x - a, y - b) < gap for a, b in at):
            continue
        g = mark(m, x, y, s)
        if g:
            at.append((x, y)); out += g
    return out


def arrow(kind, x, y, to, size):
    w, halo = size, 3
    if kind == "tide":
        tail = f"M{.5*w} {.92*w}C{.32*w} {.82*w} {.34*w} {.72*w} {.5*w} {.63*w}C{.66*w} {.54*w} {.66*w} {.46*w} {.5*w} {.34*w}"
        head, tw, col = f"M{.5*w} {.06*w}L{.76*w} {.38*w}L{.24*w} {.38*w}Z", .11 * w, TIDE
    else:
        tail = f"M{.5*w} {.92*w}L{.5*w} {.28*w}"
        head, tw, col = f"M{.5*w} {.06*w}L{.68*w} {.38*w}L{.5*w} {.30*w}L{.32*w} {.38*w}Z", .065 * w, INK
    j = 'stroke-linecap="round" stroke-linejoin="round"'
    return (f'<g transform="translate({x - w/2:.1f} {y - w/2:.1f}) rotate({to:.0f} {w/2} {w/2})">'
            f'<path d="{tail}" fill="none" stroke="#fff" stroke-width="{tw + halo}" {j}/><path d="{head}" fill="#fff" stroke="#fff" stroke-width="{halo}" {j}/>'
            f'<path d="{tail}" fill="none" stroke="{col}" stroke-width="{tw}" {j}/><path d="{head}" fill="{col}"/></g>')


def ship(x, y, cog, colour, length=26, fast=False):
    L, b = length, length * .42 / 2
    t = -L / 2
    hull = (f"M0 {t}L{b} {t+.45*L}V{-t}H{-b}V{t+.45*L}Z" if fast else
            f"M0 {t}Q{b} {t+.18*L} {b} {t+.35*L}V{-t}H{-b}V{t+.35*L}Q{-b} {t+.18*L} 0 {t}Z")
    chev = f'<path d="M{-b*.64} {t+.72*L}L0 {t+.56*L}L{b*.64} {t+.72*L}" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>' if fast else ""
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({cog})"><path d="{hull}" fill="{colour}" stroke="#fff" stroke-width="4" stroke-linejoin="round" paint-order="stroke"/>{chev}</g>'


def label(v, text, lat, lon, size=12, colour="#3a3a34", anchor="middle"):
    x, y = v(lat, lon)
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" text-anchor="{anchor}" fill="{colour}" stroke="#fff" stroke-width="3" paint-order="stroke" stroke-linejoin="round">{text}</text>'


def icon(file, size=24, colour=INK, module="feature/map"):
    x = (APP / module / "src/main/res/drawable" / f"{file}.xml").read_text()
    out = ""
    for p in re.findall(r"<path(.*?)/>", x, re.S):
        d = re.search(r'pathData="([^"]+)"', p)[1]
        out += f'<path d="{d}" ' + (f'fill="none" stroke="{colour}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>' if "strokeColor" in p else f'fill="{colour}"/>')
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24">{out}</svg>'


CSS = """
@font-face{font-family:R;src:url(roboto.woff2);font-weight:100 1000}
*{box-sizing:border-box;margin:0}body{font:400 15px/1.35 R;color:#0B1D2A;background:transparent;font-variant-numeric:tabular-nums}
.phone{width:384px;height:800px;padding:10px;background:#0B1D2A;border-radius:46px;overflow:hidden}
.scr{position:relative;width:364px;height:780px;border-radius:37px;overflow:hidden;background:#fff;display:flex;flex-direction:column}
.bar{display:flex;justify-content:space-between;padding:12px 26px 6px;font-size:14px;font-weight:600;flex:none}
.nav{flex:none;display:flex;background:#EEF3F7;padding:10px 6px 18px}.nav div{flex:1;text-align:center;font-size:12px;font-weight:500;color:#3D5566}
.nav span{display:grid;place-items:center;width:58px;height:30px;margin:0 auto 3px;border-radius:15px}.nav .on{color:#0B5CAD;font-weight:700}.nav .on span{background:#0B5CAD}
.pad{padding:6px 18px;flex:1;overflow:hidden}.row{display:flex;align-items:center;gap:10px}.sp{flex:1}
.t1{font-size:23px;font-weight:600}.t2{font-size:17px;font-weight:600}.m{color:#3D5566}.s{font-size:13px}.b{color:#0B5CAD;font-weight:600}
.chips{display:flex;gap:8px;margin:8px 0 6px}.chips b{border:1px solid #3D5566;border-radius:9px;padding:7px 11px;font-weight:500;font-size:14px;white-space:nowrap}.chips .on{background:#0B5CAD;color:#fff;border-color:#0B5CAD}
.now{background:#EEF3F7;border-radius:16px;padding:10px 16px;display:grid;grid-template-columns:1.25fr 1fr 1fr;gap:4px 10px;margin:8px 0 10px}.now .t2{grid-column:1/-1}.fig{font-size:24px;font-weight:600;line-height:1.2;white-space:nowrap}
table{border-collapse:collapse;font-size:14px;width:100%}td{padding:4px 0;text-align:center}td:first-child{text-align:left;color:#3D5566;font-size:13px;white-space:nowrap}tr:first-child td{font-weight:600}
.card{border:1px solid #3D5566;border-radius:12px;padding:11px 12px;flex:1}.card.on{border:3px solid #0B5CAD;padding:9px 10px}
.end{border:1px solid #3D5566;border-radius:12px;padding:11px 14px;display:flex;gap:12px;align-items:center;margin-bottom:8px}.end .m{width:36px;font-size:14px}
.disc{flex:none;width:30px;height:30px;border-radius:50%;background:#0B5CAD;color:#fff;display:grid;place-items:center;font-weight:700}
.tile{flex:1;background:#EEF3F7;border:1px solid #3D5566;border-radius:12px;padding:7px 9px;display:flex;gap:8px;align-items:center}
.sheet{position:absolute;left:0;right:0;bottom:0;background:#fff;border-radius:26px 26px 0 0;padding:10px 22px 26px;box-shadow:0 -6px 20px #0002}.grab{width:36px;height:4px;border-radius:2px;background:#3D5566;margin:0 auto 14px}
.fab{width:48px;height:48px;border-radius:14px;background:#0B5CAD;display:grid;place-items:center;box-shadow:0 2px 6px #0004}
.pill{background:#fff;border-radius:9px;padding:6px 11px;font-size:13px;font-weight:600;box-shadow:0 1px 4px #0003}
"""


def page(name, body, w, h):
    (HERE / "out" / f"{name}.html").write_text(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><body data-w="{w}" data-h="{h}">{body}')


def nav(on):
    out = ""
    for n in ("today", "map", "tides", "settings"):
        a = n == on
        out += f'<div class="{"on" if a else ""}"><span>{icon("ic_nav_" + n, 22, "#fff" if a else MUTED, "app")}</span>{n.title()}</div>'
    return f'<div class="nav">{out}</div>'


def phone(name, inner, tab, clock="09:00"):
    bar = f'<div class="bar"><span>{clock}</span><svg width="44" height="16"><path d="M1 13h3V9H1zM6 13h3V6H6zM11 13h3V2h-3z" fill="{INK}"/><rect x="20" y="3" width="20" height="10" rx="3" fill="{INK}"/></svg></div>'
    page(name, f'<div class="phone"><div class="scr">{bar}{inner}{nav(tab) if tab else ""}</div></div>', 384, 800)


def sym(kind, to, size=24):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}" style="flex:none;overflow:visible">{arrow(kind, size/2, size/2, to, size)}</svg>'


# --- Today ----------------------------------------------------------------------------------------
turns = [(-1.4, 4.2), (4.9, 1.0), (8.0, 2.4), (11.1, 4.35), (12.2, 4.2), (13.3, 4.3), (17.3, 1.1), (20.2, 2.4), (23.4, 4.4), (25.5, 4.3)]


def tide(t):
    for (a, h), (b, g) in zip(turns, turns[1:]):
        if a <= t <= b:
            u = (t - a) / (b - a)
            # The middle points are on the rise, so pass through them without stopping.
            if (b, g) in (turns[2], turns[7]):
                return h + (g - h) * (1 - math.cos(math.pi / 2 * u))
            if (a, h) in (turns[2], turns[7]):
                return h + (g - h) * math.sin(math.pi / 2 * u)
            return h + (g - h) * (1 - math.cos(math.pi * u)) / 2


CW, CH = 328, 108
X, Y = lambda t: 22 + t / 24 * (CW - 26), lambda h: CH - 18 - h / 5 * (CH - 34)
curve = "M" + "L".join(f"{X(t/10):.1f} {Y(tide(t/10)):.1f}" for t in range(0, 241))
axis = "".join(f'<path d="M22 {Y(h):.1f}H{CW-4}" stroke="{LINE}"/><text x="0" y="{Y(h)+4:.1f}" font-size="11" fill="{MUTED}">{h} m</text>' for h in (0, 2, 4)) + \
    "".join(f'<text x="{X(t):.0f}" y="{CH-2}" font-size="11" fill="{MUTED}" text-anchor="middle">{t:02d}</text>' for t in (0, 6, 12, 18))
chart = (f'<svg width="{CW}" height="{CH}">{axis}<path d="{curve}L{X(24):.1f} {Y(0):.1f}L22 {Y(0):.1f}Z" fill="{BLUE}" opacity=".12"/><path d="{curve}" fill="none" stroke="{BLUE}" stroke-width="2.5"/>'
         f'<path d="M{X(9):.1f} 14V{Y(0):.1f}" stroke="{INK}" stroke-width="1.5"/><circle cx="{X(9):.1f}" cy="{Y(tide(9)):.1f}" r="5" fill="{INK}" stroke="#fff" stroke-width="2"/>'
         f'<text x="{X(9):.0f}" y="11" font-size="12" font-weight="600" text-anchor="middle">Now {tide(9):.1f} m</text></svg>')
hrs = [9, 10, 11, 12, 13, 14]
rows = [("Time", [f"{h:02d}" for h in hrs]), ("Wind from", [sym("wind", 135, 20) for _ in hrs]), ("Wind kn", [11, 12, 12, 12, 13, 13]), ("Gusts kn", [15, 16, 16, 17, 18, 18]),
        ("Waves m", ["0.2"] * 6), ("Off Cowes m", ["0.3", "0.3", "0.3", "0.4", "0.4", "0.4"]), ("Tide m", [f"{tide(h):.1f}" for h in hrs])]
table = "<table>" + "".join(f"<tr><td>{a}</td>" + "".join(f'<td style="{"background:#EEF3F7;" if i == 0 else ""}">{x}</td>' for i, x in enumerate(b)) + "</tr>" for a, b in rows) + "</table>"
turn = lambda n, t, h, c="": f'<div class="row" style="padding:3px 0;{c}"><span class="sp">{n}</span><b style="font-weight:600">{t}</b><span>{h} m</span></div>'
phone("today", f'''<div class="pad"><div class="row"><span class="t1 sp">Southampton</span><span class="b">Change place</span></div>
<div class="chips"><b class="on">Today</b><b>Sun 6</b><b>Mon 7</b><b>Tue 8</b><b>Wed 9</b></div><div class="m s">All times are UK time (BST)</div>
<div class="now"><div class="t2">Now</div><div><div class="m s">Wind</div><div class="fig">NW 11 kn</div><div class="s" style="white-space:nowrap;font-size:12.5px">Moderate breeze (force 4), gusts 15 kn</div></div><div><div class="m s">Tide</div><div class="fig">{tide(9):.1f} m</div><div class="s">Rising</div></div><div><div class="m s">Waves</div><div class="fig">0.2 m</div><div class="s">From NW</div></div></div>
<div class="t2">Tides</div>{turn("Low tide", "04:54", "1.0", f"color:{MUTED}")}{turn("High tide (double)", "about 11:05 and 13:20", "4.3")}{turn("Low tide", "17:18", "1.1")}
<div style="margin:6px 0 10px">{chart}</div><div class="t2" style="margin-bottom:4px">Hour by hour</div>{table}</div>''', "today")

# --- Map: wind and tide ---------------------------------------------------------------------------
v = View(-1.425, 50.657, -1.185, 364, h=664)
arrows, cells = "", []
for s in EX["streams"]:
    if v.sees(*s["at"], -16) and s["kn"] >= .2:
        x, y = v(*s["at"]); cells.append((x, y))
        arrows += arrow("tide", x, y, s["to"], 40 * (.6 + .4 * min(1, s["kn"] / 3)))
mid = v.north - 290 / v.ky, v.west + 182 / v.k
near = min((s for s in EX["streams"] if s["kn"] > .5), key=lambda s: math.hypot(s["at"][0] - mid[0], (s["at"][1] - mid[1]) * .63))
for i in range(3):
    for j in range(5):
        x, y = 60 + i * 122, 60 + j * 112
        if all(math.hypot(x - a, y - b) > 44 for a, b in cells) and y < 480:
            arrows += arrow("wind", x, y, 135, 40 * (.6 + .4 * 12 / 30)); cells.append((x, y))
towns = "".join(label(v, *t) for t in (("Cowes", 50.7565, -1.3075, 14), ("Calshot", 50.8125, -1.335, 13), ("Fawley", 50.8285, -1.352, 13), ("Lee", 50.8085, -1.2015, 13), ("Wootton", 50.727, -1.232, 12), ("Warsash", 50.853, -1.298, 12)))
ships = "".join(ship(*v(a, b), c, col, L, f) for a, b, c, col, L, f in ((50.8395, -1.3335, 135, "#1B6E3C", 34, False), (50.7935, -1.2985, 205, "#1250B5", 26, True), (50.7765, -1.243, 285, "#A3172A", 34, False), (50.778, -1.337, 80, "#8A2A9B", 20, False), (50.7585, -1.2475, 100, "#8A2A9B", 20, False)))
COMP = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
eye = lambda: icon("ic_shown", 16, MUTED)
tiles = (f'<div style="position:absolute;left:10px;right:10px;bottom:10px;background:#fff;border-radius:16px;padding:10px;box-shadow:0 2px 8px #0004"><div class="row" style="gap:8px;align-items:stretch">'
         f'<div class="tile">{sym("wind", 135, 32)}<div class="sp"><div class="row m s" style="gap:4px"><span class="sp">Wind</span>{eye()}</div><div style="font-weight:600;font-size:14px;white-space:nowrap">12 kn from NW</div><div class="m" style="font-size:12px">Gusts 17, force 4</div></div></div>'
         f'<div class="tile">{sym("tide", near["to"], 32)}<div class="sp"><div class="row m s" style="gap:4px"><span class="sp">Tide</span>{eye()}</div><div style="font-weight:600;font-size:14px;white-space:nowrap">{near["kn"]:.1f} kn to {COMP[round(near["to"] / 22.5) % 16]}</div></div></div></div>'
         f'<div class="row" style="margin-top:10px">{icon("ic_day_back", 22, MUTED)}<b class="sp" style="text-align:center;font-weight:600">Sat 12:00</b><span class="b s">Now</span>{icon("ic_day_on", 22, BLUE)}</div>'
         f'<div style="position:relative;height:18px;margin:6px 8px 0"><div style="position:absolute;top:7px;left:0;right:0;height:4px;border-radius:2px;background:{LINE}"></div><div style="position:absolute;top:7px;left:0;width:21%;height:4px;background:{BLUE}"></div><div style="position:absolute;left:19%;width:18px;height:18px;border-radius:50%;background:{BLUE}"></div></div></div>')
fabs = "".join(f'<div class="fab">{icon(i, 24, "#fff")}</div>' for i in ("ic_route", "ic_my_position", "ic_layers"))
phone("map", f'<div style="position:relative;flex:1;overflow:hidden"><svg width="364" height="664" viewBox="0 0 364 664" style="display:block">{v.base()}{marks(v, named_only=True, s=.75, gap=30, avoid=cells)}{towns}{arrows}{ships}</svg><div class="pill" style="position:absolute;left:12px;top:10px"><span style="color:#0F6E4E">●</span> Ships live</div><div style="position:absolute;right:12px;top:10px;display:grid;gap:10px">{fabs}</div>{tiles}</div>', "map")

# --- Passage --------------------------------------------------------------------------------------
pts = [w["at"] for w in EX["wp"]]
p = View(-1.53, 50.694, -1.268, 364, h=182)
xy = [p(*q) for q in pts]
line = "M" + "L".join("%.1f %.1f" % q for q in xy)
disc = lambda q, n, r=11: f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="{r}" fill="#fff"/><circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="{r-2}" fill="{BLUE}"/><text x="{q[0]:.1f}" y="{q[1]+4:.1f}" font-size="11.5" font-weight="700" fill="#fff" text-anchor="middle">{n}</text>'
# Turns closer than a disc overlap on the phone too: draw the first and last over them.
order = [1, len(xy) - 2, *range(2, len(xy) - 2), 0, len(xy) - 1]
route = f'<path d="{line}" fill="none" stroke="#fff" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/><path d="{line}" fill="none" stroke="{BLUE}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>' + "".join(disc(xy[i], i + 1) for i in order)
pm = f'<svg width="364" height="182" style="display:block">{p.base()}{marks(p, named_only=True, s=.7, gap=24, avoid=xy)}{label(p, "Yarmouth", 50.7005, -1.4945, 12)}{label(p, "Cowes", 50.7555, -1.2935, 12)}{label(p, "Beaulieu River", 50.7875, -1.405, 11)}{route}</svg>'
hm = lambda m: f"{m // 60} h {m % 60} min"
nowt, best = EX["now"], EX["best"]
card = lambda title, t, on, when: (f'<div class="card {"on" if on else ""}"><div class="m s" style="font-weight:600">{title}</div><div class="t1" style="font-size:22px">{when}</div><div class="t2" style="font-size:16px;margin-bottom:5px">{hm(t["min"])}</div>'
    f'<div class="row s" style="gap:6px;margin-bottom:3px">{sym("tide", 0 if t["help"] > 0 else 180, 22)}{abs(t["help"]):.1f} kn {"with you" if t["help"] > 0 else "against"}</div><div class="row s" style="gap:6px">{sym("wind", 135, 22)}Wind 12 kn</div></div>')
phone("passage", f'''<div class="row" style="padding:4px 14px 10px"><span style="transform:translateY(2px)">{icon("ic_day_back", 24, INK)}</span><span class="t2 sp">Plan a route</span><span class="b">Clear</span></div>{pm}
<div class="pad" style="padding-top:12px"><div class="row"><div class="sp"><div class="end"><span class="m">From</span><b style="font-weight:600">Cowes</b></div><div class="end"><span class="m">To</span><b style="font-weight:600">Yarmouth</b></div></div>{icon("ic_swap", 24, BLUE)}</div>
<div style="border:2px solid #B25E00;background:#EEF3F7;border-radius:12px;padding:9px 12px;margin:2px 0 10px"><div class="t2" style="font-size:15px;margin-bottom:3px">Advisory: this route doesn't know how deep the water is</div><div class="s">It follows channels, buoys and open water, so it can cross water too shallow for your boat. Check every leg on your chart before you go.</div></div>
<div class="row" style="gap:8px;align-items:stretch;margin:4px 0 10px">{card("Start now", nowt, False, nowt["start"])}{card("Best start", best, True, best["start"])}</div>
<div class="b" style="margin-bottom:40px">Best start on other days</div><div style="font-size:23px;font-weight:600">{EX["nm"]:.1f} nm, {hm(best["min"])}</div><div class="t2" style="font-size:16px">Arrive {best["end"]} BST</div></div>''', "map")

find = lambda n: next(m for m in MARKS if m["name"] == n)
KIND = {"PORT": "Port-hand buoy", "NORTH": "North cardinal", "STARBOARD": "Starboard-hand buoy"}
steps = ""
for i in (2, 3, 4):
    w, l, t = EX["wp"][i], EX["legs"][i], best["legs"][i]
    aim = re.match(r"mark=(.*) ahead=(.*) (\S+) astern", l["aim"])
    head = f"Head for {aim[1]}" if aim[1] != "null" else f"{aim[2]} dead ahead"
    steps += (f'<div style="border-top:1px solid {LINE};padding:12px 0"><div class="row" style="gap:12px"><span class="disc">{i+1}</span><svg width="30" height="38" viewBox="-13 -22 26 32" style="flex:none">{mark(find(w["mark"]), 0, 0, 1)}</svg><div class="sp"><div class="t2" style="font-size:16px">{w["mark"]}</div><div class="m s">{KIND[w["kind"].split()[1]]}, {w["light"]}</div><div class="s">Keep it to {"port" if w["port"] else "starboard"}</div></div><b style="font-weight:600;font-size:16px">{best["legs"][i-1]["end"]}</b></div>'
              f'<div style="margin:10px 0 0 42px"><div class="t2" style="font-size:16px">{head}</div><div class="row s" style="gap:14px;margin-top:3px"><b style="font-weight:600;font-size:15px">{l["M"]:03.0f}° by compass</b><span class="m">{l["T"]:03.0f}° true</span><span>{l["nm"]:.1f} nm</span></div>'
              f'<div class="row s" style="gap:6px;margin-top:4px">{sym("tide", (t["to"] - l["T"]) % 360, 20)}Tide {t["stream"]:.1f} kn<span style="margin-left:8px">Steer {t["steerM"]:03.0f}° by compass, to allow for the tide</span></div></div></div>')
page("legs", f'<div style="width:380px;background:#fff;border-radius:20px;padding:4px 20px 4px"><div style="margin-top:-1px">{steps}</div></div>', 380, 0)

# --- Ships ----------------------------------------------------------------------------------------
q = View(-1.3365, 50.7685, -1.2765, 364, h=450)
big, ferry = EX["ships"][0], EX["ships"][1]
clear = "".join(f'<path d="{q.path(c)}" fill="{CAUTION}" fill-opacity=".12" stroke="{CAUTION}" stroke-width="1.5" stroke-dasharray="6 4"/>' for c in ferry["clear"][:1])
mpz = f'<path d="{q.path(big["pad"])}" fill="none" stroke="{ALERT}" stroke-dasharray="3 2"/><path d="{q.path(big["mpz"])}" fill="{ALERT}" fill-opacity=".3" stroke="{ALERT}" stroke-width="2"/>'
bx, by = q(*big["at"]); fx, fy = q(*ferry["at"])
named = "".join(label(q, n, find(n)["lat"] - .0019, find(n)["lon"], 11, "#8E1172") for n in ("West Bramble", "Thorn Knoll", "Bourne Gap", "South Bramble"))
sm = f'<svg width="364" height="450" style="display:block">{q.base()}{marks(q, named_only=True, s=1)}{named}{clear}{mpz}<circle cx="{bx:.0f}" cy="{by:.0f}" r="22" fill="none" stroke="{BLUE}" stroke-width="3"/>{ship(bx, by, big["cog"], "#1B6E3C", 34)}{ship(fx, fy, ferry["cog"], "#1250B5", 26)}{ship(*q(50.7785, -1.2905), 300, "#8A2A9B", 20)}</svg>'
fig = lambda a, b: f'<div><div class="m s">{a}</div><div class="fig">{b}</div></div>'
phone("ships", f'<div style="position:relative;flex:1">{sm}<div class="pill" style="position:absolute;left:12px;top:10px"><span style="color:#0F6E4E">●</span> Ships live</div></div><div class="sheet"><div class="grab"></div><div class="t1">EXAMPLE STAR</div><div class="m">Cargo ship · 300 m</div><div class="t2" style="margin:12px 0 2px">Position 20 s old</div><div>Shown where it should be now, from its last reported speed and course.</div><div style="margin:12px 0">Moving Prohibited Zone (MPZ) shown: 1000 m ahead of the bow, 100 m either side.</div><div style="border-top:1px solid {LINE};padding-top:12px;display:flex;gap:30px">{fig("Length", "300 m")}{fig("Speed", "11.0 kn")}{fig("Course", "040°")}</div></div>', None, "12:04")

# --- Alert ----------------------------------------------------------------------------------------
page("alert", f'''<div style="width:440px;background:#0B1D2A;border-radius:24px;padding:26px 22px 22px;color:#E6EEF3"><div style="text-align:center;font-size:54px;font-weight:300;line-height:1">12:21</div><div style="text-align:center;font-size:14px;color:#A9BBC7;margin:6px 0 22px">Sat 5 June</div>
<div style="background:#fff;color:{INK};border-radius:18px;padding:14px 16px;display:flex;gap:12px;margin-bottom:8px"><span class="disc" style="background:{ALERT}">{icon("ic_underway", 18, "#fff")}</span><div><div class="t2" style="font-size:16px">Advisory: large ship closing</div><div style="font-size:15px">EXAMPLE TRADER, 144 m, 11 kn. Could pass within 150 m of you in 4 min. Keep clear of her track.</div></div></div>
<div style="background:#16303F;border-radius:18px;padding:12px 16px;display:flex;gap:12px"><span class="disc">{icon("ic_underway", 18, "#fff")}</span><div><div style="font-weight:600">Underway: watching ships and gates</div><div style="font-size:14px;color:#A9BBC7">Advisory only. Keep a lookout and monitor VHF 12.</div></div></div></div>''', 440, 0)
print("tide 9:", round(tide(9), 1), "| mid stream", near["kn"], near["to"])
