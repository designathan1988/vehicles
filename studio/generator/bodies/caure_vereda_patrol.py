"""The sedan of an invented municipal police: white, a navy band with a gold line, shield, blue light bar."""
import numpy as np
import service as _s  # also teaches the exporter the stickers' colours
from bodies.caure_vereda import *
from bodies.caure_vereda import V

NAME = "Vereda Patrol"
LOOKS = dict(V.LOOKS, paints=[dict(name="Patrol white", color=[.760, .770, .760], flake=.03)], rims=[dict(name="Blade, graphite", style="blade", color=[.09, .09, .10])], liveries=[dict(name="Municipal police")])


FEWER_NEAR = dict(carpet="plastic")  # room for the stickers and the roof unit among the 26 materials
FROM = "caure_vereda"  # the same car: relook.py adds this one's pieces to that one's model


def trim(b):
    from outside_parts import trim as plain_trim
    plain_trim(b)
    service(b)


def service(b):
    import service as s
    b.model.tag = "out.service"
    s.stick(b, [(1.75, .588), (-1.05, .588), (-1.60, .700), (-2.02, .712), (-2.02, .770), (-1.55, .790), (-1.05, .772), (1.40, .742), (1.90, .690)], "livery_navy")
    s.stick(b, [(1.75, .562), (-1.05, .562), (-1.05, .578), (1.75, .578)], "livery_gold", places=("door_fl", "door_rl", "vehicle"))
    h = .112
    s.stick(b, (.765, .612, .765 - s.wide("policia", h), .612 + h), "livery_white", "policia", places=("door_fl",), lift=.0026)
    s.stick(b, (-.290, .606, -.290 - .145, .606 + .145), "livery_white", "shield", places=("door_rl",), lift=.0026)
    s.stick(b, (-.500, .620, -.500 - s.wide("190", .100), .720), "livery_white", "190", places=("door_rl",), lift=.0026)
    h = .070
    s.stick(b, (.60, .420, .60 - s.wide("policia_municipal", h), .420 + h), "livery_navy", "policia_municipal", places=("door_fl",))
    s.on_hood(b, "policia", "livery_navy", 1.62, .150)
    s.light_bar(b)


def fleet_extra(fl, b, level):
    import service as s
    for x, c in ((-.33, (.02, .06, .50)), (.33, (.02, .06, .50))):
        p, n, t = s.brick((.46, .07, .22), .01)
        fl.add(p + s.roof(b, -.06) + [x, .045, 0], n, t, 0, colour=c)
