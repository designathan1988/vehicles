"""One smooth body surface: a hand-placed Catmull-Clark control cage and its limit surface."""
import numpy as np


def subdivide(points, quads, levels):
    """Catmull-Clark. Returns positions pushed to the limit, normals and grid[face, u, v] -> vertex."""
    p, q = np.asarray(points, float), np.asarray(quads, int)
    face = np.arange(len(q))
    uv = np.tile(np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), (len(q), 1, 1))
    for _ in range(levels):
        n, m = len(p), len(q)
        ends = np.stack([q, np.roll(q, -1, 1)], 2).reshape(-1, 2)
        edges, back = np.unique(np.sort(ends, 1), axis=0, return_inverse=True)
        back = back.reshape(m, 4)
        shared = np.bincount(back.ravel(), minlength=len(edges))
        middle = p[q].mean(1)
        rim = shared == 1
        half = p[edges].mean(1)
        around = np.zeros((len(edges), 3))
        np.add.at(around, back.ravel(), np.repeat(middle, 4, 0))
        side = np.where(rim[:, None], half, (p[edges].sum(1) + around) / 4)
        valence = np.bincount(edges.ravel(), minlength=n)
        faces = np.bincount(q.ravel(), minlength=n)
        f_sum, e_sum = np.zeros((n, 3)), np.zeros((n, 3))
        np.add.at(f_sum, q.ravel(), np.repeat(middle, 4, 0))
        np.add.at(e_sum, edges.ravel(), np.repeat(half, 2, 0))
        k = np.maximum(valence, 1)[:, None]
        moved = (f_sum / np.maximum(faces, 1)[:, None] + 2 * e_sum / k + (k - 3) * p) / k
        on_rim = np.zeros(n, bool)
        on_rim[edges[rim].ravel()] = True
        r_sum = np.zeros((n, 3))
        np.add.at(r_sum, edges[rim].ravel(), np.repeat(half[rim], 2, 0))
        moved = np.where(on_rim[:, None], (r_sum + 2 * p) / 4, moved)
        moved = np.where((on_rim & (faces == 1))[:, None], p, moved)
        a, e, c = q, n + back, n + len(edges) + np.arange(m)
        before = np.roll(e, 1, 1)
        q = np.stack([a, e, np.repeat(c[:, None], 4, 1), before], 2).reshape(-1, 4)
        mid, nxt = uv.mean(1, keepdims=True), np.roll(uv, -1, 1)
        eu = (uv + nxt) / 2
        uv = np.stack([uv, eu, np.repeat(mid, 4, 1), np.roll(eu, 1, 1)], 2).reshape(-1, 4, 2)
        face = np.repeat(face, 4)
        p = np.concatenate([moved, side, middle])
    span = 2 ** levels
    grid = np.empty((len(quads), span + 1, span + 1), int)
    at = np.round(uv * span).astype(int)
    grid[np.repeat(face, 4), at[:, :, 0].ravel(), at[:, :, 1].ravel()] = q.ravel()
    normals = quad_normals(p, q)
    return p, normals, grid, q


def quad_normals(p, q):
    d1, d2 = p[q[:, 2]] - p[q[:, 0]], p[q[:, 3]] - p[q[:, 1]]
    n = np.cross(d1, d2)
    out = np.zeros_like(p)
    for k in range(4):
        np.add.at(out, q[:, k], n)
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


class Cage:
    """Half a body (x >= 0) as a box of four faces that share their edges: top, side, front and rear.
    top[i][j]: stations front to rear by lines from the middle out to the shoulder.
    side[i][r]: the same stations by rows from the rocker's bottom (0) up to the shoulder (last).
    front[j][r], rear[j][r]: the lines of the top going down the nose and the tail."""

    def __init__(self, top, side, front, rear):
        self.top, self.side, self.front, self.rear = (np.array(a, float) for a in (top, side, front, rear))
        self.top[:, 0, 0] = 0
        self.front[0, :, 0] = 0
        self.rear[0, :, 0] = 0
        self.side[:, -1] = self.top[:, -1]
        self.front[:, -1], self.rear[:, -1] = self.top[0], self.top[-1]
        self.front[-1], self.rear[-1] = self.side[0], self.side[-1]

    def quads(self):
        points, index = [], {}

        def at(p):
            key = tuple(np.round(p, 6))
            if key not in index:
                index[key] = len(points)
                points.append(p)
            return index[key]

        faces = []
        def sheet(a, flip):
            for i in range(a.shape[0] - 1):
                for j in range(a.shape[1] - 1):
                    f = [at(a[i, j]), at(a[i, j + 1]), at(a[i + 1, j + 1]), at(a[i + 1, j])]
                    faces.append(f if flip else f[::-1])
        sheet(self.top, True)
        sheet(self.side, False)
        sheet(self.front, False)
        sheet(self.rear, True)
        half = len(faces)
        mirrored = [[at(points[v] * [-1, 1, 1]) for v in f][::-1] for f in faces]
        return np.array(points), np.array(faces + mirrored), half

    def limit(self, levels=4):
        p, q, half = self.quads()
        pos, nor, grid, fine = subdivide(p, q, levels)
        return pos, nor, grid[:half], fine[: half * 4 ** levels]
