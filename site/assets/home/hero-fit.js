/* Keeps every patient-story hero to a fixed shape: title 2 lines, subtitle 3 lines.
   1) Long titles/subtitles get a slightly smaller font (never below a readable minimum).
   2) On desktop the subtitle column width is tuned so the text wraps to exactly 3 lines. */
(function () {
  var RULES = [
    { sel: ".sf-hero3 h1", lines: 2, min: 16 },
    { sel: ".sf-hero3 .sf-h3Sub", lines: 3, min: 14 }
  ];
  // Counts the rendered text lines (ignores min-height, so empty space is not counted).
  function lineCount(el) {
    var range = document.createRange();
    range.selectNodeContents(el);
    var tops = {}, rects = range.getClientRects();
    for (var i = 0; i < rects.length; i++) {
      if (rects[i].height > 0) tops[Math.round(rects[i].top)] = true;
    }
    return Object.keys(tops).length;
  }
  function fit(el, rule) {
    el.style.fontSize = "";
    var size = parseFloat(getComputedStyle(el).fontSize);
    var guard = 0;
    while (lineCount(el) > rule.lines && size > rule.min && guard++ < 80) {
      size = Math.max(rule.min, size - 0.5);
      el.style.fontSize = size + "px";
    }
  }
  // Subtitle column width so the text wraps to 3 lines (desktop only).
  function tuneWidth(el) {
    el.style.maxWidth = "";
    el.style.minHeight = "";
    if (window.innerWidth < 600 || !el.parentNode) return;
    var full = el.parentNode.clientWidth, minW = 280;
    if (!full) return;
    function linesAt(w) {
      el.style.maxWidth = w + "px";
      return lineCount(el);
    }
    var target;
    if (linesAt(full) >= 3) {
      // find the narrowest width that still fits in 3 lines
      var lo = minW, hi = full;
      while (hi - lo > 2) { var mid = (lo + hi) / 2; if (linesAt(mid) <= 3) hi = mid; else lo = mid; }
      target = hi;
    } else {
      // short text: find the widest width that still needs 3 lines
      var lo2 = minW, hi2 = full;
      while (hi2 - lo2 > 2) { var mid2 = (lo2 + hi2) / 2; if (linesAt(mid2) >= 3) lo2 = mid2; else hi2 = mid2; }
      target = Math.floor(lo2); // round DOWN so the width stays on the 3-line side
    }
    el.style.maxWidth = target + "px";
    el.style.minHeight = "";
  }
  function run() {
    try {
      // Phone pages with body.ps-phoneArt: title may run to 3 lines and subtitle to 5 (as in the phone design).
      var phone = document.body && document.body.classList.contains("ps-phoneArt") && window.innerWidth < 600;
      RULES.forEach(function (r) {
        var el = document.querySelector(r.sel);
        if (!el) return;
        var rule = r;
        if (phone) rule = { sel: r.sel, lines: r.sel.indexOf("h1") > -1 ? 3 : 5, min: r.min };
        fit(el, rule);
      });
      var sub = document.querySelector(".sf-hero3 .sf-h3Sub");
      if (sub) tuneWidth(sub);
    } catch (e) { window.__heroFitErr = String(e && e.message || e); }
  }
  run();
  // Fonts and layout can settle after the first pass, so re-check a few times.
  setTimeout(run, 150); setTimeout(run, 600); setTimeout(run, 1500);
  window.addEventListener("load", run);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(run);
  var t; window.addEventListener("resize", function () { clearTimeout(t); t = setTimeout(run, 120); });
})();
