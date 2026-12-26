"""What turns the plain van into an ambulance or a courier's van: stripes, words, light bar, and what lies in the load space."""
import numpy as np
from forms import aim, box, brick, curve, lathe, loft, move, pipe, ring, rod, rounded, slab, spin, sweep_line
from cabin import cushion_block
from outside_parts import plain
from panel import panel, sweep
from signs import WHITE, mark, quad
from skin import All, Any, Grow, Half, Line, Out, front_view, outline, plan_view, side_view, unit
from van_body import HALF, REAR, pressed, skin_with, turned
from van_under import out_of

COLOURS = dict(livery_red=("livery", (.62, .020, .012)), livery_orange=("livery", (.85, .20, .012)), livery_blue=("livery", (.012, .050, .30)), livery_teal=("livery", (.010, .22, .21)), livery_white=("livery", (.80, .80, .80)),
               white_card=("plastic", (.62, .63, .63)), blue_card=("plastic", (.02, .10, .26)), mattress=("plastic", (.52, .13, .022)), steel=("metal", (.62, .63, .64)))


def white(part):
    p, n, t = part[:3]
    import panel as P
    if P.COARSE and len(t) > 8:
        from thin import thin
        p, n, t = thin(p, n, t, .003, .002)
    return p, n, t, np.tile(WHITE, (len(p), 1))


def sheets(b, stripe, colour, only=None):
    """One coloured band laid over every panel it crosses, broken at the gaps."""
    m, L, i, o = b.model, b.L, b.inside, b.outside
    thin = dict(offset=.0013, hem=0, r=0, error=.0008, bend=.02)
    leaf = Out(All(L["leaf"], REAR, r=0))
    body = [stripe, o("arch_f", .01), o("arch_r", .01), o("door_f"), Grow(Out(All(L["lamp_rear"], leaf, r=0)), -.004), Grow(leaf, -.006), o("hood", .006), Half((0, 0, 1), 2.12), Grow(Out(L["lamp_front"]), -.004)]
    blank = [pressed(L["blank_1"]), pressed(L["blank_2"])]
    if only != "leaf":
        m.add("vehicle", colour, *white(skin_with(b, All(*body), blank, **thin)))
        m.add("vehicle", colour, *white(turned(skin_with(b, All(*body, o("slide"), o("rail", .004)), blank[1:], **thin))))
        m.both("door_fl", colour, *white(skin_with(b, All(stripe, i("door_f"), Out(Grow(L["pane_f"], .024))), **thin)))
        m.add("door_slide_r", colour, *white(turned(skin_with(b, All(stripe, i("slide"), Out(Grow(L["pane_s"], .024))), **thin))))
    if only != "side":
        m.both("cargo_l", colour, *white(skin_with(b, All(stripe, i("leaf"), REAR, HALF, Out(Grow(L["pane_l"], .024))), [pressed(Line(outline([(.090, .640, .05), (.800, .640, .05), (.800, 1.135, .05), (.090, 1.135, .05)]), front_view), .007, .022, lambda p: (p[:, 2] < 0).astype(float))], **thin)))


def band(y0, y1, z0=None, z1=None, lean=0.0):
    """A level band in side view, with slanted ends where asked."""
    a, c = (-9 if z0 is None else z0), (9 if z1 is None else z1)
    return Line(np.array([(a, y0), (c, y0), (c + lean, y1), (a + lean, y1)], float), side_view)


def cling(b, part, view, toward, lift, deep=0.0, flip=False):
    """Presses a flat sticker onto the body, corner by corner."""
    p, n, t, uv = part
    q = p * [-1, 1, 1] if flip else p
    flat = view(q)[0]
    side = np.ones(len(flat)) if view is side_view else np.where(flat[:, 0] < 0, -1.0, 1.0)  # the surface is known on the left alone
    on = [b.at(u if view is side_view else abs(u), v, view, toward) for u, v in flat]
    r, k = np.array([a - c * (deep - lift) for a, c in on]), np.array([c for _, c in on])
    f = np.array([-1.0, 1, 1]) if flip else np.column_stack([side, np.ones((len(side), 2))])
    return r * f, k * f, t, uv


def word(b, name, colour, place, wide, sides=(1, -1), node="vehicle", lift=.0030, deep=0.0):
    """A word on the flank: it reads from left to right on both sides."""
    m = b.model
    p, n = b.at(*place)
    for s in sides:
        k = np.array([s, 1, 1.0])
        right = np.array([0, 0, -1.0]) * s
        up = unit(np.cross(n * k, right))
        nd = node if s > 0 else {"door_fl": "door_fr"}.get(node, node)
        m.add(nd, colour, *cling(b, quad(p * k, right, up, wide, mark(name), across=2, along=3), side_view, (1, 0, 0), lift, deep, s < 0))


def behind(b, name, colour, place, wide, node, lift=.0030, deep=0.0):
    m = b.model
    s = -1 if node == "cargo_r" else 1
    p, n = b.at(abs(place[0]), place[1], front_view, (0, 0, -1))
    p, n = (p - n * deep) * [s, 1, 1], n * [s, 1, 1]
    right = unit(np.cross((0, 1, 0), n))
    m.add(node, colour, *quad(p + n * lift, right, unit(np.cross(n, right)), wide, mark(name)))


def outside(b):
    b.model.tag = "out.trim"
    (ambulance_out if b.design.SERVICE == "ambulance" else courier_out)(b)


def inside(b):
    if b.design.SERVICE == "ambulance":
        b.model.tag = "cabin.load_bay"
        ambulance_in(b)
    else:
        parcels(b)


# ---------------------------------------------------------------- ambulance
def ambulance_out(b):
    m, d = b.model, b.design
    sheets(b, band(.735, .985), "livery_orange")
    sheets(b, band(1.010, 1.040), "livery_blue")
    word(b, "ambulancia", "livery_red", (-.215, 1.720), 1.02, (1,), deep=.007)
    word(b, "ambulancia", "livery_red", (-1.560, 1.700), 1.10, (1, -1), deep=.007)
    word(b, "heartbeat", "livery_blue", (.050 - .60, 1.440), .22, (1,), deep=.007)
    word(b, "192", "livery_blue", (.020, 1.440), .34, (1,), deep=.007)
    word(b, "resgate", "livery_blue", (-1.560, 1.430), .56, (1, -1), deep=.007)
    word(b, "192", "livery_white", (.900, .860), .30, (1, -1), "door_fl", lift=.0060)
    word(b, "heartbeat", "livery_white", (-.80, .860), .20, (1,), lift=.0060)
    # over the screen of the ambulance ahead the word is read in a mirror
    p, n = b.at(0, 2.170, plan_view, (0, 1, 0))
    right = np.array([1.0, 0, 0])
    m.add("hood", "livery_red", *cling(b, quad(p, right, np.cross(n, right), .90, mark("ambulancia_mirrored"), across=16, along=3), plan_view, (0, 1, 0), .0045))
    for node in ("cargo_l", "cargo_r"):
        behind(b, "192", "livery_white", (.445, .860), .34, node, deep=.007, lift=.0060)
    # light bar over the cab: base, blue domes, white end lamps; two more lamps behind, two on the nose
    top, up = b.at(0.0, .300, plan_view, (0, 1, 0))
    add = lambda mat, q: m.add("roof_unit", mat, *q)
    y = top[1]
    for x in (-.52, .52):
        add("gloss_black", box((.070, .070, .120), .010, 1, (x, b.at(abs(x), .30, plan_view, (0, 1, 0))[0][1] + .028, .300)))
    add("gloss_black", box((1.440, .030, .270), .012, 2, (0, y + .058, .300)))
    for s in (1, -1):
        dome = [np.column_stack([np.full(12, s * x), y + .072 + h * np.maximum(np.sin(a), 0), .300 + w * np.cos(a)]) for a in [np.linspace(0, np.pi, 12)] for x, h, w in ((.200, .070, .128), (.660, .070, .128), (.705, .052, .110), (.722, .020, .075))]
        p, n, t = loft(dome, closed_across=True, sharp=50)
        add("lamp_beacon", (p, n, t))
    add("white_card", box((.390, .070, .250), .016, 2, (0, y + .106, .300)))
    for z in (.428,):
        add("lamp_cabin", box((.300, .034, .010), .003, 1, (0, y + .108, z)))
    for s in (1, -1):
        p, n = b.at(.690, -2.330, plan_view, (0, 1, 0))
        add("gloss_black", box((.200, .030, .110), .010, 1, (p + [0, .012, 0]) * [s, 1, 1]))
        add("lamp_beacon", box((.180, .046, .092), .018, 2, (p + [0, .046, 0]) * [s, 1, 1]))
        q, k = b.at(.36, .745, b.belt, (0, 0, 1))
        m.add("vehicle", "gloss_black", *move(slab(rounded(.150, .046, .012), .010, .003, 1), q * [s, 1, 1], aim(k * [s, 1, 1])))
        m.add("vehicle", "lamp_beacon", *move(slab(rounded(.132, .032, .009), .014, .003, 1), q * [s, 1, 1] + k * [s, 1, 1] * .002, aim(k * [s, 1, 1])))
    # air unit on the roof
    p, n = b.at(0, -1.10, plan_view, (0, 1, 0))
    add("white_card", box((.92, .120, .78), .040, 3, p + [0, .052, 0]))
    add("mesh", box((.70, .010, .50), .004, 1, p + [0, .112, 0]))


def ambulance_in(b):
    m, L, d = b.model, b.L, b.design
    add, both = out_of(b)
    y, z0, z1 = d.LOAD
    from closures import lining
    span = [Half((0, 0, 1), z0 - .012), Half((0, 0, -1), -z1 - .060), Out(Grow(All(L["leaf"], REAR, r=0), -.030)), Half((0, -1, 0), -y - .004)]
    for field, f in ((All(*span), lambda q: q), (All(*span, Out(Grow(L["slide"], -.026))), turned)):
        m.add("vehicle", "white_card", *f(lining(b.base, field, .062, hem=.020, r=.004)))
    # stretcher on its rails, a little to the right of the middle
    x = -.120
    add("metal_dark", box((.60, .030, 1.96), .006, 1, (x, y + .020, -1.30)))
    for s in (-.235, .235):
        add("steel", rod((x + s, y + .44, -.42), (x + s, y + .44, -2.26), .015, 8))
        for a, c in (((-.62), -1.40), ((-1.40), -.62), ((-1.35), -2.12), ((-2.12), -1.35)):
            add("steel", rod((x + s * .92, y + .085, a), (x + s * .92, y + .42, c), .011, 7))
        for z in (-.60, -2.12):
            add("rubber", move(lathe([(0, .014), (.050, .013), (.056, .006), (.056, -.006), (.050, -.013), (0, -.014)], 14, 40), (x + s * .92, y + .086, z)))
        add("steel", pipe([(x + s * 1.10, y + .47, -1.05), (x + s * 1.10, y + .63, -1.09), (x + s * 1.10, y + .63, -1.68), (x + s * 1.10, y + .47, -1.72)], .009, 7, .08))
    for z in (-.42, -1.34, -2.26):
        add("steel", rod((x - .235, y + .44, z), (x + .235, y + .44, z), .015, 8))
    add("mattress", move(cushion_block((.50, .080, 1.18), 5, 9, .010), (x, y + .500, -1.66)))
    add("mattress", move(cushion_block((.50, .080, .66), 5, 7, .010), (x, y + .610, -.760), spin("x", 24)))
    add("headliner", move(cushion_block((.40, .090, .24), 5, 6, .030), (x, y + .765, -.560), spin("x", 24)))
    for z in (-1.32, -1.78):
        add("belt", sweep_line(curve([(x - .262, y + .47, z), (x - .22, y + .545, z), (x, y + .550, z), (x + .22, y + .545, z), (x + .262, y + .47, z)], .08), np.array([(-.022, -.0010), (.022, -.0010), (.022, .0010), (-.022, .0010)]), up=(0, 0, 1)))
    # left: work top with drawers, glazed cupboards over it
    x0 = .640
    add("white_card", box((.360, .800, 1.560), .012, 1, (x0 + .110, y + .402, -.600)))
    add("steel", box((.390, .020, 1.580), .005, 1, (x0 + .100, y + .812, -.600)))
    for z in (-1.10, -.60, -.10):
        for yy, h in ((.18, .30), (.46, .20), (.68, .17)):
            add("white_card", box((.012, h, .470), .004, 1, (x0 - .072, y + yy, z)))
            add("blue_card", box((.016, .016, .160), .004, 1, (x0 - .082, y + yy + h * .5 - .034, z)))
    add("white_card", box((.300, .400, 1.560), .012, 1, (x0 + .070, y + 1.250, -.600)))
    for z in (-1.115, -.60, -.085):
        add("glass_side", box((.006, .330, .490), .002, 1, (x0 - .086, y + 1.250, z)))
        add("blue_card", box((.014, .330, .018), .003, 1, (x0 - .088, y + 1.250, z - .236)))
    # monitor, bottles of oxygen, hand rail, lamps
    add("gloss_black", move(box((.250, .190, .070), .012, 2), (x0 - .010, y + .930, -.300), spin("y", -78)))
    add("screen_none", box((.002, .001, .001), .0002, 1, (x0, y + .93, -.30))) if False else None
    for z in (.200, .060):
        add("blue_card", move(lathe([(0, .36), (.020, .36), (.030, .32), (.070, .27), (.075, -.36), (0, -.36)], 16, 50), (.780, y + .40, z), spin("z", 90)))
        add("chrome", move(lathe([(0, .050), (.018, .048), (.022, -.02)], 10, 40), (.780, y + .80, z), spin("z", 90)))
    # right: the attendant's seat against the wall behind the sliding door, a bench
    add("mattress", move(cushion_block((.40, .080, .90), 5, 8, .010), (-.700, y + .430, -1.560)))
    add("white_card", box((.400, .390, .900), .012, 1, (-.700, y + .195, -1.560)))
    add("mattress", move(cushion_block((.42, .070, .88), 5, 8, .008), (-.880, y + .740, -1.560), spin("z", 82)))
    ceiling = b.at(0, -1.0, plan_view, (0, 1, 0))[0][1] - .075
    add("steel", pipe([(x + .02, ceiling + .01, -.30), (x + .02, ceiling - .06, -.32), (x + .02, ceiling - .06, -2.0), (x + .02, ceiling + .01, -2.02)], .012, 8, .10))
    for xx in (-.42, .30):
        for z in (-.35, -1.10, -1.85):
            add("lamp_cabin", box((.110, .012, .420), .004, 1, (xx, ceiling + .004, z)))
    add("white_card", box((.150, .200, .160), .012, 1, (-.830, y + 1.18, -1.02)))


# ---------------------------------------------------------------- courier
def courier_out(b):
    sheets(b, Any(band(.720, .860, None, -.10, .30), band(.720, .990, -9, -1.05, .42), r=0), "livery_teal")
    word(b, "entregas", "livery_teal", (-1.560, 1.640), 1.18, (1, -1), deep=.007)
    word(b, "arrow", "livery_orange", (-1.300, .855), .20, (1, -1), lift=.0060)
    behind(b, "entregas", "livery_white", (.450, .860), .60, "cargo_l", deep=.007, lift=.0060)
    behind(b, "arrow", "livery_orange", (.450, .860), .24, "cargo_r", deep=.007, lift=.0060)


def parcels(b):
    """Boxes on the floor and on a rack along the left wall."""
    b.model.tag = "cabin.load_bay"
    add, _ = out_of(b)
    y = b.design.LOAD[0]
    for x in (.42, .88):
        for z in (-.05, -.98):
            add("steel", box((.030, 1.28, .030), .004, 1, (x, y + .64, z)))
    for yy in (.40, .80, 1.20):
        add("steel", box((.500, .022, 1.00), .004, 1, (.650, y + yy, -.515)))
    rng = np.random.default_rng(5)
    place = [(.65, .411, -.20, .34, .26, .42), (.65, .411, -.68, .38, .30, .38), (.62, .811, -.24, .32, .24, .30), (.66, .811, -.62, .36, .32, .40), (.64, 1.211, -.40, .40, .22, .46), (.64, 0, -.30, .42, .36, .44), (.64, 0, -.80, .40, .30, .36),
             (-.62, 0, -1.02, .44, .40, .44) if False else (-.40, 0, -1.90, .46, .42, .50), (.18, 0, -1.98, .52, .34, .40), (.16, .341, -1.98, .36, .28, .34), (-.42, .421, -1.92, .38, .26, .40)]
    for x, yy, z, w, h, l in place:
        turn = spin("y", float(rng.uniform(-7, 7)))
        add("carton", move(box((w, h, l), .006, 1), (x, y + yy + h / 2 + .001, z), turn))
        add("bottle", move(box((.050, .0012, l + .001), .0003, 1), (x, y + yy + h + .0014, z), turn))


COLOURS["carton"] = ("plastic", (.34, .20, .095))
