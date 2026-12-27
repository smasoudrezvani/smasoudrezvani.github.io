"use strict";
(() => {
  const stage = document.querySelector("#attn");
  const svg = stage.querySelector("svg");
  const toks = [...stage.querySelectorAll(".tok")];
  const cards = [...stage.querySelectorAll(".card")];
  let active = null;
  let timer = null;

  function weights(tok) {
    const raw = Object.fromEntries(tok.dataset.w.split(",").map((p) => p.split(":")));
    const total = Object.values(raw).reduce((s, v) => s + Number(v), 0);
    return Object.fromEntries(Object.entries(raw).map(([k, v]) => [k, v / total]));
  }

  function show(tok) {
    active = tok;
    const w = weights(tok);
    const origin = stage.getBoundingClientRect();
    const from = tok.getBoundingClientRect();
    const x0 = from.left + from.width / 2 - origin.left;
    const y0 = from.bottom - origin.top;
    const wide = innerWidth > 880;
    toks.forEach((t) => t.classList.toggle("on", t === tok));
    svg.replaceChildren();
    cards.forEach((card) => {
      const share = w[card.dataset.id] || 0;
      card.classList.toggle("off", !share);
      card.style.setProperty("--w", share);
      card.querySelector(".w").textContent = share ? share.toFixed(2) : "";
      if (!share || !wide) return;
      const to = card.getBoundingClientRect();
      const x1 = to.left + to.width / 2 - origin.left;
      const y1 = to.top - origin.top;
      const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
      const mid = (y1 - y0) * 0.55;
      path.setAttribute("d", `M${x0},${y0} C${x0},${y0 + mid} ${x1},${y1 - mid} ${x1},${y1}`);
      path.setAttribute("stroke-width", 1 + 7 * share);
      path.style.opacity = 0.3 + share;
      svg.appendChild(path);
      if (lab.still) return;
      const len = path.getTotalLength();
      path.animate([{ strokeDasharray: `${len}`, strokeDashoffset: len }, { strokeDasharray: `${len}`, strokeDashoffset: 0 }],
        { duration: 550, easing: "ease-out" });
    });
  }

  function stop() { clearInterval(timer); timer = null; }

  toks.forEach((t) => {
    ["pointerenter", "focus", "click"].forEach((type) => t.addEventListener(type, () => { stop(); show(t); }));
  });
  addEventListener("resize", () => active && show(active));
  document.fonts.ready.then(() => {
    show(toks[0]);
    if (!lab.still) timer = setInterval(() => show(toks[(toks.indexOf(active) + 1) % toks.length]), 2800);
  });
})();
