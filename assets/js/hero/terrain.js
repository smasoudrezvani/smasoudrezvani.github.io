"use strict";
(() => {
  const stage = document.querySelector("#terrain");
  const canvas = stage.querySelector("canvas");
  const out = { muon: stage.querySelector(".muon"), adam: stage.querySelector(".adam") };
  const rand = fx.random(5);
  const NX = 60;
  const NY = 44;
  const X = 2.4;
  const Y = 1.8;
  const height = (x, y) => Math.min(Math.sqrt(optim.loss(x, y)), 3) * 0.62;
  const grid = Array.from({ length: NY + 1 }, (_, j) =>
    Array.from({ length: NX + 1 }, (_, i) => {
      const x = -X + (2 * X * i) / NX;
      const y = -Y + (2 * Y * j) / NY;
      return { x, y, z: height(x, y) };
    })
  );
  const EL = 0.62;
  let spin = 0;
  let yaw = 0;
  let drag = null;
  let runs = null;
  let at = 0;
  let clicked = false;
  let seen = [];
  let view;

  function project(x, y, z) {
    const xr = x * Math.cos(yaw) - y * Math.sin(yaw);
    const yr = x * Math.sin(yaw) + y * Math.cos(yaw);
    const up = yr * Math.sin(EL) + z * Math.cos(EL);
    const depth = yr * Math.cos(EL) - z * Math.sin(EL);
    const f = 9 / (9 + depth);
    const s = view.small ? view.w / 5.4 : Math.min(view.w / 8.6, view.h / 4.2);
    return [(view.small ? view.w / 2 : view.w * 0.68) + xr * f * s, view.h * (view.small ? 0.74 : 0.57) - up * f * s, f];
  }

  function start(point) {
    runs = { start: point, adam: optim.adamw(point), muon: optim.muon(point) };
    at = lab.still ? optim.STEPS : 0;
  }

  function frame(ctx, v, t) {
    yaw = 0.62 + Math.sin(t * 0.00018) * 0.3 + spin;
    ctx.clearRect(0, 0, v.w, v.h);
    seen = grid.map((row) => row.map((q) => ({ q, p: project(q.x, q.y, q.z) })));
    const bands = [0.25, 0.55, 0.9, 1.3, 1.75, 9];
    const colors = [v.c.acc, v.c.acc, v.c.ok, v.c.link, v.c.violet, v.c.violet];
    const paths = bands.map(() => new Path2D());
    const edge = (a, b) => {
      const path = paths[bands.findIndex((top) => (a.q.z + b.q.z) / 2 <= top)];
      path.moveTo(a.p[0], a.p[1]);
      path.lineTo(b.p[0], b.p[1]);
    };
    seen.forEach((row, j) =>
      row.forEach((cell, i) => {
        if (i < NX) edge(cell, row[i + 1]);
        if (j < NY) edge(cell, seen[j + 1][i]);
      })
    );
    ctx.lineWidth = 0.8;
    paths.forEach((path, i) => {
      ctx.strokeStyle = colors[i];
      ctx.globalAlpha = 0.75 - i * 0.07;
      ctx.stroke(path);
    });
    ctx.globalAlpha = 1;
    at = Math.min(optim.STEPS + 200, at + 0.65);
    if (at >= optim.STEPS + 200 && !clicked) start([(rand() - 0.5) * 3.8, (rand() - 0.5) * 2.8]);
    const k = Math.min(optim.STEPS, Math.floor(at));
    const lift = (x, y) => project(x, y, height(x, y) + 0.04);
    ctx.lineCap = ctx.lineJoin = "round";
    [
      ["adam", v.c.ink],
      ["muon", v.c.acc],
    ].forEach(([name, color]) => {
      const path = runs[name];
      ctx.strokeStyle = ctx.fillStyle = color;
      ctx.lineWidth = 3.2;
      ctx.beginPath();
      path.slice(0, k + 1).forEach(([x, y], i) => {
        const p = lift(x, y);
        if (i) ctx.lineTo(p[0], p[1]);
        else ctx.moveTo(p[0], p[1]);
      });
      ctx.stroke();
      const [hx, hy, f] = lift(...path[k]);
      ctx.globalAlpha = v.c.light ? 0.3 : 1;
      ctx.drawImage(fx.glow(color, 22), hx - 22, hy - 22);
      ctx.globalAlpha = 1;
      ctx.beginPath();
      ctx.arc(hx, hy, 7 * f, 0, Math.PI * 2);
      ctx.fill();
      out[name].textContent = optim.loss(...path[k]).toFixed(3);
    });
  }

  const scene = fx.mount(canvas, {
    resize: (v) => {
      view = v;
      if (!runs) start([2.0, 1.3]);
    },
    frame,
  });
  canvas.addEventListener("pointerdown", (e) => {
    drag = { x: e.clientX, moved: 0 };
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener("pointermove", (e) => {
    if (!drag) return;
    spin += (e.clientX - drag.x) * 0.005;
    drag = { x: e.clientX, moved: drag.moved + Math.abs(e.clientX - drag.x) };
    scene.redraw();
  });
  canvas.addEventListener("pointerup", () => {
    if (drag && drag.moved < 5) {
      let best = null;
      let dist = 30;
      seen.forEach((row) =>
        row.forEach(({ q, p }) => {
          const d = Math.hypot(scene.view.mx - p[0], scene.view.my - p[1]);
          if (d < dist) {
            dist = d;
            best = q;
          }
        })
      );
      if (best) {
        clicked = true;
        start([best.x, best.y]);
        scene.redraw();
      }
    }
    drag = null;
  });
  canvas.addEventListener("pointercancel", () => (drag = null));
  stage.querySelector(".replay").addEventListener("click", () => {
    start(runs.start);
    scene.redraw();
  });
})();
