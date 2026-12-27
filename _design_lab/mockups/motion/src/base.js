"use strict";
const lab = {
  still: matchMedia("(prefers-reduced-motion: reduce)").matches,
  css: (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim(),
};

document.querySelector(".theme").addEventListener("click", () => {
  const root = document.documentElement;
  root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
  try { localStorage.setItem("lab-theme", root.dataset.theme); } catch (e) {}
  dispatchEvent(new Event("themechange"));
});

/* Contents highlight. */
const tocLinks = [...document.querySelectorAll(".toc a")];
const sections = tocLinks.map((a) => document.querySelector(a.getAttribute("href")));
function markToc() {
  if (!tocLinks.length) return;
  let current = 0;
  sections.forEach((s, i) => { if (s.getBoundingClientRect().top < innerHeight * 0.4) current = i; });
  if (innerHeight + scrollY >= document.body.scrollHeight - 4) current = sections.length - 1;
  tocLinks.forEach((a, i) => a.classList.toggle("on", i === current));
}

/* Experience line that draws while you scroll. */
const time = document.querySelector(".time");
function drawTime() {
  if (!time) return;
  const box = time.getBoundingClientRect();
  const atBottom = innerHeight + scrollY >= document.body.scrollHeight - 4;
  const p = atBottom || lab.still ? 1 : Math.min(1, Math.max(0, (innerHeight * 0.75 - box.top) / box.height));
  time.style.setProperty("--p", p);
  [...time.children].forEach((li) => li.classList.toggle("on", li.offsetTop <= p * box.height + 4));
}
addEventListener("scroll", () => { markToc(); drawTime(); }, { passive: true });
markToc();
drawTime();

/* Project preview that follows the pointer. */
if (matchMedia("(hover: hover)").matches) {
  const peek = document.createElement("img");
  peek.className = "peek";
  peek.alt = "";
  document.body.appendChild(peek);
  document.querySelectorAll(".rows a[data-img]").forEach((row) => {
    row.addEventListener("pointerenter", () => { peek.src = row.dataset.img; peek.classList.add("on"); });
    row.addEventListener("pointerleave", () => peek.classList.remove("on"));
    row.addEventListener("pointermove", (e) => {
      peek.style.left = Math.min(e.clientX + 28, innerWidth - 260) + "px";
      peek.style.top = e.clientY - 90 + "px";
    });
  });
}
