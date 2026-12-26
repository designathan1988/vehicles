"""Tamburé Coletor 11: the same cab with a rear loader for refuse."""
from bodies.tambure_porto import *
from bodies import tambure_porto as _porto

KIND, NAME = "garbage", "Coletor 11"
BAY = (1.10, -2.40, -4.10)
TAIL = -4.172
LOOKS = dict(_porto.LOOKS,
    paints=[dict(name="Municipal orange", color=[.560, .150, .012], flake=.05), dict(name="Municipal green", color=[.020, .150, .060], flake=.05), dict(name="Municipal white", color=[.740, .745, .730], flake=.05), dict(name="Municipal blue", color=[.012, .085, .270], flake=.10), dict(name="Municipal yellow", color=[.640, .350, .020], flake=.05)])
FEWER_NEAR = dict(carpet="plastic")
