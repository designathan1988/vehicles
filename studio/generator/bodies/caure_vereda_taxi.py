"""The sedan as a taxi: yellow, a chequered band, the lit sign on the roof."""
import numpy as np
import service as _s  # also teaches the exporter the stickers' colours
from bodies.caure_vereda import *
from bodies.caure_vereda import V

NAME = "Vereda Taxi"
LOOKS = dict(V.LOOKS, paints=[dict(name="Taxi yellow", color=[.780, .420, .008], flake=.05), dict(name="Taxi white", color=[.760, .770, .760], flake=.05)], liveries=[dict(name="City taxi")])


FEWER_NEAR = dict(carpet="plastic")  # room for the stickers and the roof unit among the 26 materials
FROM = "caure_vereda"  # the same car: relook.py adds this one's pieces to that one's model


def trim(b):
    from outside_parts import trim as plain_trim
    plain_trim(b)
    service(b)


def service(b):
    import service as s
    b.model.tag = "out.service"
    s.stick(b, [(1.02, .602), (-1.02, .602), (-1.02, .624), (1.02, .624)], "livery_navy", places=("door_fl", "door_rl"))
    s.stick(b, [(1.02, .686), (-1.02, .686), (-1.02, .708), (1.02, .708)], "livery_navy", places=("door_fl", "door_rl"))
    for k in range(9):
        s.stick(b, (.83 - k * .204, .630, .83 - (k + 1) * .204, .681), "livery_navy", "checker", places=("door_fl", "door_rl"))
    h = .165
    s.stick(b, (.60, .395, .60 - s.wide("taxi", h), .395 + h), "livery_navy", "taxi", places=("door_fl",))
    s.sign_box(b, "TAXI")


def fleet_extra(fl, b, level):
    import service as s
    s.fleet_box(fl, b, -.02, (.46, .085, .14), (.95, .88, .66), 5 if level == "medium" else 0, 0.0)  # the far levels may stand 9 cm over the roof
