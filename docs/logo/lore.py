"""Generates the lore mark: Trail's L, tilted 45° like fium's F, extruded back into a trail
that twists a quarter turn, split from the L by a gap so the mark stays transparent.
Depth goes straight left, as in fium's mark; seams are the extrusion's visible edges."""
import math, os, sys

U = 44
OUTLINE = [(0, 0), (U, 0), (U, 4 * U), (3.4 * U, 4 * U), (3.4 * U, 5 * U), (0, 5 * U)]  # L: fium's F stem, its top bar as the foot
TILT = -45      # degrees, about the L's centre, as fium's F
TURN = 90       # how far the trail twists, front to back
TRAIL = 600     # length of the twisting trail
GAP = 18        # clear space between the L and its trail, as fium's
SEAM = GAP      # clear space along the trail's visible edges
N = 240         # slices along the twist

LIGHT, DARK = "#1d1c1a", "#ecebe6"
PAPER, TERRACOTTA = "#f4ead6", "#c8471d"


def rotate(p, deg, c):
    t = math.radians(deg); co, si = math.cos(t), math.sin(t)
    return (c[0] + (p[0] - c[0]) * co - (p[1] - c[1]) * si, c[1] + (p[0] - c[0]) * si + (p[1] - c[1]) * co)


def hull(pts):
    """Convex hull, counter-clockwise (monotone chain)."""
    pts = sorted(set((round(x, 3), round(y, 3)) for x, y in pts))
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def inside(p, poly):
    c, j = False, len(poly) - 1
    for i in range(len(poly)):
        (xa, ya), (xb, yb) = poly[i], poly[j]
        if (ya > p[1]) != (yb > p[1]) and p[0] < (xb - xa) * (p[1] - ya) / (yb - ya) + xa: c = not c
        j = i
    return c


def d(polys, close=True):
    return "".join("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in p) + ("Z" if close else "") for p in polys)


C = (1.7 * U, 2.5 * U)          # the centre fium's F turns about
TILTED = [rotate(p, TILT, C) for p in OUTLINE]
MID = ((min(x for x, _ in TILTED) + max(x for x, _ in TILTED)) / 2, (min(y for _, y in TILTED) + max(y for _, y in TILTED)) / 2)
# which side of each outline edge is outside the L: +1 or -1 on the edge's left normal
def _in_l(p): return (0 < p[0] < U and 0 < p[1] < 5 * U) or (0 < p[0] < 3.4 * U and 4 * U < p[1] < 5 * U)
OUT = []
for k, a in enumerate(OUTLINE):
    b = OUTLINE[(k + 1) % len(OUTLINE)]; dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy)
    OUT.append(-1 if _in_l(((a[0] + b[0]) / 2 + dy / n * 0.5, (a[1] + b[1]) / 2 - dx / n * 0.5)) else 1)


def ease(s):
    s = min(1.0, max(0.0, s))
    return s * s * (3 - 2 * s)


def turn_at(depth):
    """The twist at a depth behind the L: eased from 0 at the L to TURN at the trail's start."""
    return TURN * ease(depth / TRAIL)


def depths(length, n=N):
    return [length * i / n for i in range(n + 1)]


def solid(zs, turn=turn_at):
    """Slices of the trail, front to back, in 3D: the L turned by the twist, moved back."""
    return [[(*rotate(p, turn(z), MID), -z) for p in TILTED] for z in zs]


def shapes(zs=None, turn=turn_at):
    """Ink (the trail's outline), seams to clear, the front slice, and the band the trail
    keeps to: the L's own height."""
    sl = solid(zs or depths(TRAIL), turn)
    n = len(OUTLINE)
    P = lambda p: (p[0] + p[2], p[1])        # depth goes straight left
    ps = [[P(p) for p in s] for s in sl]
    ink = [[s[k] for s in ps] + [s[(k + 1) % n] for s in reversed(ps)] for k in range(n)] + [ps[-1]]
    view = (-1, 0, 1)                         # toward the viewer, in model space

    def facing(i, k):
        k %= n
        A, B, A2 = sl[i][k], sl[i][(k + 1) % n], sl[i + 1][k]
        u = [B[j] - A[j] for j in range(3)]; v = [A2[j] - A[j] for j in range(3)]
        nr = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        ex, ey = u[0], u[1]
        if nr[0] * ey * OUT[k] - nr[1] * ex * OUT[k] < 0: nr = tuple(-c for c in nr)
        return sum(nr[j] * view[j] for j in range(3)) > 1e-9

    # a seam is an edge where both faces meeting there face the viewer and no slice
    # nearer the front covers it
    seams = []
    for k in range(n):
        run = []
        for i in range(len(sl)):
            seg = min(i, len(sl) - 2)
            ok = facing(seg, k - 1) and facing(seg, k) and not any(inside(ps[i][k], ps[j]) for j in range(i - 2))
            if ok: run.append(ps[i][k])
            else:
                if len(run) > 1: seams.append(run)
                run = []
        if len(run) > 1: seams.append(run)
    head = ps[0]
    ys = [y for _, y in [rotate(p, 0, MID) for p in TILTED]]
    top, bot = min(ys), max(ys)

    # a seam that stops near the trail's top or bottom carries on along its own line
    # until it leaves the trail, so the sliver beside it tapers out instead of ending flat
    def carry(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy) or 1
        return (b[0] + dx / n * 400, b[1] + dy / n * 400)
    near = lambda p: min(abs(p[1] - top), abs(p[1] - bot)) < 3 * SEAM
    for run in seams:
        if near(run[-1]): run.append(carry(run[-4 if len(run) > 3 else 0], run[-1]))
        if near(run[0]): run.insert(0, carry(run[3 if len(run) > 3 else -1], run[0]))
    return ink, seams, head, (top, bot)


def body(uid, paint, zs=None, turn=turn_at, clip=None, head_on=True):
    """The mark's paths: the trail, cut by its seams, by the L's hull grown by the gap
    (and everything right of it, which fium's trail never reaches) and kept within the
    L's height; then the L."""
    ink, seams, head, (top, bot) = shapes(zs, turn)
    xs = [x for p in ink + [head] for x, _ in p]
    x0, x1 = min(xs) - 2 * GAP, max(xs) + 2 * GAP
    y0, y1 = top - 2 * GAP, bot + 2 * GAP
    gap = hull(head + [(x + x1 - min(x for x, _ in head), y) for x, y in head])
    box = f'x="{x0:.1f}" y="{y0:.1f}" width="{x1-x0:.1f}" height="{y1-y0:.1f}"'
    clipdef = f'<clipPath id="{uid}c"><path d="{d([clip])}"/></clipPath>' if clip else ""
    g = f' clip-path="url(#{uid}c)"' if clip else ""
    return (f'<defs>{clipdef}<mask id="{uid}" maskUnits="userSpaceOnUse" {box}><rect {box} fill="#fff"/>'
            f'<path d="{d(seams, False)}" fill="none" stroke="#000" stroke-width="{SEAM}" stroke-linecap="round" stroke-linejoin="round"/>'
            + (f'<path d="{d([gap])}" fill="#000" stroke="#000" stroke-width="{2*GAP}"/>' if head_on else "") +
            f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1-x0:.1f}" height="{top-y0:.1f}" fill="#000"/>'
            f'<rect x="{x0:.1f}" y="{bot:.1f}" width="{x1-x0:.1f}" height="{y1-bot:.1f}" fill="#000"/></mask></defs>'
            f'<g{g}><g fill="{paint}" mask="url(#{uid})">' + "".join(f'<path d="{d([q])}"/>' for q in ink) + '</g>'
            + (f'<path d="{d([head])}" fill="{paint}"/>' if head_on else "") + '</g>')


def extent(zs=None, turn=turn_at):
    ink, _, head, (top, bot) = shapes(zs, turn)
    xs = [x for p in ink + [head] for x, _ in p]
    return min(xs), top, max(xs), bot


def mark(paint, pad=4, css=None, uid="m"):
    """paint: a fill colour, or None with css to switch colour by theme."""
    x0, y0, x1, y1 = extent()
    x0, y0, w, h = x0 - pad, y0 - pad, x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    fill = "currentColor" if css else paint
    style = f"<style>{css}</style>" if css else ""
    b = body(uid, fill)
    if css: b = b.replace('fill="currentColor"', 'class="m"')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {w:.1f} {h:.1f}" width="{w:.0f}" height="{h:.0f}">'
            f'{style}{b}</svg>')


# fium's F, for its wide header's scale: fium-wide is 109 px tall for the F's height
F_BARS = [[(0, 0), (U, 0), (U, 5 * U), (0, 5 * U)], [(0, 0), (3.4 * U, 0), (3.4 * U, U), (0, U)],
          [(0, 2.1 * U), (2.6 * U, 2.1 * U), (2.6 * U, 3.1 * U), (0, 3.1 * U)]]
_fy = [rotate(p, TILT, C)[1] for b in F_BARS for p in b]
FIUM_SCALE = 109 / (max(_fy) - min(_fy) + 8)       # fium-wide fits the F with 4 of padding each side


def stretch(paint):
    """The mark at a fixed height with a trail as long as the width it is given, as fium's.
    The trail's start holds the left edge and the L the right; between them the twist is
    drawn once and stretched across whatever width is left. The trail runs straight near
    both pieces, so the stretched middle meets them the same at any width."""
    ref = 300                                       # straight trail kept at each end
    _, top, _, bot = extent()
    s = FIUM_SCALE                                  # the L as large as fium's F
    height = round((bot - top) * s, 1)
    k = 2 * GAP                                     # mask margin

    # right: the L and a straight trail behind it, unturned
    zr = depths(ref + 200, 60)
    _, _, rx1, _ = extent(zr, lambda z: 0)
    rcut = min(x for x, _ in TILTED) - GAP - 200     # 200 of straight trail kept with the L
    # left: the trail's start, a straight trail turned the whole way
    zl = depths(ref + 200, 60)
    ink_l, _, _, _ = shapes(zl, lambda z: TURN)
    lx0 = min(x for p in ink_l for x, _ in p)
    lcut = lx0 + ref
    right_w, left_w = (rx1 - rcut) * s, (lcut - lx0) * s
    o = 4 / s                                       # 4 px of overlap at each join
    R = [(rcut - o, top - 10), (rx1 + 50, top - 10), (rx1 + 50, bot + 10), (rcut - o, bot + 10)]
    L = [(lx0 - 50, top - 10), (lcut + o, top - 10), (lcut + o, bot + 10), (lx0 - 50, bot + 10)]

    # middle: straight, twist, straight, with no L, stretched to the whole width and shown
    # only between the pieces. Its straight ends are long enough to reach under each piece
    # down to MIN_W wide, so the pieces always meet straight trail.
    T, MIN_W, half = 2 * TRAIL, 700, 125
    fr, fl = right_w / MIN_W + 0.04, left_w / MIN_W + 0.04
    X = T / (1 - fr - fl)
    m_r, m_l = fr * X - half, fl * X - half
    zm = depths(m_r + T + m_l, 3 * N)
    ink, seams, _, _ = shapes(zm, lambda z: TURN * ease((z - m_r) / T))
    xs = [x for p in ink for x, _ in p]
    mx0, mx1 = min(xs), max(xs)
    mbox = f'x="{mx0:.1f}" y="{top:.1f}" width="{mx1-mx0:.1f}" height="{bot-top:.1f}"'
    middle = (f'<svg x="0" y="0" width="100%" height="{height}" viewBox="{mx0:.1f} {top:.1f} {mx1-mx0:.1f} {bot-top:.1f}" '
              f'preserveAspectRatio="none"><defs><mask id="wm" maskUnits="userSpaceOnUse" {mbox}>'
              f'<rect {mbox} fill="#fff"/><path d="{d(seams, False)}" fill="none" stroke="#000" '
              f'stroke-width="{SEAM*s:.2f}" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></mask></defs>'
              f'<g fill="{paint}" mask="url(#wm)">' + "".join(f'<path d="{d([q])}"/>' for q in ink) + '</g></svg>')

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="{height}">',
           # the middle shows only between the two pieces: from the left piece's cut to the
           # right piece's, a rule anchored at 100% that a percentage alone cannot place
           f'<defs><mask id="wb" maskUnits="userSpaceOnUse" x="0" y="0" width="100%" height="{height}">'
           f'<rect x="{left_w:.1f}" y="0" width="100%" height="{height}" fill="#fff"/>'
           f'<svg x="100%" overflow="visible"><rect x="{-right_w:.1f}" y="0" width="{right_w + 2:.1f}" height="{height}" fill="#000"/></svg>'
           f'</mask></defs>',
           f'<g mask="url(#wb)">{middle}</g>',
           f'<g transform="scale({s:.5f}) translate({-lx0:.1f} {-top:.1f})">{body("wl", paint, zl, lambda z: TURN, L, head_on=False)}</g>',
           f'<svg x="100%" overflow="visible"><g transform="scale({s:.5f}) translate({-rx1:.1f} {-top:.1f})">'
           f'{body("wr", paint, zr, lambda z: 0, R)}</g></svg>',
           "</svg>"]
    return "\n".join(out)


def icon(bg, fg, size=512, scale=0.8):
    """The mark centred in a squircle tile."""
    inner = mark(fg, pad=0, uid="i")
    vb = [float(v) for v in inner.split('viewBox="')[1].split('"')[0].split()]
    b = inner.split(">", 1)[1].rsplit("</svg>", 1)[0]
    s = scale * size / max(vb[2], vb[3])
    cx, cy = vb[0] + vb[2] / 2, vb[1] + vb[3] / 2
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">'
            f'<defs><clipPath id="tile"><rect width="{size}" height="{size}" rx="{size*0.225:.1f}"/></clipPath></defs>'
            f'<g clip-path="url(#tile)"><rect width="{size}" height="{size}" fill="{bg}"/>'
            f'<g transform="translate({size/2} {size/2}) scale({s:.4f}) translate({-cx:.1f} {-cy:.1f})">{b}</g></g></svg>')


if __name__ == "__main__":
    outdir = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    os.makedirs(outdir, exist_ok=True)
    def save(name, s): open(os.path.join(outdir, name), "w").write(s + "\n")
    save("lore-light.svg", mark(LIGHT))
    save("lore-dark.svg", mark(DARK))
    save("lore-wide-light.svg", stretch(LIGHT))
    save("lore-wide-dark.svg", stretch(DARK))
    save("lore.svg", mark(None, css=f".m{{fill:{LIGHT}}}@media (prefers-color-scheme:dark){{.m{{fill:{DARK}}}}}"))
    save("lore-icon.svg", icon(PAPER, TERRACOTTA))
