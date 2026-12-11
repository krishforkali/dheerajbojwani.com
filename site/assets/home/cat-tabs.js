/* Category filter for hub pages (Medical Professionals, Medical Hospitals).
   Desktop: chips filter the groups.  Phone (<=599px): swipeable tabs; each
   category box opens in place into a swipeable card row with dots and a
   "Swipe horizontally" hint; the arrow on the box collapses it again. */
(function () {
  var list = document.getElementById('condList');
  if (!list) return;
  var chips = [].slice.call(document.querySelectorAll('.n-chips button'));
  var box = document.querySelector('.n-chips');
  var groups = [].slice.call(list.querySelectorAll('.n-grp'));
  var mq = window.matchMedia('(max-width:599px)');
  function mob() { return mq.matches; }
  var allOpen = document.body.classList.contains('pt-open'); /* Hospitals: every city open by default, no collapse */ /* version B: every category open by default, no collapse */

  /* dropdown picker (kept for pages/widths that still show it) */
  var pk = document.getElementById('pick'), pb = document.getElementById('pickBtn'), pl = document.getElementById('pickList');
  function op(o) { if (!pl) return; pl.hidden = !o; pb.setAttribute('aria-expanded', o); pk.classList.toggle('open', o); }
  if (pk && pb && pl) {
    pb.addEventListener('click', function () { op(pl.hidden); });
    pl.addEventListener('click', function (e) { var li = e.target.closest('li'); if (li) { f(li.getAttribute('data-f')); op(false); pb.focus(); } });
    document.addEventListener('click', function (e) { if (!pk.contains(e.target)) op(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') op(false); });
  }

  /* swipe row extras: dots + hint under every group's cards */
  groups.forEach(function (g) {
    var ul = g.querySelector('.n-cards');
    if (!ul) return;
    var n = ul.children.length, bar = document.createElement('div');
    bar.className = 'n-swipe';
    var dots = '';
    for (var i = 0; i < n; i++) dots += '<button type="button" aria-label="Show card ' + (i + 1) + ' of ' + n + '"' + (i ? '' : ' class="on"') + '></button>';
    bar.innerHTML = '<span class="n-dots">' + dots + '</span>' +
      '<span class="n-hint" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M9 11V5.5a1.5 1.5 0 0 1 3 0V11m0-1.5a1.5 1.5 0 0 1 3 0V11m0-.5a1.5 1.5 0 0 1 3 0v3.5a6 6 0 0 1-6 6h-.6a6 6 0 0 1-4.6-2.2L4.6 15a1.5 1.5 0 0 1 2.3-1.9L9 15"/><path d="M15 3h5m0 0-2-2m2 2-2 2"/></svg>Swipe horizontally<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span>';
    ul.parentNode.insertBefore(bar, ul.nextSibling);
    var ds = [].slice.call(bar.querySelectorAll('.n-dots button'));
    function step() { var li = ul.querySelector('li:not([hidden])'); return li ? li.offsetWidth + 12 : 1; }
    /* only as many dots as there are scroll positions (3 cards per view on desktop, 1 on phones) */
    function pages() { var max = ul.scrollWidth - ul.clientWidth; return max <= 4 ? 1 : Math.min(n, Math.ceil(max / step() - 0.05) + 1); }
    function upd() {
      var p = pages(), k = Math.round(ul.scrollLeft / step());
      if (ul.scrollLeft + ul.clientWidth >= ul.scrollWidth - 4) k = p - 1;
      ds.forEach(function (d, j) { d.hidden = j >= p; d.classList.toggle('on', j === Math.min(k, p - 1)); });
      bar.classList.toggle('n-noscroll', p < 2);
      if (pv) { pv.disabled = ul.scrollLeft <= 4; nx.disabled = ul.scrollLeft + ul.clientWidth >= ul.scrollWidth - 4; }
    }
    var pv = null, nx = null;
    if (document.body.classList.contains('pt-open')) {
      var ar = document.createElement('span');
      ar.className = 'n-arws';
      ar.innerHTML = '<button type="button" aria-label="Previous hospitals"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 6l-6 6 6 6"/></svg></button><button type="button" aria-label="Next hospitals"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 6l6 6-6 6"/></svg></button>';
      bar.appendChild(ar);
      /* wrap the row so the arrows can sit on its sides and the dots above it (desktop) */
      var rail = document.createElement('div');
      rail.className = 'n-rail';
      ul.parentNode.insertBefore(rail, ul);
      rail.appendChild(ul);
      rail.appendChild(bar);
      pv = ar.children[0]; nx = ar.children[1];
      pv.addEventListener('click', function () { ul.scrollBy({ left: -step(), behavior: 'smooth' }); });
      nx.addEventListener('click', function () { ul.scrollBy({ left: step(), behavior: 'smooth' }); });
    }
    ul.addEventListener('scroll', upd, { passive: true });
    window.addEventListener('resize', upd);
    window.addEventListener('load', upd);
    g.n_upd = upd;
    ds.forEach(function (d, j) { d.addEventListener('click', function () { ul.scrollTo({ left: j * step(), behavior: 'smooth' }); }); });
  });

  /* version B (body.pt-b): slim bar with name, count and close button replaces the box */
  groups.forEach(function (g) {
    var h = g.querySelector('.n-grpHead h3'), n = g.querySelector('.n-grpHead b'), ul = g.querySelector('.n-cards');
    if (!h || !ul) return;
    var d = document.createElement('div');
    d.className = 'n-grpBar';
    d.innerHTML = '<span></span><small></small><button type="button">&times;</button>';
    d.querySelector('span').textContent = h.textContent;
    d.querySelector('small').textContent = n ? n.textContent.trim() : '';
    d.querySelector('button').setAttribute('aria-label', 'Close ' + h.textContent);
    d.querySelector('button').addEventListener('click', function () { if (list.getAttribute('data-v') !== 'all') f('all'); else setOpen(g, false); });
    g.insertBefore(d, ul.parentNode === g ? ul : ul.parentNode);
  });

  function setOpen(g, o) {
    g.classList.toggle('open', o);
    var c = g.querySelector('.n-chev');
    if (c) c.setAttribute('aria-expanded', o);
    if (o) { var ul = g.querySelector('.n-cards'); if (ul) ul.scrollLeft = 0; }
    if (g.n_upd) setTimeout(g.n_upd, 0);
  }

  function f(v) {
    list.setAttribute('data-v', v);
    if (pl) pl.querySelectorAll('li').forEach(function (li) { var on = li.getAttribute('data-f') === v; li.classList.toggle('on', on); li.setAttribute('aria-selected', on); if (on) pb.innerHTML = li.innerHTML; });
    chips.forEach(function (b) { var on = b.getAttribute('data-f') === v; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
    list.querySelectorAll('li[data-c]').forEach(function (li) { li.hidden = !(v === 'all' || li.getAttribute('data-c') === v); });
    groups.forEach(function (g) {
      var m = g.getAttribute('data-g') === v;
      g.hidden = !(v === 'all' || m);
      if (mob()) setOpen(g, allOpen ? !g.hidden : (v !== 'all' && m)); else g.classList.toggle('open', m);
      if (g.n_upd) setTimeout(g.n_upd, 0);
    });
    if (mob() && box) {
      var on = box.querySelector('button.on');
      if (on) box.scrollTo({ left: on.offsetLeft - (box.clientWidth - on.offsetWidth) / 2, behavior: 'smooth' });
      var t = box.getBoundingClientRect().top;
      if (t < 0) window.scrollTo({ top: window.pageYOffset + t - 16, behavior: 'smooth' });
    }
  }

  /* tapping a category box (or its arrow) opens / closes it in place on phones */
  list.querySelectorAll('.n-grpHead').forEach(function (h) {
    h.addEventListener('click', function () {
      if (!mob() || allOpen) return;
      var g = h.parentNode, open = !g.classList.contains('open');
      if (!open && list.getAttribute('data-v') !== 'all') { f('all'); return; }
      setOpen(g, open);
      if (open) { var r = g.getBoundingClientRect().top; if (r < 0) window.scrollTo({ top: window.pageYOffset + r - 12, behavior: 'smooth' }); }
    });
  });

  chips.forEach(function (b) { b.addEventListener('click', function () { f(b.getAttribute('data-f')); }); });
  document.querySelectorAll('.n-tiles a').forEach(function (a) { a.addEventListener('click', function () { f(a.getAttribute('data-f')); }); });
  function sync() { f(list.getAttribute('data-v') || 'all'); }
  sync();
  if (mq.addEventListener) mq.addEventListener('change', sync); else mq.addListener(sync);
})();
