"""The van of an invented courier: the plain van with its stickers and parcels."""
from bodies.tiba_carreto import *
from bodies import tiba_carreto as van
from materials import MAP
from van_service import COLOURS

MAP.update(COLOURS)
NAME, SERVICE = "Carreto Entregas", "courier"
LOOKS = dict(van.LOOKS, paints=[van.LOOKS["paints"][0], dict(name="Ice", color=[.60, .64, .66], flake=.05)], liveries=[dict(name="Jaburu Entregas", colors=[[.010, .22, .21], [.85, .20, .012]])])
FLEET_COLOUR = {20: (.010, .22, .21)}


def fleet_zones(b, level):
    from skin import All, Line, Out, outline, side_view
    rest, limbs = van.fleet_zones(b, level)
    band = Line(outline([(-9, .72), (-1.05, .72), (-.63, .99), (-9, .99)]), side_view)
    return rest + ([(All(band, Out(b.L["lamp_front"]), r=0), 20)] if level == "medium" else []), limbs
