"use strict";
(() => {
  const stage = document.querySelector("#map");
  const canvas = stage.querySelector("canvas");
  const tip = stage.querySelector(".tip");
  const ctx = canvas.getContext("2d");
  const { nodes: NODES, links: LINKS } = lab.data();
  const COLOR = { me: "--acc", projects: "--acc", notes: "--link", reading: "--violet", research: "--ok" };

  let seed = 7;
  const rand = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
  const angle = { projects: Math.PI, notes: 0, reading: -Math.PI / 2, research: Math.PI / 2 };
  const nodes = NODES.map((n) => {
    const a = (angle[n.g] ?? 0) + (rand() - 0.5) * 1.4;
    const d = n.level * 90 + rand() * 30;
    return { ...n, x: Math.cos(a) * d * 1.7, y: Math.sin(a) * d, vx: 0, vy: 0 };
  });
  const byId = Object.fromEntries(nodes.map((n) => [n.id, n]));
  const links = LINKS.map(([a, b]) => [byId[a], byId[b]]);

  const ANCHOR = { projects: [-290, 30], notes: [290, 0], reading: [-20, -200], research: [30, 180] };

  function tick() {
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        const a = nodes[i];
        const b = nodes[j];
        const dx = b.x - a.x || 0.1;
        const dy = b.y - a.y || 0.1;
        const d2 = Math.max(dx * dx + dy * dy, 60);
        if (d2 > 40000) continue;
        const f = (a.level < 2 && b.level < 2 ? 2600 : 260) / d2;
        const d = Math.sqrt(d2);
        a.vx -= (dx / d) * f;
        a.vy -= (dy / d) * f;
        b.vx += (dx / d) * f;
        b.vy += (dy / d) * f;
      }
    }
    links.forEach(([a, b]) => {
      const dx = b.x - a.x;
      const dy = b.y - a.y;
      const d = Math.hypot(dx, dy) || 1;
      const rest = b.level === 1 ? 165 : b.level === 2 ? 68 : 26;
      const f = (d - rest) * 0.02;
      a.vx += (dx / d) * f;
      a.vy += (dy / d) * f;
      b.vx -= (dx / d) * f;
      b.vy -= (dy / d) * f;
    });
    nodes.forEach((n) => {
      if (n.id === "me" || n === drag) {
        n.vx = n.vy = 0;
        return;
      }
      if (n.level === 1) {
        n.vx += (ANCHOR[n.g][0] - n.x) * 0.03;
        n.vy += (ANCHOR[n.g][1] - n.y) * 0.03;
      } else {
        n.vx -= n.x * 0.0008;
        n.vy -= n.y * 0.0025;
      }
      const gap = Math.hypot(n.x, n.y) || 1;
      if (gap < 100) {
        n.vx += (n.x / gap) * (100 - gap) * 0.08;
        n.vy += (n.y / gap) * (100 - gap) * 0.08;
      }
      n.vx *= 0.82;
      n.vy *= 0.82;
      n.x += n.vx;
      n.y += n.vy;
    });
  }

  let drag = null;
  let over = null;
  let moved = 0;
  let group = null;
  let view = { s: 1, cx: 0, cy: 0, w: 0, h: 0, tall: false };
  const at = (n) => (view.tall ? [n.y, n.x] : [n.x, n.y]);
  for (let i = 0; i < 400; i++) tick();

  function fit() {
    const dpr = devicePixelRatio || 1;
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    canvas.width = w * dpr;
    canvas.height = h * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    view.tall = w < h;
    const xs = nodes.map((n) => at(n)[0]);
    const ys = nodes.map((n) => at(n)[1]);
    const spanX = Math.max(...xs) - Math.min(...xs) + 80;
    const spanY = Math.max(...ys) - Math.min(...ys) + 60;
    view = {
      tall: view.tall,
      s: Math.min(w / spanX, h / spanY, 1.5),
      w,
      h,
      cx: (Math.max(...xs) + Math.min(...xs)) / 2,
      cy: (Math.max(...ys) + Math.min(...ys)) / 2,
    };
  }

  const born = performance.now();
  function screen(n, t) {
    const grow = lab.still ? 1 : Math.min(1, Math.max(0, (t - born - n.level * 260) / 800));
    const e = 1 - Math.pow(1 - grow, 3);
    const bob = lab.still || n === drag ? 0 : Math.sin(t / 900 + n.x * 0.05) * (n.level ? 2.2 : 0);
    const [ux, uy] = at(n);
    return [view.w / 2 + (ux * e - view.cx) * view.s, view.h / 2 + (uy * e - view.cy) * view.s + bob];
  }

  function near(n) {
    return over && (n === over || links.some(([a, b]) => (a === over && b === n) || (b === over && a === n)));
  }

  function draw(t) {
    ctx.clearRect(0, 0, view.w, view.h);
    const faded = (n) => (over && !near(n)) || (group && n.g !== group && n.id !== "me");
    links.forEach(([a, b]) => {
      const [x0, y0] = screen(a, t);
      const [x1, y1] = screen(b, t);
      const hot = (over && (a === over || b === over)) || (group && b.g === group);
      ctx.strokeStyle = hot ? lab.css(COLOR[b.g]) : lab.css("--soft");
      ctx.globalAlpha = hot ? 0.9 : over || group ? 0.08 : 0.24;
      ctx.lineWidth = hot ? 1.6 : 1;
      ctx.beginPath();
      ctx.moveTo(x0, y0);
      ctx.quadraticCurveTo((x0 + x1) / 2, y0, x1, y1);
      ctx.stroke();
    });
    nodes.forEach((n) => {
      const [x, y] = screen(n, t);
      const r = n.r * Math.max(view.s, 0.7) * (n === over ? 1.35 : 1);
      ctx.globalAlpha = faded(n) ? 0.25 : 1;
      if (n.id === "me") {
        ctx.strokeStyle = lab.css("--acc");
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(x, y, 11, 0, Math.PI * 2);
        ctx.stroke();
        return;
      }
      ctx.fillStyle = lab.css(COLOR[n.g]);
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    });
    ctx.textAlign = "center";
    ctx.lineJoin = "round";
    nodes
      .filter((n) => n.level === 1 || n === over)
      .forEach((n) => {
        const [x, y] = screen(n, t);
        ctx.globalAlpha = faded(n) ? 0.3 : 1;
        ctx.font = '600 15px "Source Sans 3", sans-serif';
        if (n.level !== 1) return;
        ctx.lineWidth = 4;
        ctx.strokeStyle = lab.css("--banner");
        const half = ctx.measureText(n.label).width / 2 + 3;
        const lx = Math.min(Math.max(x, half), view.w - half);
        ctx.strokeText(n.label, lx, y - n.r - 9);
        ctx.fillStyle = lab.css("--ink");
        ctx.fillText(n.label, lx, y - n.r - 9);
      });
    ctx.globalAlpha = 1;
    tip.hidden = !over;
    if (over) {
      const [x, y] = screen(over, t);
      tip.textContent = over.label;
      tip.style.left = canvas.offsetLeft + Math.min(Math.max(x, 130), view.w - 130) + "px";
      tip.style.top = canvas.offsetTop + y + 18 + "px";
    }
  }

  function pick(e) {
    const box = canvas.getBoundingClientRect();
    const px = e.clientX - box.left;
    const py = e.clientY - box.top;
    let best = null;
    let dist = 16;
    nodes.forEach((n) => {
      const [x, y] = screen(n, performance.now());
      const d = Math.hypot(px - x, py - y) - n.r;
      if (d < dist) {
        dist = d;
        best = n;
      }
    });
    return { node: best, px, py };
  }

  canvas.addEventListener("pointerdown", (e) => {
    const hit = pick(e);
    if (!hit.node) return;
    drag = over = hit.node;
    moved = 0;
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener("pointermove", (e) => {
    const hit = pick(e);
    if (drag) {
      moved += Math.abs(e.movementX) + Math.abs(e.movementY);
      const ux = (hit.px - view.w / 2) / view.s + view.cx;
      const uy = (hit.py - view.h / 2) / view.s + view.cy;
      [drag.x, drag.y] = view.tall ? [uy, ux] : [ux, uy];
      return;
    }
    over = hit.node;
    canvas.style.cursor = over ? "grab" : "default";
  });
  canvas.addEventListener("pointerup", () => {
    if (drag && moved < 5) lab.go(drag.url);
    drag = null;
  });
  canvas.addEventListener("pointerleave", () => {
    if (!drag) over = null;
  });
  canvas.addEventListener(
    "touchstart",
    (e) => {
      if (pick(e.touches[0]).node) e.preventDefault();
    },
    { passive: false }
  );
  stage.querySelectorAll(".legend button").forEach((b) => {
    ["pointerenter", "focus"].forEach((t) => b.addEventListener(t, () => (group = b.dataset.g)));
    ["pointerleave", "blur"].forEach((t) => b.addEventListener(t, () => (group = null)));
    b.addEventListener("click", () => (group = b.dataset.g));
  });

  let visible = true;
  new IntersectionObserver((entries) => (visible = entries[0].isIntersecting)).observe(canvas);
  addEventListener("resize", fit);
  fit();
  (function loop(t) {
    if (visible) {
      if (drag) tick();
      else if (!lab.still) tick();
      draw(t || performance.now());
    }
    requestAnimationFrame(loop);
  })();
})();
