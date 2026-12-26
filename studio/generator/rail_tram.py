"""Low-floor tram of the invented maker Igarapé Bondes: three modules on two bogies, a cab at each end."""
import numpy as np
import rail_kit as K
import rail_parts as R
import rail_dress as D
import signs
from forms import box, brick, lathe, loft, move, pipe, rod, rounded, slab
from materials import MAP
from model import Model
from rail_car import Car
from rail_kit import flat, pane, put, tube_only
from rail_parts import plain, solid
from skin import All, Any, Grow, Half, Line, Out, front_view, outline, side_view

TEAL, LIME = (.004, .165, .175), (.34, .46, .03)
MAP.update(cais_teal=("livery", TEAL), cais_lime=("livery", LIME), lens_off=("chrome", (.50, .52, .55)), word_white=("livery", (.85, .85, .85)), word_dark=("livery", (.045, .05, .06)))
JOINT = 2.20


class Section:
    BASE, NAME, BRAND = "tram", "Cais 3", "Igarapé Bondes"
    FLOOR, PLATFORM, WALL, OUT, DOOR = .35, .30, .075, .055, (1.30, 2.02)
    TOP = [(0, 3.25), (.40, 3.25), (.75, 3.24), (.98, 3.19), (1.14, 3.08), (1.225, 2.90)]
    SIDE = [(1.24, .17), (1.30, .27), (1.325, .55), (1.325, 1.00), (1.325, 1.50), (1.317, 2.00), (1.290, 2.50), (1.225, 2.90)]
    COVE, CEILING = 2.43, [(1.14, 2.47), (.94, 2.62), (.80, 2.645), (0, 2.655)]
    BAND, ROOF_LINE = (.92, 2.43), 2.98
    STRIPES, DOOR_COLOUR = [((.55, .62), LIME)], (.010, .010, .011)
    NOSE, STATIONS, CAP, LOW = None, [], False, (.56, TEAL)

    def holes(self, car):
        return []

    def zones(self, car):
        return [(K.strip_of(-20, 20, *self.BAND), "gloss_black"), (K.strip_of(-20, 20, .55, .62), "cais_lime"), (K.strip_of(-20, 20, 0, .55), "cais_teal"), (Half((0, -1, 0), -self.ROOF_LINE), "paint_roof"), (None, "paint")]

    def hoop(self, z, sign, car):
        w, h = 1.50, 2.06
        car.end(z, sign, outline([(-w / 2, self.FLOOR + .002, .01), (w / 2, self.FLOOR + .002, .01), (w / 2, self.FLOOR + h, .18), (-w / 2, self.FLOOR + h, .18)], step=K.SIDES(.03, .25)))


class Middle(Section):
    FRONT, BACK, STRAIGHT = JOINT - .11, -JOINT + .11, 0.0
    DOORS = (0.0,)
    WINDOWS = [(s * 1.42, 1.64, .98, 1.22) for s in (1, -1)]
    HULL = [(JOINT, 1, 0)]

    def build(self):
        car = Car(self)
        z0, z1 = self.BACK + .06, self.FRONT - .06
        car.body(), car.doors("gloss_black", (.50, 1.62, 1.08)), car.lining(z0, z1), car.cove(z0, z1), car.floor(z0, z1), car.belly(self.BACK, self.FRONT)
        self.hoop(self.FRONT, 1, car), self.hoop(self.BACK, -1, car)
        k = 1
        for z in (1.42, -1.42):
            k = D.bench(car, z, 2, .46, first=k, hip=.29)
        D.screens(car, (.80, -.80), x_pole=.74, high=1.40)
        D.poles(car, [(0, 0)])
        D.rails(car, .52, z0 + .1, z1 - .1, straps=.42)
        D.lights(car, z0 + .05, z1 - .05, x=.50, wide=.13, long=1.9, gap=.10)
        D.line_map(car, 0, stops=8)
        for j, (x, z, t) in enumerate([(.30, .35, -80), (-.32, -.30, 90)]):
            car.point(f"stand_{j + 1:02d}", (x, self.FLOOR, z), t)
        car.m.tag = "rail.roof"
        for s in (1, -1):  # fairings along the roof
            car.add("vehicle", [("paint_roof", solid((.10, .26, 3.7), (s * .98, 3.27, 0), .04, 1))])
        D.panto(car, (0, 3.36, -.35), 1.55)
        car.m.tag = "rail.words"
        for sx in (1, -1):
            for z in (1.42,):
                car.m.add("vehicle", "livery", *D.on_side(car, sx, z * sx, .76, .20, signs.mark("wheelchair")))
        return car


class End(Section):
    """The front module; the rear one is the same, turned round."""
    FRONT, BACK, STRAIGHT = 8.75, JOINT + .11, 4.2
    DOORS = (5.95,)
    WINDOWS = [(3.72, 1.64, 2.46, 1.22)]
    BOGIE, AXLES, RADIUS = 3.72, 1.80, .30
    FACE, WALL_Z = 6.6, 6.90
    STATIONS = [(7.35, .955, .06), (6.75, .998, 0), (6.0, 1, 0), (4.6, 1, 0)]
    NOSE = dict(z=[(.10, 8.47), (.35, 8.69), (.70, 8.808), (1.05, 8.788), (1.5, 8.62), (2.0, 8.32), (2.5, 7.98), (2.9, 7.62), (3.25, 7.18)],
                round=[(.10, .82), (.7, .92), (1.5, .98), (2.5, .90), (3.25, .70)], wide=[(.10, .84), (.6, .88), (1.5, .90), (2.9, .92)], power=2.5)
    SCREEN = [(-1.00, 1.10, .16), (1.00, 1.10, .16, -.03), (1.05, 1.80, .5), (.90, 2.70, .18), (-.90, 2.70, .18, -.03), (-1.05, 1.80, .5)]
    SCREEN_TOP = 2.70
    HULL, FAR_BAND = [(7.0, 1, .04), (8.70, .86, 1.5)], (-20, 7.7)
    rear = False

    def fields(self):
        ahead = Half((0, 0, -1), -7.2)
        self.screen = All(K.poly(self.SCREEN, front_view), ahead, r=.0)
        self.lamp = All(K.poly([(.50, .60, .03), (.92, .64, .10), (1.10, .86, .03), (.86, .86, .10), (.52, .76, .03)], front_view), ahead, r=.0)
        self.side_pane = K.poly([(6.98, 1.10, .10), (7.92, 1.10, .08), (7.62, 1.95, .5), (7.28, 2.28, .10), (6.98, 2.30, .08)])
        self.hatch = All(K.poly([(-.36, .24, .08), (.36, .24, .08), (.36, .62, .10), (-.36, .62, .10)], front_view), ahead, r=.0)
        self.well = K.rect(self.BOGIE, .25, 2.55, .36, (.0, .0, .12, .12))

    def holes(self, car):
        self.fields()
        return [(self.screen, .014), (self.lamp, .050), (self.side_pane, .012), (self.hatch, .030), (self.well, .050)]

    def zones(self, car):
        mask = K.poly([(-1.12, .99, .20), (1.12, .99, .20), (1.17, 1.80, .5), (1.00, 2.84, .25), (-1.00, 2.84, .25), (-1.17, 1.80, .5)], front_view)
        band = K.poly([(-20, .92, 0), (8.10, .92, .12), (7.75, 2.05, .6), (7.30, 2.43, .3), (-20, 2.43, 0)])
        low = K.poly([(-20, 0, 0), (9.4, 0, 0), (9.4, .52, 0), (7.6, .55, 1.5), (-20, .55, 0)])
        line = K.poly([(-20, .54, 0), (7.6, .54, 1.5), (9.4, .51, 0), (9.4, .59, 0), (7.6, .62, 1.5), (-20, .62, 0)])
        return [(Grow(self.lamp, .010), "gloss_black"), (All(mask, Half((0, 0, -1), -7.1), r=0), "gloss_black"), (band, "gloss_black"), (low, "cais_teal"), (line, "cais_lime"), (Half((0, -1, 0), -self.ROOF_LINE), "paint_roof"), (None, "paint")]

    def fleet_front(self, level):
        side = lambda a: All(self.lamp, Half((a, 0, 0), a * .86), r=0)
        out = [(side(1), 3 if self.rear else 2, None), (side(-1), 8, None), (self.screen, 4, None)]
        if level == "medium":
            z = self.zones(None)
            sign = All(K.poly([(-.60, 2.46, 0), (.60, 2.46, 0), (.60, 2.61, 0), (-.60, 2.61, 0)], front_view), Half((0, 0, -1), -7.2), r=0)
            out = out[:2] + [(sign, 5, (.35, .36, .38))] + out[2:] + [(self.side_pane, 4, None), (z[1][0], 7, None), (z[2][0], 7, None), (z[3][0], 0, TEAL), (z[4][0], 0, LIME)]
        return out

    def build(self):
        car = Car(self)
        z0, z1 = self.BACK + .06, self.WALL_Z
        car.body(), car.doors("gloss_black", (.50, 1.62, 1.08)), car.lining(z0, z1), car.cove(z0, z1), car.floor(z0, z1)
        self.hoop(self.BACK, -1, car)
        # belly with a well for the bogie
        car.m.tag = "rail.under"
        b, w = self.BOGIE, 1.275
        for a, c, y in ((self.BACK, b - w, .185), (b - w, b + w, .335), (b + w, 8.05, .185)):
            car.add("vehicle", [("metal_dark", flat(car.belt(max(y, .20), a, c, .012), y, up=-1))])
        for s in (1, -1):  # walls at both ends of the well
            x = car.belt(.20, b + s * w - .01, b + s * w + .01, .012)[1][0]
            car.add("vehicle", [("metal_dark", flat([(-x, .185), (x, .185), (x, .345), (-x, .345)], b + s * w, "z", -s))])
        car.bogies((b,), self.AXLES, self.RADIUS, ("f",), spring=.12)
        self.boxes(car)
        self.cabin(car)
        D.windscreen(car, self.screen)
        car.m.tag = "rail.glass"
        car.add("vehicle", [("glass_side", pane(car.base, Grow(self.side_pane, -.004), -.006))] + ([("rubber", K.seal(car.base, Grow(self.side_pane, -.004)))] if K.LOD == 0 else []), both=True)
        D.lamps(car, self.lamp, (.63, .70), (.77, .725), ([(.55, .632), (.90, .668), (1.02, .79)], .016), ([(.56, .752), (.86, .845)], .016), deep=.05)
        car.m.tag = "rail.lamps"
        for sx, mat in ((1, "lamp_turn_l"), (-1, "lamp_turn_r")):
            rows = []
            for y in np.linspace(.70, .84, K.SIDES(4, 2)):
                p, n = car.front(sx * (.93 + (y - .70) * .75), y)
                c = p - n * .022
                rows.append([c + [sx * -.028, 0, 0], c + n * .010, c + [sx * .028, 0, -.02], c - n * .015])
            car.add("vehicle", [(mat, loft(rows, sharp=50))])
        if not self.rear:
            D.light_points(car, .63, .70)
        D.front_sign(car, "VLT CAIS", 2.545, 1.10, .045)
        D.wipers(car, [("wiper_l", .06, 1.075, 1)], .84, 6, 80)
        D.nose_hatch(car, self.hatch, .62, "cais_teal", .43, 8.36, chamber=(.38, .22, .64), squash=(.85, .62))
        car.m.tag = "rail.roof"
        car.add("vehicle", R.roof_unit(3.1, 1.80, .37), by=(0, 3.23, 4.2))
        car.add("vehicle", [("plastic", solid((.05, .10, .16), (0, 3.28, 6.55), .02))])
        car.m.tag = "rail.words"
        for sx in (1, -1):
            car.m.add("vehicle", "word_dark", *D.on_side(car, sx, 3.72, .76, .92, signs.mark("vlt")))
        D.side_sign(car, 3.72, "VLT CAIS", 2.13, .80)
        return car

    def boxes(self, car):
        """Seats over the wheels, screens and rails."""
        car.m.tag = "rail.seats"
        f = self.FLOOR
        seat = K.gather(R.seat_bucket(.44))
        if K.LOD == 0:
            seat = K.thinner(seat, .0010, .005)
        k = 1
        for z, turn in ((self.BOGIE - .93, 0), (self.BOGIE + .93, 180)):
            for s in (1, -1):
                for x in (.985, .525):
                    at = (s * x, f + .54, z)
                    car.add("vehicle", seat, turn=D.spin("y", turn), by=at, rename=dict(trim_light="seat_shell"))
                    car.point(f"seat_{k:02d}", at, turn)
                    k += 1
                car.add("vehicle", [("trim_dark", solid((.95, .42, .68), (s * .765, f + .21, z + (.03 if turn == 0 else -.03)), .02))])
        D.screens(car, (self.BOGIE + 1.34,), x_pole=.30, high=1.55)
        D.poles(car, [(0, self.DOORS[0]), (.30, self.BOGIE - 1.24), (-.30, self.BOGIE - 1.24)])
        D.rails(car, .36, self.BACK + .2, self.WALL_Z - .15, straps=.46)
        D.lights(car, self.BACK + .1, self.WALL_Z - .05, x=.56, wide=.13, long=2.1, gap=.10)
        D.line_map(car, self.DOORS[0], stops=8)
        car.point("stand_01", (.10, f, self.DOORS[0] + .45), -100), car.point("stand_02", (-.05, f, self.BOGIE), 0)

    def cabin(self, car):
        f, t = self.FLOOR, self.WALL
        car.m.tag = "rail.cab"
        edge = [(car.wide(f + .3) - t, self.WALL_Z + .05)]
        for a in np.linspace(1.0, 0, 8):
            x = a * 1.02
            edge.append((x, car.front(x, f + .20)[0][2] - .14 - .05 * a))
        half = np.array(edge)
        car.add("vehicle", [("floor", flat(np.concatenate([half, (half * [-1, 1])[::-1][1:]]), f))])
        D.cab_lining(car, self.WALL_Z, self.screen, (self.side_pane,), 1.05)
        D.cab(car, self.WALL_Z, 7.30, 7.66, .70, 1.50)
        car.point("enter_driver", (car.wide(1.5) + .38, self.PLATFORM, self.DOORS[0] + .2), -90)


class Drawing(Section):
    """The whole set."""
    ID = "tram"
    PITCH = 18.0
    SIZE = dict(length_m=17.5, width_m=2.65, height_m=3.60, lowest_m=-.029)
    RAIL = dict(modules=["module_a", "module_b", "module_c"], both_ways=True)
    LOOKS = dict(cabin_box=dict(middle=[0, 1.5, 0], half=[1.25, 1.18, 8.4]),
                 paints=[dict(name="Sail white", color=[.76, .78, .78], flake=.05), dict(name="Silver tide", color=[.42, .44, .45], flake=.7), dict(name="Deep harbour", color=[.010, .040, .085], flake=.3), dict(name="Mango", color=[.66, .27, .012], flake=.1), dict(name="Coral", color=[.52, .075, .045], flake=.1)],
                 rims=[], interiors=[dict(name="Lagoon", leather=[.030, .030, .033], fabric=[.006, .130, .140], thread=[.3, .3, .3]), dict(name="Lime", leather=[.030, .030, .033], fabric=[.150, .210, .020], thread=[.3, .3, .3]), dict(name="Graphite", leather=[.030, .030, .033], fabric=[.055, .058, .064], thread=[.3, .3, .3])],
                 liveries=[dict(name="VLT Cais", color=list(TEAL))])

    def build(self):
        master = Whole(self)
        rear_ = End()
        rear_.rear = True
        for name, d, turned in (("module_b", Middle(), False), ("module_a", End(), False), ("module_c", rear_, True)):
            joint = dict(module_a=JOINT, module_b=0.0, module_c=-JOINT)[name]
            master.join(name, d.build(), (0, 0, joint), turned)
        m = master.m
        m.tag = "rail.gangway"
        for s, n in ((1, "a"), (-1, "c")):
            node = m.node(f"gangway_{n}", (0, 0, s * JOINT))
            b = rounded(2.30, 2.62, .30)[::K.SIDES(1, 5)] + [0, 1.64]
            q = K.gather(R.bellows(b, s * JOINT - .115, s * JOINT + .115, 2, .045))
            q["trim_light"] = K.edge_wall(outline([(-.80, .33, .01), (.80, .33, .01), (.80, 2.45, .2), (-.80, 2.45, .2)], step=.1), s * JOINT - .115, s * JOINT + .115)
            q["sill"] = flat([(-.80, s * JOINT - .22), (.80, s * JOINT - .22), (.80, s * JOINT + .22), (-.80, s * JOINT + .22)], .354)
            put(m, node, q)
        return master

    def bodies(self, level):
        import rail_fleet as F
        r = End()
        r.rear = True
        if level == "distant":  # one hull for the three
            w = End()
            w.HULL_BACK, w.HULL, w.HULL_TOP, w.LOW = (-8.70, .86, 1.5), [(-7.0, 1, .04), (7.0, 1, .04), (8.70, .86, 1.5)], 3.56, None
            return [(w, F.SAME, True)]
        return [(End(), F.SAME, True), (Middle(), F.SAME, False), (r, F.TURNED, 3)]

    def fleet_things(self, fl, level):
        import rail_fleet as F
        from fleet import DARK
        if level == "distant":
            return
        for s in (1, -1):
            F.block(fl, (2.32, 2.7, .22), (0, 1.68, s * JOINT), colour=DARK, skip=("+z", "-z"))
            F.block(fl, (1.80, .40, 3.1), (0, 3.40, s * 4.2), 6, (1, 1, 1), skip=("-y",))
        F.wheels(fl, [(.30, s * (3.72 + q * .9)) for s in (1, -1) for q in (1, -1)], .30, .86, 10 if level == "medium" else 4)
        if level == "medium":
            for y, a, z in ((3.60, 1.6, -.35), (3.72, 1.7, -.45)):
                F.block(fl, (.10, .06, a), (0, y, z), colour=(.10, .10, .10))
            F.block(fl, (1.6, .05, .40), (0, 3.84, .40), colour=(.10, .10, .10))


class Whole:
    """Modules put together, each under its own node, which turns about its joint."""

    def __init__(self, d):
        self.d, self.m, self.parts, self.points = d, Model(), [], []
        self.m.turns = {}
        self.seat, self.stand = 1, 1

    def name(self, n, module):
        rear = module == "module_c"
        k = dict(module_a=1, module_b=2, module_c=3)[module]
        for head in ("enter_door_", "door_"):
            if n.startswith(head):
                side, leaf = n[len(head)], n[len(head) + 2:]
                if rear:
                    side, leaf = "r" if side == "l" else "l", {"a": "b", "b": "a", "": ""}[leaf]
                return f"{head}{side}{k}{leaf}"
        if n.startswith(("seat_", "stand_")) and n[-2:].isdigit():
            kind = n.split("_")[0]
            v = getattr(self, kind)
            setattr(self, kind, v + 1)
            return f"{kind}_{v:02d}"
        if rear:
            return {"bogie_f": "bogie_r", "wheel_f1": "wheel_r2", "wheel_f2": "wheel_r1", "coupler_front": "coupler_rear", "coupler_unit_front": "coupler_unit_rear"}.get(n, n + "_rear")
        return n

    def join(self, module, car, at, turned):
        self.m.node(module, at)
        turn = np.array([-1.0, 1, -1]) if turned else np.ones(3)
        names = {"vehicle": module}
        for n, (p, parent) in car.m.nodes.items():
            if n == "vehicle":
                continue
            names[n] = self.name(n, module)
            self.m.nodes[names[n]] = (np.asarray(p) * turn, names[parent])
        off = dict(lamp_low="lens_off", lamp_high="lens_off", lamp_drl="lens_off") if turned else dict(lamp_tail="tail_off")
        swap = dict(lamp_turn_l="lamp_turn_r", lamp_turn_r="lamp_turn_l") if turned else {}
        for q in car.m.pieces:
            mat = swap.get(q["material"], off.get(q["material"], q["material"]))
            self.m.pieces.append(dict(q, node=names[q["node"]], material=mat, p=q["p"] * turn, n=q["n"] * turn))
            if turned and q["material"] == "lamp_tail":  # brake lamps sit on the tail lamps, a finger lower
                self.m.pieces.append(dict(q, node=names[q["node"]], material="lamp_brake", p=(q["p"] + [0, -.022, .001]) * turn, n=q["n"] * turn))
        for q in car.parts:
            q = dict(q, node=names[q["node"]], axis=[round(float(v), 4) + 0.0 for v in np.array(q["axis"]) * (turn if q["moves"] != "wheel" else 1)])
            if turned and "ratio" in q:
                q["ratio"] = -q["ratio"]
            if "door" in q:
                q["door"] = names[q["door"]]
            self.parts.append(q)
        for n in car.points:
            self.points.append(names[n])
            a = getattr(car.m, "turns", {}).get(n, 0) + (180 if turned else 0)
            if a % 360:
                self.m.turns[names[n]] = a
        if module != "module_b":
            self.parts.append(dict(node=module, moves="steer", axis=[0.0, 1.0, 0.0], ratio=-1.0 if turned else 1.0))
