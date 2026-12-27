"use strict";
(() => {
  const stage = document.querySelector("#race");
  const canvas = stage.querySelector("canvas");
  const ctx = canvas.getContext("2d");
  const out = { step: stage.querySelector(".step"), adam: stage.querySelector(".adam"), muon: stage.querySelector(".muon") };
  const X = 2.2;
  const Y = 1.6;
  const { STEPS, loss, adamw, muon } = optim;

  let w = 0;
  let h = 0;
  let back = null;
  const px = (x) => ((x + X) / (2 * X)) * w;
  const py = (y) => ((Y - y) / (2 * Y)) * h;

  function contours() {
    const dpr = devicePixelRatio || 1;
    w = canvas.clientWidth;
    h = canvas.clientHeight;
    canvas.width = w * dpr;
    canvas.height = h * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    back = document.createElement("canvas");
    back.width = canvas.width;
    back.height = canvas.height;
    const g = back.getContext("2d");
    g.scale(dpr, dpr);
    g.strokeStyle = lab.css("--soft");
    g.globalAlpha = 0.35;
    const nx = 110;
    const ny = 80;
    const z = Array.from({ length: ny + 1 }, (_, j) => Array.from({ length: nx + 1 }, (_, i) => loss(-X + (2 * X * i) / nx, Y - (2 * Y * j) / ny)));
    [0.015, 0.05, 0.12, 0.25, 0.5, 0.9, 1.5, 2.5, 4, 6, 9].forEach((level) => {
      g.beginPath();
      for (let j = 0; j < ny; j++) {
        for (let i = 0; i < nx; i++) {
          const corners = [
            [i, j],
            [i + 1, j],
            [i + 1, j + 1],
            [i, j + 1],
          ];
          const cut = [];
          corners.forEach(([ax, ay], k) => {
            const [bx, by] = corners[(k + 1) % 4];
            const a = z[ay][ax] - level;
            const b = z[by][bx] - level;
            if (a < 0 !== b < 0) {
              const t = a / (a - b);
              cut.push([((ax + (bx - ax) * t) / nx) * w, ((ay + (by - ay) * t) / ny) * h]);
            }
          });
          for (let k = 0; k + 1 < cut.length; k += 2) {
            g.moveTo(...cut[k]);
            g.lineTo(...cut[k + 1]);
          }
        }
      }
      g.stroke();
    });
  }

  let runs = null;
  let at = 0;
  function start(point) {
    runs = { start: point, adam: adamw(point), muon: muon(point) };
    at = lab.still ? STEPS : 0;
  }

  function draw() {
    ctx.clearRect(0, 0, w, h);
    ctx.drawImage(back, 0, 0, w, h);
    const k = Math.floor(at);
    [
      ["adam", "--link"],
      ["muon", "--acc"],
    ].forEach(([name, color]) => {
      const path = runs[name];
      ctx.strokeStyle = ctx.fillStyle = lab.css(color);
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      path.slice(0, k + 1).forEach(([x, y], i) => (i ? ctx.lineTo(px(x), py(y)) : ctx.moveTo(px(x), py(y))));
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(px(path[k][0]), py(path[k][1]), 6, 0, Math.PI * 2);
      ctx.fill();
      ctx.lineWidth = 1;
      out[name].textContent = loss(...path[k]).toFixed(3);
    });
    ctx.strokeStyle = lab.css("--ink");
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(px(0), py(0), 9, 0, Math.PI * 2);
    ctx.stroke();
    out.step.textContent = k;
  }

  canvas.addEventListener("click", (e) => {
    const box = canvas.getBoundingClientRect();
    start([((e.clientX - box.left) / box.width) * 2 * X - X, Y - ((e.clientY - box.top) / box.height) * 2 * Y]);
  });
  stage.querySelector(".replay").addEventListener("click", () => start(runs.start));
  let visible = true;
  new IntersectionObserver((entries) => (visible = entries[0].isIntersecting)).observe(canvas);
  addEventListener("resize", () => contours());
  addEventListener("themechange", () => contours());
  contours();
  start([-1.7, 1.15]);
  (function loop() {
    if (visible) {
      at = Math.min(STEPS, at + 0.7);
      draw();
    }
    requestAnimationFrame(loop);
  })();
})();
