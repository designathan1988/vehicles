"""A cab-over truck, part by part: the cab cut from its one surface, the cabin, the chassis and the wheels. What stands on the chassis is in truck_bodies.py."""
import mapbox_earcut as earcut
import numpy as np
import exterior
import panel as P
import wheels as W
from cabin import head_rest, interp_dir, pad, picture, stitch
from closures import door_edge, flip, hinge, jamb, latch, lining, striker
import forms
from forms import aim, box, brick, curve, lathe, loft, move, pipe, ring, rounded, signed, slab, spin, sweep_line
from materials import MAP
from outside_parts import handle, lamp_unit, plain, plate, run_flip, two_sided
from panel import Relief, contour, join, sweep
from signs import WHITE
from skin import All, Any, Grow, Half, Line, Out, front_view, outline, plan_view, side_view, unit

MAP.update(box_white=("livery", (.70, .71, .70)), tape_white=("livery", (.80, .80, .78)), tape_red=("livery", (.42, .008, .010)), sign_yellow=("livery", (.72, .42, .015)), stripe=("livery", (.010, .060, .200)), sticker=("livery", (1, 1, 1)),
           box_inside=("plastic", (.46, .45, .42)), trim_mid=("plastic", (.105, .105, .108)), worn=("plastic", (.225, .215, .200)), wood=("plastic", (.17, .105, .055)), alu=("metal", (.58, .59, .60)), steel=("metal", (.24, .25, .26)), sheet=("metal", (.40, .41, .42)), frame=("plastic", (.030, .031, .034)), cast=("metal", (.090, .092, .098)),
           hose_red=("rubber", (.25, .012, .012)), hose_cloth=("plastic", (.52, .47, .36)))
AHEAD = (0, 0, 1)
FRONT = Half((0, 0, -1), -3.40)


SWAP = np.array([[0, 1.0, 0], [1, 0, 0], [0, 0, -1]])


def rod(a, b_, r, sides=12, r2=None, bevel=0.0):
    """forms.rod, also for a bar that stands upright."""
    a, b_ = np.array(a, float), np.array(b_, float)
    if abs(unit(b_ - a)[1]) < .999:
        return forms.rod(a, b_, r, sides, r2, bevel)
    p, n, t = forms.rod(SWAP @ a, SWAP @ b_, r, sides, r2, bevel)
    return p @ SWAP, n @ SWAP, t


class Cab(exterior.Body):
    """The cab's surface with the reliefs a truck has: one flare and the hollow behind the handle."""

    def make_reliefs(self):
        rows = (0.0, .014, .036, .058, .068, .080) if P.COARSE else exterior.FLARE_ROWS
        out = [Relief(self.L["arch_f"], [(d, exterior.flare_height(d)) for d in rows], curve=(exterior.flare_height, exterior.flare_slope))]
        for z, y in self.design.HANDLES:
            cup = Line(outline([(z - .075, y - .030, .025), (z + .055, y - .030, .025), (z + .055, y + .022, .025), (z - .075, y + .022, .025)]), side_view)
            out.append(Relief(cup, [(d, exterior.cup_height(d)) for d in ((-.014, -.006, .002) if P.COARSE else exterior.CUP_ROWS)], curve=(exterior.cup_height, exterior.cup_slope)))
        return out

    def build(self):
        import truck_bodies
        m = self.model
        m.axes, m.places = {}, {}
        body = [getattr(truck_bodies, n) for n in truck_bodies.KINDS[self.design.KIND]]
        for step in [skins, doors, glazing, nose, mirrors, wipers, shell, floor, dash, wheel, seats, door_cards, roof_things, belts, frame, axles] + [tanks] * (self.design.KIND != "fire") + [rear_end] + body:
            m.tag = TAGS.get(step.__name__, "body." + step.__name__)
            step(self)
        if P.COARSE:  # brackets, bolts and handles smaller than a hand's width do not show from twelve metres
            small = lambda q: np.ptp(q["p"], axis=0).max() < (.36 if q["tag"].startswith(("truck.", "under.")) else .24)
            m.pieces = [q for q in m.pieces if not (q["tag"].startswith(("truck.", "under.", "body.")) and not q["material"].startswith(("lamp_", "glass", "plate")) and small(q))]
        for q in m.pieces:  # plain areas of the liveries' picture
            if q["uv"] is None and MAP.get(q["material"], (q["material"],))[0] == "livery":
                q["uv"] = np.tile(WHITE, (len(q["p"]), 1))
        return m


TAGS = dict(skins="out.skins", doors="out.doors", glazing="out.glazing", nose="out.nose", mirrors="out.mirrors", wipers="out.wipers", shell="cabin.shell", floor="cabin.floor", dash="cabin.dash", wheel="cabin.wheel", seats="cabin.seat", door_cards="cabin.door_cards",
            roof_things="cabin.roof_things", belts="cabin.belts", frame="under.frame", axles="under.axles", tanks="truck.tanks", rear_end="truck.rear_end")


# ---------------------------------------------------------------- the cab outside
def skins(b):
    m, L, i, o, d = b.model, b.L, b.inside, b.outside, b.design
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    nose_ = Half((0, 0, -1), -3.5)
    both("paint", b.panel(All(Grow(Out(L["low"]), -.002), o("door"), o("screen", .0015), o("cowl"), o("cheek"), o("pane_q", 0))))
    both("paint", b.panel(All(i("cheek"), o("flap"), o("lamp", .0018), nose_)))
    both("paint", b.panel(All(i("flap"), o("grille", 0))))
    both("paint", b.panel(All(i("bumper"), Grow(Out(L["lip"]), -.0015), o("intake", 0), o("fog", 0), nose_)))
    both("gloss_black", plain(b, All(i("cowl"), o("door"), o("screen", .0015), nose_), -.002, .010))
    both("plastic", plain(b, All(Grow(L["lip"], -.0015), Half((0, -1, 0), -.345), nose_), -.001, .012))
    both("plastic", b.panel(All(i("skirt"), o("arch_f", 0), o("well", 0))))
    m.tag = "out.trim"
    # the steps in their well
    x0 = .80
    runs = contour(b.base, L["well"], most=.07, sag=.0008)
    both("plastic", sweep(runs, [(0, -.008), (-.002, -.012), (-.004, -.245)], flip=True))
    both("plastic", move(slab(outline([(-3.90, .42), (-3.52, .42), (-3.52, .93), (-3.90, .93)]), .004), (x0, 0, 0), spin("y", 90)))
    for y, deep in ((.452, .235), (.690, .215)):
        both("metal", box((deep, .022, .300), .006, 1, (1.046 - deep / 2, y, 3.720)))
        for k in range(0 if P.COARSE else 9):
            both("steel", brick((deep - .03, .006, .010), .002, (1.046 - deep / 2, y + .013, 3.600 + .030 * k)))
        both("sign_yellow", brick((.004, .010, .290), .001, (1.0465, y, 3.720)))
    m.tag = "under.housings"
    p, n, t = lathe([(.05, .600), (.455, .600), (.482, .625), (.492, .680), (.492, 1.030), (.4900, 1.046)], 26, 50, arc=196, start=82)
    p, n, t = move((p, n, t), (0, d.HUB_Y, d.HUB_F), spin("x", 180))
    both("plastic", (p, n, t))
    both("plastic", flip((p - n * .004, n, t)))
    both("plastic", flip(plain(b, All(i("skirt"), o("arch_f", 0), o("well", 0), Half((0, 0, 1), 3.5)), -.014, 0)))
    m.tag = "out.trim"
    # grab rail behind the door
    m.tag = "out.grab"
    at = lambda y, off: b.at(2.842, y)[0] + [off, 0, 0]
    both("gloss_black", pipe([at(1.190, -.004), at(1.200, .016), at(1.240, .027), at(1.60, .029), at(1.960, .031), at(2.000, .020), at(2.010, -.004)], .0100, 10, .035))
    m.places["grab"], m.places["grab_high"] = at(1.30, .028), at(1.94, .031)
    if d.KIND == "box":
        deflector(b)


def deflector(b):
    """The fairing on the roof that leads the air over the box."""
    m = b.model
    rows = []
    for s in np.linspace(0, 1, 9):
        z = 3.40 - 1.12 * s
        roof = b.at(0, z, plan_view, (0, 1, 0))[0][1]
        high = roof - .020 + .52 * s ** .82 * (1 - .06 * s)
        w = .74 + .10 * s
        half = [(0, high + .012, z)] + [(w * k, high + .012 - .020 * k ** 2, z) for k in (.35, .65, .84)] + [(w * .945, high - .012, z), (w * .985, high - .045 * min(1, .3 + s), z), (w, high - .11 * min(1, .2 + s), z), (w + .012, roof - .055, z)]
        rows.append([(-x, y, zz) for x, y, zz in half[:0:-1]] + half)
    p, n, t = loft(rows, closed_across=False, caps=False, sharp=50)
    n, t = (n, t) if n[:, 1].mean() > 0 else (-n, t[:, ::-1])
    m.add("vehicle", "paint", p, n, t)
    m.add("vehicle", "plastic", *flip((p - n * .010, n, t)))
    m.add("vehicle", "gloss_black", *sweep_line((np.array(rows[-1]) + [0, 0, -.002])[1:-1], ring(.009, 6), up=(0, 0, 1)))
    for x in (.55, -.55):
        m.add("vehicle", "frame", *rod((x, 2.46, 2.36), (x, 2.90, 2.33), .013, 7))


CARD = [(2.0, .9), (4.2, .9), (4.2, 1.585), (3.80, 1.590), (3.62, 1.600), (3.41, 1.657), (2.95, 1.686), (2.0, 1.690)]   # where the door's card ends under the pane


def doors(b):
    m, L, i, o, d = b.model, b.L, b.inside, b.outside, b.design
    node, glass = "door_fl", "glass_fl"
    hz, hy = d.HINGE["door"]
    pivot = b.at(hz - .004, hy)[0] + [-.012, 0, .004]
    for s, nd, gl in ((1, node, glass), (-1, "door_fr", "glass_fr")):
        m.node(nd, pivot * [s, 1, 1])
        m.node(gl, (pivot + [-.02, .3, -.45]) * [s, 1, 1], nd)
    inside = i("door")
    m.both(node, "paint", *b.panel(All(inside, Out(L["dlo"]))))
    m.both(node, "gloss_black", *plain(b, All(inside, Grow(L["dlo"], -.0006), o("pane", .0006)), -.0025, .008))
    m.tag = "out.edge"
    skin_, seal = door_edge(b.base, L["door"], None)
    m.both(node, "paint", *skin_)
    m.both(node, "rubber", *seal)
    js, jr = jamb(b.base, L["door"])
    m.both("vehicle", "paint", *js, other="vehicle")
    m.both("vehicle", "rubber", *jr, other="vehicle")
    m.tag = "out.doors"
    m.both(glass, "glass_side", *plain(b, i("pane", -.004), -.009, .004, .0006))
    runs = contour(b.base, L["pane"], most=.09, sag=.0006, keep=lambda p: p[:, 1] > 1.70)
    m.both(node, "rubber", *sweep(runs, [(-.0015, -.050), (-.0015, -.0135), (0.0, -.0035)]))
    upper = All(Grow(L["door"], -.0355), o("pane", -.001), Out(Line(outline(CARD), side_view)))
    m.both(node, "plastic", *lining(b.base, upper, .050, hem=.012, r=.002))
    run = b.run([(3.800, 1.5900), (3.62, 1.5985), (3.41, 1.6555), (2.968, 1.6835)])
    m.both(node, "gloss_black", *sweep(run, [(-.001, -.004), (0, .0012), (.0035, .0030), (.011, .0026), (.0135, .0006), (.0135, -.004)], "smooth", flip=not run_flip(run)))
    z, y = d.HANDLES[0]
    m.both(node, "gloss_black", *handle(b, z, y))
    m.both(node, "chrome", *move(lathe([(0, .002), (.0085, .0015), (.0105, 0)], 14, 40), b.at(z - .125, y)[0] + b.at(z - .125, y)[1] * .0005))
    m.tag = "out.edge"
    for y in d.HINGE_Y:
        m.both("vehicle", "metal", *hinge(b.at(hz - .004, y)[0] + [-.030, 0, .006], None, 1), other="vehicle")
    q = b.at(*d.LATCH)[0]
    body, bite = latch(q + [-.030, 0, .012])
    m.both(node, "metal", *body)
    m.both(node, "gloss_black", *bite)
    m.both("vehicle", "metal", *move(striker((0, 0, 0)), q + [-.034, 0, -.016]), other="vehicle")


def glazing(b):
    m, L, i, o = b.model, b.L, b.inside, b.outside
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    both("glass_front", plain(b, i("screen", .0015), -.001, .005, .001))
    band = lambda name, w: All(i(name, .003), Out(Grow(L[name], -w)))
    both("gloss_black", two_sided(lining(b.base, All(band("screen", .038), FRONT, r=0), .0056, hem=0, r=.001)))
    both("glass_side", plain(b, i("pane_q", .0006), -.004, .004, .0006))
    both("gloss_black", two_sided(lining(b.base, band("pane_q", .026), .0085, hem=0, r=.001)))
    both("rubber", sweep(contour(b.base, L["pane_q"], most=.09, sag=.0005), [(0, -.010), (-.002, -.003), (0, .0004)]))


def mark(size):
    """The mark of the invented maker Tamburé: a drum's rim with three beats rising."""
    k = size / 2
    a = np.linspace(0, 2 * np.pi, 41)
    line = np.column_stack([k * np.cos(a), k * np.sin(a) * .72, np.zeros(41)])
    line[-1] = line[0]
    parts = [sweep_line(line, [(-.045 * size, -.0010), (.045 * size, -.0010), (.034 * size, .0030), (-.034 * size, .0030)], up=(0, 0, 1))]
    for x, h in ((-.40, .34), (0, .62), (.40, .34)):
        parts.append(slab(np.array([(x - .10, -.30), (x + .10, -.30), (x + .10, h - .22), (x, h - .12), (x - .10, h - .22)]) * k, .0032, .0009, 1))
    return join(parts)


def turning(m, part):
    """A turn lamp on both sides: the left one is lamp_turn_l, its twin lamp_turn_r."""
    m.both("vehicle", "lamp_turn_l", *part, other="vehicle")
    m.pieces[-1]["material"] = "lamp_turn_r"


def nose(b):
    m, L, i, o, d, belt = b.model, b.L, b.inside, b.outside, b.design, b.belt
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    prof = lambda w, h: [(-w, -h), (-w, 0), (-w * .5, h * .6), (w * .5, h * .6), (w, 0), (w, -h)]
    under = lambda runs, by: [(p - n * by, n, s, q) for p, n, s, q in runs]
    c = L["corner"]
    # headlamps
    both("glass_lamp", plain(b, i("lamp", .0018), 0, .004, .0012))
    both("gloss_black", sweep(contour(b.base, Grow(L["lamp"], -.003), most=.05, sag=.0005), [(0, -.004), (-.003, -.034), (-.010, -.038), (-.012, -.086)], flip=True))
    both("gloss_black", flip(lining(b.base, Grow(L["lamp"], -.0135), .086, hem=0, r=.001)))
    ways = [("lamp_drl", .0065, [(.856, .8440), (c - .055, .8790), (c + .070, .8900), (c + .1160, .8720), (c + .1250, .8300), (c + .0880, .7680)]), ("lamp_turn_l", .0060, [(.800, .7580), (c - .06, .7430), (c + .010, .7420)])]
    for mat, w, way in ways:
        r = b.run(way, belt, AHEAD, .022)
        part = sweep(under(r, .024), prof(w, .008), "smooth", flip=not run_flip(r))
        turning(m, part) if mat == "lamp_turn_l" else both(mat, part)
    for mat, u, y, rad in (("lamp_low", c - .068, .8060, .0360), ("lamp_high", c - .165, .7990, .0320)):
        p, n = b.at(u, y, belt, AHEAD)
        lens, ringed, bowl = lamp_unit(p - n * .066, rad, unit(n * [.18, 0, 1]))
        both(mat, lens), both("chrome", ringed), both("gloss_black", bowl)
    p = b.at(c - .068, .806, belt, AHEAD)[0]
    for s, nd in ((1, "light_low_l"), (-1, "light_low_r")):
        m.node(nd, p * [s, 1, 1])
    # grille: frame, blades with a bright edge, mesh
    both("gloss_black", sweep(contour(b.base, L["grille"], most=.06, sag=.0006), [(0, -.004), (-.004, -.010), (-.018, -.018), (-.022, -.060)], flip=True))
    both("mesh", plain(b, Grow(L["grille"], -.012), -.060, 0))
    for y in (.775, .850, .925, 1.000, 1.075):
        half = float(np.interp(y, [.705, .905, 1.145], [.505, .625, .560])) - .024
        r = b.run([(0.0, y), (half * .5, y), (half, y)], front_view, AHEAD, .06)
        both("gloss_black", sweep(under(r, .020), [(-.020, -.026), (-.021, -.004), (-.015, .010), (.004, .012), (.013, .002), (.010, -.026)], "smooth", flip=not run_flip(r)))
        both("chrome", sweep(under(r, .0075), [(-.0165, .0002), (-.0150, .0018), (-.0105, .0018), (-.0090, .0002)], flip=not run_flip(r)))
    # the mark on its dark bar
    p, n = b.at(0.0, 1.268, front_view, AHEAD)
    r = b.run([(0, 1.268), (.20, 1.268), (.52, 1.262)], front_view, AHEAD, .06)
    both("gloss_black", sweep(r, [(-.0230, -.003), (-.0215, .0022), (.0215, .0022), (.0230, -.003)], flip=not run_flip(r)))
    both("chrome", sweep(r, [(-.0245, -.003), (-.0238, .0030), (-.0215, .0032), (-.0210, .0015)], flip=not run_flip(r)))
    m.add("vehicle", "gloss_black", *move(slab(curve([(np.cos(a) * .098, np.sin(a) * .072) for a in np.linspace(0, 2 * np.pi, 28, endpoint=False)], .015, closed=True)[:-1], .010, .004, 2), p - n * .003, aim(n)))
    m.add("vehicle", "chrome", *move(mark(.160), p + n * .0075, aim(n)))
    # lower intake, fog lamps
    both("plastic", sweep(contour(b.base, L["intake"], most=.06, sag=.0006), [(0, -.006), (-.005, -.012), (-.010, -.060)], flip=True))
    both("mesh", plain(b, Grow(L["intake"], -.006), -.055, 0))
    for y in (.508, .542, .576):
        half = .53 - (y - .47) * .40
        r = b.run([(0.0, y), (half * .5, y), (half, y)], belt, AHEAD, .06)
        both("plastic", sweep(under(r, .022), [(-.006, -.014), (-.007, .002), (.005, .005), (.006, -.014)], "smooth", flip=not run_flip(r)))
    both("plastic", sweep(contour(b.base, L["fog"], most=.05, sag=.0006), [(0, -.006), (-.004, -.012), (-.012, -.050)], flip=True))
    both("plastic", plain(b, Grow(L["fog"], -.008), -.046, 0))
    p, n = b.at((.69 + c - .085) / 2, .538, belt, AHEAD)
    lens, ringed, bowl = lamp_unit(p - n * .040, .029, unit(n * [.3, 0, 1]))
    both("glass_lamp", lens), both("chrome", ringed), both("gloss_black", bowl)
    # plate
    p, n = b.at(0.0, .545, belt, AHEAD)
    m.add("vehicle", "plastic", *box((.44, .16, .050), .008, 1, p - [0, 0, .022]))
    plate(m, "vehicle", p + [0, 0, .003], AHEAD, (.40, .13))
    m.node("plate_front", p + [0, 0, .010])
    # turn lamp on the cheek's side
    q, k = b.at(4.010, 1.080)
    both("gloss_black", move(slab(rounded(.092, .036, .012), .007, .003, 1), q - k * .001, aim(k)))
    turning(m, move(slab(rounded(.078, .024, .008), .0075, .003, 2), q + k * .003, aim(k)))
    # small lamps on the roof's rim
    q, k = b.at(.62, 2.385, front_view, AHEAD)
    turned = aim(unit(k * [1, 0, 1]))
    both("gloss_black", move(box((.090, .026, .030), .008, 1), q - k * .004, turned))
    both("lamp_position", move(box((.072, .016, .012), .005, 1), q + k * .010, turned))


def mirrors(b):
    """Two arms, the tall main glass, the wide-angle glass under it; over the kerb side's screen one that looks at the front corner."""
    m = b.model
    foot = b.at(3.850, 1.790)[0]
    for s, nd in ((1, "mirror_l"), (-1, "mirror_r")):
        m.node(nd, foot * [s, 1, 1], "door_fl" if s > 0 else "door_fr")
    N = "mirror_l"
    top, low = b.at(3.700, 2.130)[0], b.at(3.880, 1.605)[0]
    out = np.array([1.275, 0, 3.930])
    for at, y in ((top, 2.175), (low, 1.560)):
        elbow = np.array([out[0], y, out[2]])
        line = curve([at - [.004, 0, 0], at + [.035, (y - at[1]) * .3, .03], (at + elbow) / 2 + [0, (y - at[1]) * .25, .03], elbow - [.045, 0, .004], elbow + [-.004, -.045 if y > 1.9 else .045, 0]], .03)
        m.both(N, "gloss_black", *sweep_line(line, ring(.0125, 10), sharp=70))
        m.both(N, "gloss_black", *move(box((.018, .075, .060), .006, 1), at + [.001, 0, 0]))
    m.both(N, "gloss_black", *rod(out + [0, 1.60, 0], out + [0, 2.135, 0], .0115, 10))
    w = .205
    for y0, y1, look in ((1.790, 2.115, (-.16, .015, -1.0)), (1.600, 1.770, (-.22, -.12, -1.0))):
        h, mid = y1 - y0, (y0 + y1) / 2
        rows = []
        for zz, a, c in ((-.012, .985, .985), (-.006, 1.0, 1.0), (.030, .985, .99), (.066, .88, .94), (.088, .66, .80), (.095, .36, .50)):
            q = rounded(w * a, h * c, .034 * min(1, a + .1))
            rows.append(np.column_stack([q[:, 0], q[:, 1], np.full(len(q), zz)]))
        turn, at = aim(-unit(np.array(look))), np.array([out[0] + .012, mid, out[2] + .004])
        m.both(N, "gloss_black" if y0 < 1.7 else "paint", *move(loft(rows, sharp=60), at, turn))
        q = rounded(w * .985, h * .985, .032)
        rim_ = np.column_stack([q[:, 0], q[:, 1], np.full(len(q), -.013)])
        m.both(N, "gloss_black", *move(sweep_line(np.concatenate([rim_, rim_[:1]]), ring(.0045, 6), up=(0, 0, 1)), at, turn))
        m.both(N, "mirror", *move(move(slab(rounded(w - .014, h - .014, .026), .002, 0), turn=spin("y", 180)), at + turn @ np.array([0, 0, -.0135]), turn))
    q = b.at(.80, 2.330, front_view, AHEAD)[0] * [-1, 1, 1]
    at = q + [-.03, .020, .250]
    m.add("vehicle", "gloss_black", *pipe([q + [0, 0, -.004], q + [-.004, .055, .06], q + [-.02, .075, .17], at + [0, .030, 0]], .0085, 8, .03))
    tilt = aim(-unit(np.array([.10, -.86, .22]))) @ np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.0]])
    m.add("vehicle", "gloss_black", *move(lathe([(0, .050), (.045, .046), (.080, .030), (.098, .004), (.098, -.004), (0, -.006)], 24, 40), at, tilt))
    m.add("vehicle", "mirror", *move(lathe([(.092, -.0065), (.050, -.0085), (0, -.008)], 24, 60), at, tilt))


def on_face(b, x, y):
    """A place on the face of the cab, on either side of its middle."""
    p, n = b.at(abs(x), y, front_view, AHEAD)
    return (p, n) if x >= 0 else (p * [-1, 1, 1], n * [-1, 1, 1])


def wipers(b):
    m, d = b.model, b.design
    for node, (pivot, way, reach) in d.WIPERS.items():
        at, axis = on_face(b, *pivot)
        m.node(node, at)
        m.axes[node] = axis
        places = [on_face(b, x, y) for x, y in curve(way, .05)]
        p, n = np.array([q for q, _ in places]), np.array([k for _, k in places])
        g = unit(np.cross(unit(np.gradient(p, axis=0)), n))
        blade = [(p, n, g, False)]
        m.add(node, "rubber", *sweep(blade, [(-.0014, .0005), (-.0014, .012), (.0014, .012), (.0014, .0005)]))
        m.add(node, "gloss_black", *sweep(blade, [(-.005, .010), (-.0085, .014), (-.004, .021), (.004, .021), (.0085, .014), (.005, .010)], "smooth"))
        k = int(len(p) * reach)
        hold = p[k] + n[k] * .024
        elbow = at + axis * .030 + (hold - at) * .22
        m.add(node, "gloss_black", *sweep_line(np.array([at + axis * .022, elbow, (elbow + hold) / 2 + axis * .006, hold]), np.array([(-.010, -.003), (.010, -.003), (.008, .004), (-.008, .004)]), up=axis, sharp=40, scale=[1.25, 1.1, .85, .6]))
        m.add(node, "gloss_black", *rod(at - axis * .02, at + axis * .030, .0140, 14, .011, .002))
        m.add(node, "plastic", *move(box((.018, .010, .046), .003, 1), hold - n[k] * .002, aim(p[min(k + 1, len(p) - 1)] - p[k - 1], n[k])))


# ---------------------------------------------------------------- the cab inside
def shell(b):
    m, L, o = b.model, b.L, b.outside
    keep = [Out(Grow(L["door"], -.0235)), Any(o("screen", -.022), Out(FRONT), r=0), o("pane_q", -.010), Any(Half((0, 0, 1), 3.90), Half((0, -1, 0), -1.46), r=0)]
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    both("headliner", lining(b.base, All(*keep, Half((0, -1, 0), -2.225)), .045, hem=.004, r=.003))
    both("trim_light", lining(b.base, All(*keep, Half((0, 1, 0), 2.222), Half((0, -1, 0), -1.640)), .047, hem=.030, r=.004))
    both("trim_mid", lining(b.base, All(*keep, Half((0, 1, 0), 1.637), Half((0, -1, 0), -.98)), .052, hem=.030, r=.004))


def floor(b):
    m, d = b.model, b.design
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    y, top = d.FLOOR, 1.215
    # from the tunnel over the engine out to the sill, and up the toe board
    rows = []
    for z, yy in ((4.020, 1.38), (3.985, 1.24), (3.925, 1.085), (3.80, y + .010), (3.72, y), (3.20, y), (2.70, y), (2.305, y)):
        hump = max(top, yy)
        rows.append([(0, hump, z), (.180, hump, z), (.212, max(top - .030, yy), z), (.232, min(yy + .010, hump), z), (.246, yy, z), (.96, yy, z), (.992, yy + .002, z), (1.004, yy - .012, z)])
    p, n, t = loft(rows, closed_across=False, caps=False, sharp=45)
    both("mat", (p, n, t) if n[:, 1].mean() > 0 else (p, -n, t[:, ::-1]))
    both("cast", box((1.0, .035, 1.62), .010, 1, (.505, y - .030, 3.10)))
    both("cast", box((.02, .26, 1.60), .006, 1, (.238, y + .10, 3.10)))
    both("chrome", brick((.050, .004, .82), .0015, (.985, y + .003, 3.43)))
    for k in range(0 if P.COARSE else 16):
        both("rubber", brick((.52, .006, .012), .002, (.60, y + .003, 2.98 + .045 * k)))
    # pedals
    x, turn = d.HIP[0], spin("x", 40)
    for px, w, h, yy, z in ((x - .150, .062, .230, 1.105, 3.880), (x - .030, .095, .075, 1.175, 3.850)):
        m.add("vehicle", "metal", *move(box((w, h, .010), .003, 1), (px, yy, z), turn))
        for k in np.linspace(-.38, .38, 7 if h > .1 else 3):
            m.add("vehicle", "rubber", *move(brick((w * .84, .010, .006), .002), np.array((px, yy, z)) + turn @ np.array([0, h * k, -.007]), turn))
    m.add("vehicle", "cast", *rod((x - .030, 1.19, 3.86), (x - .030, 1.36, 3.92), .010, 7))
    m.add("vehicle", "rubber", *move(box((.085, .200, .020), .006, 1), (x + .165, 1.105, 3.880), turn))
    # bunk behind the seats
    both("trim_mid", box((.98, .30, .40), .02, 1, (.492, y + .15, 2.515)))
    m.add("vehicle", "fabric", *box((1.93, .115, .445), .045, 3, (0, y + .358, 2.530)))
    for z in (2.330, 2.728):
        stitch(m, "vehicle", np.array([(-.93, y + .398, z), (0, y + .400, z), (.93, y + .398, z)]), (0, 1, -.4 if z < 2.5 else .4))
    # box between the seats: lid, cup holders
    m.add("vehicle", "trim_mid", *box((.330, .115, .560), .020, 2, (0, 1.262, 3.050)))
    m.add("vehicle", "leather", *box((.300, .040, .330), .016, 2, (0, 1.335, 2.950)))
    for px in (-.075, .075):
        m.add("vehicle", "chrome", *move(lathe([(.035, .0035), (.0395, .003), (.041, 0)], 22, 40), (px, 1.3205, 3.235), spin("z", 90)))
        m.add("vehicle", "rubber", *move(lathe([(0, .0005), (.0355, .0005)], 18, 40), (px, 1.3205, 3.235), spin("z", 90)))


def sway(x):
    """How far the dash stands back at x: the middle comes to the driver, the ends sweep to the doors."""
    return .070 * np.maximum(0, (np.abs(x) - .62) / .36) ** 2 - .045 * np.exp(-((x + .02) / .27) ** 4)


def dash_rows(xs):
    prof = [(4.110, 1.418), (4.010, 1.436), (3.905, 1.436), (3.842, 1.424), (3.812, 1.398), (3.806, 1.364), (3.820, 1.356), (3.808, 1.262), (3.820, 1.254), (3.842, 1.170), (3.905, 1.095), (4.000, 1.060)]
    # the first line runs along the foot of the windscreen
    return np.array([[(x, 1.456, 4.150 - .098 * (abs(x) / .935) ** 2.3)] + [(x, y - .010 * (abs(x) / .95) ** 2 * (y > 1.3), z + sway(x) * (1 if z < 3.98 else .15)) for z, y in prof[1:]] for x in xs])


def dash(b):
    m, d = b.model, b.design
    add = lambda mat, q: m.add("vehicle", mat, *q)
    rows = dash_rows(np.array([-.985, -.94, -.80, -.62, -.42, -.30, -.18, 0, .18, .30, .42, .62, .80, .94, .985]))
    p, n, t = loft(rows, closed_across=False, caps=False, sharp=36)
    if n[np.argmax(p[:, 1])][1] < 0:
        n, t = -n, t[:, ::-1]
    col = np.array([np.abs(rows.reshape(-1, 3) - q).sum(1).argmin() % rows.shape[1] for q in p])
    top = np.isin(col[t], (0, 1, 2, 3, 4, 5)).all(1)
    m.add("vehicle", "dash_pad", p, n, t[top])
    m.add("vehicle", "trim_mid", p, n, t[~top])
    stitch(m, "vehicle", dash_rows(np.linspace(-.93, .93, 25))[:, 3] + [0, .0005, -.002], (0, .8, -.6))
    for x in (-.985, .985):  # its ends, seen at the open doors
        r = dash_rows([x])[0]
        c = earcut.triangulate_float64(r[:, 1:], np.array([len(r)], np.uint32)).reshape(-1, 3).astype(int)
        f = np.cross(r[c[:, 1]] - r[c[:, 0]], r[c[:, 2]] - r[c[:, 0]])
        m.add("vehicle", "plastic", r, np.tile([np.sign(x), 0, 0], (len(r), 1)), np.where(f[:, :1] * x > 0, c, c[:, ::-1]))
    face = lambda x, y: float(np.interp(y, [1.170, 1.254, 1.262, 1.356], [3.842, 3.820, 3.808, 3.820]) + sway(x))
    back = spin("y", 180)
    # vents, switches, radio, drawers
    for x, w in ((.850, .115), (-.850, .115), (.275, .105), (-.330, .105)):
        z = face(x, 1.31)
        add("gloss_black", move(slab(rounded(w, .062, .014), .010, .003, 1), (x, 1.310, z + .004), back))
        for k in (-.018, -.006, .006, .018):
            add("plastic", move(brick((w - .016, .0020, .014), .0006), (x, 1.310 + k, z - .0065), spin("x", 14)))
        add("chrome", brick((.012, .007, .006), .0015, (x, 1.310, z - .015)))
    z = face(0, 1.31)
    add("gloss_black", move(slab(rounded(.270, .072, .008), .006, .002, 1), (-.020, 1.312, z + .003), back))
    for k in range(6):
        add("plastic", brick((.032, .024, .008), .002, (-.110 + .036 * k, 1.326, z - .006)))
    add("lamp_brake_none", brick((.030, .020, .008), .002, (-.110, 1.296, z - .006)))
    for x in (.055, .100, -.060):
        add("chrome", move(lathe([(0, .020), (.0125, .020), (.0145, .018), (.0150, 0)], 18, 40), (x, 1.292, z - .002), spin("y", 90)))
    for x0, x1 in ((-.62, -.23), (-.17, .13)):
        q = outline([(x0, 1.175, .012), (x1, 1.175, .012), (x1, 1.245, .012), (x0, 1.245, .012)])
        line = np.column_stack([q[:, 0], q[:, 1], [face(a, c) - .0005 for a, c in q]])
        add("gloss_black", sweep_line(np.concatenate([line, line[:1]]), ring(.0018, 4), up=(0, 0, 1)))
        add("chrome", brick((.075, .010, .008), .002, ((x0 + x1) / 2, 1.231, face((x0 + x1) / 2, 1.231) - .004)))
    # instruments under their hood
    c, tip = np.array(d.CLUSTER, float), spin("x", 20)
    turn, (cw, ch) = tip @ back, (.340, .118)
    around = lambda a, zz: np.column_stack([-a[:, 0], a[:, 1], np.zeros(len(a))]) @ tip.T + c + tip @ np.array([0, 0, zz])
    add("plastic", loft([around(rounded(cw * k + .016, ch * (k if zz > .05 else 1) + .016, .034), zz) for zz, k in ((-.030, 1.0), (.010, 1.06), (.060, .94), (.095, .70))], caps=False, sharp=50))
    p, n, t = loft([around(rounded(w, h, r), zz) for w, h, r, zz in ((cw + .016, ch + .016, .034, -.030), (cw, ch, .028, -.028), (cw - .004, ch - .004, .026, .001))], caps=False, sharp=50)
    add("plastic", (p, n, t) if ((p - c) * n).sum() < 0 else (p, -n, t[:, ::-1]))
    add("plastic", move(box((.30, .110, .120), .025, 1), c + [0, -.095, .045], tip))
    picture(m, "vehicle", "dash", c, turn, (cw, ch), (0, 0, 1, 1), .024)
    m.axes["needle_speed"] = m.axes["needle_rpm"] = turn[:, 2]
    for node, x in (("needle_speed", .102), ("needle_rpm", -.102)):
        at = c + turn @ np.array([-x, -.0042, .0022])
        m.node(node, at)
        needle = move(slab([(-.0018, -.010), (.0018, -.010), (.0007, .038), (-.0007, .038)], .0010), at, turn @ spin("z", 125))
        m.add(node, "dash", *needle, np.tile([.5, .985], (len(needle[0]), 1)))
        m.add(node, "gloss_black", *move(lathe([(0, .0035), (.0062, .003), (.0070, 0)], 12, 40), at, turn @ np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.0]])))
    # screen in the middle, turned a little to the driver
    s, turn = np.array(d.SCREEN, float), spin("y", 8) @ spin("x", 12) @ back
    add("gloss_black", move(slab(rounded(.262, .158, .012), .014, .003, 1), s - turn[:, 2] * .0135, turn))
    add("plastic", box((.14, .09, .050), .01, 1, s + [0, -.065, .040]))
    picture(m, "vehicle", "screen", s + turn[:, 2] * .0007, turn, (.248, .144), (0, 0, 1, 1), .006)


def wheel(b):
    m, d = b.model, b.design
    hub = np.array(d.HIP) + [0, .234, .4955]
    R = .220
    turn = spin("x", np.degrees(1.0)) @ spin("y", 180)   # local +Z to the driver, +Y up the rim
    node = m.node("steering_wheel", hub)
    m.axes["steering_wheel"] = turn[:, 2]
    a = np.linspace(0, 2 * np.pi, 53)
    line = np.column_stack([R * np.cos(a), R * np.sin(a), np.zeros(53)])
    line[-1] = line[0]
    m.add(node, "leather", *move(sweep_line(line, ring(.0150, 9), up=(0, 0, 1), sharp=80), hub, turn))
    stitch(m, node, (line * (R - .0153) / R) @ turn.T + hub, -(line @ turn.T) / R)
    padded = curve([(-.070, .036), (0, .048), (.070, .036), (.080, -.010), (.046, -.062), (0, -.072), (-.046, -.062), (-.080, -.010)], .018, closed=True)[:-1]
    m.add(node, "dash_pad", *move(slab(padded, .044, .016, 2), hub + turn @ np.array([0, 0, -.045]), turn))
    m.add(node, "chrome", *move(mark(.060), hub + turn @ np.array([0, 0, -.0010]), turn))
    for s in (1, -1):
        q = R - .006
        spoke = [[(s * .060, .024, -.026), (s * .060, -.024, -.026), (s * .060, -.024, -.040), (s * .060, .024, -.040)], [(s * .140, .018, -.018), (s * .140, -.016, -.018), (s * .140, -.016, -.030), (s * .140, .018, -.030)], [(s * q, .022, -.003), (s * q, -.016, -.003), (s * q, -.016, -.014), (s * q, .022, -.014)]]
        m.add(node, "gloss_black", *move(loft(spoke, sharp=40), hub, turn))
        for dx, dy in ((.105, .008), (.133, .008), (.105, -.009), (.133, -.009)):
            m.add(node, "plastic", *move(brick((.023, .013, .006), .0016), hub + turn @ np.array([s * dx, dy, -.0205]), turn))
        m.node("grip_l" if s < 0 else "grip_r", hub + turn @ np.array([s * R * .93, -R * .3676, .012]), node)
    q = R - .006
    low = [[(-.028, -.058, -.026), (.028, -.058, -.026), (.028, -.058, -.038), (-.028, -.058, -.038)], [(-.024, -.130, -.018), (.024, -.130, -.018), (.024, -.130, -.030), (-.024, -.130, -.030)], [(-.036, -q, -.003), (.036, -q, -.003), (.036, -q, -.014), (-.036, -q, -.014)]]
    m.add(node, "gloss_black", *move(loft(low, sharp=40), hub, turn))
    # column and stalks stay with the cab
    rows = [np.column_stack([q[:, 0], q[:, 1], np.full(len(q), z)]) for q, z in ((rounded(.100, .090, .03), -.050), (rounded(.135, .120, .035), -.095), (rounded(.130, .125, .03), -.230), (rounded(.110, .110, .03), -.420))]
    m.add("vehicle", "plastic", *move(loft(rows, sharp=50), hub, turn))
    for s in (1, -1):
        way = curve([(s * .055, .012, -.080), (s * .120, .030, -.075), (s * .185, .042, -.068)], .03)
        m.add("vehicle", "plastic", *move(sweep_line(way, ring(.0075, 7) * [1.0, .7], up=(0, 0, 1), scale=np.linspace(.8, 1.4, len(way)), sharp=70), hub, turn))


def seat_ways(hip):
    """Middle lines of cushion and backrest, measured on the reference people in cabDrive."""
    side, hip = np.array([1.0, 0, 0]), np.array(hip, float)
    cushion = [(.345, -.150, .90, .1, .030), (.340, -.108, .97, .35, .070), (.318, -.080, 1.0, .7, .100), (.275, -.066, 1.0, 1, .118), (.190, -.054, 1.0, 1, .118), (.100, -.050, 1.0, 1, .110), (.010, -.062, 1.0, .9, .100), (-.075, -.074, .97, .5, .085), (-.110, -.086, .93, .1, .050)]
    back = [(-.060, -.056, .92, .15, .050), (.010, -.064, .97, .7, .085), (.100, -.086, 1.0, 1, .105), (.200, -.112, 1.0, 1, .108), (.300, -.158, 1.0, 1, .100), (.400, -.194, .98, .9, .090), (.490, -.216, .92, .7, .080), (.555, -.236, .82, .4, .068), (.592, -.250, .72, .1, .050), (.612, -.266, .62, .05, .024)]

    def path(rows, up):  # rows: z, y, share of the width, share of the bolster, thickness
        out = []
        for (z, y, w, bs, th), (dz, dy) in zip(rows, np.gradient(np.array([r[:2] for r in rows]), axis=0)):
            n = unit(np.array([0, dz, -dy]))
            out.append((hip + [0, y, z], n if n @ up > 0 else -n, side, w, bs, th))
        return out
    return path(cushion, np.array([0, 1.0, .1])), path([(z, y, w, bs, th) for y, z, w, bs, th in back], np.array([0, .1, 1.0]))


def seats(b):
    m, d = b.model, b.design
    add = lambda mat, q: m.add("vehicle", mat, *q)
    for s in (1, -1):
        hip = np.array(d.HIP) * [s, 1, 1]
        m.node("seat_driver" if s > 0 else "seat_front", hip)
        for path, bolster in zip(seat_ways(hip), (.030, .046)):
            sides, middle, lines = pad(path, .252, .1, bolster, None, None)
            add("leather", sides), add("fabric", middle)
            nn = np.array([r[1] for r in path])
            for line in lines:
                stitch(m, "vehicle", curve(line[1:-1] + nn[1:-1] * .0012, .03), interp_dir(nn[1:-1], line[1:-1], curve(line[1:-1], .03)))
        head_rest(m, "vehicle", hip + [0, -.004, -.006])
        add("plastic", box((.46, .060, .40), .014, 1, hip + [0, -.190, .110]))
        # the air spring: bellows between two plates
        rows = []
        for k in range(9):
            q = rounded(.36 - .035 * (k % 2), .30 - .035 * (k % 2), .05)
            rows.append(np.column_stack([hip[0] + q[:, 0], np.full(len(q), d.FLOOR + .050 + .027 * k), hip[2] + .10 + q[:, 1]]))
        add("rubber", loft(rows, sharp=30))
        add("plastic", box((.44, .050, .42), .012, 1, (hip[0], d.FLOOR + .026, hip[2] + .10)))
        for x in (-.235, .235):
            add("plastic", box((.022, .100, .40), .008, 1, hip + [x * 1.09, -.150, .110]))
            add("gloss_black", move(brick((.012, .020, .070), .004), hip + [x * 1.15, -.150, .22 if x * s > 0 else .02]))
        add("leather", box((.055, .050, .290), .020, 2, hip + [-s * .300, .205, .040]))   # arm rest on the inner side
        add("plastic", rod(hip + [-s * .245, .195, -.120], hip + [-s * .322, .195, -.120], .022, 10))
        add("plastic", move(box((.30, .34, .014), .006, 1), hip + [0, .235, -.236], spin("x", 14)))
        q = hip + [-s * .262, -.045, -.040]
        add("plastic", move(box((.018, .085, .030), .005, 1), q, spin("x", 20)))
        add("lamp_brake_none", move(brick((.012, .010, .020), .002), q + [0, .042, .015], spin("x", 20)))


def door_cards(b):
    m, L, d = b.model, b.L, b.design
    node = "door_fl"
    flat = lambda q: Line(outline(q), side_view)
    card = All(Grow(L["door"], -.0355), flat(CARD))
    arm = flat([(3.66, 1.245, .03), (3.64, 1.320, .03), (2.99, 1.350, .03), (2.99, 1.260, .03)])
    upper = flat([(3.90, 1.500, .04), (3.90, 1.75, .01), (2.90, 1.75, .01), (2.92, 1.545, .04)])
    pocket = flat([(3.84, 1.020, .04), (3.84, 1.170, .05), (3.05, 1.170, .06), (3.05, 1.020, .04)])
    reliefs = [Relief(arm, [(-.030, .046), (-.012, .042), (.0, .010), (.012, 0)]), Relief(upper, [(-.06, .012), (-.012, .010), (.004, 0)]), Relief(pocket, [(-.05, .034), (-.014, .028), (.0, .003), (.006, 0)])]
    p, n, t = lining(b.base, card, .064, reliefs, hem=.022, r=.004, error=.0009)
    c, u = p[t].mean(1), unit(n[t].mean(1))
    soft = (arm(c, u)[0] < -.004) | (upper(c, u)[0] < -.004)
    m.both(node, "leather", p, n, t[soft])
    m.both(node, "trim_mid", p, n, t[~soft])

    def place(z, y, depth):
        q, k = b.at(z, y)
        return q - k * depth, -k
    way = [place(z, y, .0765) for z, y in curve([(3.86, 1.512), (3.45, 1.538), (2.95, 1.556)], .06)]
    stitch(m, node, np.array([q for q, _ in way]), np.array([k for _, k in way]), mirror=True)
    spot = dict(handle=b.at(*d.HANDLES[0])[0] + b.at(*d.HANDLES[0])[1] * .022, pull=place(3.58, 1.512, .105)[0], pull_near=place(3.36, 1.443, .108)[0], release=place(3.30, 1.555, .070)[0], edge=place(2.93, 1.62, .030)[0])
    m.places["door_fl"], m.places["door_fr"] = spot, {k: v * [-1, 1, 1] for k, v in spot.items()}
    ends = [place(3.41 + s * .19, 1.460 + s * .060, q)[0] for s, q in ((1, .062), (.75, .100), (0, .108), (-.75, .100), (-1, .062))]
    m.both(node, "gloss_black", *sweep_line(curve(ends, .03), ring(.0095, 7) * [.8, 1.5], up=(0, 1, 0), sharp=70))
    q, k = place(3.25, 1.558, .0745)
    m.both(node, "gloss_black", *move(slab(rounded(.120, .046, .016), .006, .002, 1), q, aim(k)))
    m.both(node, "chrome", *move(box((.086, .018, .008), .003, 1), q + k * .013, aim(k)))
    for j in range(3):
        m.both(node, "gloss_black", *brick((.022, .008, .032), .002, place(3.56 - .045 * j, 1.3230 + .0021 * j, .092)[0] + [0, .004, 0]))
    q, k = place(3.74, 1.235, .0645)
    turn = aim(k)
    m.both(node, "mesh", *move(lathe([(0, .004), (.055, .0045), (.066, .003), (.072, .006), (.078, .004), (.080, 0)], 26, 40), q, np.stack([turn[:, 2], turn[:, 0], turn[:, 1]], 1)))
    q, k = place(2.98, 1.060, .066)
    m.both(node, "lamp_cabin", *move(brick((.045, .016, .005), .002), q, aim(k)))


def roof_things(b):
    m = b.model
    add = lambda mat, q: m.add("vehicle", mat, *q)
    # shelf over the windscreen with three bins, visors under it
    for x, w in ((0, .46), (.56, .54), (-.56, .54)):
        add("trim_light", box((w, .135, .22), .018, 1, (x, 2.335, 3.560)))
        add("plastic", box((w - .05, .080, .012), .004, 1, (x, 2.335, 3.447)))
        add("gloss_black", brick((.070, .012, .008), .002, (x, 2.300, 3.440)))
    for s in (1, -1):
        add("trim_light", move(box((.60, .175, .016), .007, 1), (s * .47, 2.225, 3.700), spin("x", -62)))
        add("plastic", rod((s * .15, 2.268, 3.655), (s * .79, 2.268, 3.655), .006, 6))
    add("trim_light", box((.300, .020, .150), .008, 1, (0, 2.402, 3.100)))
    for x in (-.075, .075):
        add("lamp_cabin", box((.090, .008, .060), .003, 1, (x, 2.390, 3.100)))
    # handles at the pillars
    pts = [b.at(z, y)[0] - b.at(z, y)[1] * q for z, y, q in ((3.955, 1.640, .046), (3.945, 1.660, .085), (3.870, 1.850, .092), (3.795, 2.040, .085), (3.785, 2.060, .046))]
    m.both("vehicle", "gloss_black", *sweep_line(curve(pts, .035), ring(.0110, 8), up=(1, 0, 0), sharp=70), other="vehicle")
    m.places["pillar"], m.places["pillar_low"] = pts[2], pts[1] * .8 + pts[2] * .2
    add("plastic", box((.20, .060, .020), .008, 1, (0, 2.215, 3.735)))
    add("mirror", move(slab(rounded(.186, .048, .012), .0015, 0), (0, 2.215, 3.7245), spin("y", 180)))


def belts(b):
    m = b.model
    both = lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    inner = lambda z, y, q: b.at(z, y)[0] - b.at(z, y)[1] * q
    top, low, w = inner(2.855, 2.080, .066), inner(2.855, 1.110, .070), .023
    both("belt", sweep_line(curve([top + [0, .010, 0], (top + low) / 2 - [.004, 0, 0], low], .10), np.array([(-w, -.0007), (w, -.0007), (w, .0007), (-w, .0007)]), up=(1, .2, 0)))
    both("plastic", box((.022, .055, .062), .008, 1, top + [.004, .012, 0]))
    both("plastic", box((.030, .070, .085), .008, 1, low + [.006, -.010, 0]))
    both("metal", brick((.003, .030, .040), .001, (top + low) / 2 - [.006, .06, 0]))


# ---------------------------------------------------------------- chassis
def rail(z0, z1, x=.420, y0=.620, y1=.845, flange=.068, thick=.009):
    """A channel open to the inside."""
    c = [(0, y0), (0, y1), (-flange, y1), (-flange, y1 - thick), (-thick, y1 - thick), (-thick, y0 + thick), (-flange, y0 + thick), (-flange, y0)]
    s = np.sign(z1 - z0)  # sweep_line's side is +X when the way runs ahead
    return sweep_line([(x, 0, z0), (x, 0, z1)], [(a * s, y) for a, y in c], sharp=30)


def beam(a, b_, w, h, r=.006):
    """A square bar between two places."""
    a, b_ = np.array(a, float), np.array(b_, float)
    return move(brick((w, h, np.linalg.norm(b_ - a)), r), (a + b_) / 2, aim(b_ - a, (0, 0, 1) if abs(unit(b_ - a)[1]) > .999 else (0, 1, 0)))


def frame(b):
    m = b.model
    add, both = lambda mat, q: m.add("vehicle", mat, *q), lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    both("frame", rail(4.02, -4.06))
    for z in (3.96, 2.10, 1.10, .20, -.75, -2.45, -3.30, -4.04):
        add("frame", box((.83, .150, .060), .010, 1, (0, .735, z)))
    for z in np.arange(1.9, -4.0, -.42) if not P.COARSE else ():   # bolts
        both("steel", rod((.419, .800, z), (.429, .800, z), .011, 6))
        both("steel", rod((.419, .665, z - .06), (.429, .665, z - .06), .011, 6))
    # engine and gearbox under the tunnel, radiator behind the grille
    add("cast", box((.46, .46, .92), .05, 1, (0, .880, 3.24)))
    add("steel", box((.40, .16, .84), .03, 1, (0, 1.110, 3.24)))
    add("cast", box((.44, .20, .66), .04, 1, (0, .570, 3.22)))
    add("steel", box((.74, .56, .055), .010, 1, (0, .920, 4.050)))
    add("cast", move(lathe([(.10, .02), (.30, .02), (.31, -.03), (.10, -.03)], 26, 40), (0, .90, 3.985), spin("y", 90)))
    add("cast", loft([np.column_stack([ring(r, 14), np.full(14, z)]) + [0, .700, 2.34] for r, z in ((.19, .44), (.20, .20), (.15, .05), (.13, -.28), (.07, -.34))], sharp=40))
    shaft = lambda z: float(np.interp(z, [-1.34, .2, 2.02], [.455, .61, .68]))
    add("steel", rod((0, .680, 2.02), (0, .610, .28), .046, 14))
    add("steel", rod((0, .610, .20), (0, .455, -1.34), .046, 14))
    add("cast", box((.20, .10, .06), .012, 1, (0, .625, .24)))
    for z in (2.00, .28, .20, -1.33):
        add("cast", rod((-.07, shaft(z), z), (.07, shaft(z), z), .032, 10))


def leaves(z, x, y, long, sag, count):
    """A pack of leaf springs: the eyes high, the middle low."""
    parts = []
    for k in range(count):
        half = long / 2 * (1 - .19 * k)
        s = np.linspace(-1, 1, 9)
        line = np.column_stack([np.full(9, x), y - .014 * k + sag * (s * half / (long / 2)) ** 2, z + s * half])
        parts.append(sweep_line(line, [(-.035, -.0055), (.035, -.0055), (.035, .0055), (-.035, .0055)], sharp=40))
    parts += [rod((x - .045, y + sag, z + s * long / 2), (x + .045, y + sag, z + s * long / 2), .022, 10) for s in (1, -1)]
    return join(parts)


def axles(b):
    m, d = b.model, b.design
    add, both = lambda mat, q: m.add("vehicle", mat, *q), lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    zf, zr, y = d.HUB_F, d.HUB_R, d.HUB_Y
    add("cast", loft([[(x, y + h + a, zf + c) for a, c in ((-.045, -.045), (-.045, .045), (.045, .045), (.045, -.045))] for x, h in ((-.70, 0), (-.60, -.02), (-.50, -.085), (.50, -.085), (.60, -.02), (.70, 0))], sharp=40))
    both("cast", rod((.690, y - .12, zf), (.690, y + .13, zf), .032, 10))
    both("cast", rod((.66, y, zf), (.80, y, zf), .048, 12))
    both("steel", leaves(zf, .420, y + .015, 1.25, .140, 2))
    both("steel", rod((.470, y + .02, zf - .16), (.505, .840, zf - .20), .030, 10))
    both("steel", rod((.0, y - .05, zf - .16), (.655, y - .05, zf - .16), .016, 8))
    # driven axle
    add("cast", rod((-.78, y, zr), (.78, y, zr), .062, 14))
    add("cast", move(lathe([(0, .16), (.09, .15), (.16, .10), (.185, 0), (.16, -.10), (.09, -.15), (0, -.16)], 20, 50), (0, y, zr)))
    add("cast", rod((0, y + .010, zr + .10), (0, y + .055, zr + .30), .085, 14, .055))
    both("steel", leaves(zr, .490, y + .085, 1.42, .125, 4))
    both("cast", box((.11, .10, .13), .012, 1, (.490, y + .025, zr)))
    for z in (-.055, .055):
        both("steel", rod((.455, y - .06, zr + z), (.455, y + .125, zr + z), .010, 6))
        both("steel", rod((.527, y - .06, zr + z), (.527, y + .125, zr + z), .010, 6))
    both("cast", rod((.545, y, zr - .02), (.64, y, zr - .02), .175, 20))
    # guards over the twin wheels, with their flaps
    x = d.WHEELS["wheel_rl"][0]
    both("plastic", move(lathe([(.474, .250), (.482, .254), (.486, .242), (.486, -.252), (.482, -.264), (.474, -.262)], 22, 40, arc=164, start=-82), (x, y, zr)))
    both("plastic", move(lathe([(.473, -.262), (.473, .250)], 22, 40, arc=164, start=-82), (x, y, zr)))
    both("rubber", box((.500, .400, .010), .003, 1, (x, .290, zr - .492)))
    for s in (1, -1):
        both("steel", rod((.42, .700, zr + s * .470), (1.06, .560, zr + s * .470), .013, 8))


def strap_round(at, w, h, r, thick=.004, wide=.045):
    """A flat strap round a tank that lies along Z."""
    q = rounded(w, h, r)
    line, c = np.column_stack([q[:, 0], q[:, 1], np.zeros(len(q))]) + at, np.asarray(at, float)
    out = unit((line - c) * [1, 1, 0])
    rows = [line + out * thick + [0, 0, -wide / 2], line + out * thick + [0, 0, wide / 2], line - out * .002 + [0, 0, wide / 2], line - out * .002 + [0, 0, -wide / 2]]
    return loft([np.array([r[k] for r in rows]) for k in list(range(len(line))) + [0]], caps=False, sharp=30)


def tanks(b):
    from truck_bodies import GUARD
    m, kind = b.model, b.design.KIND
    add, both = lambda mat, q: m.add("vehicle", mat, *q), lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    # left: the fuel tank
    z0, z1, at = .35, 1.62, np.array([.760, .590, 0])
    rows = []
    for z, k in ((z0, .90), (z0 + .004, .955), (z0 + .020, .99), (z0 + .040, 1), (z1 - .040, 1), (z1 - .020, .99), (z1 - .004, .955), (z1, .90)):
        q = rounded(.500 * k, .430 * k, .125 * k)
        rows.append(np.column_stack([q[:, 0], q[:, 1], np.full(len(q), z)]) + at)
    add("alu", loft(rows, sharp=40))
    for z in (z0 + .24, z1 - .24):
        add("steel", strap_round(at + [0, 0, z], .500, .430, .125))
        add("frame", box((.10, .12, .06), .010, 1, (.470, .680, z)))
        add("frame", box((.44, .030, .06), .008, 1, (.700, .366, z)))
    add("gloss_black", move(lathe([(0, .040), (.050, .038), (.056, .030), (.056, 0)], 20, 40), (.880, .795, .62), spin("z", 62)))
    add("steel", brick((.12, .010, .30), .003, (.720, .808, 1.35)))
    # right: batteries, two air vessels, exhaust cleaner
    add("frame", box((.470, .400, .560), .018, 1, (-.765, .600, 1.690)))
    add("plastic", box((.480, .050, .570), .014, 1, (-.765, .815, 1.690)))
    for z in (1.50, 1.88):
        add("steel", box((.012, .070, .034), .003, 1, (-1.004, .770, z)))
    for y in (.500, .715):
        add("steel", move(lathe([(0, .33), (.060, .325), (.092, .295), (.100, .260), (.100, -.260), (.092, -.295), (.060, -.325), (0, -.33)], 20, 40), (-.800, y, 1.020), spin("y", 90)))
        for z in (.86, 1.18):
            add("frame", strap_round(np.array([-.800, y, z]), .2002, .2002, .100, .003, .030))
    for z in (.86, 1.18):
        add("frame", box((.32, .05, .05), .008, 1, (-.60, .610, z)))
    add("sheet", move(lathe([(0, .25), (.12, .245), (.165, .225), (.175, .200), (.175, -.200), (.165, -.225), (.12, -.245), (0, -.25)], 24, 40), (-.760, .610, .380), spin("y", 90)))
    for z in (.26, .50):
        add("steel", strap_round(np.array([-.760, .610, z]), .3502, .3502, .175, .003, .034))
    add("frame", box((.18, .09, .30), .010, 1, (-.500, .640, .38)))
    add("steel", pipe([(-.18, .78, 2.75), (-.34, .66, 2.45), (-.36, .56, 2.05), (-.40, .53, .95), (-.60, .56, .62)], .040, 12, .10))
    add("steel", pipe([(-.760, .60, .14), (-.760, .56, -.02), (-.80, .50, -.10), (-.94, .47, -.13)], .036, 12, .05))
    m.node("exhaust_1", (-.95, .47, -.13))
    # side guards: two rails on posts
    z0, z1 = GUARD.get(kind, (2.00, -.98))
    for y in (.470, .700):
        both("alu", box((.024, .090, z0 - z1), .006, 1, (1.066, y, (z0 + z1) / 2)))
        for z in (z0, z1):
            both("plastic", box((.028, .094, .016), .004, 1, (1.066, y, z)))
    for z in np.linspace(z0 - .18, z1 + .16, 4):
        both("frame", box((.030, .480, .050), .006, 1, (1.036, .640, z)))
        if not .30 < z < 1.98:
            both("frame", beam((.42, .800, z), (1.03, .800, z), .045, .060))


def rear_end(b):
    """Underrun bar, the crossbar with the lamps, the plate, the spare wheel."""
    m, d = b.model, b.design
    add, both = lambda mat, q: m.add("vehicle", mat, *q), lambda mat, q: m.both("vehicle", mat, *q, other="vehicle")
    zb, back, x0 = getattr(d, "TAIL", -4.150), spin("y", 180), .850
    add("steel", box((2.080, .120, .060), .014, 1, (0, .470, zb)))
    for k in range(7):
        both("tape_red" if k % 2 == 0 else "tape_white", brick((.1485, .090, .002), .0005, (.0745 + .1490 * k, .470, zb - .0305)))
    both("frame", box((.060, .30, .080), .010, 1, (.400, .540, zb + .055)))
    add("frame", box((2.060, .100, .060), .010, 1, (0, .690, zb + .030)))
    both("frame", box((.060, .16, .070), .008, 1, (.400, .750, zb + .040)))
    both("gloss_black", box((.400, .128, .070), .016, 2, (x0, .690, zb - .020)))
    cell = lambda x, w, h=.092: move(slab(rounded(w, h, .010), .010, .004, 2), (x, .690, zb - .0535), back)
    turning(m, cell(x0 + .140, .088))
    both("lamp_reverse", cell(x0 - .142, .084))
    # the tail lamp is a bright frame round the brake lamp
    both("lamp_tail", move(slab(rounded(.158, .100, .012), .0085, .003, 1), (x0 - .001, .690, zb - .0535), back))
    both("gloss_black", move(slab(rounded(.134, .076, .008), .0095, .001, 1), (x0 - .001, .690, zb - .0535), back))
    both("lamp_brake", move(slab(rounded(.124, .066, .008), .0125, .004, 2), (x0 - .001, .690, zb - .0535), back))
    p, n, t = slab(rounded(.392, .120, .016), .004, .003, 2)
    both("glass_lamp", move((p, n, t), (x0, .690, zb - .0675), back))
    q = np.column_stack([rounded(.394, .122, .016), np.full(len(rounded(.394, .122, .016)), -.004)])
    both("gloss_black", move(sweep_line(np.concatenate([q, q[:1]]), [(-.0045, -.010), (.0045, -.010), (.0045, .007), (-.0045, .007)], up=(0, 0, 1)), (x0, .690, zb - .0600), back))
    both("lamp_fog", move(slab(rounded(.080, .040, .008), .012, .004, 1), (.560, .690, zb - .001), back))
    # plate with its lamps, in the middle under the sill
    plate(m, "vehicle", (0, .690, zb - .002), (0, 0, -1), (.40, .13))
    m.node("plate_rear", (0, .690, zb - .010))
    for x in (-.11, .11):
        add("gloss_black", box((.060, .022, .040), .005, 1, (x, .778, zb - .015)))
        add("lamp_plate", brick((.044, .006, .020), .002, (x, .766, zb - .024)))
    # spare wheel under the overhang, in its cradle
    if d.KIND == "box":
        radius, width, rim_r = d.TYRE
        at, flat = np.array([0, .500, -3.02]), spin("z", -90)
        p, n, t, uv = W.tyre(radius * .985, width, rim_r, 14 if P.COARSE else 36, 0 if P.COARSE else 3)
        m.add("vehicle", "tyre", p @ flat.T + at, n @ flat.T, t, uv)
        for q in rim_parts(d.TYRE, 0.0, .080, True):
            add("frame", move(q, at, flat))
        for z in (-2.78, -3.26):
            add("frame", box((.80, .040, .050), .008, 1, (0, .640, z)))
        add("steel", rod((0, .64, -3.02), (0, .33, -3.02), .016, 8))


# ---------------------------------------------------------------- wheels
def pierced(outer, holes, depth):
    """A flat sheet (x, y) with holes, upper face at z = 0, and the walls that go down by depth."""
    rings = [np.asarray(outer, float)] + [np.asarray(h, float) for h in holes]
    q = np.concatenate(rings)
    t = earcut.triangulate_float64(q, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3).astype(int)
    t = t if signed(q, t) > 0 else t[:, ::-1]
    p = np.column_stack([q, np.zeros(len(q))])
    parts = [(p, np.tile([0, 0, 1.0], (len(p), 1)), t)]
    for r in rings[1:]:
        c, k, i = r.mean(0), len(r), np.arange(len(r))
        pp = np.concatenate([np.column_stack([r, np.zeros(k)]), np.column_stack([r, np.full(k, -depth)])])
        nn = np.column_stack([np.tile(unit(c - r), (2, 1)), np.zeros(2 * k)])
        tt = np.concatenate([np.stack([i, (i + 1) % k, i + k], 1), np.stack([(i + 1) % k, (i + 1) % k + k, i + k], 1)])
        g = np.cross(pp[tt[:, 1]] - pp[tt[:, 0]], pp[tt[:, 2]] - pp[tt[:, 0]])
        parts.append((pp, nn, np.where(((g * nn[tt[:, 0]]).sum(1) < 0)[:, None], tt[:, ::-1], tt)))
    return join(parts)


def rim_parts(spec, middle, face, near):
    """A steel rim round `middle` (x) with its disc at `face`: what is seen from outside, and its back."""
    radius, width, rim_r = spec
    h, sides = width / 2, 16 if near else 72
    lip, bed = rim_r + .013, rim_r - .013
    x = lambda k: middle + h * k
    barrel = lathe([(bed - .003, face - .012), (bed, x(.62)), (rim_r - .003, x(.76)), (lip - .008, x(.86)), (lip - .003, x(.87)), (lip + .001, x(.84)), (lip, x(.80)), (rim_r + .001, x(.80))], sides, 34)
    back = lathe([(rim_r + .001, x(-.80)), (lip, x(-.86)), (rim_r, x(-.78)), (bed - .001, x(-.60)), (bed - .001, face - .012)], max(16, sides // 2), 40)
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    circle = lambda r: np.column_stack([r * np.cos(a), r * np.sin(a)])
    holes = [circle(.140)]
    e = np.linspace(0, 2 * np.pi, 18, endpoint=False)
    for k in range(0 if near else 8):
        g = 2 * np.pi * (k + .5) / 8
        holes.append(np.column_stack([.170 + .0175 * np.cos(e), .0250 * np.sin(e)]) @ np.array([[np.cos(g), np.sin(g)], [-np.sin(g), np.cos(g)]]))
    disc = move(pierced(circle(.196), holes, .016), (face, 0, 0), np.array([[0, 0, 1.0], [1, 0, 0], [0, 1, 0]]))
    slope = lathe([(.196, face), (bed - .003, face - .012)], sides, 30)
    middle_ = lathe([(0, face + .0085), (.128, face + .0085), (.134, face + .0065), (.1405, face)], sides, 26)
    return join([barrel, disc, slope, middle_]), back


def truck_wheel(spec, twin, rear, near):
    """Turning parts for the left side, the outside looking to +X."""
    out = {}
    add = lambda mat, q: out.setdefault(mat, []).append(q)
    radius, width, rim_r = spec
    centres, face, tyres = (twin / 2, -twin / 2) if rear else (0.0,), .030 if rear else .072, []
    for k, x in enumerate(centres):
        p, n, t, uv = W.tyre(radius, width, rim_r, (14 if k == 0 else 8) if near else (54 if k == 0 else 34), 0 if near else 4 if k == 0 else 3, crown=.004)
        tyres.append((p + [x, 0, 0], n, t, uv))
    bright, back = rim_parts(spec, centres[0], face, near)
    add("rim", bright), add("cast", back)
    if rear:
        h = width / 2
        add("cast", lathe([(rim_r + .001, -twin / 2 - h * .80), (rim_r + .013, -twin / 2 - h * .86), (rim_r - .012, -twin / 2 - h * .6), (rim_r - .012, -twin / 2 + h * .7)], 16 if near else 30, 40))
    for k in range(0 if near else 8):
        a = 2 * np.pi * k / 8
        at = np.array([face + .008, .1125 * np.cos(a), .1125 * np.sin(a)])
        add("steel", rod(at, at + [.016, 0, 0], .0155, 6))
        add("chrome", rod(at + [.014, 0, 0], at + [.026, 0, 0], .0095, 8, .008))
    n_ = 8 if near else 40
    if rear:
        add("cast", lathe([(0, face + .112), (.050, face + .110), (.062, face + .098), (.066, face + .060), (.082, face + .052), (.086, face + .040), (.086, face)], n_, 30))
        for k in range(0 if near else 8):
            a = 2 * np.pi * (k + .5) / 8
            at = np.array([face + .052, .0725 * np.cos(a), .0725 * np.sin(a)])
            add("steel", rod(at, at + [.007, 0, 0], .0065, 6))
    else:
        add("cast", lathe([(0, face + .063), (.058, face + .060), (.066, face + .052), (.070, face + .026), (.084, face + .020), (.086, face)], n_, 30))
        add("chrome", lathe([(.0665, face + .038), (.0685, face + .037), (.0685, face + .031), (.0665, face + .030)], n_, 60))
        if not near:
            for k, q in W.disc(.190, -.040, 44).items():
                add(k, q)
    if not near:
        add("rubber", rod((face + .02, .205, .02), (face + .055, .190, .02), .0038, 7))
    return tyres, {k: join(v) for k, v in out.items()}


def wheels(model, places, spec, twin, near):
    model.tag = "wheels"
    for node, hub in places.items():
        turn = np.array([1.0, 1, 1]) if hub[0] > 0 else np.array([-1.0, 1, -1])
        model.node(node, hub)
        tyres, turning_ = truck_wheel(spec, twin, node[6] == "r", near)
        for p, n, t, uv in tyres:
            model.add(node, "tyre", p * turn + hub, n * turn, t, uv)
        for mat, q in turning_.items():
            model.add(node, mat, q[0] * turn + hub, q[1] * turn, q[2])


def entry_parts(usual, part, axes, nodes, down):
    keep = [p for p in usual if p["node"] in nodes and not p["node"].startswith(("glass", "hood", "tailgate"))]
    keep += [part(n, "slide", (s * .02, -1, 0), open_m=down, seconds=3.0) for n, s in (("glass_fl", 1), ("glass_fr", -1))]
    keep += [part("cargo_l", "hinge", (0, -1, 0), open_deg=90, seconds=1.8), part("cargo_r", "hinge", (0, 1, 0), open_deg=90, seconds=1.8)]
    if "tailgate" in nodes:  # the hopper of a refuse truck lifts whole
        keep.append(part("tailgate", "hinge", (1, 0, 0), open_deg=72, seconds=6.0))
    return keep
