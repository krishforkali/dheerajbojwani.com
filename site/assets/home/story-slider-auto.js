/* "More Patient Stories": a continuous, slow, looping row of cards.
   Every card keeps moving (no page-by-page jumps). Hover, keyboard focus or touch pauses it. */
(function () {
  var track = document.querySelector(".ps-track");
  if (!track) return;
  var box = track.parentNode;
  var SPEED = 36;          // pixels per second (about one card every 10 seconds)
  var originals = Array.prototype.slice.call(track.children);
  if (!originals.length) return;

  // Old arrow buttons and counter are not used in the continuous row.
  var ctl = box.querySelector(".ps-sctl");
  if (ctl) ctl.style.display = "none";

  // Turn off the snap-to-card behaviour so the row can move freely.
  track.style.scrollSnapType = "none";
  track.style.scrollBehavior = "auto";

  // Add a copy of every card after the originals so the row loops seamlessly.
  if (!track.getAttribute("data-looping")) {
    track.setAttribute("data-looping", "1");
    originals.forEach(function (card) {
      var c = card.cloneNode(true);
      c.setAttribute("aria-hidden", "true");
      c.setAttribute("tabindex", "-1");
      track.appendChild(c);
    });
  }

  var loop = 0, pos = 0, last = 0, paused = false;
  function measure() {
    var all = track.children;
    var half = originals.length;
    if (all.length > half) {
      loop = all[half].getBoundingClientRect().left - all[0].getBoundingClientRect().left;
    }
  }
  function frame(now) {
    if (!last) last = now;
    var dt = Math.min(0.1, (now - last) / 1000);
    last = now;
    if (!paused && loop > 0) {
      pos += SPEED * dt;
      if (pos >= loop) pos -= loop;
      track.scrollLeft = pos;
    }
    requestAnimationFrame(frame);
  }
  function pause() { paused = true; }
  function resume() { pos = track.scrollLeft; last = 0; paused = false; }

  box.addEventListener("mouseenter", pause);
  box.addEventListener("mouseleave", resume);
  box.addEventListener("focusin", pause);
  box.addEventListener("focusout", resume);
  box.addEventListener("touchstart", pause, { passive: true });
  box.addEventListener("touchend", function () { setTimeout(resume, 1500); }, { passive: true });
  window.addEventListener("resize", measure);

  measure();
  pos = track.scrollLeft;
  requestAnimationFrame(frame);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(measure);
  window.addEventListener("load", measure);
})();
