"""Tamburé Resgate 11: the same cab as a fire engine of an invented brigade."""
from bodies.tambure_porto import *
from bodies import tambure_porto as _porto

KIND, NAME = "fire", "Resgate 11"
BAY = (1.08, -3.50, -4.10)
TAIL = -4.172
LOOKS = dict(_porto.LOOKS,
    paints=[dict(name="Brigade red", color=[.420, .012, .010], flake=.05), dict(name="Deep red", color=[.260, .010, .010], flake=.15), dict(name="Signal lime", color=[.420, .520, .030], flake=.05)])
FEWER_NEAR = dict(carpet="plastic")
