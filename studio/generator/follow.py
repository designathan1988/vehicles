"""Draws a new body from the stations of the first one: new heights and places for its middle line and its shoulder, all other lines carried along.
The same change carries any point drawn on the old body (door edges, hinges, handles) to its place on the new one."""
import numpy as np
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from surface import Cage


def raw(design):
    """The tables of a design as arrays [station, line or row, xyz] and [line, row, xyz]."""
    d = design
    top = np.array([d.CENTRE, d.INNER, d.OUTER, d.PILLAR_IN, d.RAIL, d.GLASS, d.BELT, d.SHOULDER], float).transpose(1, 0, 2)
    side = np.array([d.R0, d.R1, d.R2, d.R3, d.R4, d.R5, d.R6, d.SHOULDER], float).transpose(1, 0, 2)
    return top, side, np.array(d.FRONT, float), np.array(d.REAR, float)


class Follow:
    """centre, shoulder: 18 pairs (y, z). wide: factor on x for (body side, glass line, roof rail). rows: heights of the side rows at (front, rear), bottom up, 7.
    nose, tail: seven (y, z) of the middle line of the front and rear faces, bottom up. blunt: how much of the old sweep the two faces keep."""

    def __init__(self, old, centre, shoulder, wide, rows, nose, tail, blunt=(1.0, 1.0)):
        self.old = raw(old)
        top, side, front, rear = (a.copy() for a in self.old)
        c, s = np.array(centre, float), np.array(shoulder, float)
        c0, s0 = self.old[0][:, 0], self.old[0][:, 7]
        w = np.interp(np.arange(8), [0, 4, 5, 6, 7], [wide[2], wide[2], wide[1], wide[0], wide[0]])
        r0, r1 = np.array(rows[0], float), np.array(rows[1], float)
        for i in range(18):
            ky = (c[i, 0] - s[i, 0]) / (c0[i, 1] - s0[i, 1])
            dz = s0[i, 2] - c0[i, 2]
            # the share of the way from the middle to the shoulder, by width
            share = (top[i, :, 0] / s0[i, 0]) ** 2
            top[i, :, 1] = s[i, 0] + (self.old[0][i, :, 1] - s0[i, 1]) * ky
            moved = self.old[0][i, :, 2] + (c[i, 1] - c0[i, 2]) * (1 - share) + (s[i, 1] - s0[i, 2]) * share
            top[i, :, 2] = moved
            u = i / 17
            for r in range(7):
                side[i, r, 1] = r0[r] * (1 - u) + r1[r] * u if r < 6 else s[i, 0] - (s0[i, 1] - self.old[1][i, 6, 1])
                side[i, r, 2] = self.old[1][i, r, 2] + (s[i, 1] - s0[i, 2])
            side[i, :7, 0] *= wide[0]
        top[..., 0] *= w
        for a, a0, line, keep in ((front, self.old[2], np.array(nose, float), blunt[0]), (rear, self.old[3], np.array(tail, float), blunt[1])):
            for j in range(7):
                for r in range(7):
                    a[j, r] = (a0[j, r, 0] * wide[0], line[r, 0] + (a0[j, r, 1] - a0[0, r, 1]), line[r, 1] + (a0[j, r, 2] - a0[0, r, 2]) * keep)
        self.top, self.side, self.front, self.rear = top, side, front, rear
        self.maps = {}

    def cage(self, narrow=.982):
        pad = lambda rows, edge: np.concatenate([np.concatenate([rows, edge[:7, None]], 1), np.zeros((1, 8, 3))])
        c = Cage(self.top, self.side, pad(self.front, self.top[0]), pad(self.rear, self.top[-1]))
        for a in (c.top, c.side, c.front, c.rear):
            a[..., 0] *= narrow
        return c

    def _map(self, view, axes, a, b):
        if view not in self.maps:
            q, r = a.reshape(-1, 3)[:, axes], b.reshape(-1, 3)[:, axes]
            # far corners move with the nearest edge
            self.maps[view] = LinearNDInterpolator(q, r - q), NearestNDInterpolator(q, r - q)
        lin, near = self.maps[view]
        def move(points):
            out = []
            for p in points:
                d = lin([p[:2]])[0]
                d = near([p[:2]])[0] if np.isnan(d).any() else d
                out.append((float(p[0] + d[0]), float(p[1] + d[1])) + tuple(p[2:]))
            return out
        return move

    def in_side(self, points):
        """Points (z, y, ...) on the flank and its glass."""
        a = np.concatenate([self.old[0][:, 4:].reshape(-1, 3), self.old[1].reshape(-1, 3)])
        b = np.concatenate([self.top[:, 4:].reshape(-1, 3), self.side.reshape(-1, 3)])
        return self._map("side", [2, 1], a, b)(points)

    def in_plan(self, points):
        """Points (x, z, ...) on hood, screen and roof."""
        flip = np.array([-1.0, 1, 1])
        a, b = self.old[0][:13], self.top[:13]
        return self._map("plan", [0, 2], np.concatenate([a, a * flip]), np.concatenate([b, b * flip]))(points)

    def in_tail(self, points):
        """Points (x, y, ...) on the rear face, seen from behind."""
        flip = np.array([-1.0, 1, 1])
        a = np.concatenate([self.old[0][13:, :7].reshape(-1, 3), self.old[3].reshape(-1, 3)])
        b = np.concatenate([self.top[13:, :7].reshape(-1, 3), self.rear.reshape(-1, 3)])
        return self._map("tail", [0, 1], np.concatenate([a, a * flip]), np.concatenate([b, b * flip]))(points)
