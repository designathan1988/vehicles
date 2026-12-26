"""The van as an ambulance: the same body, with its own stripes, lamps and room behind."""
from bodies.tiba_carreto import *
from bodies import tiba_carreto as van
from materials import MAP
from van_service import COLOURS

MAP.update(COLOURS)
NAME, SERVICE = "Carreto Socorro", "ambulance"
LOOKS = dict(van.LOOKS, paints=[van.LOOKS["paints"][0]], rims=[van.LOOKS["rims"][0]], liveries=[dict(name="Ambulance", colors=[[.85, .20, .012], [.012, .050, .30], [.62, .020, .012]])])
FLEET_COLOUR = {20: (.85, .20, .012), 21: (.02, .07, .40)}


def fleet_zones(b, level):
    from skin import All, Line, Out, outline, side_view
    rest, limbs = van.fleet_zones(b, level)
    band = Line(outline([(-9, .735), (9, .735), (9, .985), (-9, .985)]), side_view)
    return rest + [(All(band, Out(b.L["lamp_front"]), r=0), 20)], limbs


def fleet_inside(fl, b, quad):
    van.fleet_inside(fl, b, quad)
    bar(fl, b)


def fleet_extra(fl, b, level):
    if level == "far":
        bar(fl, b, True)


def bar(fl, b, few=False):
    from forms import brick
    from skin import plan_view
    y = b.at(0, .30, plan_view, (0, 1, 0))[0][1]
    if few:
        p, n, t = brick((1.40, .10, .26), .0)
        return fl.add(p + [0, y + .045, .30], n, t, 0, colour=FLEET_COLOUR[21])
    for x, w, c in ((-.45, .50, 21), (.45, .50, 21), (0, .38, None)):
        p, n, t = brick((w, .10, .25), .01)
        fl.add(p + [x, y + .045, .30], n, t, 0, colour=FLEET_COLOUR[c] if c else (.6, .6, .6))
