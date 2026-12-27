"use strict";
(() => {
  const stage = document.querySelector("#search");
  const input = stage.querySelector("input");
  const field = stage.querySelector(".field");
  const list = stage.querySelector("ol");
  const status = stage.querySelector(".status");
  const STOP = new Set("a an and are as at be by for from how in into is it its of on or that the this to was what when with".split(" "));
  const avg = DOCS.reduce((s, d) => s + d.n, 0) / DOCS.length;

  /* Must match tokens() in build_motion.py. */
  const stem = (w) => (w.length > 3 && w.endsWith("s") && !w.endsWith("ss") ? w.slice(0, -1) : w);
  const tokens = (text) => (text.toLowerCase().match(/[a-z0-9]+/g) || []).filter((w) => !STOP.has(w)).map(stem);

  const dots = DOCS.map((d) => {
    const dot = document.createElement("i");
    dot.className = d.k;
    dot.title = d.t;
    field.appendChild(dot);
    return dot;
  });

  function bm25(query) {
    const terms = [...new Set(tokens(query))];
    const k1 = 1.2;
    const b = 0.75;
    const idf = terms.map((t) => {
      const df = DOCS.filter((d) => Object.hasOwn(d.tf, t)).length;
      return Math.log(1 + (DOCS.length - df + 0.5) / (df + 0.5));
    });
    return DOCS.map((d, i) => {
      let score = 0;
      terms.forEach((t, j) => {
        const tf = Object.hasOwn(d.tf, t) ? d.tf[t] : 0;
        score += (idf[j] * tf * (k1 + 1)) / (tf + k1 * (1 - b + (b * d.n) / avg));
      });
      return { i, score };
    }).filter((r) => r.score > 0).sort((a, b2) => b2.score - a.score);
  }

  function fly(from, to, delay) {
    const a = from.getBoundingClientRect();
    const z = to.getBoundingClientRect();
    const ghost = document.createElement("i");
    ghost.className = "ghost " + from.className;
    ghost.style.left = a.left + "px";
    ghost.style.top = a.top + "px";
    document.body.appendChild(ghost);
    ghost.animate(
      [{ transform: "translate(0,0) scale(1)" }, { transform: `translate(${z.left - a.left}px, ${z.top - a.top}px) scale(1.3)` }],
      { duration: 650, delay, easing: "cubic-bezier(.5,0,.2,1)", fill: "forwards" },
    ).onfinish = () => { ghost.remove(); to.closest("li").classList.add("in"); };
  }

  function run(query) {
    const hits = bm25(query);
    const top = hits.slice(0, 6);
    const matched = new Set(hits.map((h) => h.i));
    dots.forEach((dot, i) => {
      dot.classList.toggle("miss", !matched.has(i));
      dot.classList.remove("pick");
    });
    document.querySelectorAll(".ghost").forEach((g) => g.remove());
    list.replaceChildren();
    top.forEach((hit, rank) => {
      const d = DOCS[hit.i];
      const li = document.createElement("li");
      li.innerHTML = `<i class="${d.k}"></i><a></a><span class="bar"><span></span></span><code></code>`;
      li.querySelector("a").textContent = d.t;
      li.querySelector("a").href = d.u;
      li.querySelector(".bar span").style.width = (100 * hit.score) / top[0].score + "%";
      li.querySelector("code").textContent = hit.score.toFixed(2);
      list.appendChild(li);
      dots[hit.i].classList.add("pick");
      if (lab.still) li.classList.add("in");
      else fly(dots[hit.i], li.querySelector("i"), rank * 90);
    });
    status.textContent = query.trim()
      ? `BM25 over ${DOCS.length} items: ${hits.length} match, top ${top.length} shown.`
      : `${DOCS.length} posts, projects and papers. Type to rank them.`;
  }

  let wait = null;
  input.addEventListener("input", () => { clearTimeout(wait); wait = setTimeout(() => run(input.value), 260); });
  stage.querySelectorAll(".chips button").forEach((chip) => {
    chip.addEventListener("click", () => { input.value = chip.textContent; run(input.value); });
  });
  document.fonts.ready.then(() => setTimeout(() => { if (!input.value) input.value = "fraud detection"; run(input.value); }, 700));
})();
