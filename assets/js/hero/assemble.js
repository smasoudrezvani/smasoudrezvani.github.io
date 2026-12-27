"use strict";
(() => {
  const stage = document.querySelector("#assemble");
  const canvas = stage.querySelector("canvas");
  const tip = stage.querySelector(".tip");
  const { nodes: NODES, links: LINKS } = lab.data();
  const buttons = [...stage.querySelectorAll("[data-mode]")];
  const COLOR = { me: "acc", projects: "acc", notes: "link", reading: "violet", research: "ok" };
  const ANCHOR = { projects: [-330, 20], notes: [330, 0], reading: [-20, -150], research: [30, 170] };

  /* Settle the map once with a small force layout. */
  const rand = fx.random(7);
  const nodes = NODES.map((n) => ({
    ...n,
    x: (ANCHOR[n.g] || [0, 0])[0] + rand() * 80 - 40,
    y: (ANCHOR[n.g] || [0, 0])[1] + rand() * 80 - 40,
    vx: 0,
    vy: 0,
  }));
  const byId = Object.fromEntries(nodes.map((n) => [n.id, n]));
  const links = LINKS.map(([a, b]) => [byId[a], byId[b]]);
  byId.me.x = byId.me.y = 0;
  for (let step = 0; step < 450; step++) {
    nodes.forEach((a, i) =>
      nodes.slice(i + 1).forEach((b) => {
        const dx = b.x - a.x || 0.1;
        const dy = b.y - a.y || 0.1;
        const d2 = Math.max(dx * dx + dy * dy, 60);
        if (d2 > 40000) return;
        const f = (a.level < 2 && b.level < 2 ? 2600 : 260) / d2 / Math.sqrt(d2);
        a.vx -= dx * f;
        a.vy -= dy * f;
        b.vx += dx * f;
        b.vy += dy * f;
      })
    );
    links.forEach(([a, b]) => {
      const d = Math.hypot(b.x - a.x, b.y - a.y) || 1;
      const f = ((d - (b.level === 1 ? 170 : b.level === 2 ? 68 : 26)) * 0.02) / d;
      a.vx += (b.x - a.x) * f;
      a.vy += (b.y - a.y) * f;
      b.vx -= (b.x - a.x) * f;
      b.vy -= (b.y - a.y) * f;
    });
    nodes.forEach((n) => {
      if (n.id === "me") {
        n.vx = n.vy = 0;
        return;
      }
      if (n.level === 1) {
        n.vx += (ANCHOR[n.g][0] - n.x) * 0.03;
        n.vy += (ANCHOR[n.g][1] - n.y) * 0.03;
      }
      n.vx *= 0.82;
      n.vy *= 0.82;
      n.x += n.vx;
      n.y += n.vy;
    });
  }

  let dots = [];
  let mode = "name";
  let touched = false;
  let shown = 0;
  let over = null;
  let born = null;

  function namePoints(view) {
    const off = document.createElement("canvas");
    off.width = view.w;
    off.height = view.h;
    const g = off.getContext("2d");
    const lines = view.small ? byId.me.label.split(" ") : [byId.me.label];
    const size = view.small ? view.w * 0.23 : Math.min(view.w * 0.115, 150);
    g.font = `700 ${size}px "Source Sans 3", sans-serif`;
    g.textAlign = "center";
    g.textBaseline = "middle";
    lines.forEach((line, i) => g.fillText(line, view.w / 2, view.h * 0.42 + (i - (lines.length - 1) / 2) * size * 1.05));
    const alpha = g.getImageData(0, 0, view.w, view.h).data;
    const gap = view.small ? 4 : 5;
    const points = [];
    for (let y = 0; y < view.h; y += gap) {
      for (let x = 0; x < view.w; x += gap) {
        if (alpha[(y * view.w + x) * 4 + 3] > 128) points.push([x + rand() * 2 - 1, y + rand() * 2 - 1]);
      }
    }
    for (let i = points.length - 1; i > 0; i--) {
      const j = Math.floor(rand() * (i + 1));
      [points[i], points[j]] = [points[j], points[i]];
    }
    return points.slice(0, 2600);
  }

  function build(view) {
    const points = namePoints(view);
    const xs = nodes.map((n) => (view.small ? n.y : n.x));
    const ys = nodes.map((n) => (view.small ? n.x : n.y));
    const midX = (Math.max(...xs) + Math.min(...xs)) / 2;
    const midY = (Math.max(...ys) + Math.min(...ys)) / 2;
    const s = Math.min((view.w - 40) / (Math.max(...xs) - Math.min(...xs)), (view.h - 240) / (Math.max(...ys) - Math.min(...ys)), 1.4);
    nodes.forEach((n, i) => {
      n.sx = view.w / 2 + (xs[i] - midX) * s;
      n.sy = (view.h - 150) / 2 + 8 + (ys[i] - midY) * s;
    });
    const old = dots;
    dots = points.map((home, i) => {
      const node = i < nodes.length ? nodes[i] : null;
      const near = node || nodes[Math.floor(rand() * nodes.length)];
      const a = rand() * Math.PI * 2;
      const d = node ? 0 : 4 + rand() * rand() * 34;
      return {
        node,
        near,
        home,
        map: [near.sx + Math.cos(a) * d, near.sy + Math.sin(a) * d],
        x: old[i] ? old[i].x : rand() * view.w,
        y: old[i] ? old[i].y : rand() * view.h,
        vx: 0,
        vy: 0,
        phase: rand() * Math.PI * 2,
      };
    });
  }

  function setMode(next) {
    mode = next;
    buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.mode === mode)));
  }

  function frame(ctx, view, t) {
    const c = view.c;
    if (born === null) born = t;
    if (!touched && mode === "name" && t - born > 4200) setMode("map");
    shown += ((mode === "map" ? 1 : 0) - shown) * 0.05;
    if (lab.still) shown = 1;
    ctx.clearRect(0, 0, view.w, view.h);

    /* Links drawn as three slowly waving strands. */
    ctx.lineWidth = 0.7;
    links.forEach(([a, b], i) => {
      const hot = over && (a === over || b === over);
      ctx.strokeStyle = c[COLOR[b.g]];
      ctx.globalAlpha = shown * shown * (hot ? 0.95 : 0.2);
      for (let k = -1; k <= 1; k++) {
        const bend = Math.sin(t * 0.0011 + i + k * 1.7) * (b.level === 3 ? 5 : 16) + k * 4;
        const len = Math.hypot(b.sx - a.sx, b.sy - a.sy) || 1;
        ctx.beginPath();
        ctx.moveTo(a.sx, a.sy);
        ctx.quadraticCurveTo((a.sx + b.sx) / 2 - ((b.sy - a.sy) / len) * bend, (a.sy + b.sy) / 2 + ((b.sx - a.sx) / len) * bend, b.sx, b.sy);
        ctx.stroke();
      }
    });

    dots.forEach((p) => {
      const target = mode === "map" ? p.map : p.home;
      if (lab.still) [p.x, p.y] = p.map;
      else {
        const drift = mode === "map" && !p.node ? 3 : 1;
        p.vx += (target[0] + Math.cos(t * 0.0012 + p.phase) * drift - p.x) * 0.014;
        p.vy += (target[1] + Math.sin(t * 0.0015 + p.phase) * drift - p.y) * 0.014;
        const dx = p.x - view.mx;
        const dy = p.y - view.my;
        const d = Math.hypot(dx, dy);
        if (d < 70 && d > 0 && !(mode === "map" && p.node)) {
          p.vx += (dx / d) * (70 - d) * 0.04;
          p.vy += (dy / d) * (70 - d) * 0.04;
        }
        p.vx *= 0.85;
        p.vy *= 0.85;
        p.x += p.vx;
        p.y += p.vy;
      }
      const group = COLOR[p.near.g];
      const mix = p.home[0] / view.w;
      ctx.fillStyle = shown > 0.5 ? c[group] : mix < 0.4 ? c.acc : mix < 0.62 ? c.ink : c.link;
      const big = p.node ? (p.node.id === "me" ? 7 : p.node.r) : 1.1;
      const r = p.node ? 1.6 + (big - 1.6) * shown * (p.node === over ? 1.5 : 1) : 1.6 - 0.5 * shown;
      ctx.globalAlpha = p.node ? 1 : 0.95 - 0.5 * shown;
      ctx.beginPath();
      ctx.arc(p.x, p.y, r, 0, Math.PI * 2);
      ctx.fill();
    });

    ctx.textAlign = "center";
    ctx.lineJoin = "round";
    ctx.font = '600 15px "Source Sans 3", sans-serif';
    nodes
      .filter((n) => n.level === 1)
      .forEach((n) => {
        ctx.globalAlpha = shown * shown;
        ctx.lineWidth = 4;
        ctx.strokeStyle = c.banner;
        ctx.strokeText(n.label, n.sx, n.sy - n.r - 9);
        ctx.fillStyle = c.ink;
        ctx.fillText(n.label, n.sx, n.sy - n.r - 9);
      });
    ctx.globalAlpha = 1;
    fx.tip(tip, over, over && over.sx, over && over.sy, view.w);
  }

  const nearest = (view) => {
    if (mode !== "map") return null;
    let best = null;
    let dist = 12;
    nodes.forEach((n) => {
      const d = Math.hypot(view.mx - n.sx, view.my - n.sy) - n.r;
      if (n.url && d < dist) {
        dist = d;
        best = n;
      }
    });
    return best;
  };

  document.fonts.load('700 80px "Source Sans 3"').finally(() => {
    if (lab.still) setMode("map");
    const scene = fx.mount(canvas, { resize: build, frame });
    canvas.addEventListener("pointermove", () => {
      over = nearest(scene.view);
      canvas.style.cursor = over ? "pointer" : "default";
      scene.redraw();
    });
    canvas.addEventListener("click", () => lab.go(nearest(scene.view)?.url));
    canvas.addEventListener("pointerleave", () => (over = null));
    buttons.forEach((b) =>
      b.addEventListener("click", () => {
        touched = true;
        setMode(b.dataset.mode);
      })
    );
  });
})();
