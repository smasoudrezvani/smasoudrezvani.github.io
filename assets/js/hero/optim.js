"use strict";
/* One toy loss and the two optimisers, shared by every optimiser mock-up. */
const optim = (() => {
  const STEPS = 160;
  const LR = 0.07;
  const WD = 0.01;

  /* Curved, ill-conditioned valley, turned 25 degrees, minimum at the origin. */
  const c = Math.cos(0.44);
  const s = Math.sin(0.44);
  const K1 = 0.3;
  const K2 = 5;
  const A = 0.45;
  const B = 1.6;
  const parts = (x, y) => {
    const u = c * x + s * y;
    return { u, v: -s * x + c * y - A * Math.sin(B * u) };
  };
  const loss = (x, y) => {
    const { u, v } = parts(x, y);
    return 0.5 * (K1 * u * u + K2 * v * v);
  };
  const grad = (x, y) => {
    const { u, v } = parts(x, y);
    const du = K1 * u - K2 * v * A * B * Math.cos(B * u);
    const dv = K2 * v;
    return [du * c - dv * s, du * s + dv * c];
  };
  const rate = (t) => LR * 0.5 * (1 + Math.cos((Math.PI * (t - 1)) / STEPS));

  function adamw(start) {
    let [x, y] = start;
    const m = [0, 0];
    const v = [0, 0];
    const path = [[x, y]];
    for (let t = 1; t <= STEPS; t++) {
      const step = grad(x, y).map((g, i) => {
        m[i] = 0.9 * m[i] + 0.1 * g;
        v[i] = 0.999 * v[i] + 0.001 * g * g;
        return m[i] / (1 - 0.9 ** t) / (Math.sqrt(v[i] / (1 - 0.999 ** t)) + 1e-8);
      });
      x -= rate(t) * (step[0] + WD * x);
      y -= rate(t) * (step[1] + WD * y);
      path.push([x, y]);
    }
    return path;
  }

  /* Weights form a 1x2 matrix, so the orthogonalised update is the momentum over its norm. */
  function muon(start) {
    let [x, y] = start;
    let buf = [0, 0];
    const path = [[x, y]];
    for (let t = 1; t <= STEPS; t++) {
      const g = grad(x, y);
      buf = [0.95 * buf[0] + g[0], 0.95 * buf[1] + g[1]];
      const ahead = [g[0] + 0.95 * buf[0], g[1] + 0.95 * buf[1]]; /* Nesterov */
      const n = Math.hypot(...ahead) || 1;
      x -= rate(t) * (ahead[0] / n + WD * x);
      y -= rate(t) * (ahead[1] / n + WD * y);
      path.push([x, y]);
    }
    return path;
  }

  return { STEPS, loss, grad, adamw, muon };
})();
