#!/usr/bin/env python3
"""Particle head hero loop - procedural render (numpy + small C core, no GPU).

  particle_head.py stills 0 60 120     -> build/still_XXX.png
  particle_head.py render              -> build/master.mkv (lossless), out/particle-head-poster.jpg
Everything that moves is a function of t in [0,1) built only from whole cycles, so frame N == frame 0.
"""
import sys, os, ctypes, subprocess
import numpy as np, cv2
cv2.setNumThreads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
W, H, FPS, SECS = 1440, 1080, 30, 8
NF = FPS * SECS
CX, CY, S, CAM = 905., 418., 292., 9.     # head centre (px), px per unit, camera distance
TAU = 2 * np.pi
YAW0, YAW1 = 90., 42.                      # profile right -> three-quarter

L = ctypes.CDLL(os.path.join(HERE, 'librender.so'))  # absolute: Windows needs it
f4, i4, I, Fl = np.ctypeslib.ndpointer('f4', flags='C'), np.ctypeslib.ndpointer('i4', flags='C'), ctypes.c_int, ctypes.c_float
L.raster.argtypes = [f4, i4, I, I, I, f4]
L.visible.argtypes = [f4, I, I, I, f4, Fl, Fl, f4]
L.splat.argtypes = [f4, I, f4, f4, I, I, I, f4]
L.lines.argtypes = [f4, f4, I, Fl, I, I, f4]
L.poisson.argtypes = [f4, f4, I, Fl, i4]
A = lambda x: np.ascontiguousarray(x, 'f4')
def ss(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

# ------------------------------------------------------------------ static scene
rng = np.random.default_rng(11)
d = np.load('build/head_mesh.npz')
MP, MN, MT, MF, EYES, ER = d['P'], d['N'], d['T'], d['F'], d['eyes'], float(d['eye_r'])

def curvature():
    """signed mean curvature: + on ridges (nose, lids, lips), - in creases"""
    e = np.r_[MT[:, [0, 1]], MT[:, [1, 2]], MT[:, [2, 0]]]
    acc, cnt = np.zeros(len(MP)), np.zeros(len(MP))
    dv = MP[e[:, 1]] - MP[e[:, 0]]; l2 = (dv ** 2).sum(1) + 1e-9
    for a, sg in ((0, 1), (1, -1)):
        k = -(sg * dv * MN[e[:, a]]).sum(1) / l2
        np.add.at(acc, e[:, a], k); np.add.at(cnt, e[:, a], 1)
    c = acc / np.maximum(cnt, 1)
    for _ in range(3):
        acc = np.zeros(len(MP)); np.add.at(acc, e[:, 0], c[e[:, 1]]); np.add.at(acc, e[:, 1], c[e[:, 0]])
        c = .4 * c + .6 * acc / np.maximum(cnt, 1)
    return c
CURV = curvature()

x, y, z = MP.T
ax = np.abs(x)
front = ss(.15, .60, z) * ss(-1.08, -.93, y) * ss(.80, .45, y)              # the face, soft border
lids = np.zeros(len(MP))
for c in EYES:
    q = np.linalg.norm((MP - c) * [1, 1, .8], axis=1) / ER
    lids = np.maximum(lids, np.exp(-((q - 1.015) / .055) ** 2) * ss(.02, .10, z - c[2]) * (.40 + .60 * ss(-.03, .04, y - c[1])))
bx = np.clip((ax - .10) / .36, 0, 1)                                       # brow arc
by = .205 + .075 * np.sin(np.pi * np.clip(bx, 0, 1) * .72) - .05 * bx ** 3
brow = np.exp(-((y - by) / (.030 - .012 * bx)) ** 2) * ss(.06, .13, ax) * ss(.50, .43, ax) * ss(.3, .5, z)
lips, nose, chin, _, ears = MF.T
bridge = np.exp(-(ax / .055) ** 2) * ss(-.36, -.25, y) * ss(.22, .05, y) * ss(.7, .8, z)
nose = np.maximum(ss(.12, .7, nose), .9 * bridge)
lips = ss(.10, .55, lips)
ridge = ss(2.0, 10, CURV) * front
crease = ss(-1.5, -9, CURV) * front
FEAT = np.clip(np.max([.82 * lips, .85 * nose, lids, .75 * ss(.1, .9, chin), .65 * brow, .55 * ridge], 0), 0, 1) * ss(0, .3, front)
EARM = ss(.25, .5, ears) * ss(.57, .63, ax) * ss(-.50, -.42, y) * ss(.22, .14, y)
EAR = EARM * np.clip(.22 + .95 * ss(0, 9, CURV), 0, 1)
crease = np.maximum(crease, EARM * ss(0, -8, CURV))
FACE = front
NECK = ss(-.95, -1.15, y) * (1 - front)
FADE = ss(-2.02, -1.12, y) * (1 - ss(.75, 1.75, ax) * ss(-1.0, -1.4, y))   # bust fades out
BACK = ss(.05, -.75, z) * ss(-1.0, -.7, y)
CREASE = crease
VATTR = np.c_[FEAT, FACE, NECK, FADE, BACK, CREASE, EAR, lips, lids]

def sample(n, w):
    a, b, c = MP[MT[:, 0]], MP[MT[:, 1]], MP[MT[:, 2]]
    ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) * w[MT].mean(1)
    t = rng.choice(len(MT), n, p=ar / ar.sum())
    u, v = rng.random(n), rng.random(n); m = u + v > 1; u[m], v[m] = 1 - u[m], 1 - v[m]
    B = np.c_[1 - u - v, u, v]
    g = lambda Q: (Q[MT[t]] * B[:, :, None]).sum(1)
    N = g(MN); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    return g(MP), N, g(VATTR)

def blue(n, w, rfun, cell):
    P, N, Q = sample(n, w); r = rfun(P, Q); keep = np.zeros(n, 'i4')
    L.poisson(A(P), A(r), n, cell, keep); k = keep > 0
    return P[k], N[k], Q[k]

# head particles, blue-noise spaced, finer where the features are
def rad(P, Q):
    feat, face, neck, fade, back, cr, ear, lp, lid = Q.T
    r = .0235 - .0105 * face + .010 * neck
    r = r * (1 - .45 * feat) * (1 - .62 * np.minimum(1, ear * 1.6)) * (1 - .15 * lid)
    return r + .012 * (1 - fade)
dens = np.clip(.25 + 1.2 * FACE + 3 * FEAT + 4.0 * EARM, 0, None) * (FADE > .01)
HP, HN, HQ = blue(1_100_000, dens, rad, .012)
n = len(HP)
h_rand = rng.random(n); h_ph = rng.random(n); h_k = rng.integers(1, 4, n)
h_big = (rng.random(n) < .035 * (1 - .75 * HQ[:, 1])) 
h_sig = np.where(h_big, rng.uniform(1.35, 2.0, n), rng.uniform(.72, 1.02, n) + .12 * (1 - HQ[:, 1]))
h_amp = np.where(h_big, rng.uniform(1.0, 1.7, n), .45 + .75 * h_rand ** 1.5)
h_off = np.where(rng.random(n) < .05, rng.exponential(.018, n), 0) * (1 - HQ[:, 0])
HP = HP + HN * h_off[:, None]
print('head particles', n, 'face', int((HQ[:, 1] > .5).sum()))

# eyes: limbal ring, iris fibres, pupil edge, sclera
def eyeball():
    P, amp, sig, col = [], [], [], []
    th0, thp = np.radians(28.5), np.radians(11.5)
    def add(th, ph, a, s, c):
        P.append(np.c_[np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)]); amp.append(np.broadcast_to(a, th.shape)); sig.append(np.full(th.shape, s)); col.append(np.full(th.shape, c))
    m = 190; ph = rng.random(m) * TAU; add(th0 - np.abs(rng.normal(0, .035, m)), ph, .16 + .30 * rng.random(m), .72, .58)
    ph = np.arange(36) / 36 * TAU; add(np.full(36, thp), ph, .30, .66, .6)
    for j in range(64):                                     # radial fibres
        a0 = (j + rng.normal(0, .2)) / 64 * TAU; f = np.linspace(.12 + .25 * rng.random(), .70 + .25 * rng.random(), 6)
        add(thp + (th0 - thp) * f, a0 + rng.normal(0, .03, 6), np.linspace(.30, .10, 6) * rng.uniform(.4, 1.5), .66, .55)
    m = 620; ct = rng.uniform(np.cos(1.35), np.cos(th0 * 1.08), m); add(np.arccos(ct), rng.random(m) * TAU, .10 + .22 * rng.random(m), .75, .5)
    return np.concatenate(P), np.concatenate(amp), np.concatenate(sig), np.concatenate(col)
eP, eA, eS, eC = eyeball()
EP = np.concatenate([c + eP * ER for c in EYES]); EN = np.tile(eP, (2, 1)); EA, ES, EC = np.tile(eA, 2), np.tile(eS, 2), np.tile(eC, 2)
# eyeball occluders for the depth buffer
u, v = np.meshgrid(np.linspace(0, np.pi, 25), np.linspace(0, TAU, 49), indexing='ij')
sp = np.stack([np.sin(u) * np.cos(v), np.sin(u) * np.sin(v), np.cos(u)], -1).reshape(-1, 3)
idx = np.arange(25 * 49).reshape(25, 49); q0, q1, q2, q3 = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()
st = np.r_[np.c_[q0, q1, q2], np.c_[q0, q2, q3]]
OCC_P = np.r_[MP, EYES[0] + sp * ER * .985, EYES[1] + sp * ER * .985]
OCC_T = np.ascontiguousarray(np.r_[MT, st + len(MP), st + len(MP) + len(sp)], 'i4')

# rippling dotted sheets
SHEETS = []
for k in range(6):
    nl, m = [38, 34, 36, 28, 30, 26][k], [26, 20, 24, 18, 22, 16][k]; nd = m * round(156 / m)       # lines, dots, dots advanced per loop
    SHEETS.append(dict(nl=nl, nd=nd, m=m,
        y0=[.42, .10, -.18, .62, -.40, .26][k], y1=[.16, .02, -.10, .30, -.30, -.02][k], z=[-.25, .10, -.05, -.45, -.35, -.6][k],
        w0=[.36, .42, .34, .24, .24, .5][k], w1=[.40, .30, .42, .34, .34, .5][k],
        ph=rng.random(8), th=rng.uniform(-.5, .5), tw=[1.5, -1.9, 1.7, -1.3, 1.6, 2.2][k], gain=[1., 1.05, .95, .75, .75, .55][k],
        line=.55 + .75 * rng.random(nl) ** 2, dot=.6 + .8 * rng.random((nl, m)) ** 2, spark=rng.random((nl, m)) < .02, off=rng.random(nl)))

# connected web: free nodes drifting left + fixed nodes on skull/neck
KW = 3                                                       # life = KW loops, KW phase-shifted copies keep it seamless
nw = 120
wfam = np.tile(np.arange(nw), KW); wph = np.tile(rng.random(nw), KW) + np.repeat(np.arange(KW), nw)
wy, wz = np.tile(rng.normal(0, 1, nw), KW), np.tile(rng.uniform(-.75, .55, nw), KW)
wl = np.tile(rng.random((nw, 6)), (KW, 1)); wsz = np.tile(rng.random(nw), KW)
nP, nN, nQ = blue(60000, np.clip((1 - FACE) * (FADE > .15), 0, 1), lambda P, Q: .115 + .05 * Q[:, 2], .06)
nk = (nQ[:, 1] < .30); nP, nN, nQ = nP[nk], nN[nk], nQ[nk]
nfam = np.arange(len(nP)) + nw
nrand = rng.random(len(nP))
HASH = rng.random((nw + len(nP), nw + len(nP))); HASH = np.triu(HASH, 1); HASH = HASH + HASH.T
print('web nodes', nw * KW, '+', len(nP))

# particles shed from the back of the skull
KS = 2; ns = 1700
sP, sN, sQ = sample(ns, np.clip(BACK, 0, 1) ** 1.2 + 1e-6)
sP, sN = np.tile(sP, (KS, 1)), np.tile(sN, (KS, 1)); sph = np.tile(rng.random(ns), KS) + np.repeat(np.arange(KS), ns)
sr = np.tile(rng.random((ns, 7)), (KS, 1))
# drifting dust
KD = 4; nd = 520
dr = np.tile(rng.random((nd, 9)), (KD, 1)); dph = np.tile(rng.random(nd), KD) + np.repeat(np.arange(KD), nd)
dgy = np.tile(rng.normal(0, 1, nd), KD)

# ------------------------------------------------------------------ helpers
RAMP_X = np.array([0, .30, .62, .85, 1.0])
RAMP = np.array([[.03, .20, .95], [.04, .42, 1.0], [.10, .80, 1.0], [.42, .94, 1.0], [.84, 1.0, 1.0]])   # electric blue -> cyan -> ice
def colour(c, a):
    c = np.clip(c, 0, 1)
    return A(np.stack([np.interp(c, RAMP_X, RAMP[:, k]) for k in range(3)], 1) * np.asarray(a)[:, None])
def yaw_at(t):                                  # radians; t may be an array
    return np.radians((YAW0 + YAW1) / 2 + (YAW0 - YAW1) / 2 * np.cos(TAU * t))
def turn(P, t, N=None):
    """bust turn: head gets the whole angle, shoulders about half (neck twists)"""
    w = ss(-1.75, -.75, P[:, 1])
    a = yaw_at(t); ymid = np.radians((YAW0 + YAW1) / 2)
    a = ymid - .10 + (a - ymid + .10) * w + (a - ymid) * .45 * (1 - w)
    c, s = np.cos(a), np.sin(a)
    r = lambda V: np.c_[V[:, 0] * c + V[:, 2] * s, V[:, 1], -V[:, 0] * s + V[:, 2] * c]
    return r(P) if N is None else (r(P), r(N))
def proj(P):
    k = CAM / (CAM - P[:, 2])
    return A(np.c_[CX + P[:, 0] * S * k, CY - P[:, 1] * S * k, P[:, 2] * S])
KEY = np.array([.80, .40, .46]); KEY /= np.linalg.norm(KEY)
FILL = np.array([-.25, .25, .93]); FILL /= np.linalg.norm(FILL)

xx, yy = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5)
MASK = A(ss(26, 330, xx) * ss(W - 26, W - 190, xx) * ss(18, 105, yy) * ss(H - 24, H - 210, yy))

def frame(n):
    t = n / NF                                  # not wrapped, so frame(NF) really tests the loop
    img = np.zeros((H, W, 3), 'f4'); soft = np.zeros((H, W, 3), 'f4')
    zb = np.zeros((H, W), 'f4')
    L.raster(proj(turn(OCC_P, t)), OCC_T, len(OCC_T), W, H, zb)
    def vis(p, bias, sft):
        o = np.zeros(len(p), 'f4'); L.visible(p, len(p), W, H, zb, bias, sft, o); return o
    def put(p, sig, col, dst=img): L.splat(p, 3, A(sig), col, len(p), W, H, dst)

    # --- head
    P, N = turn(HP, t, HN)
    p = proj(P); feat, face, neck, fade, back, cr, ear, lp, lid = HQ.T
    v = vis(p, 5, 7) * ss(-.02, .22, N[:, 2])
    ghost = .05 * (1 - face)
    lam = np.clip((N @ KEY + .16) / 1.16, 0, 1) ** 1.5
    rim = np.clip(1 - np.abs(N[:, 2]), 0, 1) ** 3
    tw = 1 + (.28 - .12 * feat) * np.sin(TAU * (h_k * t + h_ph))
    fill = np.clip(N @ FILL, 0, 1) ** 2
    lit = .07 + .74 * lam + .20 * fill + .22 * rim
    graze = np.clip(.34 + 1.15 * N[:, 2], 0, 1)                  # points crowd together at grazing angles: hold them back
    body = lit * (.52 + .26 * face + .95 * feat * (.45 + .55 * lam) * graze + 1.05 * ear + .50 * lid * graze + .20 * neck) * (1 - .85 * cr * (1 - lid))
    body *= (1 - .35 * back * (1 - np.minimum(1, 2 * ear))) * (.55 + .45 * graze * face + .45 * (1 - face))
    a = h_amp * tw * fade * (v * body + ghost * (1 - v))
    c = .16 + .44 * lam + .24 * feat + .12 * face - .10 * neck + .14 * h_rand - .06 + .10 * ear + .16 * lid
    put(p, h_sig, colour(c, a * 1.45))

    # --- eyes
    P, N = turn(EP, t, EN); p = proj(P)
    v = vis(p, 1.5, 3) * ss(.0, .25, N[:, 2])
    lidsh = 1 - .45 * ss(.1, .5, EN[:, 1])
    put(p, ES, colour(EC + .20, EA * v * lidsh * 1.9))
    for c0 in EYES:                              # catch-light, stays where the light is
        g = turn(np.array([[0, 0, 1.]]), t)[0]; hv = g * .93 + [.17 * g[2], .075, .12]; hv = hv / np.linalg.norm(hv)
        cc = turn(c0[None], t)[0] + hv * ER * 1.01; q = proj(cc[None])
        put(q, [1.7], colour(np.array([1.]), np.array([3.0]) * vis(q, 2, 4) * 1))

    # --- dotted sheets
    for k, q in enumerate(SHEETS):
        nl, nd, m = q['nl'], q['nd'], q['m']
        i = np.arange(nd)[None, :]
        s = ((i + q['off'][:, None] + m * t) / nd)                # dots flow left, m places per loop
        s = s % 1.0; idx = (np.floor(i + q['off'][:, None] * 0).astype(int)) % m
        # identity of a dot must repeat every m places so that loop end == loop start
        vv = np.linspace(-1, 1, nl)[:, None] * np.ones((1, nd)); f = q['ph']
        X = -.22 - 2.95 * s
        lag = yaw_at(t - .16 * s) - np.radians(90)
        X = X - .38 * lag * np.exp(-2.2 * s) * .6
        amp = .05 + .20 * ss(0, .55, s)
        y = q['y0'] + (q['y1'] - q['y0']) * ss(0, .8, s) + amp * (.62 * np.sin(TAU * (1.35 * s - t + f[0] + .10 * vv)) + .34 * np.sin(TAU * (2.3 * s - 2 * t + f[1] - .16 * vv)) + .12 * np.sin(TAU * (4.1 * s - 3 * t + f[2] + .3 * vv)))
        th = q['th'] + q['tw'] * s + .55 * np.sin(TAU * (.9 * s - t + f[3])) + .35 * np.sin(TAU * (1.7 * s - t + f[4] + .2 * vv))
        w = q['w0'] + (q['w1'] - q['w0']) * s
        w = w * (1 + .18 * np.sin(TAU * (1.2 * s - t + f[5])))
        Y = y + vv * w * np.cos(th) * .75
        Z = q['z'] * (1 - .3 * s) + vv * w * np.sin(th) + .16 * np.sin(TAU * (1.5 * s - t + f[6]))
        p = proj(np.c_[X.ravel(), Y.ravel(), Z.ravel()])
        pulse = ss(.55, 1, np.sin(TAU * (.8 * s - t + f[7]))) 
        a = q['gain'] * q['line'][:, None] * q['dot'][np.arange(nl)[:, None], idx] * (1 + 1.1 * pulse)
        a = a * ss(.06, .30, s) * ss(1.0, .55, s) * (1 - .75 * np.abs(vv) ** 3)
        sp = q['spark'][np.arange(nl)[:, None], idx]
        dep = np.clip(.75 + .6 * Z, .35, 1.25)
        a = (a * dep).ravel() * vis(p, -4, 26); c = (.30 + .30 * pulse + .30 * (dep - .7) + .30 * sp).ravel()
        put(p, np.where(sp, 1.5, .84).ravel() + .15 * (1 - dep.ravel()).clip(0), colour(c, a * .80 * np.where(sp, 1.6, 1).ravel()))

    # --- web
    age = ((wph + t) / KW) % 1.0
    WX = -.05 - 2.55 * age
    sway = np.stack([.05 * np.sin(TAU * (t * (1 + (wl[:, j] > .6)) + wl[:, j + 3])) for j in range(3)], 1)
    WPw = np.c_[WX, .12 + wy * (.44 - .20 * age) * .9, wz * (1 - .3 * age)] + sway
    wa = ss(0, .16, age) * ss(1, .62, age)
    NPw, NNw = turn(nP, t, nN)
    AP = np.r_[WPw, NPw]; fam = np.r_[wfam, nfam]; p = proj(AP)
    hv = vis(p[len(WPw):], 6, 10) * ss(-.05, .3, NNw[:, 2])
    aa = np.r_[wa * vis(p[:len(WPw)], -2, 20), (.12 + .88 * hv) * nQ[:, 3] * (1 - ss(.1, .35, nQ[:, 1]))]
    D = np.sqrt(((AP[:, None] - AP[None]) ** 2).sum(-1)); D[np.tril_indices(len(D))] = 9
    dmax = .36
    i, j = np.nonzero(D < dmax)
    e = (1 - D[i, j] / dmax) ** 1.2 * ss(.48, .85, HASH[fam[i], fam[j]]) * np.minimum(aa[i], aa[j])
    both = (i >= len(WPw)) & (j >= len(WPw)); e = e * np.where(both, .70, 1.35)
    ok = e > .01; i, j, e = i[ok], j[ok], e[ok]
    L.lines(A(np.c_[p[i, :2], p[j, :2]]), colour(np.full(len(e), .48), e * .52), len(e), .62, W, H, img)
    na = np.r_[.5 + 1.0 * wsz ** 3, .35 + .6 * nrand ** 2] * aa
    put(p, np.r_[1.15 + 1.1 * wsz ** 3, 1.0 + .7 * nrand ** 2], colour(np.r_[.55 + .3 * wsz, .42 + .2 * nrand], na))

    # --- particles leaving the skull
    age = ((sph + t) / KS) % 1.0
    P = turn(sP, t - age * KS); NN = sN
    go = age ** 1.35
    P = P + np.c_[-(1.0 + 1.5 * sr[:, 0]) * go, .10 * go * np.sin(TAU * (age * 1.5 + sr[:, 1])) + (.18 - .55 * P[:, 1]) * go * .55, (sr[:, 2] - .5) * .5 * go]
    P[:, 1] += .07 * go * np.sin(TAU * (1.4 * P[:, 0] + t + .3 * sr[:, 3]))
    p = proj(P)
    a = ss(0, .10, age) * ss(1, .35, age) * (.25 + .85 * sr[:, 4] ** 3) * vis(p, -1, 14)
    put(p, .75 + .9 * sr[:, 5] ** 6, colour(.28 + .45 * sr[:, 6], a * .85))

    # --- fine dust, with a little depth of field
    age = ((dph + t) / KD) % 1.0
    X = 1.15 - 4.2 * age; Z = -1.4 + 2.9 * dr[:, 1]
    Y = .02 + dgy * (.34 + .28 * age) + .05 * np.sin(TAU * (t + dr[:, 2])) + .05 * np.sin(TAU * (.8 * X + dr[:, 3]))
    p = proj(np.c_[X, Y, Z])
    blur = .72 + 2.4 * np.clip(np.abs(Z - .1) - .75, 0, 1) ** 1.5
    a = ss(0, .12, age) * ss(1, .8, age) * (.18 + .85 * dr[:, 5] ** 4) * ss(.75, -.4, X) * (1 + .4 * np.sin(TAU * ((1 + (dr[:, 6] > .5)) * t + dr[:, 7])))
    put(p, blur, colour(.22 + .5 * dr[:, 8], a * .95 / blur ** 1.3 * vis(p, 0, 12)))

    # --- glow, tone, fade to pure black
    q = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    g = .55 * cv2.GaussianBlur(q, (0, 0), 1.6) + .38 * cv2.GaussianBlur(q, (0, 0), 5) 
    q2 = cv2.resize(q, (W // 16, H // 16), interpolation=cv2.INTER_AREA)
    g += .22 * cv2.resize(cv2.GaussianBlur(q2, (0, 0), 4), (W // 4, H // 4), interpolation=cv2.INTER_CUBIC)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC) * np.array([.55, .85, 1.1], 'f4')
    out = img * 1.05 + np.maximum(g, 0)
    out = 1 - cv2.exp(-out.reshape(H, W * 3)).reshape(H, W, 3)
    out = out * MASK[..., None]
    return np.clip((out - .012) / .988, 0, 1)

def frame16(n): return (frame(n) * 65535 + .5).astype('<u2').tobytes()
def save(path, im): cv2.imwrite(path, (im[..., ::-1] * 255 + .5).astype('u1'))

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        import time
        for a in sys.argv[2:]:
            t0 = time.time(); save(f'build/still_{int(a):03d}.png', frame(int(a))); print(a, round(time.time() - t0, 2), 's')
    else:
        from multiprocessing import Pool
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
            '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p10le',
            '-c:v', 'ffv1', '-level', '3', '-slices', '12', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', 'build/master.part.mkv'], stdin=subprocess.PIPE)
        with Pool(2) as pool:
            for k, b in enumerate(pool.imap(frame16, range(NF), chunksize=2)):
                ff.stdin.write(b)
                if k % 40 == 0: print('frame', k, flush=True)
        ff.stdin.close(); assert ff.wait() == 0
        im = frame(0); cv2.imwrite('out/particle-head-poster.jpg', (im[..., ::-1] * 255 + .5).astype('u1'), [cv2.IMWRITE_JPEG_QUALITY, 92])
        os.rename('build/master.part.mkv', 'build/master.mkv')
