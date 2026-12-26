"""Metro of the invented maker Itaúna Trilhos: driving car and middle car."""
import numpy as np
import rail_kit as K
import rail_parts as R
from forms import box, brick, lathe, loft, move, pipe, rod, rounded, slab
from panel import join
from rail_car import Car
from rail_kit import flat, pane, put
import rail_dress as D
import signs
from materials import MAP
from skin import All, Any, Grow, Half, Line, Out, front_view, outline, side_view


W = (*signs.WHITE, *signs.WHITE)


class Drawing:
    ID, BASE, NAME, BRAND = "metro_middle", "metro", "Tietê 400", "Itaúna Trilhos"
    FRONT, BACK = 8.75, -8.75
    FLOOR, PLATFORM, WALL, OUT, DOOR = 1.10, 1.10, .085, .060, (1.30, 1.96)
    TOP = [(0, 3.80), (.36, 3.80), (.72, 3.785), (1.00, 3.725), (1.22, 3.585), (1.345, 3.33)]
    SIDE = [(1.36, .90), (1.425, .98), (1.450, 1.20), (1.450, 1.60), (1.450, 2.05), (1.442, 2.50), (1.415, 2.95), (1.345, 3.33)]
    COVE, CEILING = 3.08, [(1.27, 3.115), (1.02, 3.305), (.90, 3.335), (0, 3.345)]
    STATIONS, NOSE, STRAIGHT = [], None, -4.0
    DOORS = (6.3, 2.1, -2.1, -6.3)
    WINDOWS = [(z, 2.42, 1.62, 1.02) for z in (4.2, 0.0, -4.2)] + [(s * 7.92, 2.42, .84, 1.02) for s in (1, -1)]
    BENCH = (4.2, 0.0, -4.2)
    BAND = (1.80, 3.04)
    SIZE = dict(length_m=17.5, width_m=2.9, height_m=4.15, lowest_m=-.029)
    LOOKS = dict(cabin_box=dict(middle=[0, 2.2, 0], half=[1.37, 1.15, 8.7]),
                 paints=[dict(name="Brushed silver", color=[.40, .41, .42], flake=.7), dict(name="Reef white", color=[.74, .75, .74], flake=.05), dict(name="Basalt grey", color=[.085, .09, .098], flake=.5), dict(name="Lagoon blue", color=[.012, .075, .22], flake=.4), dict(name="Ipê yellow", color=[.62, .36, .02], flake=.1)],
                 rims=[], interiors=[dict(name="Azul Maré", leather=[.030, .030, .033], fabric=[.020, .085, .20], thread=[.3, .3, .3]), dict(name="Terracotta", leather=[.030, .030, .033], fabric=[.26, .060, .028], thread=[.3, .3, .3]), dict(name="Graphite", leather=[.030, .030, .033], fabric=[.055, .058, .064], thread=[.3, .3, .3])],
                 liveries=[dict(name="Metrô Maré, linha 1", color=[.42, .010, .014])])

    ROOF_LINE, STRIPES, DOOR_COLOUR = 3.42, [((1.02, 1.15), (.42, .010, .014))], (.42, .010, .014)
    HULL = [(8.75, 1, 0)]
    BOGIES, UNITS = (5.7, -5.7), [(-4.6, 3.2, 1.75, .36), (-1.2, 1.5, 1.5, .24)]

    def fleet_things(self, fl, level):
        """Running gear and what stands on the roof."""
        import rail_fleet as F
        from fleet import DARK
        if level == "distant":
            for s in (1, -1):
                F.quad(fl, [(s * 1.1, .15, z) for z in (7.0, -7.0)][::s] + [(s * 1.1, .92, z) for z in (-7.0, 7.0)][::s], 0, colour=(.030, .030, .032))
            F.block(fl, (1.75, .42, 3.2), (0, 3.94, -4.4), 6, (1, 1, 1), skip=("-y",))
            return
        hubs = [(.42, z + s * 1.05) for z in self.BOGIES for s in (1, -1)]
        F.wheels(fl, hubs, .42, .84, 12 if level == "medium" else 5)
        skip = ("+y", "-y")
        for z in self.BOGIES if level == "medium" else ():
            for x in (.98, -.98):
                F.block(fl, (.16, .22, 2.9), (x, .52, z), colour=DARK)
        for x in (.97, -.97) if level == "medium" else (0,):
            F.block(fl, (.62 if x else 2.5, .36, 7.0), (x, .73, 0), colour=DARK, skip=skip[:1] if level == "medium" else skip)
        for z, a, b, c in self.UNITS:
            F.block(fl, (b, c + .08, a), (0, 3.79 + c / 2 - .04, z), 6, (1, 1, 1), skip=("-y",))
        if level == "medium" and not self.NOSE:
            for y, a in ((4.05, 1.7), (4.20, 1.8)):
                F.block(fl, (.10, .06, a), (0, y, 3.4), colour=(.10, .10, .10))
            F.block(fl, (1.6, .05, .40), (0, 4.28, 4.1), colour=(.10, .10, .10))

    def holes(self, car):
        return []

    def zones(self, car):
        a, b = self.BAND
        return [(K.strip_of(-20, 20, a, b), "gloss_black"), (K.strip_of(-20, 20, 1.02, 1.15), "metro_red"), (Half((0, -1, 0), -3.42), "paint_roof"), (None, "paint")]

    def build(self):
        car = Car(self)
        z0, z1 = self.BACK + .10, self.FRONT - .10
        car.body(), car.doors("metro_red"), car.lining(z0, z1, low=None), car.cove(z0, z1), car.floor(z0, z1), car.belly(self.BACK, self.FRONT)
        self.saloon(car, z0, z1)
        D.ends(car, 1), D.ends(car, -1)
        car.bogies((5.7, -5.7), spring=1.41)
        D.underframe(car, [(-3.6, -1.9, "box"), (-1.75, -.55, "grille"), (-.4, 1.1, "light"), (1.25, 3.5, "box")])
        car.m.tag = "rail.roof"
        car.add("vehicle", R.roof_unit(3.2, 1.75, .36), by=(0, 3.79, -4.6))
        car.add("vehicle", R.roof_unit(1.5, 1.5, .24, fans=0), by=(0, 3.785, -1.2))
        D.panto(car, (0, 3.93, 3.4))
        self.words(car)
        return car

    def saloon(self, car, z0, z1, first=1):
        k = first
        for z in self.BENCH:
            k = D.bench(car, z, 5, first=k)
            D.screens(car, (z - 1.27, z + 1.27))
        D.poles(car, [(0, z) for z in self.DOORS])
        D.rails(car, .60, z0 + .5, z1 - .5, skip=[(z - .2, z + .2) for z in self.DOORS])
        D.lights(car, z0 + .1, z1 - .1)
        for z in self.DOORS:
            D.line_map(car, z)
        for j, (x, z, turn) in enumerate([(.28, self.DOORS[0] - .3, -80), (-.35, self.DOORS[1] + .3, 90), (.30, self.DOORS[1] - 1.0, -90), (-.25, self.DOORS[2] - .3, 60), (.35, self.DOORS[3] + .6, -70), (-.35, self.DOORS[3] + .2, 90)]):
            car.point(f"stand_{j + 1:02d}", (x, self.FLOOR, z), turn)
        if K.LOD == 0:
            car.m.tag = "rail.notices"
            for sx in (1, -1):
                for z in (self.DOORS[1] - 1.12, self.DOORS[2] + 1.12):
                    x = car.wide(2.7) - self.WALL - .002
                    # inside, the viewer looks outward: the word runs the other way
                    car.m.add("vehicle", "livery", *signs.quad((sx * x, 2.72, z), (0, 0, sx), (0, 1, 0), .13, signs.mark("no_smoking" if z > 0 else "exit")))

    def words(self, car):
        car.m.tag = "rail.words"
        for sx in (1, -1):
            for z in self.BENCH[::2]:
                car.m.add("vehicle", "word_dark", *D.on_side(car, sx, z, 1.47, 1.30, signs.mark("metro")))
            z = self.DOORS[1] + (.92 if sx > 0 else .92)
            car.m.add("vehicle", "livery", *D.on_side(car, sx, z, 1.50, .24, signs.mark("wheelchair")))
        D.side_sign(car, self.BENCH[1], "LINHA 1 VERMELHA", 2.83)


class Cab(Drawing):
    ID = "metro_cab"
    DOORS = (5.35, 1.20, -2.95, -7.10)
    WINDOWS = [(z, 2.42, 1.62, 1.02) for z in (3.275, -.875, -5.025)] + [(-8.32, 2.42, .46, 1.02)]
    BENCH = (3.275, -.875, -5.025)
    FACE, WALL_Z = 7.3, 6.46
    STATIONS = [(7.53, .985, .05), (7.03, 1.0, .0), (6.3, 1.0, 0.0), (5.4, 1, 0)]
    NOSE = dict(z=[(.85, 8.538), (1.0, 8.698), (1.35, 8.778), (1.75, 8.768), (2.15, 8.688), (2.6, 8.508), (3.0, 8.308), (3.4, 8.078), (3.8, 7.838)],
                round=[(.85, .78), (1.4, .80), (2.0, .80), (3.0, .72), (3.8, .62)], wide=[(.85, .94), (1.2, .965), (2.0, .97), (3.4, .955)], power=2.7)
    SCREEN = [(-1.16, 1.98, .12), (1.16, 1.98, .12, -.02), (1.13, 2.70, .3), (1.02, 3.17, .16), (-1.02, 3.17, .16, -.03), (-1.13, 2.70, .3)]
    SCREEN_TOP = 3.17
    CAB_DOOR = (6.98, .62)

    def fields(self):
        ahead = Half((0, 0, -1), -7.55)
        self.screen = All(K.poly(self.SCREEN, front_view), ahead, r=.0)
        self.lamp = All(K.poly([(.60, 1.44, .04), (1.13, 1.50, .05), (1.19, 1.72, .05), (.66, 1.62, .04)], front_view), ahead, r=.0)
        z, w = self.CAB_DOOR
        self.side_door = K.rect(z, self.FLOOR + .97, w, 1.94, (.03, .03, .07, .07))
        self.side_pane = K.rect(z, 2.42, w - .17, .92, .07)

    HULL, FAR_BAND = [(7.6, 1, .05), (8.70, .90, .75)], (-20, 7.45)
    OUTSIDE = ["handrails"]
    UNITS = [(-4.4, 3.2, 1.75, .36), (2.6, 3.2, 1.75, .36)]

    def fleet_front(self, level):
        """Zones of the nose for the levels seen from afar: (field, part, colour)."""
        from fleet import BLACK, LENS
        half = lambda y0, y1: All(self.lamp, Line([(-2, y0), (2, y0 + (.0 if y0 < 1 else 0)), (2, y1), (-2, y1)], front_view), r=0)
        out = [(half(0, 1.585), 2, None), (half(1.585, 3), 3, None)]
        if level == "medium":
            sign = All(K.poly([(-.68, 2.94, 0), (.68, 2.94, 0), (.68, 3.11, 0), (-.68, 3.11, 0)], front_view), Half((0, 0, -1), -7.5), r=0)
            mask = All(K.poly([(-1.30, 1.83, 0), (1.30, 1.83, 0), (1.25, 2.72, 0), (1.12, 3.30, 0), (-1.12, 3.30, 0), (-1.25, 2.72, 0)], front_view), Half((0, 0, -1), -7.42), r=0)
            low = All(K.poly([(-1.6, 1.36, 0), (1.6, 1.36, 0), (1.6, .5, 0), (-1.6, .5, 0)], front_view), Half((0, 0, -1), -7.60), r=0)
            out += [(sign, 5, (.35, .36, .38)), (self.screen, 4, None), (mask, 7, None), (self.side_pane, 4, None), (low, 0, (.42, .010, .014))]
        else:
            out += [(self.screen, 4, None)]
        return out

    def holes(self, car):
        self.fields()
        return [(self.screen, .014), (self.lamp, .055), (self.side_door, .040)]

    def zones(self, car):
        mask = K.poly([(-1.30, 1.83, .16), (0, 1.76, .5), (1.30, 1.83, .16), (1.25, 2.72, .3), (1.12, 3.30, .22), (-1.12, 3.30, .22), (-1.25, 2.72, .3)], front_view)
        low = K.poly([(-1.6, 1.36, 0), (-.50, 1.36, .10), (-.42, 1.18, .10), (.42, 1.18, .10), (.50, 1.36, .10), (1.6, 1.36, 0), (1.6, .5, 0), (-1.6, .5, 0)], front_view)
        ahead = Half((0, 0, -1), -7.42)
        return [(Grow(self.lamp, .010), "gloss_black"), (All(mask, ahead, r=0), "gloss_black"), (All(low, Half((0, 0, -1), -7.60), r=0), "metro_red")] + Drawing.zones(self, car)

    def build(self):
        car = Car(self)
        z0, z1 = self.BACK + .10, self.WALL_Z
        car.body(), car.doors("metro_red"), car.lining(z0, z1), car.cove(z0, z1), car.floor(z0, z1), car.belly(self.BACK, 8.05)
        self.saloon(car, z0, z1)
        self.cabin(car)
        D.windscreen(car, self.screen)
        D.lamps(car, self.lamp, (.80, 1.555), (.98, 1.60), ([(.66, 1.475), (1.12, 1.525)], .020), ([(.70, 1.615), (1.15, 1.690)], .020))
        D.light_points(car, .80, 1.555)
        D.front_sign(car, "LINHA 1 VERMELHA", 3.03)
        D.wipers(car, [("wiper_l", .16, 1.925, 1), ("wiper_r", -.16, 1.925, -1)], .80, 6, 80)
        D.ends(car, -1)
        D.ends(car, 1, way=None)
        car.bogies((5.7, -5.7), spring=1.41)
        D.deflector(car, 7.95)
        D.underframe(car, [(-3.6, -1.9, "box"), (-1.75, -.2, "light"), (-.05, 1.35, "grille"), (1.5, 3.5, "box")])
        car.m.tag = "rail.roof"
        for z in (-4.4, 2.6):
            car.add("vehicle", R.roof_unit(3.2, 1.75, .36), by=(0, 3.79, z))
        self.words(car)
        car.m.add("vehicle", "word_dark", *D.on_front(car, -.44, .44, 1.52, None, signs.mark("metro")))
        self.trim(car)
        return car

    def trim(self, car):
        """Ribs that lock into the next train, aerial, rails for the shunter."""
        car.m.tag = "rail.trim"
        parts = []
        for y in (.99, 1.05, 1.11):
            line = [car.front(x, y) for x in np.linspace(-.62, .62, K.SIDES(13, 3))]
            parts.append(("metal_dark", loft([[p + n * a + np.array([0, b, 0]) for a, b in ((-.01, -.012), (.022, -.010), (.022, .010), (-.01, .012))] for p, n in line], sharp=30)))
        parts.append(("gloss_black", loft([[(x * k, 3.80 + y * k, 6.4 + z * k) for x, y, z in ((-.05, -.01, 0), (.05, -.01, 0), (0, .16, -.06))] for k in (1, .6)], sharp=30)) if False else ("plastic", R.solid((.09, .11, .22), (0, 3.85, 6.7), .03)))
        car.add("vehicle", parts)

    def cabin(self, car):
        f = self.FLOOR
        car.m.tag = "rail.cab"
        x = car.wide(f + .05) - self.WALL
        z1 = 7.55
        # floor of the cab follows the nose
        edge = [(car.wide(f + .05) - self.WALL, self.WALL_Z + .05), (x, 7.35)]
        for a in np.linspace(.86, 0, 7):
            q = car.front(a * 1.25, f + .10)[0]
            edge.append((q[0], q[2] - .12))
        half = np.array(edge)
        car.add("vehicle", [("floor", flat(np.concatenate([half, (half * [-1, 1])[::-1][1:]]), f))])
        D.cab_lining(car, self.WALL_Z, self.screen, (), 1.96, (self.side_door,))
        D.cab(car, self.WALL_Z, 7.02, 7.42)
        # the driver's own doors, hung at their front edge
        z, w = self.CAB_DOOR
        d, p = Grow(self.side_door, -.004), self.side_pane
        parts = K.shell(car.base, [Out(d), p], [(K.strip_of(-20, 20, *self.BAND), "gloss_black"), (K.strip_of(-20, 20, 1.02, 1.15), "metro_red"), (None, "paint")], [.034, .010])
        parts += K.shell(car.base, [Out(Grow(d, -.002)), Grow(p, .01)], [(None, "cab_wall")], [0, .018], offset=-.036, flip=True, error=.002)
        parts += [("glass_side", pane(car.base, Grow(p, -.003), -.006))] + ([("rubber", K.seal(car.base, Grow(p, -.003), .0185))] if K.LOD == 0 else [])
        parts += [("chrome", R.solid((.020, .035, .15), (car.wide(2.0) + .012, 1.72, z - w / 2 + .13), .008)), ("metal", R.solid((.03, .10, .03), (car.wide(2.0) - .055, 2.05, z - w / 2 + .10), .008))]
        parts = K.gather(parts)
        car.m.tag = "rail.doors"
        if K.LOD == 0:
            car.m.node("handrails")
        for side, sx in (("l", 1), ("r", -1)):
            at = (sx * (car.wide(2.0) - .012), f, z + w / 2)
            n = car.m.node(f"door_cab_{side}", at)
            put(car.m, n, parts, mirror=sx < 0)
            car.part(n, "hinge", (0, -sx, 0), open_deg=80, seconds=1.2)
            if K.LOD == 0:
                for dz in (-1, 1):
                    car.add("handrails", [("metal", K.tube_only((car.wide(2.0) + .045, 1.42, z + dz * (w / 2 + .06)), (car.wide(2.0) + .045, 2.75, z + dz * (w / 2 + .06)), .012, 8))] + [("metal", rod((car.wide(2.0) - .01, y, z + dz * (w / 2 + .06)), (car.wide(2.0) + .045, y, z + dz * (w / 2 + .06)), .010, 8)) for y in (1.44, 2.73)], mirror=sx < 0)
        car.point("enter_driver", (car.wide(2.0) + .42, self.PLATFORM, z), -90)
