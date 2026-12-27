/* Card groups end level: long text is cut to the same height (max LINES lines) with a Read more button.
   The full text stays in the page. Add new card groups to GROUPS. */
(function () {
  var LINES = 4;
  var GROUPS = ".ds-types,.ds-why:not(.ds-why--rows),.ds-journey,#s11 .ds-duo,#s5 .ds-duo";
  var groups = [].map.call(document.querySelectorAll(GROUPS), function (group) {
    return [].map.call(group.children, function (item) {
      var card = item.querySelector(".ds-card") || item;
      var body = document.createElement("div");
      body.className = "rm";
      [].filter.call(card.children, function (el) { return el.tagName === "P"; })
        .forEach(function (p) { body.appendChild(p); });
      card.appendChild(body);
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "rm-btn";
      btn.setAttribute("aria-expanded", "false");
      btn.textContent = "Read more";
      btn.onclick = function () {
        var open = body.classList.toggle("rm-open");
        btn.setAttribute("aria-expanded", open);
        btn.textContent = open ? "Read less" : "Read more";
      };
      card.appendChild(btn);
      return { body: body, btn: btn, title: card.querySelector("h3") };
    });
  });

  function fit() {
    groups.forEach(function (cards) {
      var lh = 0, shortest = LINES, any = false, head = 0;
      /* headings share the tallest one's height, so card text starts on one line */
      cards.forEach(function (c) { if (c.title) { c.title.style.minHeight = ""; } });
      cards.forEach(function (c) { if (c.title) { head = Math.max(head, c.title.offsetHeight); } });
      if (window.innerWidth >= 768) cards.forEach(function (c) { if (c.title) c.title.style.minHeight = head + "px"; });
      cards.forEach(function (c) {
        c.body.style.cssText = "";
        c.body.classList.remove("rm-cut");
        var p = c.body.querySelector("p");
        if (!p) return;
        lh = parseFloat(getComputedStyle(p).lineHeight);
        shortest = Math.min(shortest, Math.round(c.body.scrollHeight / lh));
      });
      /* every card is cut at the same line: the shortest card's end, between 3 and LINES lines */
      var limit = Math.round(lh * Math.max(3, shortest));
      cards.forEach(function (c) {
        c.long = lh && c.body.scrollHeight > limit + lh / 2;
        any = any || c.long;
      });
      var sideBySide = window.innerWidth >= 768;
      cards.forEach(function (c) {
        c.btn.hidden = !c.long;
        c.body.classList.toggle("rm-cut", !!c.long);
        if (!any) return;
        c.body.style.setProperty("--rm", limit + "px");
        if (sideBySide) c.body.style.minHeight = "var(--rm)";
      });
    });
  }
  fit();
  var width = window.innerWidth;
  window.addEventListener("resize", function () {
    if (window.innerWidth !== width) { width = window.innerWidth; fit(); }
  });
  if (document.fonts) document.fonts.ready.then(fit);
})();

/* Section headings stay on ONE line on wide screens: long ones get a smaller size, never below MIN.
   On phones, or if even MIN is too wide, they wrap normally. */
(function () {
  var MIN = 22;
  var heads = document.querySelectorAll(".ds-head h2,.sf-h h2");
  function fit() {
    [].forEach.call(heads, function (h) {
      h.style.removeProperty("font-size");
      h.style.removeProperty("white-space");
      if (window.innerWidth < 900) return;
      var size = parseFloat(getComputedStyle(h).fontSize);
      h.style.setProperty("white-space", "nowrap", "important");
      while (h.scrollWidth > h.clientWidth && size > MIN) {
        size -= 1;
        h.style.setProperty("font-size", size + "px", "important");
      }
      if (h.scrollWidth > h.clientWidth) {
        h.style.removeProperty("font-size");
        h.style.removeProperty("white-space");
      }
    });
  }
  fit();
  window.addEventListener("resize", fit);
  if (document.fonts) document.fonts.ready.then(fit);
})();

/* Two columns side by side: if one runs past the other, the paragraphs at its end go under
   Read more so both finish at about the same level. Text stays in the page. */
(function () {
  var BTN = 48;
  var pairs = [].map.call(document.querySelectorAll(".ds-two"), function (grid) {
    return [].map.call(grid.children, function (col) {
      var tail = [], el = col.lastElementChild;
      while (el && /^(P|H3)$/.test(el.tagName)) { tail.unshift(el); el = el.previousElementSibling; }
      var c = { col: col, body: null, btn: null };
      if (!tail.length) return c;
      var body = c.body = document.createElement("div");
      body.className = "rm";
      tail.forEach(function (t) { body.appendChild(t); });
      var btn = c.btn = document.createElement("button");
      btn.type = "button";
      btn.className = "rm-btn";
      btn.hidden = true;
      btn.setAttribute("aria-expanded", "false");
      btn.textContent = "Read more";
      btn.onclick = function () {
        var open = body.classList.toggle("rm-open");
        btn.setAttribute("aria-expanded", open);
        btn.textContent = open ? "Read less" : "Read more";
      };
      col.appendChild(body);
      col.appendChild(btn);
      return c;
    });
  });

  function end(c) {                                   /* height of the column's real content */
    var last = c.body || c.col.lastElementChild;
    return last.getBoundingClientRect().bottom - c.col.getBoundingClientRect().top;
  }

  function fit() {
    pairs.forEach(function (cols) {
      cols.forEach(function (c) {
        if (!c.body) return;
        c.body.style.cssText = "";
        c.body.classList.remove("rm-cut", "rm-open");
        c.btn.hidden = true;
        c.btn.style.marginTop = "";
        c.btn.setAttribute("aria-expanded", "false");
        c.btn.textContent = "Read more";
      });
      if (cols.length !== 2 || window.innerWidth < 768) return;
      var a = cols[0], b = cols[1];
      if (Math.abs(a.col.getBoundingClientRect().top - b.col.getBoundingClientRect().top) > 4) return;
      var long = end(a) > end(b) ? a : b, short = long === a ? b : a;
      if (!long.body || end(long) - end(short) < 48) return;
      var p = long.body.querySelector("p");
      var line = p ? parseFloat(getComputedStyle(p).lineHeight) : 28;
      var start = long.body.getBoundingClientRect().top - long.col.getBoundingClientRect().top;
      /* cut at the bottom of a whole line, also when paragraphs with space between them come before it */
      var room = end(short) - start - BTN, cut = 0, from = long.body.getBoundingClientRect().top;
      [].forEach.call(long.body.querySelectorAll("p"), function (q) {
        var r = q.getBoundingClientRect(), n = Math.min(Math.round(r.height / line), Math.floor((room - (r.top - from)) / line));
        if (n > 0) cut = Math.max(cut, r.top - from + n * line);
      });
      if (cut < line * 2) cut = 0;
      long.body.style.setProperty("--rm", Math.round(cut) + "px");
      if (!cut) long.body.style.marginTop = "0";
      long.body.classList.add("rm-cut");
      long.btn.hidden = false;
      /* whole lines leave a small remainder: push the link down so both columns end level */
      var gap = end(short) - (long.btn.getBoundingClientRect().bottom - long.col.getBoundingClientRect().top);
      if (gap > 0 && gap < line * 3) long.btn.style.marginTop = (4 + gap) + "px";
    });
  }
  fit();
  var width = window.innerWidth;
  window.addEventListener("resize", function () {
    if (window.innerWidth !== width) { width = window.innerWidth; fit(); }
  });
  window.addEventListener("load", fit);              /* again once pictures have their size */
  if (document.fonts) document.fonts.ready.then(fit);
})();

/* Every section gets the same VISIBLE space below its content as above it. Padding alone is not
   enough: a last row or paragraph often carries extra invisible space of its own. */
(function () {
  var sections = document.querySelectorAll(".ds-wrap>section.ds");
  function edges(s) {
    var top = Infinity, bottom = -Infinity;
    function add(r, t, b) { if (!r.width || !r.height) return; if (t) top = Math.min(top, r.top); if (b) bottom = Math.max(bottom, r.bottom); }
    [].forEach.call(s.querySelectorAll("*"), function (e) {
      if (e.closest(".rm-cut:not(.rm-open),details:not([open])>:not(summary),.sr,svg")) return;
      var c = getComputedStyle(e);
      if (c.visibility === "hidden" || c.position === "absolute") return;
      var r = e.getBoundingClientRect();
      function line(side) { return parseFloat(c["border" + side + "Width"]) && !/transparent|, 0\)/.test(c["border" + side + "Color"]); }
      var box = c.backgroundColor !== "rgba(0, 0, 0, 0)" || /IMG|BUTTON|SUMMARY/.test(e.tagName);
      add(r, box || line("Top"), box || line("Bottom"));
      [].forEach.call(e.childNodes, function (n) {
        if (n.nodeType !== 3 || !n.textContent.trim()) return;
        var g = document.createRange(); g.selectNodeContents(n);
        [].forEach.call(g.getClientRects(), function (x) { add(x, true, true); });
      });
    });
    var box = s.getBoundingClientRect();
    return { above: top - box.top, below: box.bottom - bottom };
  }
  function fit() {
    [].forEach.call(sections, function (s) {
      s.style.removeProperty("padding-bottom");
      var g = edges(s);
      if (!isFinite(g.above) || !isFinite(g.below)) return;
      var pad = parseFloat(getComputedStyle(s).paddingBottom) + g.above - g.below;
      s.style.setProperty("padding-bottom", Math.max(0, Math.round(pad)) + "px", "important");
    });
  }
  function later() { setTimeout(fit, 0); }          /* after the other layout scripts */
  later();
  window.addEventListener("load", later);
  window.addEventListener("resize", later);
  if (document.fonts) document.fonts.ready.then(later);
})();
