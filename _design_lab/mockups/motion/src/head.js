"use strict";
const hero = document.querySelector(".headhero");
const video = hero.querySelector("video");
const pause = hero.querySelector(".pause");
let paused = lab.still; // reduced motion starts on the still poster

function run() {
  if (!paused) video.play().catch(() => {});
  else video.pause();
}
function apply() {
  hero.classList.toggle("paused", paused);
  pause.textContent = paused ? "Play motion" : "Pause motion";
  run();
}
pause.addEventListener("click", () => { paused = !paused; apply(); });
apply();

/* Stop decoding while the hero is scrolled out of view. */
new IntersectionObserver(([entry]) => (entry.isIntersecting ? run() : video.pause())).observe(hero);
