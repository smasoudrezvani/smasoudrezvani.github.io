"use strict";
(() => {
  const stage = document.querySelector("#flow");
  const trail = stage.querySelector("canvas.trail");
  const top = stage.querySelector("canvas.paths");
  const tctx = trail.getContext("2d");
  const out = { muon: stage.querySelector(".muon"), adam: stage.querySelector(".adam") };
  const rand = fx.random(23);
  let parts = [];
  let map = { s: 1, cx: 0, cy: 0 };
  let runs = null;
  let at = 0;
  let clicked = false;
  let view;

  const px = (x) => map.cx + x * map.s;
  const py = (y) => map.cy - y * map.s;
  const inverse = (sx, sy) => [(sx - map.cx) / map.s, (map.cy - sy) / map.s];
  const spawn = (p) => {
    [p.x, p.y] = inverse(rand() * view.w, rand() * view.h);
    p.life = 40 + rand() * 160;
    return p;
  };

  function start(point) {
    runs = { start: point, adam: optim.adamw(point), muon: optim.muon(point) };
    at = lab.still ? optim.STEPS : 0;
  }

  /* Every particle is a random initialisation sliding downhill, with a gentle wave. */
  function advect(t) {
    const paths = [new Path2D(), new Path2D(), new Path2D()];
    parts.forEach((p) => {
      const g = optim.grad(p.x, p.y);
      const mag = Math.hypot(...g) || 1;
      const wave = 0.55 * (Math.sin(2.6 * p.y + t * 0.0009) + Math.cos(2.2 * p.x - t * 0.0007));
      const dx = -g[0] / mag;
      const dy = -g[1] / mag;
      const speed = 0.005 + 0.011 * Math.min(1, mag / 3);
      const band = mag < 0.9 ? 0 : mag < 2.6 ? 1 : 2;
      paths[band].moveTo(px(p.x), py(p.y));
      p.x += (dx * Math.cos(wave) - dy * Math.sin(wave)) * speed;
      p.y += (dx * Math.sin(wave) + dy * Math.cos(wave)) * speed;
      paths[band].lineTo(px(p.x), py(p.y));
      if (--p.life < 0 || mag < 0.12) spawn(p);
    });
    [view.c.acc, view.c.link, view.c.violet].forEach((color, i) => {
      tctx.strokeStyle = color;
      tctx.globalAlpha = view.c.light ? 0.5 : 0.65;
      tctx.lineWidth = 1.1;
      tctx.stroke(paths[i]);
    });
    tctx.globalAlpha = 1;
  }

  function frame(ctx, v, t) {
    if (!lab.still) {
      tctx.globalCompositeOperation = "destination-out";
      tctx.fillStyle = "rgba(0,0,0,0.055)";
      tctx.fillRect(0, 0, v.w, v.h);
      tctx.globalCompositeOperation = "source-over";
      advect(t);
    }
    ctx.clearRect(0, 0, v.w, v.h);
    at = Math.min(optim.STEPS + 200, at + 0.65);
    if (at >= optim.STEPS + 200 && !clicked) start([(rand() - 0.5) * 3.6, (rand() - 0.5) * 2.6]);
    const k = Math.min(optim.STEPS, Math.floor(at));
    ctx.strokeStyle = v.c.ink;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(px(0), py(0), 9, 0, Math.PI * 2);
    ctx.stroke();
    ctx.lineCap = ctx.lineJoin = "round";
    [
      ["adam", v.c.ink],
      ["muon", v.c.acc],
    ].forEach(([name, color]) => {
      const path = runs[name];
      ctx.strokeStyle = ctx.fillStyle = color;
      ctx.lineWidth = 3;
      ctx.beginPath();
      path.slice(0, k + 1).forEach(([x, y], i) => (i ? ctx.lineTo(px(x), py(y)) : ctx.moveTo(px(x), py(y))));
      ctx.stroke();
      ctx.globalAlpha = v.c.light ? 0.3 : 1;
      ctx.drawImage(fx.glow(color, 16), px(path[k][0]) - 16, py(path[k][1]) - 16);
      ctx.globalAlpha = 1;
      ctx.beginPath();
      ctx.arc(px(path[k][0]), py(path[k][1]), 6, 0, Math.PI * 2);
      ctx.fill();
      out[name].textContent = optim.loss(...path[k]).toFixed(3);
    });
  }

  function resize(v) {
    view = v;
    fx.size(trail, tctx);
    map = v.small ? { s: v.w / 4.2, cx: v.w / 2, cy: v.h * 0.72 } : { s: Math.min(v.w / 6, v.h / 3.4), cx: v.w * 0.66, cy: v.h * 0.52 };
    parts = Array.from({ length: v.small ? 700 : 1800 }, () => spawn({}));
    if (!runs) start([1.7, -1.0]);
    if (lab.still) for (let i = 0; i < 70; i++) advect(i * 16);
  }

  const scene = fx.mount(top, { resize, frame });
  top.addEventListener("click", () => {
    clicked = true;
    start(inverse(scene.view.mx, scene.view.my));
    scene.redraw();
  });
  stage.querySelector(".replay").addEventListener("click", () => {
    start(runs.start);
    scene.redraw();
  });
})();
