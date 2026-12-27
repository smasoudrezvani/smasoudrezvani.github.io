"use strict";
/* Canvas plumbing: sharp pixels, theme colours, pause off screen, reduced motion. */
const fx = {
  sprites: new Map(),

  colors() {
    const names = ["acc", "link", "violet", "ok", "ink", "soft", "line", "banner"];
    const c = Object.fromEntries(names.map((n) => [n, lab.css("--" + n)]));
    c.light = document.documentElement.dataset.theme === "light";
    return c;
  },

  size(canvas, ctx) {
    const dpr = Math.min(devicePixelRatio || 1, 2);
    canvas.width = canvas.clientWidth * dpr;
    canvas.height = canvas.clientHeight * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  },

  mount(canvas, hooks) {
    const ctx = canvas.getContext("2d");
    const view = { w: 0, h: 0, mx: -1e4, my: -1e4, c: null, small: false, visible: true };
    function fit() {
      view.w = canvas.clientWidth;
      view.h = canvas.clientHeight;
      view.small = view.w < 760;
      view.c = fx.colors();
      fx.size(canvas, ctx);
      hooks.resize(view);
      if (lab.still) hooks.frame(ctx, view, 0);
    }
    const track = (e) => {
      const box = canvas.getBoundingClientRect();
      view.mx = e.clientX - box.left;
      view.my = e.clientY - box.top;
    };
    canvas.addEventListener("pointermove", track);
    canvas.addEventListener("pointerdown", track);
    canvas.addEventListener("pointerleave", () => (view.mx = view.my = -1e4));
    new IntersectionObserver((entries) => (view.visible = entries[0].isIntersecting)).observe(canvas);
    /* Small height changes (a phone's address bar) do not restart the scene. */
    addEventListener("resize", () => {
      if (canvas.clientWidth !== view.w || Math.abs(canvas.clientHeight - view.h) > 80) fit();
    });
    addEventListener("themechange", fit);
    fit();
    if (lab.still) {
      /* Repaint once the web font is in; re-fitting here would undo a visitor's click. */
      document.fonts.ready.then(() => hooks.frame(ctx, view, 0));
    } else {
      requestAnimationFrame(function loop(t) {
        if (view.visible) hooks.frame(ctx, view, t);
        requestAnimationFrame(loop);
      });
    }
    return { view, fit, redraw: () => lab.still && hooks.frame(ctx, view, 0) };
  },

  glow(color, radius) {
    const key = color + radius;
    if (!fx.sprites.has(key)) {
      const sprite = document.createElement("canvas");
      sprite.width = sprite.height = radius * 2;
      const g = sprite.getContext("2d");
      const fill = g.createRadialGradient(radius, radius, 0, radius, radius, radius);
      fill.addColorStop(0, color);
      fill.addColorStop(1, "transparent");
      g.fillStyle = fill;
      g.fillRect(0, 0, radius * 2, radius * 2);
      fx.sprites.set(key, sprite);
    }
    return fx.sprites.get(key);
  },

  tip(el, node, x, y, width) {
    el.hidden = !node;
    if (!node) return;
    el.textContent = node.label;
    el.style.left = Math.min(Math.max(x, 135), width - 135) + "px";
    el.style.top = y + 14 + "px";
  },

  random(seed) {
    return () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
  },
};
