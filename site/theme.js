// Loaded in <head>, so the saved or system theme is set before the first paint.
(function () {
  var saved = null;
  try { saved = localStorage.getItem("theme"); } catch (e) { /* storage is blocked */ }
  var light = window.matchMedia("(prefers-color-scheme: light)").matches;
  document.documentElement.dataset.theme = saved || (light ? "light" : "dark");
  document.documentElement.classList.add("js");
})();
