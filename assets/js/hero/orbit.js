"use strict";
(() => {
  const stage = document.querySelector("#orbit");
  const canvas = stage.querySelector("canvas");
  const tip = stage.querySelector(".tip");
  const { nodes: NODES, links: LINKS } = lab.data();
  const COLOR = { me: "acc", projects: "acc", notes: "link", reading: "violet", research: "ok" };
  const DIR = { projects: [-1, 0.25, 0.3], notes: [1, 0.15, 0.35], reading: [0.15, -0.9, -0.5], research: [-0.15, 0.9, -0.3] };
  const rand = fx.random(11);

  const byId = Object.fromEntries(NODES.map((n) => [n.id, { ...n, kids: [] }]));
  LINKS.forEach(([a, b]) => byId[a].kids.push(byId[b]));
  const nodes = Object.values(byId);
  const links = LINKS.map(([a, b]) => [byId[a], byId[b]]);
  const unit = (v) => {
    const n = Math.hypot(...v) || 1;
    return v.map((k) => k / n);
  };
  const onSphere = (i, n) => {
    const y = 1 - (2 * (i + 0.5)) / n;
    const r = Math.sqrt(1 - y * y);
    return [Math.cos(i * 2.39996) * r, y, Math.sin(i * 2.39996) * r];
  };
  function place(node, at, out) {
    node.p = at;
    node.kids.forEach((kid, i) => {
      const dir = node.id === "me" ? unit(DIR[kid.g]) : unit(onSphere(i, node.kids.length).map((v, k) => v + out[k] * 0.9));
      const len = node.id === "me" ? 215 : node.level === 1 ? 108 : 55;
      place(
        kid,
        at.map((v, k) => v + dir[k] * len),
        dir
      );
    });
  }
  place(byId.me, [0, 0, 0], [0, 0, 1]);

  const dust = Array.from({ length: 700 }, () => unit([rand() - 0.5, rand() - 0.5, rand() - 0.5]).map((v) => v * (180 + rand() * 320)));
  const pulses = Array.from({ length: 90 }, () => ({ link: Math.floor(rand() * links.length), u: rand() }));

  let spin = 0;
  let tilt = -0.18;
  let angle = 0;
  let last = 0;
  let drag = null;
  let over = null;
  let glows = {};
  let pos = new Map();

  function project(p, view) {
    const x = p[0] * Math.cos(angle) - p[2] * Math.sin(angle);
    let z = p[0] * Math.sin(angle) + p[2] * Math.cos(angle);
    const y = p[1] * Math.cos(tilt) - z * Math.sin(tilt);
    z = p[1] * Math.sin(tilt) + z * Math.cos(tilt);
    const f = 700 / (700 + z);
    const s = view.small ? view.w / 790 : Math.min(view.w / 1450, view.h / 920);
    const cx = view.small ? view.w / 2 : view.w * 0.64;
    const cy = view.small ? view.h * 0.67 : view.h * 0.52;
    return [cx + x * f * s, cy + y * f * s, f, s];
  }

  function frame(ctx, view, t) {
    const c = view.c;
    if (!over && !drag && last) spin += (t - last) * 0.00009;
    last = t;
    angle = spin;
    ctx.clearRect(0, 0, view.w, view.h);
    ctx.fillStyle = c.soft;
    dust.forEach((p) => {
      const [x, y, f] = project(p, view);
      ctx.globalAlpha = Math.max(0, f - 0.65) * 0.6;
      ctx.fillRect(x, y, 1.4 * f, 1.4 * f);
    });
    pos = new Map(nodes.map((n) => [n, project(n.p, view)]));
    links.forEach(([a, b]) => {
      const [x0, y0, f0] = pos.get(a);
      const [x1, y1, f1] = pos.get(b);
      const hot = over && (a === over || b === over);
      ctx.strokeStyle = c[COLOR[b.g]];
      ctx.globalAlpha = hot ? 1 : Math.min(0.55, Math.max(0.06, (f0 + f1) / 2 - 0.68));
      ctx.lineWidth = hot ? 1.8 : 0.9;
      ctx.beginPath();
      ctx.moveTo(x0, y0);
      ctx.lineTo(x1, y1);
      ctx.stroke();
    });
    ctx.fillStyle = c.ink;
    pulses.forEach((p) => {
      p.u += 0.007;
      if (p.u > 1) {
        p.u = 0;
        p.link = Math.floor(rand() * links.length);
      }
      const [a, b] = links[p.link];
      const [x, y, f] = project(
        a.p.map((v, k) => v + (b.p[k] - v) * p.u),
        view
      );
      ctx.globalAlpha = Math.sin(Math.PI * p.u) * Math.min(1, f - 0.4);
      ctx.beginPath();
      ctx.arc(x, y, 1.7 * f, 0, Math.PI * 2);
      ctx.fill();
    });
    [...nodes]
      .sort((a, b) => pos.get(a)[2] - pos.get(b)[2])
      .forEach((n) => {
        const [x, y, f, s] = pos.get(n);
        const r = (n.id === "me" ? 9 : n.r) * f * Math.max(s, 0.65) * (n === over ? 1.6 : 1);
        ctx.globalAlpha = Math.min(1, Math.max(0.25, f - 0.3)) * (c.light ? 0.15 : 0.5);
        ctx.drawImage(glows[COLOR[n.g]], x - r * 3, y - r * 3, r * 6, r * 6);
        ctx.globalAlpha = Math.min(1, Math.max(0.3, f - 0.25));
        ctx.fillStyle = c[COLOR[n.g]];
        ctx.beginPath();
        ctx.arc(x, y, r, 0, Math.PI * 2);
        if (n.id === "me") {
          ctx.strokeStyle = c.acc;
          ctx.lineWidth = 2.5;
          ctx.stroke();
        } else ctx.fill();
      });
    ctx.textAlign = "center";
    ctx.lineJoin = "round";
    ctx.font = '600 15px "Source Sans 3", sans-serif';
    nodes
      .filter((n) => n.level === 1)
      .forEach((n) => {
        const [x, y, f] = pos.get(n);
        ctx.globalAlpha = Math.min(1, Math.max(0.45, f - 0.2));
        ctx.lineWidth = 4;
        ctx.strokeStyle = c.banner;
        ctx.strokeText(n.label, x, y - n.r * f - 9);
        ctx.fillStyle = c.ink;
        ctx.fillText(n.label, x, y - n.r * f - 9);
      });
    ctx.globalAlpha = 1;
    fx.tip(tip, over, over && pos.get(over)[0], over && pos.get(over)[1], view.w);
  }

  const scene = fx.mount(canvas, {
    resize: (view) => {
      glows = Object.fromEntries(["acc", "link", "violet", "ok"].map((k) => [k, fx.glow(view.c[k], 32)]));
    },
    frame,
  });
  const view = scene.view;
  function nearest() {
    let best = null;
    let dist = 12;
    pos.forEach(([x, y], n) => {
      const d = Math.hypot(view.mx - x, view.my - y) - n.r;
      if (n.url && d < dist) {
        dist = d;
        best = n;
      }
    });
    return best;
  }
  canvas.addEventListener("pointerdown", (e) => {
    over = nearest();
    drag = { x: e.clientX, y: e.clientY, moved: 0 };
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener("pointermove", (e) => {
    if (!drag) {
      over = nearest();
      canvas.style.cursor = over ? "pointer" : "grab";
    } else {
      const dx = e.clientX - drag.x;
      const dy = e.clientY - drag.y;
      spin += dx * 0.006;
      tilt = Math.max(-0.9, Math.min(0.9, tilt + dy * 0.004));
      drag = { x: e.clientX, y: e.clientY, moved: drag.moved + Math.abs(dx) + Math.abs(dy) };
    }
    scene.redraw();
  });
  canvas.addEventListener("pointerup", () => {
    if (drag && drag.moved < 5 && over) lab.go(over.url);
    drag = null;
  });
  canvas.addEventListener("pointercancel", () => (drag = null));
  canvas.addEventListener("pointerleave", () => {
    if (!drag) over = null;
  });
})();
