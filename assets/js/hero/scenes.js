"use strict";
(() => {
  const stage = document.querySelector("#scene");
  const canvas = stage.querySelector("canvas");
  const tip = stage.querySelector(".tip");
  const rand = fx.random(31);

  /* Reinforcement learning: real value iteration on a grid world. */
  const rl = {
    init(view) {
      this.cols = view.small ? 11 : 24;
      this.rows = view.small ? 13 : 11;
      this.cw = view.w / this.cols;
      this.top = view.small ? view.h * 0.42 : 0;
      this.ch = (view.h - this.top) / this.rows;
      this.goal = [this.cols - 3, 2];
      this.wall = new Set();
      for (let y = 0; y < this.rows - 3; y++) this.wall.add(`${Math.floor(this.cols * 0.72)},${y + 1}`);
      for (let x = Math.floor(this.cols * 0.45); x < this.cols * 0.62; x++) this.wall.add(`${x},${this.rows - 4}`);
      this.reset();
    },
    reset() {
      this.V = Array.from({ length: this.rows }, () => Array(this.cols).fill(0));
      this.V[this.goal[1]][this.goal[0]] = 1;
      this.tick = 0;
      this.agent = [Math.floor(this.cols * 0.5), this.rows - 2];
      if (lab.still) for (let i = 0; i < 80; i++) this.sweep();
    },
    around(x, y) {
      return [
        [1, 0],
        [0, 1],
        [-1, 0],
        [0, -1],
      ]
        .map(([dx, dy]) => [x + dx, y + dy])
        .filter(([a, b]) => a >= 0 && b >= 0 && a < this.cols && b < this.rows && !this.wall.has(`${a},${b}`));
    },
    best(x, y) {
      return this.around(x, y).reduce((m, [a, b]) => (this.V[b][a] > this.V[m[1]][m[0]] ? [a, b] : m), [x, y]);
    },
    sweep() {
      this.V = this.V.map((row, y) =>
        row.map((v, x) => {
          if (x === this.goal[0] && y === this.goal[1]) return 1;
          if (this.wall.has(`${x},${y}`)) return 0;
          return 0.93 * Math.max(0, ...this.around(x, y).map(([a, b]) => this.V[b][a]));
        })
      );
    },
    frame(ctx, view) {
      this.tick++;
      if (this.tick % 7 === 0) this.sweep();
      if (this.tick % 9 === 0) {
        const next = this.best(...this.agent);
        const done = next[0] === this.goal[0] && next[1] === this.goal[1];
        this.agent = done ? [Math.floor(rand() * this.cols), this.rows - 1 - Math.floor(rand() * 2)] : next;
      }
      const c = view.c;
      this.V.forEach((row, y) =>
        row.forEach((v, x) => {
          const cx = x * this.cw;
          const cy = this.top + y * this.ch;
          ctx.globalAlpha = 0.55 * v;
          ctx.fillStyle = c.acc;
          ctx.fillRect(cx + 1, cy + 1, this.cw - 2, this.ch - 2);
          ctx.globalAlpha = 0.5;
          if (this.wall.has(`${x},${y}`)) {
            ctx.fillStyle = c.soft;
            ctx.fillRect(cx + 3, cy + 3, this.cw - 6, this.ch - 6);
            return;
          }
          ctx.strokeStyle = c.line;
          ctx.strokeRect(cx + 0.5, cy + 0.5, this.cw - 1, this.ch - 1);
          const [a, b] = this.best(x, y);
          if (v <= 0 || v === 1) return;
          const angle = Math.atan2(b - y, a - x);
          const mx = cx + this.cw / 2;
          const my = cy + this.ch / 2;
          ctx.strokeStyle = c.ink;
          ctx.globalAlpha = 0.45;
          ctx.beginPath();
          [2.5, 0, -2.5].forEach((d, i) => {
            const r = d ? 6 : 6;
            const px = mx + Math.cos(angle + d) * r;
            const py = my + Math.sin(angle + d) * r;
            if (i) ctx.lineTo(px, py);
            else ctx.moveTo(px, py);
          });
          ctx.stroke();
        })
      );
      ctx.globalAlpha = 1;
      ctx.fillStyle = c.ok;
      ctx.fillRect(this.goal[0] * this.cw + 3, this.top + this.goal[1] * this.ch + 3, this.cw - 6, this.ch - 6);
      ctx.fillStyle = c.link;
      ctx.beginPath();
      ctx.arc((this.agent[0] + 0.5) * this.cw, this.top + (this.agent[1] + 0.5) * this.ch, 7, 0, Math.PI * 2);
      ctx.fill();
    },
    click(view) {
      const x = Math.floor(view.mx / this.cw);
      const y = Math.floor((view.my - this.top) / this.ch);
      if (y < 0) return;
      const key = `${x},${y}`;
      if (!this.wall.delete(key)) this.wall.add(key);
      this.reset();
    },
  };

  /* Game theory: replicator dynamics of rock-paper-scissors around its mixed equilibrium. */
  const flux = (x) => {
    const pay = [x[2] - x[1], x[0] - x[2], x[1] - x[0]];
    const mean = x.reduce((s, v, i) => s + v * pay[i], 0);
    return x.map((v, i) => v * (pay[i] - mean));
  };
  const rk4 = (x, h) => {
    const at = (k, m) => x.map((v, i) => v + k[i] * m);
    const k1 = flux(x);
    const k2 = flux(at(k1, h / 2));
    const k3 = flux(at(k2, h / 2));
    const k4 = flux(at(k3, h));
    return x.map((v, i) => v + (h / 6) * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]));
  };
  const game = {
    init(view) {
      const side = view.small ? view.w * 0.82 : Math.min(view.w * 0.46, view.h * 0.86);
      const cx = view.small ? view.w / 2 : view.w * 0.68;
      const cy = view.small ? view.h * 0.74 : view.h * 0.6;
      const tall = side * 0.866;
      this.corner = [
        [cx, cy - (tall * 2) / 3],
        [cx - side / 2, cy + tall / 3],
        [cx + side / 2, cy + tall / 3],
      ];
      this.pop = Array.from({ length: 46 }, () => {
        const a = [rand() + 0.03, rand() + 0.03, rand() + 0.03];
        const sum = a[0] + a[1] + a[2];
        return { x: a.map((v) => v / sum), tail: [] };
      });
      if (lab.still) for (let i = 0; i < 90; i++) this.move();
    },
    screen(x) {
      return [0, 1].map((k) => x[0] * this.corner[0][k] + x[1] * this.corner[1][k] + x[2] * this.corner[2][k]);
    },
    move() {
      this.pop.forEach((p) => {
        p.x = rk4(p.x, 0.035);
        p.tail.push(this.screen(p.x));
        if (p.tail.length > 55) p.tail.shift();
      });
    },
    frame(ctx, view) {
      this.move();
      const c = view.c;
      ctx.strokeStyle = c.soft;
      ctx.lineWidth = 1;
      ctx.globalAlpha = 0.6;
      ctx.beginPath();
      this.corner.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
      ctx.closePath();
      ctx.stroke();
      ctx.font = '600 14px "Source Sans 3", sans-serif';
      ctx.fillStyle = c.ink;
      ctx.textAlign = "center";
      ["Rock", "Paper", "Scissors"].forEach((name, i) => ctx.fillText(name, this.corner[i][0], this.corner[i][1] + (i ? 18 : -8)));
      this.pop.forEach((p, n) => {
        const color = [c.acc, c.link, c.violet][n % 3];
        ctx.strokeStyle = color;
        for (let i = 1; i < p.tail.length; i++) {
          ctx.globalAlpha = (i / p.tail.length) * 0.7;
          ctx.beginPath();
          ctx.moveTo(...p.tail[i - 1]);
          ctx.lineTo(...p.tail[i]);
          ctx.stroke();
        }
      });
      ctx.globalAlpha = 1;
      const [nx, ny] = this.screen([1 / 3, 1 / 3, 1 / 3]);
      ctx.strokeStyle = c.ink;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(nx, ny, 7, 0, Math.PI * 2);
      ctx.stroke();
      ctx.fillText("Nash equilibrium", nx, ny + 24);
    },
    click(view) {
      const [a, b, d] = this.corner;
      const den = (b[1] - d[1]) * (a[0] - d[0]) + (d[0] - b[0]) * (a[1] - d[1]);
      const u = ((b[1] - d[1]) * (view.mx - d[0]) + (d[0] - b[0]) * (view.my - d[1])) / den;
      const v = ((d[1] - a[1]) * (view.mx - d[0]) + (a[0] - d[0]) * (view.my - d[1])) / den;
      if (u > 0 && v > 0 && u + v < 1) this.pop.push({ x: [u, v, 1 - u - v], tail: [] });
    },
  };

  /* Data systems: a schematic leader and four followers copying its log. */
  const ddia = {
    init(view) {
      const cx = view.small ? view.w / 2 : view.w * 0.68;
      const cy = view.small ? view.h * 0.72 : view.h * 0.52;
      const r = view.small ? view.w * 0.32 : Math.min(view.h * 0.34, 190);
      this.client = view.small ? [20, view.h * 0.5] : [view.w * 0.4, view.h * 0.86];
      this.nodes = Array.from({ length: 5 }, (_, i) => ({
        x: cx + Math.cos(-Math.PI / 2 + (i * 2 * Math.PI) / 5) * r,
        y: cy + Math.sin(-Math.PI / 2 + (i * 2 * Math.PI) / 5) * r,
        log: 0,
        down: 0,
      }));
      this.leader = 0;
      this.packets = [];
      this.tick = 0;
      this.wait = 0;
      if (lab.still) this.nodes.forEach((n, i) => (n.log = 7 - (i % 3)));
    },
    send(from, to, speed, done) {
      this.packets.push({ from, to, u: 0, speed, done });
    },
    frame(ctx, view) {
      const c = view.c;
      const lead = this.nodes[this.leader];
      this.tick++;
      this.nodes.forEach((n) => (n.down = Math.max(0, n.down - 1)));
      if (lead.down) {
        if (++this.wait > 80) {
          const up = this.nodes.map((n, i) => ({ n, i })).filter(({ n }) => !n.down);
          if (up.length) this.leader = up.reduce((m, q) => (q.n.log > m.n.log ? q : m)).i;
          this.wait = 0;
        }
      } else if (this.tick % 55 === 0) {
        this.send(this.client, [lead.x, lead.y], 0.03, () => {
          if (lead.down) return;
          lead.log++;
          this.nodes.forEach((f) => {
            if (f !== lead && !f.down) this.send([lead.x, lead.y], [f.x, f.y], 0.008 + rand() * 0.018, () => (f.log = lead.log));
          });
        });
      }
      ctx.lineWidth = 1;
      ctx.strokeStyle = c.line;
      this.nodes.forEach((n) => {
        if (n === this.nodes[this.leader]) return;
        ctx.beginPath();
        ctx.moveTo(this.nodes[this.leader].x, this.nodes[this.leader].y);
        ctx.lineTo(n.x, n.y);
        ctx.stroke();
      });
      const arrived = [];
      this.packets = this.packets.filter((p) => {
        p.u += p.speed;
        ctx.fillStyle = c.link;
        ctx.beginPath();
        ctx.arc(p.from[0] + (p.to[0] - p.from[0]) * p.u, p.from[1] + (p.to[1] - p.from[1]) * p.u, 4, 0, Math.PI * 2);
        ctx.fill();
        if (p.u < 1) return true;
        arrived.push(p);
        return false;
      });
      arrived.forEach((p) => p.done()); /* may send new packets */
      ctx.textAlign = "center";
      ctx.font = '600 14px "Source Sans 3", sans-serif';
      this.nodes.forEach((n, i) => {
        const leading = i === this.leader && !n.down;
        ctx.fillStyle = c.banner;
        ctx.strokeStyle = n.down ? c.soft : leading ? c.acc : c.link;
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.arc(n.x, n.y, 26, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = n.down ? c.soft : c.ink;
        ctx.fillText(n.down ? "down" : String(n.log), n.x, n.y + 5);
        ctx.fillText(leading ? "leader" : "follower", n.x, n.y - 34);
        ctx.fillStyle = leading ? c.acc : c.link;
        for (let k = 0; k < (n.log ? ((n.log - 1) % 12) + 1 : 0); k++) ctx.fillRect(n.x - 30 + k * 5, n.y + 32, 4, 9);
      });
    },
    click(view) {
      const hit = this.nodes.find((n) => Math.hypot(view.mx - n.x, view.my - n.y) < 30);
      if (hit) hit.down = 420;
    },
  };

  /* Reading list: every paper in the list, grouped by its category. */
  const reading = {
    init(view) {
      const PAPERS = lab.data().papers;
      const groups = [...new Set(PAPERS.map((p) => p.category))].sort(
        (a, b) => PAPERS.filter((p) => p.category === b).length - PAPERS.filter((p) => p.category === a).length
      );
      const cols = view.small ? 3 : 4;
      const left = view.small ? 0 : view.w / 2 - 40; /* right of the title */
      const top = view.small ? view.h * 0.5 : view.h * 0.08;
      const gw = (view.w - left) / cols;
      const gh = (view.h - top) / Math.ceil(groups.length / cols);
      const seed = fx.random(3);
      this.heads = groups.map((name, i) => ({ name, x: left + gw * ((i % cols) + 0.5), y: top + gh * (Math.floor(i / cols) + 0.5) }));
      this.stars = PAPERS.map((p) => {
        const head = this.heads.find((h) => h.name === p.category);
        const a = seed() * Math.PI * 2;
        const d = Math.sqrt(seed()) * Math.min(gw, gh) * 0.42;
        return { label: p.title, head, x: head.x + Math.cos(a) * d, y: head.y + Math.sin(a) * d, phase: seed() * 6.3 };
      });
    },
    frame(ctx, view, t) {
      const c = view.c;
      let over = null;
      const at = this.stars.map((s) => {
        const x = s.x + Math.cos(t * 0.0006 + s.phase) * 5;
        const y = s.y + Math.sin(t * 0.0008 + s.phase) * 5;
        if (Math.hypot(view.mx - x, view.my - y) < 11) over = { label: s.label, x, y };
        return [s, x, y];
      });
      at.forEach(([s, x, y]) => {
        ctx.strokeStyle = c.violet;
        ctx.globalAlpha = 0.18;
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.lineTo(s.head.x, s.head.y);
        ctx.stroke();
        ctx.globalAlpha = 0.65 + 0.35 * Math.sin(t * 0.002 + s.phase);
        ctx.fillStyle = c.violet;
        ctx.beginPath();
        ctx.arc(x, y, 3.6, 0, Math.PI * 2);
        ctx.fill();
      });
      ctx.globalAlpha = 1;
      ctx.textAlign = "center";
      ctx.font = '600 14px "Source Sans 3", sans-serif';
      ctx.fillStyle = c.ink;
      this.heads.forEach((h) => ctx.fillText(h.name, h.x, h.y + 4));
      fx.tip(tip, over, over && over.x, over && over.y, view.w);
    },
    click() {},
  };

  /* Text drawn small enough to fit a given width. */
  const label = (ctx, text, x, y, width, size, weight = 600) => {
    ctx.font = `${weight} ${size}px "Source Sans 3", sans-serif`;
    const real = ctx.measureText(text).width;
    if (real > width) ctx.font = `${weight} ${(size * width) / real}px "Source Sans 3", sans-serif`;
    ctx.fillText(text, x, y);
  };

  /* Blog: an open book. Each turn of a page lets out the terms of one series. */
  const blog = {
    init(view) {
      this.series = lab.data().blog;
      this.cx = view.small ? view.w / 2 : view.w / 2 + Math.min(view.w / 4, 330);
      this.base = view.small ? view.h - 74 : view.h - 100;
      this.half = view.small ? view.w * 0.34 : Math.min(view.w * 0.16, 200);
      this.top = view.small ? view.h * 0.45 : 44;
      this.turn = 0;
      this.age = lab.still ? 150 : 0;
    },
    colour(c, i) {
      return [c.acc, c.violet, c.ok, c.link][i % 4];
    },
    page(ctx, side, lift, colour, c) {
      const { cx, base, half } = this;
      const x = cx + Math.cos(lift) * half * side;
      const y = base - 16 - Math.sin(lift) * half * 0.8;
      ctx.beginPath();
      ctx.moveTo(cx, base);
      ctx.quadraticCurveTo((cx + x) / 2, (base + y) / 2 - 28, x, y);
      ctx.lineTo(x, y + 30);
      ctx.quadraticCurveTo((cx + x) / 2, (base + y) / 2 + 4, cx, base + 30);
      ctx.closePath();
      ctx.fillStyle = c.banner;
      ctx.fill();
      ctx.strokeStyle = colour;
      ctx.stroke();
    },
    frame(ctx, view) {
      const c = view.c;
      if (++this.age > 330) {
        this.age = 0;
        this.turn = (this.turn + 1) % this.series.length;
      }
      const now = this.series[this.turn];
      const colour = this.colour(c, this.turn);
      const { cx, base, half } = this;
      ctx.lineWidth = 1.2;
      for (let k = 3; k >= 0; k--) {
        ctx.globalAlpha = 0.25 + 0.18 * (3 - k);
        this.page(ctx, -1, 0.04 + k * 0.05, c.soft, c);
        this.page(ctx, 1, 0.04 + k * 0.05, c.soft, c);
      }
      ctx.globalAlpha = 1;
      if (this.age < 70 && !lab.still) {
        const u = this.age / 70;
        this.page(ctx, 1, Math.PI * (u * u * (3 - 2 * u)), colour, c);
      }
      ctx.textAlign = "center";
      this.spots = [];
      const rise = base - 70 - this.top;
      const spread = view.small ? view.w * 0.27 : half * 1.05;
      now.words.forEach((word, i) => {
        const u = Math.min(1, Math.max(0, (this.age - 25 - i * 14) / 80));
        if (!u) return;
        const ease = 1 - (1 - u) ** 3;
        const tx = cx + (i % 2 ? 1 : -1) * spread * (0.45 + 0.4 * ((i % 3) / 3));
        const ty = this.top + rise * (i / now.words.length);
        const x = cx + (tx - cx) * ease;
        const y = base - 20 + (ty - base + 20) * ease + Math.sin(this.age * 0.03 + i) * 3;
        const fade = this.age > 300 ? (330 - this.age) / 30 : 1;
        ctx.globalAlpha = 0.3 * u * fade;
        ctx.strokeStyle = colour;
        ctx.beginPath();
        ctx.moveTo(cx, base);
        ctx.quadraticCurveTo(cx, y, x, y + 8);
        ctx.stroke();
        ctx.globalAlpha = u * fade;
        ctx.fillStyle = c.ink;
        label(ctx, word, x, y, view.w * 0.42, view.small ? 14 : 18);
        this.spots.push({ x, y, url: now.url });
      });
      ctx.globalAlpha = 1;
      const step = view.small ? view.w / this.series.length : Math.min(150, (view.w / 2 - 20) / this.series.length);
      this.marks = this.series.map((s, i) => ({ x: cx + (i - (this.series.length - 1) / 2) * step, y: base + 58, url: s.url }));
      this.marks.forEach((m, i) => {
        ctx.fillStyle = this.colour(c, i);
        ctx.globalAlpha = i === this.turn ? 1 : 0.45;
        ctx.fillRect(m.x - step * 0.4, m.y - 18, step * 0.8, 3);
        label(ctx, this.series[i].short, m.x, m.y, step * 0.94, 14);
      });
      ctx.globalAlpha = 1;
    },
    click(view) {
      const hit = [...this.marks, ...this.spots].find((p) => Math.abs(view.mx - p.x) < 60 && Math.abs(view.my - p.y + 5) < 14);
      if (hit) lab.go(hit.url);
    },
  };

  /* Projects: one small working picture per project. Numbers are the ones on the project pages. */
  const panels = {
    "text2sql-grpo"(ctx, b, t, c) {
      const rows = [
        ["base", 36.0, c.soft],
        ["SFT", 52.8, c.link],
        ["GRPO", 54.6, c.acc],
      ];
      rows.forEach(([name, value, colour], i) => {
        const y = b.y + (b.h / 3) * i + 4;
        const u = Math.min(1, Math.max(0, t * 3 - i * 0.6));
        const len = (b.w - 92) * (value / 60) * (1 - (1 - u) ** 3);
        ctx.fillStyle = c.ink;
        ctx.textAlign = "left";
        label(ctx, name, b.x, y + 11, 40, 12);
        ctx.fillStyle = colour;
        ctx.fillRect(b.x + 42, y, len, Math.min(14, b.h / 4));
        ctx.fillStyle = c.ink;
        if (u === 1) label(ctx, value.toFixed(1) + "%", b.x + 48 + len, y + 11, 44, 12);
      });
    },
    muon(ctx, b, t, c) {
      ctx.beginPath();
      ctx.rect(b.x - 4, b.y - 4, b.w + 8, b.h + 8);
      ctx.clip();
      const cx = b.x + b.w * 0.74;
      const cy = b.y + b.h * 0.64;
      ctx.strokeStyle = c.line;
      [1, 0.72, 0.46, 0.22].forEach((s) => {
        ctx.beginPath();
        ctx.ellipse(cx, cy, b.w * 0.6 * s, b.h * 0.42 * s, -0.25, 0, Math.PI * 2);
        ctx.stroke();
      });
      const u = Math.min(1, t * 1.6);
      [
        [c.acc, (s) => [b.x + 6 + (cx - b.x - 6) * s, b.y + 6 + (cy - b.y - 6) * s ** 1.5]],
        [c.ink, (s) => [b.x + 6 + (cx - b.x - 6) * s ** 1.4, b.y + 6 + (cy - b.y - 6) * s + Math.sin(s * 19) * (1 - s) * b.h * 0.2]],
      ].forEach(([colour, at], i) => {
        ctx.strokeStyle = ctx.fillStyle = colour;
        ctx.lineWidth = 2;
        ctx.beginPath();
        for (let s = 0; s <= u * (i ? 0.88 : 1); s += 0.02) ctx.lineTo(...at(s));
        ctx.stroke();
        ctx.beginPath();
        ctx.arc(...at(u * (i ? 0.88 : 1)), 4, 0, Math.PI * 2);
        ctx.fill();
        ctx.textAlign = "right";
        label(ctx, ["Muon", "AdamW"][i], b.x + b.w, b.y + 12 + i * 15, 60, 12);
      });
      ctx.lineWidth = 1;
    },
    "mind-ltr"(ctx, b, t, c) {
      const relevant = [false, true, false, true, false, true];
      const after = [3, 0, 4, 1, 5, 2];
      const u = Math.min(1, Math.max(0, t * 2.5 - 0.6));
      const ease = u * u * (3 - 2 * u);
      const step = b.h / relevant.length;
      relevant.forEach((good, i) => {
        const y = b.y + step * (i + (after[i] - i) * ease);
        ctx.fillStyle = good ? c.ok : c.soft;
        ctx.globalAlpha = good ? 1 : 0.45;
        ctx.fillRect(b.x + 6 * Math.sin(Math.PI * ease) * (good ? -1 : 1), y, b.w * (good ? 0.58 : 0.46), step - 4);
      });
      ctx.globalAlpha = 1;
      ctx.fillStyle = c.ink;
      ctx.textAlign = "right";
      label(ctx, u < 1 ? "0.745" : "0.802", b.x + b.w, b.y + b.h * 0.45, b.w * 0.36, 20);
      label(ctx, "synthetic NDCG@10", b.x + b.w, b.y + b.h * 0.45 + 16, b.w * 0.38, 11, 400);
    },
    "ticket-triage"(ctx, b, t, c) {
      const u = (t * 2.2) % 1;
      const mid = b.y + b.h * 0.45;
      ctx.fillStyle = c.soft;
      [0.3, 0.26, 0.31, 0.2].forEach((w, i) => ctx.fillRect(b.x, mid - 22 + i * 12, b.w * w, 4));
      ctx.fillStyle = c.violet;
      for (let i = 0; i < 4; i++) {
        const s = Math.min(1, Math.max(0, u * 1.8 - i * 0.12));
        ctx.beginPath();
        ctx.arc(b.x + b.w * (0.34 + 0.14 * s), mid - 20 + i * 12 + (i - 1.5) * -8 * s, 3, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.textAlign = "left";
      ctx.fillStyle = c.ink;
      const lines = ["{", '  "category": "billing",', '  "priority": "high"', "}"];
      lines.forEach((line, i) => label(ctx, line, b.x + b.w * 0.53, mid - 20 + i * 15, b.w * 0.47, 12, 400));
      ctx.fillStyle = c.violet;
      label(ctx, "0.75% of weights trained", b.x, b.y + b.h - 2, b.w, 12);
    },
  };
  const projects = {
    init(view) {
      this.list = lab.data().projects;
      const left = view.small ? 10 : view.w / 2 + 10;
      const width = view.small ? view.w - 20 : Math.min(view.w - left - 16, 640);
      const top = view.small ? view.h * 0.4 : 24;
      const height = view.h - top - (view.small ? 10 : 24);
      const gap = view.small ? 8 : 16;
      this.boxes = this.list.map((p, i) => ({
        ...p,
        x: left + (i % 2) * ((width + gap) / 2),
        y: top + Math.floor(i / 2) * ((height + gap) / 2),
        w: (width - gap) / 2,
        h: (height - gap) / 2,
      }));
      this.tick = lab.still ? 260 : 0;
    },
    frame(ctx, view) {
      const c = view.c;
      this.tick++;
      this.boxes.forEach((b, i) => {
        const over = view.mx > b.x && view.mx < b.x + b.w && view.my > b.y && view.my < b.y + b.h;
        const t = lab.still ? 1 : ((this.tick + i * 110) % 520) / 520;
        ctx.lineWidth = 1;
        ctx.strokeStyle = over ? c.acc : c.line;
        ctx.strokeRect(b.x + 0.5, b.y + 0.5, b.w - 1, b.h - 1);
        ctx.fillStyle = c.ink;
        ctx.textAlign = "left";
        label(ctx, b.short, b.x + 12, b.y + 22, b.w - 24, view.small ? 13 : 16);
        ctx.fillStyle = c.soft;
        label(ctx, b.tags, b.x + 12, b.y + 38, b.w - 24, view.small ? 11 : 12, 400);
        const inner = { x: b.x + 12, y: b.y + 52, w: b.w - 24, h: b.h - 64 };
        ctx.save();
        panels[b.slug]?.(ctx, inner, t, c);
        ctx.restore();
      });
    },
    click(view) {
      const hit = this.boxes.find((b) => view.mx > b.x && view.mx < b.x + b.w && view.my > b.y && view.my < b.y + b.h);
      if (hit) lab.go(hit.url);
    },
  };

  const current = { rl, game, ddia, reading, blog, projects }[stage.dataset.scene];
  const scene = fx.mount(canvas, {
    resize: (view) => current.init(view),
    frame: (ctx, view, t) => {
      ctx.clearRect(0, 0, view.w, view.h);
      ctx.save();
      current.frame(ctx, view, t);
      ctx.restore();
    },
  });
  canvas.addEventListener("click", () => {
    current.click(scene.view);
    scene.redraw();
  });
  /* With reduced motion only the paper titles need a redraw on hover; the others would start moving. */
  if (current === reading) canvas.addEventListener("pointermove", () => scene.redraw());
})();
