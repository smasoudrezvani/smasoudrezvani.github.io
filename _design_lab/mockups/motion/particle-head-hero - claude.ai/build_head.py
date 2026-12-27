#!/usr/bin/env python3
"""Step 1. Turn the CC0 MakeHuman base mesh into a smooth, neutral, non-specific head
with per-vertex feature masks.   Output: build/head_mesh.npz

usage: build_head.py <dir with base.obj and t/*.target>  <out.npz>
"""
import sys, os
import numpy as np

src, out = sys.argv[1], sys.argv[2]

# ---------- load ----------
V, faces, group = [], {}, None
for line in open(os.path.join(src, 'base.obj')):
    p = line.split()
    if not p: continue
    if p[0] == 'v': V.append([float(x) for x in p[1:4]])
    elif p[0] == 'g': group = p[1]
    elif p[0] == 'f': faces.setdefault(group, []).append([int(q.split('/')[0]) - 1 for q in p[1:]])
V = np.array(V)

def target(name):
    d = np.zeros_like(V)
    for line in open(os.path.join(src, 't', name + '.target')):
        if line[0] == '#' or not line.strip(): continue
        i, x, y, z = line.split()
        d[int(i)] = float(x), float(y), float(z)
    return d

# ---------- blend averaged shapes: nobody in particular ----------
MALE = 0.62
for race in ('caucasian', 'african', 'asian'):
    V = V + target(f'{race}-male-young') * MALE / 3 + target(f'{race}-female-young') * (1 - MALE) / 3
V = V + 0.5 * MALE * target('male-young-averagemuscle-averageweight-idealproportions')
V = V + 0.5 * (1 - MALE) * target('female-young-averagemuscle-averageweight-idealproportions')

V = V + 0.45 * target('chin-prominent-incr')
for side in 'lr':                                          # relaxed, less wide-open eyes
    for k in '123': V = V + 0.38 * target(f'{side}-eye-height{k}-decr')

joint = lambda n: V[np.unique(np.array(faces['joint-' + n]))].mean(0)
def eye(side):
    P = V[np.unique(np.array(faces[f'helper-{side}-eye']))]
    A = np.c_[2 * P, np.ones(len(P))]                      # least-squares sphere
    s = np.linalg.lstsq(A, (P ** 2).sum(1), rcond=None)[0]
    return s[:3], np.sqrt(s[3] + (s[:3] ** 2).sum())
(le, lr), (re, rr) = eye('l'), eye('r')

# ---------- feature masks from target displacement ----------
def mask(*names):
    m = sum(np.linalg.norm(target(n), axis=1) / np.linalg.norm(target(n), axis=1).max() for n in names)
    return np.clip(m / m.max(), 0, 1)
lips = np.clip(mask('mouth-upperlip-volume-incr') + mask('mouth-lowerlip-volume-incr'), 0, 1)
nose = np.clip(mask('nose-volume-incr') + .8 * mask('nose-point-up') + .6 * mask('nose-nostrils-width-incr'), 0, 1)
chin = mask('chin-prominent-incr')
brow = mask('eyebrows-trans-up')
ears = np.clip(mask('l-ear-scale-incr') + mask('r-ear-scale-incr'), 0, 1)

# ---------- keep head, neck and upper shoulders, drop mouth interior etc. ----------
F = np.array([f if len(f) == 4 else f + [f[-1]] for f in faces['body']])
neck_y = joint('neck')[1]
top = V[np.unique(F), 1].max()
H = top - joint('mouth')[1]
cut = neck_y - 1.05 * H
F = F[(V[F, 1].min(1) > cut) & (np.abs(V[F, 0]).max(1) < 1.75 * H)]
print('joint y neck/mouth/head top', neck_y, joint('mouth'), top, 'faces', len(F), 'eyes', le, lr, re, rr)

attr = np.c_[V, lips, nose, chin, brow, ears]
used, inv = np.unique(F, return_inverse=True)
P, Q = attr[used], inv.reshape(F.shape)

# ---------- Catmull-Clark x2 ----------
def catmull(P, Q):
    n = len(P)
    E = np.sort(np.stack([Q, np.roll(Q, -1, 1)], -1).reshape(-1, 2), 1)
    ue, ei, cnt = np.unique(E, axis=0, return_inverse=True, return_counts=True)
    ei = ei.reshape(-1)
    fp = P[Q].mean(1)
    fsum = np.zeros((len(ue), P.shape[1])); np.add.at(fsum, ei, np.repeat(fp, 4, 0))
    mid = P[ue].mean(1)
    border = cnt == 1
    ep = np.where(border[:, None], mid, (2 * mid + fsum) / 4)
    val = np.zeros(n); np.add.at(val, ue.ravel(), 1)
    R = np.zeros_like(P); np.add.at(R, ue[:, 0], mid); np.add.at(R, ue[:, 1], mid); R /= val[:, None]
    fc = np.zeros(n); np.add.at(fc, Q.ravel(), 1)
    A = np.zeros_like(P); np.add.at(A, Q.ravel(), np.repeat(fp, 4, 0)); A /= fc[:, None]
    vp = (A + 2 * R + (val[:, None] - 3) * P) / val[:, None]
    be = ue[border]
    if len(be):
        bs = np.zeros_like(P); np.add.at(bs, be[:, 0], P[be[:, 1]]); np.add.at(bs, be[:, 1], P[be[:, 0]])
        bv = np.unique(be); vp[bv] = .75 * P[bv] + .125 * bs[bv]
    f0, e0 = n, n + len(Q)
    ei = ei.reshape(-1, 4) + e0
    fi = np.arange(len(Q)) + f0
    NQ = np.concatenate([np.stack([Q[:, k], ei[:, k], fi, ei[:, (k - 1) % 4]], 1) for k in range(4)])
    return np.r_[vp, fp, ep], NQ
for _ in range(2): P, Q = catmull(P, Q)
T = np.r_[Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]

# ---------- normalise: origin inside skull on the turn axis, head height (crown to chin) = 2 ----------
mid = np.abs(P[:, 0]) < .03
chinpt = P[np.argmax(P[:, 5] * mid)]
chin_y = P[(P[:, 5] > .35), 1].min()
crown = P[:, 1].max()
s = 2 / (crown - chin_y)
headv = (P[:, 1] > chin_y + .3 * (crown - chin_y)) & (np.abs(P[:, 0]) < 1.2)
zc = (P[headv, 2].min() + P[headv, 2].max()) / 2
org = np.array([0, (crown + chin_y) / 2, zc - .10 / s])
P[:, :3] = (P[:, :3] - org) * s
le, re, lr = (le - org) * s, (re - org) * s, (lr + rr) / 2 * s
a, b, c = P[T[:, 0], :3], P[T[:, 1], :3], P[T[:, 2], :3]
fn = np.cross(b - a, c - a)
N = np.zeros((len(P), 3))
for k in range(3): np.add.at(N, T[:, k], fn)
N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
print('verts', len(P), 'tris', len(T), 'x', P[:, 0].min(), P[:, 0].max(), 'y', P[:, 1].min(), P[:, 1].max(),
      'z', P[:, 2].min(), P[:, 2].max(), 'eye', le, lr)
np.savez(out, P=np.ascontiguousarray(P[:, :3], 'f4'), N=np.ascontiguousarray(N, 'f4'), T=np.ascontiguousarray(T, 'i4'), F=np.ascontiguousarray(P[:, 3:], 'f4'),
         eyes=np.array([le, re], 'f4'), eye_r=np.float32(lr))
