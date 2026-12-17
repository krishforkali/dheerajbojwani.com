/* Shared review comments.
   On the preview site they are stored on the server (/api/comments) so everyone sees them.
   On a local test server they stay in this browser only.
   Who is commenting (Furquan Sir or Krish) is chosen with the switch on the page. */
(function (w) {
  var AK = "redesign-review-as-v3", LK = "redesign-review-local-v3";
  var local = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname) || location.protocol === "file:";
  var API = local ? "" : "/api/comments";
  var cache = [], subs = [];

  function who() { try { var n = localStorage.getItem(AK); return n === "Krish" ? "Krish" : "Furquan Sir"; } catch (e) { return "Furquan Sir"; } }
  function uid() { return "c" + Date.now().toString(36) + Math.random().toString(36).slice(2, 8); }
  function emit() { subs.forEach(function (f) { try { f(cache); } catch (e) {} }); }
  function normItems(arr) { return (arr || []).map(function (c) { if (c && c.author === "Manager") c.author = "Furquan Sir"; return c; }); }
  function readLocal() { try { return normItems(JSON.parse(localStorage.getItem(LK) || "[]")); } catch (e) { return []; } }
  function writeLocal() { try { localStorage.setItem(LK, JSON.stringify(cache)); } catch (e) {} }

  function call(action, body) {
    var p = { action: action };
    for (var k in body) p[k] = body[k];
    return fetch(API, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(p), cache: "no-store" })
      .then(function (r) { return r.json().catch(function () { return { ok: false, error: "server" }; }); })
      .then(function (j) { if (!j.ok) throw new Error(j.error || "failed"); return j; });
  }
  function fail(e) { S.error = "failed"; S.ok = false; emit(); }

  var S = {
    shared: !!API,
    error: null,
    items: function (page) { return page ? cache.filter(function (c) { return c.page === page; }) : cache.slice(); },
    on: function (f) { subs.push(f); },
    ok: false,
    name: who,
    setName: function (n) { try { localStorage.setItem(AK, n === "Krish" ? "Krish" : "Furquan Sir"); } catch (e) {} emit(); },
    state: function () { return !API ? "This browser only" : S.ok ? "Connected" : S.error ? "Not connected" : "Connecting..."; },
    mount: function (el) {
      var st = document.createElement("style");
      st.textContent = ".rv-id{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;font:13px system-ui,sans-serif;color:#334155}.rv-id .rv-s{display:inline-flex;align-items:center;gap:6px;font-weight:600;color:#123B5D}.rv-id .rv-s i{width:9px;height:9px;border-radius:50%;background:#64748B}.rv-id .rv-s.on i{background:#1f8a4c}.rv-id .rv-s.off i{background:#c2410c}.rv-id .rv-b{display:inline-flex;border:2px solid #B8D1E5;border-radius:999px;overflow:hidden}.rv-id .rv-b button{font:inherit;font-weight:600;padding:4px 12px;border:0;background:#fff;color:#123B5D;cursor:pointer}.rv-id .rv-b button[aria-pressed=true]{background:#123B5D;color:#fff}";
      document.head.appendChild(st);
      el.className += " rv-id";
      el.innerHTML = '<span class="rv-s"><i></i><span class="rv-t"></span></span><span>Commenting as</span><span class="rv-b" role="group" aria-label="Commenting as"><button type="button" data-n="Furquan Sir">Furquan Sir</button><button type="button" data-n="Krish">Krish</button></span>';
      el.querySelector(".rv-b").addEventListener("click", function (e) { var b = e.target.closest("button"); if (b) S.setName(b.dataset.n); });
      function paint() {
        var s = S.state(), sp = el.querySelector(".rv-s");
        el.querySelector(".rv-t").textContent = s;
        sp.className = "rv-s" + (s === "Connected" ? " on" : s === "Not connected" ? " off" : "");
        [].forEach.call(el.querySelectorAll(".rv-b button"), function (b) { b.setAttribute("aria-pressed", String(b.dataset.n === S.name())); });
      }
      S.on(paint); paint();
    },
    refresh: function () {
      if (!API) { cache = readLocal(); emit(); return Promise.resolve(); }
      return call("list", {}).then(function (j) { cache = normItems(j.items); S.error = null; S.ok = true; emit(); }).catch(fail);
    },
    add: function (c) {
      var item = { id: uid(), page: c.page, key: c.key, label: c.label, idx: c.idx || 0, path: c.path || "", view: c.view || "", author: S.name(), text: c.text, created: new Date().toISOString(), status: "open", fixedAt: "" };
      cache.push(item); emit();
      if (!API) { writeLocal(); return Promise.resolve(item); }
      return call("add", { item: item }).then(function () { return item; }, function (e) { cache = cache.filter(function (x) { return x !== item; }); fail(e); });
    },
    edit: function (id, text) {
      var it = cache.filter(function (x) { return x.id === id; })[0]; if (!it) return Promise.resolve();
      it.text = text; emit();
      return API ? call("edit", { id: id, text: text }).catch(fail) : (writeLocal(), Promise.resolve());
    },
    setStatus: function (id, status) {
      var it = cache.filter(function (x) { return x.id === id; })[0]; if (!it) return Promise.resolve();
      it.status = status; it.fixedAt = status === "fixed" ? new Date().toISOString() : ""; emit();
      return API ? call("status", { id: id, status: status }).catch(fail) : (writeLocal(), Promise.resolve());
    },
    del: function (id) {
      cache = cache.filter(function (x) { return x.id !== id; }); emit();
      return API ? call("del", { id: id }).catch(fail) : (writeLocal(), Promise.resolve());
    },
    when: function (iso) { try { return new Date(iso).toLocaleString([], { dateStyle: "medium", timeStyle: "short" }); } catch (e) { return iso; } },
    counts: function (list) { var o = 0, f = 0; list.forEach(function (c) { if (c.status === "fixed") f++; else o++; }); return { open: o, fixed: f }; },
    problem: function () { return S.error ? "Could not reach the comment store. Your last change may not be saved." : ""; }
  };
  w.ReviewStore = S;
  S.refresh();
  setInterval(function () { if (!document.hidden) S.refresh(); }, 25000);
  w.addEventListener("focus", function () { S.refresh(); });
})(window);
