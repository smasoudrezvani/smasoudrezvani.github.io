"use strict";
/* Shared by the page headers: reduced motion, theme colours and the data embedded in the page. */
const lab = (() => {
  const colors = new Map();
  /* theme.js sets data-theme on <html>; tell the canvases to redraw with the new colours. */
  new MutationObserver(() => {
    colors.clear();
    dispatchEvent(new Event("themechange"));
  }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

  return {
    still: matchMedia("(prefers-reduced-motion: reduce)").matches,
    css(name) {
      if (!colors.has(name)) colors.set(name, getComputedStyle(document.documentElement).getPropertyValue(name).trim());
      return colors.get(name);
    },
    data: () => JSON.parse(document.getElementById("hero-data").textContent),
    go(url) {
      if (url) location.href = url;
    },
  };
})();
