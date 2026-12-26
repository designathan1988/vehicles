"""Intercity train of the invented maker Paranoá Ferroviária: aerodynamic driving car and middle car."""
import numpy as np
import rail_kit as K
import rail_parts as R
import rail_dress as D
import signs
from forms import brick, lathe, loft, move, pipe, rod, rounded, slab
from materials import MAP
from rail_car import Car
from rail_kit import flat, pane, put, tube_only
from rail_parts import plain, solid
from skin import All, Any, Grow, Half, Line, Out, front_view, outline, side_view

BLUE, GREEN = (.008, .045, .150), (.015, .300, .170)
MAP.update(serra_blue=("livery", BLUE), serra_green=("livery", GREEN))


class Drawing:
    ID, BASE, NAME, BRAND = "train_middle", "train", "Serra 200", "Paranoá Ferroviária"
    FRONT, BACK = 8.75, -8.75
    FLOOR, PLATFORM, WALL, OUT, DOOR = 1.15, 1.10, .085, .060, (1.20, 1.98)
    TOP = [(0, 3.93), (.40, 3.93), (.80, 3.90), (1.08, 3.80), (1.28, 3.62), (1.385, 3.36)]
    SIDE = [(1.33, .55), (1.41, .62), (1.445, .85), (1.450, 1.30), (1.450, 1.90), (1.445, 2.45), (1.425, 2.95), (1.385, 3.36)]
    COVE, CEILING = 3.17, [(1.29, 3.21), (1.04, 3.43), (.90, 3.46), (0, 3.47)]
    STATIONS, NOSE, STRAIGHT = [], None, -3.0
    DOORS = (7.30, -7.30)
    WINDOWS = [(z, 2.50, 1.50, .98) for z in (5.40, 3.60, 1.80, 0.0, -1.80, -3.60, -5.40)]
    BAND, ROOF_LINE = (1.94, 3.06), 3.40
    STRIPES, DOOR_COLOUR = [((.50, .98), BLUE), ((.98, 1.03), GREEN)], BLUE
    BOGIES, RADIUS, AXLES, WELL = (5.7, -5.7), .46, 2.4, 1.78
    UNITS = [(4.4, 3.8, 2.0, .235), (-4.4, 3.8, 2.0, .235)]
    ROWS = [(6.05 - .92 * k, 180) for k in range(7)] + [(-6.05 + .92 * k, 0) for k in range(7)]
    WALLS = (6.56, -6.56)
    HULL, HULL_TOP, LOW = [(8.75, 1, 0)], 4.07, (.98, BLUE)
    SIZE = dict(length_m=17.5, width_m=2.9, height_m=4.15, lowest_m=-.029)
    LOOKS = dict(cabin_box=dict(middle=[0, 2.3, 0], half=[1.37, 1.18, 8.7]),
                 paints=[dict(name="Serra white", color=[.76, .77, .77], flake=.05), dict(name="Silver mist", color=[.42, .43, .45], flake=.7), dict(name="Araucária green", color=[.018, .085, .050], flake=.3), dict(name="Night blue", color=[.010, .025, .075], flake=.4), dict(name="Pitanga red", color=[.32, .012, .012], flake=.2)],
                 rims=[], interiors=[dict(name="Serra blue", leather=[.16, .10, .055], fabric=[.022, .055, .130], thread=[.3, .3, .3]), dict(name="Moss", leather=[.05, .05, .052], fabric=[.050, .085, .045], thread=[.3, .3, .3]), dict(name="Graphite", leather=[.030, .030, .033], fabric=[.060, .063, .070], thread=[.3, .3, .3])],
                 liveries=[dict(name="Trilhos da Serra", color=list(BLUE))])

    # ---- lines
    def wells(self):
        return [K.rect(z, .615, 2 * self.WELL, .89, (.0, .0, .16, .16)) for z in self.BOGIES]

    def holes(self, car):
        return [(f, .05) for f in self.wells()]

    def zones(self, car):
        return [(K.strip_of(-20, 20, *self.BAND), "gloss_black"), (K.strip_of(-20, 20, .40, .98), "serra_blue"), (K.strip_of(-20, 20, .98, 1.03), "serra_green"), (Half((0, -1, 0), -self.ROOF_LINE), "paint_roof"), (None, "paint")]

    # ---- the car
    def build(self):
        car = Car(self)
        z0, z1 = self.BACK + .10, self.FRONT - .10
        car.body(), car.doors("serra_blue", (.34, 1.14, 1.24)), car.lining(z0, z1), car.cove(z0, z1), car.floor(z0, z1)
        self.under(car, self.BACK, self.FRONT)
        self.saloon(car, z0, z1)
        for s in (1, -1):
            D.ends(car, s, .92, (1.0, 1.98))
        self.roof(car)
        D.panto(car, (0, 4.07, .35))
        self.words(car)
        return car

    def under(self, car, z0, z1):
        """Closed belly with a well over each bogie."""
        car.m.tag = "rail.under"
        y0, y1, w = .565, 1.06, self.WELL
        cuts = sorted([z0, z1] + [z + s * w for z in self.BOGIES for s in (1, -1)])
        parts = []
        for k in range(0, len(cuts), 2):
            a, b = cuts[k], cuts[k + 1]
            parts.append(("metal_dark", flat(car.belt(y0 + .02, a, b, .02), y0, up=-1)))
        for z in self.BOGIES:
            parts.append(("metal_dark", flat(car.belt(y1, z - w, z + w, .02), y1, up=-1)))
            for s in (1, -1):
                xa, xb = (car.belt(y, z + s * w - .01, z + s * w + .01, .02)[1][0] for y in (y0 + .02, y1))
                parts.append(("metal_dark", flat([(-xa, y0), (xa, y0), (xb, y1), (-xb, y1)], z + s * w, "z", -s)))
        if K.LOD == 0:  # vents and lids in the skirt
            for z in np.arange(-3.2, 3.3, 1.6):
                for q in range(7):
                    parts += [("plastic", plain((.012, .012, .70), (s * (car.wide(.80) + .001), .70 + .032 * q, z), ("-x" if s > 0 else "+x",))) for s in (1, -1)]
        car.add("vehicle", parts)
        car.bogies(self.BOGIES, self.AXLES, self.RADIUS, spring=1.60)

    def roof(self, car):
        car.m.tag = "rail.roof"
        for z, a, b, c in self.UNITS:
            car.add("vehicle", R.roof_unit(a, b, c, fans=3), by=(0, 4.15 - c, z))
        for x in (.42, -.42):
            for z0, z1 in ((-2.3, 2.3),):
                car.add("vehicle", [("plastic", solid((.05, .06, z1 - z0), (x, 3.95, (z0 + z1) / 2), .01, 0))])

    def seats(self, car, first=1):
        car.m.tag = "rail.seats"
        seat = K.gather(R.seat_coach(.455))
        if K.LOD == 0:
            seat = K.thinner(seat, .0012, .006)
        k = first
        xs = (1.115, .640)
        arm = K.gather(R.armrest((0, 0, 0), .36)) if K.LOD == 0 else None
        for z, turn in self.ROWS:
            for s in (1, -1):
                for x in xs:
                    at = (s * x, self.FLOOR + .54, z)
                    car.add("vehicle", seat, turn=D.spin("y", turn), by=at)
                    car.point(f"seat_{k:02d}", at, turn)
                    k += 1
                f = -1 if turn else 1
                car.add("vehicle", [("metal", plain((.07, .30, .34), (s * .88, self.FLOOR + .20, z + f * .03), ("-y", "+y")))] + ([("metal", solid((.96, .05, .10), (s * .88, self.FLOOR + .36, z), .01, 0))] if K.LOD == 0 else []))
                if arm:
                    for x in (.402, .878):
                        car.add("vehicle", arm, by=(s * x, self.FLOOR + .665, z + f * .03))
        return k

    def saloon(self, car, z0, z1):
        self.seats(car)
        f = self.FLOOR
        car.m.tag = "rail.end"
        # walls between the entrance and the seats: panel below, glass above, a way in the middle
        xw = car.wide(f + .9) - self.WALL
        for z in self.WALLS:
            w = xw - .48
            car.add("vehicle", [("trim_wood", solid((w, .92, .035), (.48 + w / 2, f + .46, z), .008, 0)), ("glass_lamp", plain((w - .04, .98, .010), (.48 + w / 2, f + 1.42, z)))] + [("metal", tube_only((.48, f, z), (.48, D.ceiling_at(self, .48), z), .020, K.SIDES(12, 5)))], both=True)
        # luggage racks
        car.m.tag = "rail.poles"
        a, b = min(self.WALLS) + .1, max(self.WALLS) - .1
        x1 = car.wide(self.COVE) - self.WALL
        parts = [("glass_lamp", plain((.36, .008, b - a), (x1 - .21, self.COVE - .06, (a + b) / 2)))]
        for x in (x1 - .40, x1 - .02):
            parts.append(("metal", tube_only((x, self.COVE - .055, a), (x, self.COVE - .055, b), .016, K.SIDES(10, 4))))
        n = 1 + round((b - a) / 1.8)
        for z in np.linspace(a, b, n):
            parts.append(("metal", tube_only((x1 - .40, self.COVE - .055, z), (x1 - .02, self.COVE - .10, z), .011, K.SIDES(7, 3))))
        for q in range(int((b - a) / 1.84)):
            if K.LOD == 0:
                parts.append(("lamp_cabin", solid((.05, .012, .14), (x1 - .30, self.COVE - .070, a + .9 + 1.84 * q), .003, 0)))
        car.add("vehicle", parts, both=True)
        D.lights(car, z0 + .1, z1 - .1, x=.62, wide=.11, long=2.6, gap=.08)
        self.tables(car)
        for z in self.DOORS:
            if z0 < z < z1:
                D.poles(car, [(.0 + s * .52, z + (.50 if z < 0 else -.50)) for s in (1, -1)])
        for j, (x, z, t) in enumerate([(.25, max(self.WALLS) + .35, -80), (-.3, min(self.WALLS) - .45, 90), (.02, 1.3, 0), (.0, -2.7, 180)]):
            car.point(f"stand_{j + 1:02d}", (x, f, z), t)
        for z, s in ((max(self.WALLS), -1), (min(self.WALLS), 1)):  # signs over the ways, seen from the seats
            car.m.tag = "rail.sign"
            y = f + 2.10
            car.add("vehicle", [("sign", signs.quad((0, y, z + s * .035), (s, 0, 0), (0, 1, 0), .80, signs.sign_uv("EXPRESSO SERRA"), .10)), ("gloss_black", plain((.86, .14, .05), (0, y, z)))])

    def tables(self, car):
        """Tables where the two halves meet."""
        a = [z for z, t in self.ROWS if t == 180]
        b = [z for z, t in self.ROWS if t == 0]
        if not a or not b:
            return
        z = (min(a) + max(b)) / 2
        car.m.tag = "rail.seats"
        car.add("vehicle", [("trim_wood", solid((.80, .030, .46), (.945, self.FLOOR + .73, z), .010)), ("metal", tube_only((.86, self.FLOOR, z), (.86, self.FLOOR + .72, z), .030, K.SIDES(14, 5)))], both=True)

    def words(self, car):
        car.m.tag = "rail.words"
        for sx in (1, -1):
            for z in self.WORDS:
                car.m.add("vehicle", "word_dark", *D.on_side(car, sx, z, 1.52, 2.0, signs.mark("trem")))
            car.m.add("vehicle", "livery", *D.on_side(car, sx, self.DOORS[1] + .92, 1.55, .26, signs.mark("wheelchair")))
        D.side_sign(car, self.WINDOWS[-1][0], "EXPRESSO SERRA", 2.90, .90)

    WORDS = (3.6, -3.6)

    # ---- from afar
    def fleet_things(self, fl, level):
        import rail_fleet as F
        from fleet import DARK
        if level == "distant":
            for s in (1, -1):
                F.quad(fl, [(s * 1.0, .10, z) for z in (7.4, -7.4)][::s] + [(s * 1.0, .62, z) for z in (-7.4, 7.4)][::s], 0, colour=(.030, .030, .032))
            return
        F.wheels(fl, [(self.RADIUS, z + s * self.AXLES / 2) for z in self.BOGIES for s in (1, -1)], self.RADIUS, .86, 12 if level == "medium" else 5)
        for z in self.BOGIES if level == "medium" else ():
            for x in (.98, -.98):
                F.block(fl, (.16, .22, 3.0), (x, .56, z), colour=DARK)
            c = [(-1.40, 1.0, z - 1.7), (1.40, 1.0, z - 1.7), (1.40, 1.0, z + 1.7), (-1.40, 1.0, z + 1.7)]
            F.quad(fl, c, 0, colour=DARK)
        for z, a, b, c in self.UNITS:
            F.block(fl, (b, c + .06, a), (0, 4.15 - c / 2 - .03, z), 6, (1, 1, 1), skip=("-y",))
        if level == "medium" and not self.NOSE:
            for y, a, z in ((4.30, 1.6, .35), (4.42, 1.7, .25)):
                F.block(fl, (.10, .06, a), (0, y, z), colour=(.10, .10, .10))
            F.block(fl, (1.6, .05, .40), (0, 4.55, 1.1), colour=(.10, .10, .10))

    def fleet_holes(self, level):
        return self.wells() if level == "medium" else []


class Cab(Drawing):
    ID = "train_cab"
    DOORS = (2.55, -7.30)
    WINDOWS = [(z, 2.50, 1.50, .98) for z in (.70, -1.10, -2.90, -4.70)] + [(-6.05, 2.50, .72, .98)]
    BOGIES = (5.0, -5.7)
    UNITS = [(-4.4, 3.8, 2.0, .235), (.6, 3.4, 2.0, .235)]
    ROWS = [(1.18 - .92 * k, 180) for k in range(4)] + [(-6.05 + .92 * k, 0) for k in range(4)]
    WALLS = (1.72, -6.56)
    WORDS = (-2.90,)
    FACE, WALL_Z = 3.4, 3.50
    STATIONS = [(4.6, .90, .10), (3.75, .990, .0), (3.0, 1.0, 0), (1.8, 1, 0)]
    NOSE = dict(z=[(.45, 8.36), (.70, 8.69), (1.0, 8.86), (1.3, 8.85), (1.7, 8.55), (2.1, 8.02), (2.5, 7.46), (2.9, 6.86), (3.3, 6.22), (3.83, 5.35)],
                round=[(.45, 1.15), (1.0, 1.55), (1.7, 1.80), (2.6, 1.70), (3.83, 1.10)], wide=[(.45, .70), (1.0, .78), (1.8, .84), (2.6, .88), (3.4, .90)], power=2.3)
    SCREEN = [(-.90, 2.04, .22), (.90, 2.04, .22, -.03), (1.00, 2.46, .35), (.80, 3.14, .18), (-.80, 3.14, .18, -.03), (-1.00, 2.46, .35)]
    SCREEN_TOP = 3.14
    HULL, FAR_BAND, LAMP_AT = [(4.9, .985, .10), (8.70, .66, 2.3)], (-20, 5.3), (.35, .82, .95, 1.18)

    def fields(self):
        ahead = Half((0, 0, -1), -5.2)
        self.screen = All(K.poly(self.SCREEN, front_view), ahead, r=.0)
        self.lamp = All(K.poly([(.40, 1.40, .03), (.80, 1.50, .15), (1.10, 1.78, .04), (.82, 1.70, .15), (.44, 1.52, .04)], front_view), ahead, r=.0)
        self.side_pane = K.poly([(4.05, 2.22, .12), (5.55, 2.22, .10), (5.05, 2.78, .20), (4.05, 2.92, .12)])
        self.hatch = All(K.poly([(-.38, .72, .10), (.38, .72, .10), (.38, 1.12, .12), (-.38, 1.12, .12)], front_view), ahead, r=.0)

    def holes(self, car):
        self.fields()
        return Drawing.holes(self, car) + [(self.screen, .014), (self.lamp, .055), (self.side_pane, .012), (self.hatch, .030)]

    def zones(self, car):
        ahead = Half((0, 0, -1), -3.0)
        mask = K.poly([(-1.02, 1.92, .25), (1.02, 1.92, .25), (1.16, 2.45, .4), (.96, 3.30, .25), (-.96, 3.30, .25), (-1.16, 2.45, .4)], front_view)
        band = K.poly([(-20, 1.94, 0), (4.6, 1.94, .6), (6.25, 2.10, .15), (5.35, 2.86, .4), (4.2, 3.06, .8), (-20, 3.06, 0)])
        low = K.poly([(-20, .40, 0), (9.4, .40, 0), (9.4, 1.18, 0), (8.0, 1.16, 1.2), (5.6, .98, 2.0), (-20, .98, 0)])
        line = K.poly([(-20, .97, 0), (5.6, .97, 2.0), (8.0, 1.15, 1.2), (9.4, 1.17, 0), (9.4, 1.24, 0), (8.0, 1.22, 1.2), (5.6, 1.03, 2.0), (-20, 1.03, 0)])
        return [(Grow(self.lamp, .010), "gloss_black"), (All(mask, Half((0, 0, -1), -5.0), r=0), "gloss_black"), (band, "gloss_black"), (low, "serra_blue"), (line, "serra_green"), (Half((0, -1, 0), -self.ROOF_LINE), "paint_roof"), (None, "paint")]

    def fleet_front(self, level):
        half = lambda up: All(self.lamp, Line([(-2, 1.0), (2, 1.0), (2, 1.60), (-2, 1.60)] if not up else [(-2, 1.60), (2, 1.60), (2, 2), (-2, 2)], front_view), r=0)
        out = [(half(False), 2, None), (half(True), 3, None), (self.screen, 4, None)]
        if level == "medium":
            z = self.zones(None)
            out += [(self.side_pane, 4, None), (z[1][0], 7, None), (All(z[2][0], Half((0, 0, -1), -3.2), r=0), 7, None), (All(z[3][0], Half((0, 0, -1), -5.0), r=0), 0, BLUE), (All(z[4][0], Half((0, 0, -1), -5.0), r=0), 0, GREEN)]
        return out

    def build(self):
        car = Car(self)
        z0, z1 = self.BACK + .10, self.WALL_Z
        car.body(), car.doors("serra_blue", (.34, 1.14, 1.24)), car.lining(z0, z1), car.cove(z0, z1), car.floor(z0, z1)
        self.under(car, self.BACK, 7.95)
        self.saloon(car, z0, z1)
        self.cabin(car)
        D.windscreen(car, self.screen)
        car.m.tag = "rail.glass"
        car.add("vehicle", [("glass_side", pane(car.base, Grow(self.side_pane, -.004), -.006))] + ([("rubber", K.seal(car.base, Grow(self.side_pane, -.004)))] if K.LOD == 0 else []), both=True)
        D.lamps(car, self.lamp, (.66, 1.545), (.82, 1.62), ([(.46, 1.435), (.80, 1.540), (1.03, 1.735)], .018), ([(.50, 1.535), (.80, 1.675), (.98, 1.755)], .016))
        D.light_points(car, .66, 1.545)
        D.front_sign(car, "EXPRESSO SERRA", 2.98, 1.05, .05)
        D.wipers(car, [("wiper_l", .10, 2.00, 1), ("wiper_r", -.10, 2.00, -1)], .60, 7, 72)
        D.ends(car, -1, .92, (1.0, 1.98))
        D.nose_hatch(car, self.hatch, 1.12, "serra_blue", .92, 8.36, (.42, .68, 1.135))
        self.roof(car)
        self.words(car)
        car.m.add("vehicle", "word_white", *D.on_front(car, -.20, .20, 1.62, .115, signs.mark("wing")))
        return car

    def cabin(self, car):
        f, t = self.FLOOR, self.WALL
        car.m.tag = "rail.cab"
        edge = [(car.wide(f + .05) - t, self.WALL_Z + .05)]
        for a in np.linspace(1.0, 0, 9):
            best = min((abs(q[0] - a * 1.02 * 1.3) + .0, q[2]) for q in car.front_p[np.abs(car.front_p[:, 1] - (f + .25)) < .03])
            edge.append((a * 1.02 * 1.3 - .06 * a, best[1] - .22))
        half = np.array(edge)
        car.add("vehicle", [("floor", flat(np.concatenate([half, (half * [-1, 1])[::-1][1:]]), f))])
        D.cab_lining(car, self.WALL_Z, self.screen, (self.side_pane,), 2.0)
        D.cab(car, self.WALL_Z, 5.00, 5.42, .76, 1.90)
        # shelf from the desk to the glass, cupboards behind the driver
        car.add("vehicle", [("dash_pad", flat(car.belt(f + .87, 5.95, 7.85, t + .01), f + .87)), ("cab_wall", solid((.90, 1.75, .34), (.86, f + .875, self.WALL_Z + .24), .02, 0)), ("cab_wall", solid((.90, 1.75, .34), (-.86, f + .875, self.WALL_Z + .24), .02, 0))])
        car.point("enter_driver", (car.wide(2.0) + .38, self.PLATFORM, self.DOORS[0]), -90)


MAP.update(trim_wood=("plastic", (.30, .165, .080)), word_white=("livery", (.85, .85, .85)), word_dark=("livery", (.045, .05, .06)))
