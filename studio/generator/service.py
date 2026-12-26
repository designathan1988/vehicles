"""Service cars: stickers that follow the body, a lit roof sign, a light bar. Used by designs from their `trim` step."""
import numpy as np
import materials
from forms import box, brick, loft, move, rounded, slab
from model import FLIP
from outside_parts import plain
from panel import join
from signs import WHITE, mark, sign_uv
from skin import All, Grow, Half, Line, outline, plan_view, side_view

TINTS = dict(livery_white=(.80, .80, .80), livery_navy=(.010, .022, .085), livery_gold=(.62, .36, .03), livery_black=(.012, .012, .013), livery_blue=(.012, .060, .300))
materials.MAP.update({k: ("livery", v) for k, v in TINTS.items()})


def panels(b):
    """The painted fields of the side, each with its node: (node of the left side, field)."""
    L, i, o = b.L, b.inside, b.outside
    arch = [o("arch_f", .001), o("arch_r", .001)]
    rest = [o("door_f"), o("door_r"), *arch, o("lamp_front", .003), o("lamp_rear", .003), o("hood"), o("tailgate")]
    return [("door_fl", i("door_f")), ("door_rl", i("door_r")), ("vehicle", All(*rest, Half((0, 0, 1), -.4))), ("vehicle", All(*rest, Grow(L["fender"], -.004), Half((0, 0, -1), -.4)))]


def stick(b, area, tint, name=None, places=None, view=side_view, lift=.0014):
    """A sticker over every panel it crosses. area: (z of its front end, y low, z of its rear end, y high), or outline points when it is plain colour.
    name: a mark of the shared picture, upright and readable on both sides; without it, plain colour."""
    m = b.model
    shape = Line(outline(area), view) if name is None else Line(outline([(area[0], area[1]), (area[0], area[3]), (area[2], area[3]), (area[2], area[1])]), view)
    for node, field in panels(b):
        if places and node not in places:
            continue
        p, n, t = plain(b, All(shape, Grow(field, -.0015), r=0), lift, 0, 0)
        if not len(t):
            continue
        right = node[:-1] + "r" if node != "vehicle" else node
        if name is None:
            uv = np.tile(WHITE, (len(p), 1))
            m.add(node, tint, p, n, t, uv), m.add(right, tint, p * FLIP, n * FLIP, t[:, ::-1], uv)
            continue
        u0, v0, u1, v1 = mark(name)
        s, h = (area[0] - p[:, 2]) / (area[0] - area[2]), (p[:, 1] - area[1]) / (area[3] - area[1])
        uv = lambda a: np.column_stack([u0 + (u1 - u0) * a, v1 + (v0 - v1) * h])
        m.add(node, tint, p, n, t, uv(s)), m.add(right, tint, p * FLIP, n * FLIP, t[:, ::-1], uv(1 - s))


def wide(name, high):
    """How wide a mark is when it is so high."""
    u0, v0, u1, v1 = mark(name)
    return high * (u1 - u0) / (v1 - v0)


def on_hood(b, name, tint, z, high):
    """A word on the bonnet, read by whoever stands ahead."""
    w = wide(name, high) / 2
    shape = Line(outline([(-w, z - high / 2), (w, z - high / 2), (w, z + high / 2), (-w, z + high / 2)]), plan_view)
    p, n, t = plain(b, All(shape, b.inside("hood"), r=0), .0014, 0, 0)
    u0, v0, u1, v1 = mark(name)
    for q, k, f in ((p, n, t), (p * FLIP, n * FLIP, t[:, ::-1])):
        b.model.add("hood", tint, q, k, f, np.column_stack([u0 + (u1 - u0) * (q[:, 0] + w) / (2 * w), v0 + (v1 - v0) * (q[:, 2] - z + high / 2) / high]))


def roof(b, z):
    return b.at(0.0, z, plan_view, (0, 1, 0))[0]


def sign_box(b, words, z=-.02, size=(.46, .135, .15)):
    """A lit box across the roof, words ahead and behind, on a dark foot."""
    m = b.model
    w, h, deep = size
    at = roof(b, z) + [0, .030, 0]
    m.add("roof_unit", "gloss_black", *box((w + .05, .034, deep + .03), .010, 1, at - [0, .006, 0]))
    shell = [np.column_stack([a[:, 0], np.full(len(a), y), a[:, 1]]) + at for a, y in ((rounded(w, deep, .035), .010), (rounded(w * .985, deep * .92, .034), h * .55), (rounded(w * .93, deep * .66, .030), h * .93), (rounded(w * .88, deep * .50, .024), h))]
    p, n, t = loft(shell, sharp=60)
    u0, v0, u1, v1 = sign_uv(words)
    mid, half = (u0 + u1) / 2, (h / w) * 0 + .5 * min(1.0, w / h / 8 * 1.0)
    s = (p[:, 0] - at[0]) / w * np.where(n[:, 2] >= 0, 1, -1)
    q = (p[:, 1] - at[1]) / h
    flat = np.abs(n[:, 2]) > .45  # words only on the two faces; the ends and the top are lit and blank
    uv = np.column_stack([np.where(flat, mid + s * half * 2, u0 + .02), np.where(flat, v1 + (v0 - v1) * np.clip(q, .02, .98), v0 + (v1 - v0) * .5)])
    face = flat[t].all(1)
    m.add("roof_unit", "sign", p, n, t[face], uv)
    m.add("roof_unit", "sign", p, n, t[~face], np.tile([u0 + .02, (v0 + v1) / 2], (len(p), 1)))


def light_bar(b, z=-.06, wide_=1.16):
    """Two blue lenses on a dark rail, a clear one between them."""
    m = b.model
    at = roof(b, z) + [0, .034, 0]
    m.add("roof_unit", "gloss_black", *box((wide_ - .04, .026, .20), .010, 1, at))
    for x in (-.44, .44):
        p = b.at(x, z, plan_view, (0, 1, 0))[0]
        m.add("roof_unit", "gloss_black", *box((.07, at[1] - p[1] + .012, .13), .010, 1, (x, (at[1] + p[1]) / 2 - .002, z)))
    def lens(x0, x1, deep, material, high=.070):
        rows = []
        for s in np.linspace(0, 1, 7):
            x = x0 + (x1 - x0) * s
            k = 1 - .34 * max(0.0, abs(x) - wide_ * .40) / (wide_ * .10)  # the ends narrow
            a = rounded(deep * k, high, .024)
            rows.append(np.column_stack([np.full(len(a), x), a[:, 1] + high / 2 + .010, a[:, 0]]) + at)
        m.add("roof_unit", material, *loft(rows, sharp=50))
    lens(-wide_ / 2, -.115, .225, "lamp_beacon"), lens(.115, wide_ / 2, .225, "lamp_beacon"), lens(-.108, .108, .200, "chrome", .060)
    for x in (-.112, .112, -.345, .345):
        m.add("roof_unit", "gloss_black", *box((.010, .078, .235), .004, 1, at + [x, .046, 0]))


def fleet_box(fl, b, z, size, colour, part=0, up=.05):
    """The same roof unit for the farther levels."""
    p, n, t = brick(size, .01)
    fl.add(p + roof(b, z) + [0, up + size[1] / 2, 0], n, t, part, colour=colour)
