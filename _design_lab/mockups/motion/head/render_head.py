"""Render the seamless particle-head loop for the home-page hero.

The head is sampled from the MakeHuman base mesh (CC0, see mesh/LICENSE.ASSETS.md).
Everything that moves is periodic in ``LOOP_S``, so the last frame runs into the first.

Usage (from this folder):
    uv run --no-project --with numpy --with scipy --with pillow python -I render_head.py --still 0 2 4
    uv run --no-project --with numpy --with scipy --with pillow python -I render_head.py \\
        --video master.mkv --encode master.mkv
"""

from __future__ import annotations

import argparse
import logging
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

log = logging.getLogger("render_head")

HERE = Path(__file__).resolve().parent
MESH = HERE / "mesh" / "base.obj"
OUT = HERE / "out"

W, H = 1440, 1080
FPS, LOOP_S = 30, 8.0
SCALE = 252.0  # screen pixels per mesh unit at the pivot
CENTRE = (0.605 * W, 0.505 * H)
PIVOT = np.array([0.0, 6.93, 0.35])
CAM_D = 24.0
TAU = 2 * np.pi

CYAN = np.array([0.07, 0.84, 1.00])
BLUE = np.array([0.06, 0.34, 1.00])
TEAL = np.array([0.03, 0.82, 0.72])
ICE = np.array([0.66, 0.95, 1.00])
LIGHT = np.array([0.72, 0.42, 0.55]) / np.linalg.norm([0.72, 0.42, 0.55])

Points = tuple[np.ndarray, np.ndarray]  # positions (N, 3) and linear RGB (N, 3)


def smoothstep(a: float, b: float, x: np.ndarray) -> np.ndarray:
    """Hermite ramp from 0 at ``a`` to 1 at ``b``."""
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def unit(v: np.ndarray) -> np.ndarray:
    """Normalise row vectors."""
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


# ---------------------------------------------------------------- mesh
def load_obj(path: Path) -> tuple[np.ndarray, dict[str, list[list[int]]]]:
    """Read vertices and the faces of every group from a Wavefront OBJ file."""
    verts: list[list[float]] = []
    groups: dict[str, list[list[int]]] = {}
    name = "none"
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "v":
            verts.append([float(x) for x in parts[1:4]])
        elif parts[0] == "g":
            name = parts[1] if len(parts) > 1 else "none"
        elif parts[0] == "f":
            groups.setdefault(name, []).append([int(t.split("/")[0]) - 1 for t in parts[1:]])
    return np.array(verts), groups


def crop(verts: np.ndarray, faces: list[list[int]], keep: np.ndarray) -> Points:
    """Keep the quads whose corners are all selected, and reindex the vertices."""
    sel = np.array([f for f in faces if len(f) == 4 and keep[f].all()])
    used, inverse = np.unique(sel, return_inverse=True)
    return verts[used], inverse.reshape(sel.shape)


def edge_table(quads: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return unique edges, the edge id of each quad side, and faces per edge."""
    sides = np.stack([quads, np.roll(quads, -1, axis=1)], axis=2).reshape(-1, 2)
    edges, ids = np.unique(np.sort(sides, axis=1), axis=0, return_inverse=True)
    ids = ids.reshape(-1)
    return edges, ids.reshape(-1, 4), np.bincount(ids, minlength=len(edges))


def catmull_clark(v: np.ndarray, q: np.ndarray) -> Points:
    """One Catmull-Clark subdivision step for a quad mesh with open borders."""
    nv, nf = len(v), len(q)
    face_pt = v[q].mean(axis=1)
    edges, eid, count = edge_table(q)
    ne = len(edges)
    mid = v[edges].mean(axis=1)
    fsum = np.zeros((ne, 3))
    np.add.at(fsum, eid.ravel(), np.repeat(face_pt, 4, axis=0))
    inner = count == 2
    edge_pt = mid.copy()
    edge_pt[inner] = (v[edges[inner]].sum(axis=1) + fsum[inner]) / 4

    qsum, rsum = np.zeros((nv, 3)), np.zeros((nv, 3))
    np.add.at(qsum, q.ravel(), np.repeat(face_pt, 4, axis=0))
    np.add.at(rsum, edges.ravel(), np.repeat(mid, 2, axis=0))
    nfaces = np.maximum(np.bincount(q.ravel(), minlength=nv), 1)[:, None]
    val = np.maximum(np.bincount(edges.ravel(), minlength=nv), 1)[:, None]
    new_v = (qsum / nfaces + 2 * rsum / val + (val - 3) * v) / val

    border = edges[~inner]
    bsum = np.zeros((nv, 3))
    np.add.at(bsum, border[:, 0], v[border[:, 1]])
    np.add.at(bsum, border[:, 1], v[border[:, 0]])
    on_border = np.bincount(border.ravel(), minlength=nv) == 2
    new_v[on_border] = (6 * v[on_border] + bsum[on_border]) / 8

    centre = np.repeat(nv + ne + np.arange(nf)[:, None], 4, axis=1)
    quads = np.stack([q, nv + eid, centre, nv + np.roll(eid, 1, axis=1)], axis=2)
    return np.vstack([new_v, edge_pt, face_pt]), quads.reshape(-1, 4)


def normals(v: np.ndarray, q: np.ndarray) -> Points:
    """Area-weighted vertex normals and unit face normals."""
    fn = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]])
    vn = np.zeros_like(v)
    np.add.at(vn, q.ravel(), np.repeat(fn, 4, axis=0))
    return unit(vn), unit(fn)


def curvature(v: np.ndarray, q: np.ndarray, fn: np.ndarray) -> np.ndarray:
    """Mean dihedral angle (radians) of the edges around each vertex."""
    edges, eid, count = edge_table(q)
    order = np.argsort(eid.ravel(), kind="stable")
    face_of = np.repeat(np.arange(len(q)), 4)[order]
    start = np.concatenate([[0], np.cumsum(count)[:-1]])
    inner = count == 2
    a, b = face_of[start[inner]], face_of[start[inner] + 1]
    angle = np.zeros(len(edges))
    angle[inner] = np.arccos(np.clip((fn[a] * fn[b]).sum(1), -1, 1))
    total = np.zeros(len(v))
    np.add.at(total, edges.ravel(), np.repeat(angle, 2))
    return total / np.maximum(np.bincount(edges.ravel(), minlength=len(v)), 1)


def sample(v: np.ndarray, q: np.ndarray, vn: np.ndarray, n: int, rng: np.random.Generator) -> Points:
    """Area-uniform random surface samples with interpolated normals."""
    tri = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    area = np.linalg.norm(np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]), axis=1)
    pick = tri[rng.choice(len(tri), n, p=area / area.sum())]
    r1, r2 = np.sqrt(rng.random(n)), rng.random(n)
    bary = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], axis=1)[:, :, None]
    return (v[pick] * bary).sum(1), unit((vn[pick] * bary).sum(1))


def thin(points: np.ndarray, cell: float, rng: np.random.Generator) -> np.ndarray:
    """Indices of one random point per grid cell, for an even dot spacing."""
    order = rng.permutation(len(points))
    keys = np.floor(points[order] / cell).astype(np.int64) + 2048
    code = (keys[:, 0] << 24) | (keys[:, 1] << 12) | keys[:, 2]
    return order[np.unique(code, return_index=True)[1]]


def base_fade(p: np.ndarray) -> np.ndarray:
    """Fade out the lower neck and shoulders so the bust dissolves."""
    return smoothstep(4.95, 6.2, p[:, 1]) * (1 - smoothstep(0.85, 1.85, np.abs(p[:, 0])))


def openness(occluder: np.ndarray, points: np.ndarray, views: int = 48) -> np.ndarray:
    """Share of viewing directions from which each point can be seen (0 = inside the head)."""
    k = np.arange(views)
    z = 1 - 2 * (k + 0.5) / views
    ring = np.sqrt(1 - z**2)
    ang = k * np.pi * (3 - np.sqrt(5))
    dirs = np.stack([ring * np.cos(ang), ring * np.sin(ang), z], axis=1)
    occ, pts = occluder - PIVOT, points - PIVOT
    seen = np.zeros(len(points))
    cell, size = 0.05, 160
    for d in dirs:
        a = unit(np.cross(d, [0.0, 1.0, 0.0]))
        b = np.cross(a, d)
        zb = np.full(size * size, -np.inf)
        ij = lambda p: np.clip((p / cell + size / 2).astype(np.int64), 0, size - 1)
        np.maximum.at(zb, ij(occ @ b) * size + ij(occ @ a), occ @ d)
        seen += (pts @ d) >= zb[ij(pts @ b) * size + ij(pts @ a)] - 0.075
    return seen / views


# ---------------------------------------------------------------- scene
class Scene:
    """All particles, built once; ``render`` draws one moment of the loop."""

    def __init__(self, seed: int = 7) -> None:
        rng = np.random.default_rng(seed)
        verts, groups = load_obj(MESH)
        keep = (verts[:, 1] > 4.7) & (np.abs(verts[:, 0]) < 2.6)
        v, q = crop(verts, groups["body"], keep)
        v, q = catmull_clark(v, q)
        vn, fn = normals(v, q)
        nose = np.argmax(np.where((v[:, 1] > 6.6) & (v[:, 1] < 7.3), v[:, 2], -9))
        if vn[nose, 2] < 0:
            vn, fn = -vn, -fn

        eyes = [verts[np.unique(np.array(groups[g]))] for g in ("helper-l-eye", "helper-r-eye")]
        occ = [sample(v, q, vn, 380_000, rng)[0]]
        for eye in eyes:
            d = unit(rng.normal(size=(2500, 3)))
            occ.append(eye.mean(0) + d * (np.ptp(eye, axis=0) / 2))
        solid = np.vstack(occ)
        self.occluder = solid[base_fade(solid) > 0.55]

        self._build_head(v, q, vn, fn, eyes, rng)
        self._build_plexus(v, vn, rng)
        self._build_shed(v, q, vn, rng)
        self._build_cloud(v, q, vn, rng)
        self._build_streams(rng)
        self._build_dust(rng)

        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        edge = smoothstep(0, 0.09, xx / W) * smoothstep(0, 0.07, 1 - xx / W)
        edge *= smoothstep(0, 0.08, yy / H) * smoothstep(0, 0.12, 1 - yy / H)
        self.edge = edge[:, :, None].astype(np.float32)
        self.dither = (rng.random((H, W, 1)) - 0.5).astype(np.float32) / 255

    # -- builders
    def _build_head(
        self,
        v: np.ndarray,
        q: np.ndarray,
        vn: np.ndarray,
        fn: np.ndarray,
        eyes: list[np.ndarray],
        rng: np.random.Generator,
    ) -> None:
        dense_p, dense_n = sample(v, q, vn, 700_000, rng)
        even = thin(dense_p, 0.047, rng)
        grain = rng.choice(len(dense_p), 130_000, replace=False)

        curv = curvature(v, q, fn)
        face = (v[:, 2] > 0.85) & (v[:, 1] > 6.05) & (v[:, 1] < 7.75) & (np.abs(v[:, 0]) < 0.85)
        ears = (np.abs(v[:, 0]) > 0.82) & (v[:, 1] > 6.55) & (v[:, 1] < 7.65) & (v[:, 2] < 0.75)
        feat = np.zeros(len(v))
        for region, share in ((face, 0.80), (ears, 0.82)):
            lo, hi = np.quantile(curv[region], [share, 0.97])
            feat[region] = smoothstep(lo, hi, curv[region])

        # dotted contours along the sharp edges of eyes, nose, lips and ears
        edges, _, _ = edge_table(q)
        strong = edges[(feat[edges] > 0.25).all(axis=1)]
        frac = rng.random((len(strong), 5, 1))
        line_p = (v[strong[:, 0]][:, None] * (1 - frac) + v[strong[:, 1]][:, None] * frac).reshape(-1, 3)
        line_n = unit(np.repeat(vn[strong[:, 0]] + vn[strong[:, 1]], 5, axis=0))
        line_f = np.repeat(feat[strong].mean(axis=1), 5)

        parts = [
            # positions, normals, lit amplitude, flat amplitude, ice mix, buffer
            (dense_p[even], dense_n[even], rng.lognormal(-0.55, 0.45, len(even)), 0.0, 0.0),
            (dense_p[grain], dense_n[grain], np.full(len(grain), 0.13), 0.0, 0.0),
            (v, vn, np.full(len(v), 0.26), 0.0, 0.0),
            (line_p, line_n, 0.20 * line_f, 0.040 * line_f, 0.7),
        ]

        def face_light(p: np.ndarray, n: np.ndarray) -> np.ndarray:
            region = smoothstep(0.55, 1.15, p[:, 2]) * smoothstep(5.95, 6.35, p[:, 1])
            region *= (1 - smoothstep(7.75, 8.25, p[:, 1])) * (1 - smoothstep(0.45, 0.82, np.abs(p[:, 0])))
            front = np.clip(n @ unit(np.array([0.0, 0.18, 1.0])), 0, 1) ** 2.2

            def spot(x: float, y: float, rx: float, ry: float) -> np.ndarray:
                return np.exp(-(((np.abs(p[:, 0]) - x) / rx) ** 2) - ((p[:, 1] - y) / ry) ** 2)

            accent = spot(0.0, 7.05, 0.09, 0.30) + 0.8 * spot(0.0, 6.64, 0.20, 0.09)  # nose, lips
            accent += 0.6 * spot(0.33, 7.45, 0.20, 0.07) + 0.5 * spot(0.0, 6.33, 0.18, 0.11)  # brows, chin
            accent += 0.4 * spot(0.45, 7.02, 0.20, 0.16)  # cheekbones
            return region * front * (0.48 + 1.9 * accent)

        skin = sample(v, q, vn, 700_000, rng)
        near_face = (skin[0][:, 2] > 0.6) & (skin[0][:, 1] > 6.0) & (skin[0][:, 1] < 8.1)
        face_p, face_n = skin[0][near_face], skin[1][near_face]
        outside = openness(self.occluder, face_p) > 0.14  # skip mouth and nostril interiors
        face_p, face_n = face_p[outside], face_n[outside]
        parts.append((face_p, face_n, np.zeros(len(face_p)), 0.36 * face_light(face_p, face_n), 0.80))
        even_glow = face_light(dense_p[even], dense_n[even])
        parts.append((dense_p[even], dense_n[even], np.zeros(len(even)), 1.25 * even_glow, 0.9))

        pos = np.vstack([p[0] for p in parts])
        self.h_pos = pos
        self.h_nrm = np.vstack([p[1] for p in parts])
        fade = base_fade(pos) * (0.03 + 0.97 * smoothstep(0.02, 0.24, openness(self.occluder, pos)))
        self.h_lit = np.concatenate([p[2] for p in parts]) * fade
        self.h_flat = np.concatenate([np.broadcast_to(p[3], len(p[0])) for p in parts]) * fade
        self.h_ice = np.concatenate([np.full(len(p[0]), p[4]) for p in parts])

        glow_pick = np.flatnonzero(feat > 0.55)
        spark = dense_p[even][rng.random(len(even)) < 0.010]
        self.g_pos = np.vstack([v[glow_pick], spark])
        self.g_nrm = np.vstack([vn[glow_pick], dense_n[even][: len(spark)] * 0 + unit(spark - PIVOT)])
        self.g_amp = np.concatenate([0.135 * feat[glow_pick], np.full(len(spark), 0.9)])
        self.g_amp *= base_fade(self.g_pos) * smoothstep(0.04, 0.30, openness(self.occluder, self.g_pos))

        iris_p, iris_a = [], []
        for eye in eyes:
            c, r = eye.mean(0), np.ptp(eye, axis=0).mean() / 2
            for radius, count, amp in ((0.45, 80, 0.17), (0.17, 24, 0.12), (0.03, 3, 0.9)):
                a = np.linspace(0, TAU, count, endpoint=False)
                ring = np.stack([np.cos(a), np.sin(a), np.zeros(count)], axis=1) * radius * r
                iris_p.append(c + ring + [0, 0, r * np.sqrt(1 - radius**2) + 0.012])
                iris_a.append(np.full(count, amp))
        self.iris_pos, self.iris_amp = np.vstack(iris_p), np.concatenate(iris_a)

    def _build_plexus(self, v: np.ndarray, vn: np.ndarray, rng: np.random.Generator) -> None:
        back = np.flatnonzero((v[:, 2] < 0.55 - 0.45 * smoothstep(6.6, 7.4, v[:, 1])) & (v[:, 1] > 5.2))
        cand = v[back]
        chosen = [int(rng.integers(len(back)))]
        dist = np.linalg.norm(cand - cand[chosen[0]], axis=1)
        for _ in range(330):
            chosen.append(int(np.argmax(dist)))
            dist = np.minimum(dist, np.linalg.norm(cand - cand[chosen[-1]], axis=1))
        ids = back[chosen]
        nodes = v[ids] + vn[ids] * (rng.random((len(ids), 1)) ** 2 * 0.17 + 0.015)
        nodes += rng.normal(0, 0.035, nodes.shape)
        gap = np.linalg.norm(nodes[:, None] - nodes[None], axis=2)
        near = np.argsort(gap, axis=1)[:, 1:5]
        pairs = {tuple(sorted((i, int(j)))) for i in range(len(nodes)) for j in near[i] if gap[i, j] < 0.62}
        self.pairs = np.array(sorted(pairs))
        self.nodes, self.node_nrm = nodes, vn[ids]
        self.node_amp = (0.55 + 0.9 * rng.random(len(nodes)) ** 3) * base_fade(nodes)

        frac = np.linspace(0, 1, 90)[None, :, None]
        a, b = nodes[self.pairs[:, 0]][:, None], nodes[self.pairs[:, 1]][:, None]
        self.web_pos = (a * (1 - frac) + b * frac).reshape(-1, 3)
        web_n = unit(self.node_nrm[self.pairs[:, 0]] + self.node_nrm[self.pairs[:, 1]])
        self.web_nrm = np.repeat(web_n, 90, axis=0)
        self.web_amp = 0.085 * base_fade(self.web_pos)

        k = 130
        self.pulse_edge = rng.choice(len(self.pairs), k, replace=False)
        self.pulse_phase = rng.random(k)
        self.pulse_rate = rng.integers(3, 8, k)

    def _build_cloud(self, v: np.ndarray, q: np.ndarray, vn: np.ndarray, rng: np.random.Generator) -> None:
        p, n = sample(v, q, vn, 60_000, rng)
        weight = smoothstep(0.75, -0.35, p[:, 2]) * base_fade(p) + 0.04 * base_fade(p) * (p[:, 2] < 0.9)
        pick = rng.choice(len(p), 950, p=weight / weight.sum())
        far = rng.random(950) ** 1.7
        far[:250] *= 0.12
        self.c_anchor = p[pick] + n[pick] * 0.05
        self.c_off = np.stack(
            [-2.1 * far, rng.normal(0, 0.34, 950) * (far + 0.12), rng.normal(0, 0.45, 950) * (far + 0.12)], axis=1
        )
        self.c_far = far
        self.c_phase = rng.random((950, 2))
        rest = (self.c_anchor - PIVOT) * [0.6, 1, 0.6] + self.c_off
        gap = np.linalg.norm(rest[:, None] - rest[None], axis=2)
        order = np.argsort(gap, axis=1)
        pairs = set()
        for i in range(950):
            for j in np.concatenate([order[i, 1:4], order[i, rng.integers(5, 14, 1)]]):
                if gap[i, j] < 0.75:
                    pairs.add((min(i, int(j)), max(i, int(j))))
        self.c_pairs = np.array(sorted(pairs))

        m = 120
        pick = rng.choice(len(p), m, p=weight / weight.sum())
        self.k_anchor = p[pick]
        self.k_len = rng.uniform(0.5, 2.6, m) ** 1.0
        self.k_rise = rng.uniform(-0.55, 0.45, m) + 0.35 * smoothstep(7.2, 8.2, p[pick, 1])
        self.k_curl = rng.uniform(0.07, 0.30, (m, 2))
        self.k_turns = rng.uniform(0.7, 2.4, (m, 2))
        self.k_phase = rng.random((m, 2))

    def _build_shed(self, v: np.ndarray, q: np.ndarray, vn: np.ndarray, rng: np.random.Generator) -> None:
        p, n = sample(v, q, vn, 80_000, rng)
        weight = smoothstep(0.7, -0.6, p[:, 2]) * base_fade(p)
        pick = rng.choice(len(p), 7000, p=weight / weight.sum())
        self.shed_pos, self.shed_nrm = p[pick], n[pick]
        self.shed_rnd = rng.random((7000, 5))

    def _build_streams(self, rng: np.random.Generator) -> None:
        n = 16
        self.n_streams = n
        self.s_y = np.linspace(-1.35, 1.30, n) + rng.normal(0, 0.035, n)
        self.s_z = rng.uniform(-1.1, 0.5, n)
        self.s_x = rng.uniform(-0.15, 0.35, n) - 0.35 * smoothstep(0.2, -1.3, self.s_y)
        self.s_amp = rng.uniform(0.10, 0.55, n) * np.where(rng.random(n) < 0.22, 1.9, 1.0)
        self.s_phase = rng.random(n)
        self.s_packet = rng.random(n) < 0.35

        m = 20  # wisps trailing from the base of the neck
        self.t_start = np.stack(
            [rng.uniform(-0.75, 0.45, m), rng.uniform(-1.75, -1.05, m), rng.uniform(-0.5, 0.5, m)], axis=1
        )
        self.t_dir = np.stack(
            [rng.uniform(-3.2, -0.9, m), rng.uniform(-0.75, -0.05, m), rng.uniform(-0.6, 0.6, m)], axis=1
        )
        self.t_phase = rng.random(m)

    def _build_dust(self, rng: np.random.Generator) -> None:
        n = 2600
        lo, hi = np.array([-4.2, -2.3, -2.0]), np.array([2.6, 2.2, 2.0])
        self.d_pos = lo + rng.random((n, 3)) * (hi - lo)
        self.d_rnd = rng.random((n, 3))
        self.d_amp = 0.10 + 1.1 * rng.random(n) ** 7
        self.b_pos = lo + rng.random((45, 3)) * (hi - lo)
        self.b_amp = rng.uniform(1.0, 3.5, 45)

    # -- per frame
    def _streams(self, u: float) -> Points:
        dots = 230
        s = ((np.arange(dots)[None] + 92 * u) / dots) % 1.0  # 92 dot spacings per loop
        i = np.arange(self.n_streams)[:, None]
        ph = self.s_phase[:, None]
        x = self.s_x[:, None] - 4.7 * s
        sheet = 0.34 * s * np.sin(TAU * (1.15 * s - u) + 0.23 * i)
        own = self.s_amp[:, None] * s * np.sin(TAU * (1.7 * s - u + ph))
        y = self.s_y[:, None] * (1 + 0.42 * s) + sheet + 0.55 * own
        z = self.s_z[:, None] + 0.75 * s * np.cos(TAU * (0.9 * s - u) + 0.2 * i)
        env = smoothstep(0.0, 0.14, s) * (1 - s) ** 0.85
        head = (((s - u + ph) % 1.0) - 0.5) / 0.022
        packet = np.exp(-(head**2)) * self.s_packet[:, None]
        amp = env * (0.80 + 3.4 * packet)
        mix = smoothstep(0.05, 0.75, s)[:, :, None]
        col = (CYAN * (1 - mix) + BLUE * mix) * amp[:, :, None] + ICE * (packet * env)[:, :, None]
        return np.stack([x, y, z], axis=2).reshape(-1, 3), col.reshape(-1, 3)

    def _sheets(self, u: float) -> Points:
        lines, dots = 24, 210
        s = ((np.arange(dots)[None] + 84 * u) / dots) % 1.0  # 84 dot spacings per loop
        v = np.linspace(-0.5, 0.5, lines)[:, None]
        pts, cols = [], []
        # centre y, height, start x, depth, wave size, phase, strength
        for cy, hh, x0, z0, amp, ph, gain in (
            (0.78, 0.95, -0.10, -0.55, 0.30, 0.00, 0.85),
            (-0.15, 1.20, -0.30, -0.95, 0.36, 0.37, 1.00),
            (-1.12, 0.95, -0.45, -0.20, 0.27, 0.71, 0.80),
        ):
            a1 = TAU * (1.5 * s + 0.85 * v - u + ph)
            a2 = TAU * (2.7 * s - 0.55 * v - 2 * u + 2 * ph)
            y = cy + v * hh * (1 + 0.45 * s) + amp * s**0.6 * np.sin(a1) + 0.32 * amp * s * np.sin(a2)
            x = x0 - 4.5 * s + 0.16 * s * np.sin(a2 + 2 * v)
            z = z0 + 0.55 * s * np.cos(a1 + 1.3)
            env = smoothstep(0.0, 0.13, s) * (1 - s) ** 0.9 * (1 - (2 * v) ** 4 * 0.75)
            crest = np.clip(np.cos(a1), 0, 1) ** 7
            a = gain * env * (0.34 + 1.05 * crest)
            mix = np.clip(crest * 0.8, 0, 1)[:, :, None]
            base = TEAL * 0.45 + CYAN * 0.55
            col = (base * (1 - mix) + ICE * mix) * a[:, :, None]
            fall = smoothstep(0.35, 0.95, s)[:, :, None]
            col = col * (1 - fall) + BLUE * a[:, :, None] * fall
            pts.append(np.stack([x + 0 * y, y, z + 0 * y], axis=2).reshape(-1, 3))
            cols.append(col.reshape(-1, 3))
        return np.vstack(pts), np.vstack(cols)

    def _tendrils(self, u: float) -> Points:
        dots = 130
        s = ((np.arange(dots)[None] + 39 * u) / dots) % 1.0
        ph = self.t_phase[:, None]
        base = self.t_start[:, None] + self.t_dir[:, None] * s[:, :, None]
        wob = 0.30 * s * np.sin(TAU * (1.3 * s - u + ph))
        wob2 = 0.22 * s * np.cos(TAU * (1.9 * s - u + 2 * ph))
        base = base + np.stack([0.4 * wob2, wob + wob2 - 0.5 * s**2, wob2], axis=2)
        amp = 1.0 * smoothstep(0.0, 0.18, s) * (1 - s) ** 1.2
        col = TEAL * amp[:, :, None]
        return base.reshape(-1, 3), np.broadcast_to(col, (len(self.t_phase), dots, 3)).reshape(-1, 3)

    def _dust(self, u: float) -> Points:
        r = self.d_rnd
        drift = np.stack([np.sin(TAU * (u + r[:, 0])), np.cos(TAU * (u + r[:, 1])), 0 * r[:, 2]], axis=1)
        twinkle = 0.6 + 0.4 * np.sin(TAU * (2 * u + r[:, 2]))
        return self.d_pos + 0.11 * drift, BLUE[None] * (self.d_amp * twinkle)[:, None] * 1.3

    def render(self, t: float) -> np.ndarray:
        """Draw the frame at time ``t`` seconds as an (H, W, 3) uint8 image."""
        u = (t / LOOP_S) % 1.0
        yaw = np.radians(58 + 30 * np.cos(TAU * u))
        pitch = np.radians(2.2 * np.sin(TAU * u))
        cy, sy_, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch)
        rot = np.array([[cy, 0, sy_], [0, 1, 0], [-sy_, 0, cy]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])

        def turn(p: np.ndarray) -> np.ndarray:
            return (p - PIVOT) @ rot.T

        def project(p: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
            depth = CAM_D - p[:, 2]
            k = SCALE * CAM_D / depth
            return CENTRE[0] + p[:, 0] * k, CENTRE[1] - p[:, 1] * k, depth

        zw, zh = W // 3, H // 3
        ox, oy, od = project(turn(self.occluder))
        zb = np.full(zw * zh, np.inf)
        ix, iy = (ox // 3).astype(np.int64), (oy // 3).astype(np.int64)
        ok = (ix >= 0) & (ix < zw) & (iy >= 0) & (iy < zh)
        np.minimum.at(zb, iy[ok] * zw + ix[ok], od[ok])
        zb = ndimage.minimum_filter(zb.reshape(zh, zw), 3)

        layers: dict[str, list[tuple[np.ndarray, np.ndarray, np.ndarray]]] = {"fine": [], "soft": [], "bokeh": []}

        def add(name: str, p: np.ndarray, col: np.ndarray, hidden: float, eps: float = 0.10) -> None:
            x, y, depth = project(p)
            xi = np.clip((x // 3).astype(np.int64), 0, zw - 1)
            yi = np.clip((y // 3).astype(np.int64), 0, zh - 1)
            behind = depth - zb[yi, xi] - eps
            vis = np.clip(1 - behind / 0.12, hidden, 1.0)
            layers[name].append((x, y, col * vis[:, None]))

        scan_y = 9.3 - 5.6 * u  # one pass of light from above the crown to below the neck

        def lit(nrm: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
            n = nrm @ rot.T
            return np.clip(n @ LIGHT, 0, 1), (1 - np.abs(np.clip(n[:, 2], -1, 1))) ** 2.6

        def band(p: np.ndarray) -> np.ndarray:
            return np.exp(-(((p[:, 1] - scan_y) / 0.085) ** 2))

        key, rim = lit(self.h_nrm)
        amp = self.h_lit * (0.42 + 1.45 * key**1.5 + 2.3 * rim) + self.h_flat
        amp *= 1 + 1.7 * band(self.h_pos)
        warm = np.clip(1.1 * key + 0.7 * rim - 0.05, 0, 1)[:, None]
        col = BLUE + (CYAN - BLUE) * warm
        col = col + (ICE - col) * self.h_ice[:, None]
        add("fine", turn(self.h_pos), col * amp[:, None], 0.055)

        gkey, grim = lit(self.g_nrm)
        add("soft", turn(self.g_pos), ICE[None] * (self.g_amp * (0.55 + 0.6 * gkey + grim))[:, None], 0.04)
        add("soft", turn(self.iris_pos), ICE[None] * self.iris_amp[:, None], 0.0, 0.035)

        _, wrim = lit(self.web_nrm)
        add("fine", turn(self.web_pos), TEAL[None] * (self.web_amp * (0.6 + 1.5 * wrim))[:, None], 0.10)
        add("soft", turn(self.nodes), (TEAL * 0.5 + CYAN * 0.5)[None] * self.node_amp[:, None], 0.10)
        f = (self.pulse_phase + self.pulse_rate * u) % 1.0
        a, b = (self.nodes[self.pairs[self.pulse_edge, k]] for k in (0, 1))
        glint = np.sin(np.pi * f) * 2.6 * base_fade(a)
        add("soft", turn(a + (b - a) * f[:, None]), ICE[None] * glint[:, None], 0.08)

        anchor = turn(self.c_anchor)
        sway = np.stack(
            [
                np.sin(TAU * (u + self.c_phase[:, 0])),
                np.sin(TAU * (u + self.c_phase[:, 1])),
                np.cos(TAU * (u + self.c_phase[:, 0])),
            ],
            axis=1,
        )
        cloud = anchor + self.c_off + sway * (0.025 + 0.13 * self.c_far)[:, None]
        c_amp = (1 - 0.75 * self.c_far) * base_fade(self.c_anchor)
        frac = np.linspace(0, 1, 46)[None, :, None]
        i, j = self.c_pairs[:, 0], self.c_pairs[:, 1]
        web = (cloud[i][:, None] * (1 - frac) + cloud[j][:, None] * frac).reshape(-1, 3)
        web_amp = np.repeat((c_amp[i] + c_amp[j]) / 2, 46)
        web_col = TEAL * 0.6 + CYAN * 0.4
        add("fine", web, web_col[None] * (0.19 * web_amp)[:, None], 0.16)
        twinkle = 0.55 + 0.45 * np.sin(TAU * (3 * u + self.c_phase[:, 1]))
        add("soft", cloud, (CYAN * 0.55 + ICE * 0.45)[None] * (0.75 * c_amp * twinkle)[:, None], 0.16)

        n_pts = 150
        t_ = np.linspace(0, 1, n_pts)[None]
        start = turn(self.k_anchor)[:, None]
        curl = [
            self.k_curl[:, k, None]
            * t_**0.8
            * np.sin(TAU * (self.k_turns[:, k, None] * t_ - u + self.k_phase[:, k, None]))
            for k in (0, 1)
        ]
        strand = np.stack(
            [
                -self.k_len[:, None] * t_ + 0.45 * curl[1],
                self.k_rise[:, None] * t_**1.6 + curl[0],
                curl[1],
            ],
            axis=2,
        )
        k_amp = 0.27 * (1 - t_) ** 1.1 * base_fade(self.k_anchor)[:, None]
        k_col = (TEAL * 0.35 + CYAN * 0.65)[None, None] * k_amp[:, :, None]
        add("fine", (start + strand).reshape(-1, 3), k_col.reshape(-1, 3), 0.14)

        sheet_p, sheet_c = self._sheets(u)
        add("fine", sheet_p, 2.15 * sheet_c, 0.07)
        add(
            "soft",
            sheet_p.reshape(-1, 210, 3)[::4].reshape(-1, 3),
            0.28 * sheet_c.reshape(-1, 210, 3)[::4].reshape(-1, 3),
            0.05,
        )

        r = self.shed_rnd
        age = (r[:, 0] + 2 * u) % 1.0
        drift = np.stack(
            [
                -(0.25 + 2.4 * r[:, 1] ** 1.5) * age**1.5,
                (r[:, 2] - 0.45) * 1.1 * age + 0.16 * np.sin(TAU * (age + r[:, 4])) * age,
                (r[:, 3] - 0.5) * 1.1 * age,
            ],
            axis=1,
        )
        life = np.sin(np.pi * age) ** 0.8 * (0.45 + 2.2 * r[:, 4] ** 5)
        shed_col = CYAN + (BLUE - CYAN) * age[:, None]
        add("fine", turn(self.shed_pos) + drift, shed_col * life[:, None], 0.10)

        flow_p, flow_c = self._streams(u)
        add("fine", flow_p, flow_c, 0.07)
        thick = flow_c.reshape(self.n_streams, -1, 3)[::3]
        add("soft", flow_p.reshape(self.n_streams, -1, 3)[::3].reshape(-1, 3), 0.22 * thick.reshape(-1, 3), 0.05)
        neck_p, neck_c = self._tendrils(u)
        add("fine", neck_p, neck_c, 0.15)
        add("fine", *self._dust(u), 0.10)
        add("bokeh", self.b_pos, BLUE[None] * self.b_amp[:, None], 0.0)

        def splat(name: str) -> np.ndarray:
            x = np.concatenate([p[0] for p in layers[name]]) - 0.5
            y = np.concatenate([p[1] for p in layers[name]]) - 0.5
            c = np.concatenate([p[2] for p in layers[name]])
            x0, y0 = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
            m = (x0 >= 0) & (x0 < W - 1) & (y0 >= 0) & (y0 < H - 1)
            x0, y0, c = x0[m], y0[m], c[m]
            dx, dy = x[m] - x0, y[m] - y0
            idx = y0 * W + x0
            all_idx = np.concatenate([idx, idx + 1, idx + W, idx + W + 1])
            weight = np.concatenate([(1 - dx) * (1 - dy), dx * (1 - dy), (1 - dx) * dy, dx * dy])
            tiled = np.tile(c, (4, 1))
            img = [np.bincount(all_idx, weight * tiled[:, k], minlength=W * H) for k in range(3)]
            return np.stack(img, axis=1).reshape(H, W, 3).astype(np.float32)

        def blur(img: np.ndarray, sigma: float) -> np.ndarray:
            return ndimage.gaussian_filter(img, (sigma, sigma, 0), truncate=3.0)

        hdr = splat("fine")
        hdr = 0.22 * hdr + 1.12 * blur(hdr, 0.82)  # lines about 2 px wide, so colour survives 4:2:0
        hdr += blur(splat("soft"), 1.25) * 3.0
        hdr += blur(splat("bokeh"), 7.0) * 9.0

        small = hdr.reshape(H // 4, 4, W // 4, 4, 3).mean(axis=(1, 3))
        glow = 0.42 * blur(small, 1.3) + 0.34 * blur(small, 5.0) + 0.30 * blur(small, 15.0)
        hdr += ndimage.zoom(glow, (4, 4, 1), order=1) * 0.85
        hot = hdr.max(axis=2, keepdims=True)
        hdr += 0.16 * np.maximum(hot - 0.75, 0)

        img = (1 - np.exp(-1.25 * hdr)) * self.edge
        img = np.clip((img - 0.008) / 0.992, 0, 1)
        img = np.where(img > 0.004, np.clip(img + self.dither, 0, 1), 0)
        return (img * 255 + 0.5).astype(np.uint8)


# ---------------------------------------------------------------- output
_scene: Scene | None = None


def _init_worker() -> None:
    global _scene
    _scene = Scene()


def _frame(k: int) -> bytes:
    assert _scene is not None
    return _scene.render(k / FPS).tobytes()


def render_master(path: Path, workers: int) -> None:
    """Render every frame of one loop into a lossless intermediate file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}"]
    cmd += ["-r", str(FPS), "-i", "-", "-c:v", "ffv1", str(path)]
    frames = int(LOOP_S * FPS)
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        assert proc.stdin is not None
        with ProcessPoolExecutor(workers, initializer=_init_worker) as pool:
            for k, raw in enumerate(pool.map(_frame, range(frames))):
                proc.stdin.write(raw)
                if k % 30 == 0:
                    log.info("frame %d/%d", k, frames)
        proc.stdin.close()
    if proc.returncode:
        raise RuntimeError(f"ffmpeg failed with code {proc.returncode}")


def encode(master: Path, out: Path) -> None:
    """Write the web files from the master: AV1 with an H.264 fallback in two sizes, plus a poster."""
    out.mkdir(parents=True, exist_ok=True)
    ffmpeg = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(master)]
    tags = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
    codecs = {
        "av1": ["-c:v", "libsvtav1", "-preset", "4", "-crf", "33", "-svtav1-params", "tune=0"],
        "h264": ["-c:v", "libx264", "-preset", "slow", "-crf", "25", "-x264-params", "chroma-qp-offset=-4:aq-mode=3"],
    }
    for width, height in ((W, H), (960, 720)):
        scale = f"scale={width}:{height}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p"
        for name, codec in codecs.items():
            target = out / f"head-{width}.{name}.mp4"
            subprocess.run([*ffmpeg, "-vf", scale, *codec, *tags, "-an", "-movflags", "+faststart", target], check=True)
            log.info("%s %.2f MB", target.name, target.stat().st_size / 1e6)
    subprocess.run([*ffmpeg, "-frames:v", "1", "-c:v", "libwebp", "-quality", "82", out / "poster.webp"], check=True)


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--still", type=float, nargs="*", help="times in seconds to save as PNG")
    parser.add_argument("--stills-dir", type=Path, default=OUT)
    parser.add_argument("--video", type=Path, help="render the loop to this lossless .mkv")
    parser.add_argument("--encode", type=Path, help="write web files into out/ from this master")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")

    if args.still is not None:
        scene = Scene()
        args.stills_dir.mkdir(parents=True, exist_ok=True)
        for t in args.still:
            out = args.stills_dir / f"still_{t:04.1f}.png"
            Image.fromarray(scene.render(t)).save(out)
            log.info("saved %s", out)
    if args.video:
        render_master(args.video, args.workers)
        log.info("master written to %s", args.video)
    if args.encode:
        encode(args.encode, OUT)


if __name__ == "__main__":
    main()
