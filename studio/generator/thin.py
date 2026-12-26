"""Fewer triangles for the same look: meshoptimizer (MIT) with the normals weighed in."""
import ctypes

import numpy as np
import meshoptimizer as mo
from meshoptimizer import simplifier as _s
from model import weld

_u, _f, _c = (ctypes.POINTER(k) for k in (ctypes.c_uint, ctypes.c_float, ctypes.c_ubyte))
_z, _fl = ctypes.c_size_t, ctypes.c_float
_s.lib.meshopt_simplifyWithAttributes.argtypes = [_u, _u, _z, _f, _z, _z, _f, _z, _f, _z, _c, _z, _fl, ctypes.c_uint, _f]
_s.lib.meshopt_simplifyWithAttributes.restype = _z


def thin(p, n, t, error=0.0004, bend=0.004, uv=None, target=0, lock=None, options=4):
    if len(t) < 8:
        return (p, n, t) if uv is None else (p, n, t, uv)
    out = weld(p, n, t, uv)
    p, n, t = out[:3]
    uv = out[3] if uv is not None else None
    at = n if uv is None else np.concatenate([n, uv], 1)
    weights = np.array([bend] * 3 + ([error * 8] * uv.shape[1] if uv is not None else []), "f4")
    dst = np.zeros(t.size, "u4")
    count = mo.simplify_with_attributes(dst, np.ascontiguousarray(t.ravel(), "u4"), np.ascontiguousarray(p, "f4"), np.ascontiguousarray(at, "f4"), weights,
                                        target_index_count=target * 3, target_error=error, options=options, vertex_lock=lock)
    t = dst[:count].reshape(-1, 3).astype(int)
    used, inv = np.unique(t, return_inverse=True)
    r = (p[used], n[used], inv.reshape(-1, 3))
    return r if uv is None else r + (uv[used],)


def thin_sheet(p, n, t, error=0.0003, bend=0.004, lock=None, target=0):
    """Same corners, fewer triangles; the corners keep their numbers."""
    if len(t) < 8:
        return t
    dst = np.zeros(t.size, "u4")
    count = mo.simplify_with_attributes(dst, np.ascontiguousarray(t.ravel(), "u4"), np.ascontiguousarray(p, "f4"), np.ascontiguousarray(n, "f4"), np.array([bend] * 3, "f4"),
                                        target_index_count=target * 3, target_error=error, options=4, vertex_lock=lock)
    return dst[:count].reshape(-1, 3).astype(int)
