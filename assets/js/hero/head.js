"use strict";
(() => {
  const hero = document.querySelector(".headhero");
  const video = hero.querySelector("video");
  const button = hero.querySelector(".hh-pause");
  let paused = lab.still; /* reduced motion starts on the still poster */
  let onScreen = true;

  /* No decoding while paused or scrolled out of view. */
  const run = () => {
    if (paused || !onScreen) video.pause();
    else
      video.play().catch((error) => {
        /* A phone in low-power mode refuses autoplay: show the poster and offer "Play motion". */
        if (error.name !== "NotAllowedError") return;
        paused = true;
        apply();
      });
  };
  const apply = () => {
    hero.classList.toggle("paused", paused);
    button.textContent = paused ? "Play motion" : "Pause motion";
    run();
  };

  button.addEventListener("click", () => {
    paused = !paused;
    apply();
  });
  new IntersectionObserver(([entry]) => {
    onScreen = entry.isIntersecting;
    run();
  }).observe(hero);
  apply();
})();
