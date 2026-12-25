"""The Solent as a sideways chart (west is down, north is left), from the app's own depths and buoys."""
import json, math, sys
from pathlib import Path
import numpy as np
APP = Path(sys.argv[1]); HERE = Path(__file__).parent
N, E, KY = 50.822, -0.845, 9500.0
KX = KY * math.cos(math.radians(50.75))
W, H = 1720, 5080
XY = lambda lat, lon: ((N - lat) * KY, (E - lon) * KX)
ROWS, COLS, PER = 336, 912, 960.0
raw = np.frombuffer((APP / "content/depths.bin").read_bytes(), np.uint8).reshape(ROWS, COLS)
dep = (raw.astype(float) - 50) / 10
land = raw == 0
wetness = np.where(land, 0.0, 1.0)


def blur(a, n):
    for _ in range(n):
        p = np.pad(a, 1, mode="edge"); a = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 4 * a) / 8
    return a


# Depths carried a little way ashore, so contours don't stop short of the coast.
d = np.where(land, -3.0, dep)
smooth = blur(d, 3)
coast = blur(wetness, 2)


def region(f, level, below=True):
    """SVG path round everywhere f is below (or above) level."""
    a = np.pad((level - f) if below else (f - level), 1, constant_values=-9.0)
    seg = {}
    ins = a >= 0
    code = ins[:-1, :-1] * 8 + ins[:-1, 1:] * 4 + ins[1:, 1:] * 2 + ins[1:, :-1] * 1
    for r, c in zip(*np.nonzero((code > 0) & (code < 15))):
        T, R, B, K = (0, r, c), (1, r, c + 1), (0, r + 1, c), (1, r, c)
        for s, t in {1: [(K, B)], 2: [(B, R)], 3: [(K, R)], 4: [(R, T)], 5: [(K, T), (R, B)], 6: [(B, T)], 7: [(K, T)], 8: [(T, K)], 9: [(T, B)],
                     10: [(T, R), (B, K)], 11: [(T, R)], 12: [(R, K)], 13: [(R, B)], 14: [(B, K)]}[int(code[r, c])]:
            seg[s] = t
    out = []
    while seg:
        k = next(iter(seg)); pts = []
        while k in seg:
            kind, r, c = k
            if kind == 0:
                u = a[r, c] / (a[r, c] - a[r, c + 1]); rr, cc = r, c + min(max(u, 0), 1)
            else:
                u = a[r, c] / (a[r, c] - a[r + 1, c]); rr, cc = r + min(max(u, 0), 1), c
            pts.append(XY(50.95 - (rr - .5) / PER, -1.75 + (cc - .5) / PER)); k = seg.pop(k)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        if len(pts) > 10 and max(xs) > -40 and min(xs) < W + 40 and max(ys) > -40 and min(ys) < H + 40:
            # Chaikin once: the grid's corners go, the shape stays.
            q = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                q += [(x0 * .75 + x1 * .25, y0 * .75 + y1 * .25), (x0 * .25 + x1 * .75, y0 * .25 + y1 * .75)]
            q = q[::2] if len(pts) > 40 else q
            out.append("M" + "L".join("%.0f %.0f" % p for p in q) + "Z")
    return "".join(out)


def soundings():
    # 255 is the grid's ceiling (20.5 m or more), not a depth, so nothing is printed there.
    out, step = [], 58
    for j in range(1, H // step):
        for i in range(1, W // step):
            x, y = i * step + (j % 2) * step / 2 + math.sin(i * 7 + j * 3) * 9, j * step + math.sin(i * 5 + j * 11) * 10
            lat, lon = N - x / KY, E - y / KX
            r, c = int((50.95 - lat) * PER), int((lon + 1.75) * PER)
            if 1 < r < ROWS - 2 and 1 < c < COLS - 2 and raw[r, c] < 255 and not land[r - 1:r + 2, c - 1:c + 2].any():
                v = dep[r, c]; a = abs(v); w = int(a); t = int(round((a - w) * 10)) % 10
                sub = f'<tspan dy="4" font-size="9">{t}</tspan>' if a < 21 and t else ""
                und = ' text-decoration="underline"' if v < 0 else ""
                out.append((x, y, f'<text x="{x:.0f}" y="{y:.0f}"{und}>{w}{sub}</text>'))
    return out


if __name__ == "__main__":
    V = json.loads((HERE / "voyage.json").read_text())
    svg = {"land": region(coast, .5), "dries": region(smooth, 0), "five": region(smooth, 5), "ten": region(smooth, 10)}
    print({k: len(v) for k, v in svg.items()})
    for w, t in zip(V["wp"], [V["best"]["start"]] + [l["end"] for l in V["best"]["legs"]]):
        print(t, w.get("mark"), w.get("sight"), [round(v) for v in XY(*w["at"])])
    print(V["nm"], V["best"]["min"], V["now"] and V["now"]["min"])
    snd = "".join(s for *_, s in soundings())
    (HERE / "parts.json").write_text(json.dumps({**svg, "snd": snd}))
    (HERE / "base.html").write_text(f'<body style="margin:0"><svg width="{W}" height="{H}" style="background:#fff"><path d="{svg["ten"]}" fill="#D9ECF6"/><path d="{svg["five"]}" fill="#A9D3EA"/><path d="{svg["dries"]}" fill="#A8C49A"/><path d="{svg["land"]}" fill="#EFCF86" stroke="#222"/><g font-size="13" font-family="Archivo" text-anchor="middle">{snd}</g></svg>')
