"""Builds and calls the small C helper."""
import ctypes, os, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "_fast.so")
if not os.path.exists(LIB) or os.path.getmtime(LIB) < os.path.getmtime(os.path.join(HERE, "fast.c")):
    subprocess.check_call(["gcc", "-O3", "-march=native", "-fopenmp", "-shared", "-fPIC", os.path.join(HERE, "fast.c"), "-o", LIB, "-lm"])
_lib = ctypes.CDLL(LIB)
_ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)


def nearest(q, a, b):
    q, a, b = (np.ascontiguousarray(v, "f8") for v in (q, a, b))
    d, k, t, odd = np.empty(len(q)), np.empty(len(q), np.int64), np.empty(len(q)), np.empty(len(q), np.uint8)
    _lib.nearest(_ptr(q), ctypes.c_long(len(q)), _ptr(a), _ptr(b), ctypes.c_long(len(a)), _ptr(d), _ptr(k), _ptr(t), _ptr(odd))
    return d, k, t, odd.astype(bool)


def openness(p, n, v, t, rays=48, reach=0.40):
    """How open each place is, 0 to 1, by rays over its hemisphere."""
    i = np.arange(rays) + 0.5
    r, a = np.sqrt(i / rays), np.pi * (1 + 5 ** 0.5) * i
    dirs = np.ascontiguousarray(np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)], 1), "f4")
    p, n, v = (np.ascontiguousarray(x, "f4") for x in (p, n, v))
    t = np.ascontiguousarray(t, "i4")
    out = np.empty(len(p), "f4")
    _lib.openness(_ptr(p), _ptr(n), ctypes.c_long(len(p)), _ptr(v), _ptr(t), ctypes.c_long(len(t)), _ptr(dirs), ctypes.c_int(rays), ctypes.c_float(reach), _ptr(out))
    return out


def visible(p, eye, v, t):
    """Which places are seen from the eye with nothing between."""
    p = np.asarray(p, float)
    way = np.ascontiguousarray(np.asarray(eye, float) - p, "f4")
    start = np.ascontiguousarray(p + unit_(way) * .0015 - way * .0025, "f4")  # the tracer itself steps .0025 of the way
    dirs = np.array([[0, 0, 1]], "f4")
    v, t = np.ascontiguousarray(v, "f4"), np.ascontiguousarray(t, "i4")
    out = np.empty(len(p), "f4")
    _lib.openness(_ptr(start), _ptr(way), ctypes.c_long(len(p)), _ptr(v), _ptr(t), ctypes.c_long(len(t)), _ptr(dirs), ctypes.c_int(1), ctypes.c_float(.995), _ptr(out))
    return out > .99


def unit_(v):
    return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-12)
