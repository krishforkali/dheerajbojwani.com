/* Shared review comments.
   On the preview site they are stored on the server (/api/comments) so everyone sees them.
   On a local test server they stay in this browser only.
   A link like  all-live-links.html?k=SECRET&as=Manager  saves the key and name once. */
(function (w) {
  var AK = "redesign-review-auth-v2", LK = "redesign-review-local-v3";
  var local = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname) || location.protocol === "file:";
  var API = local ? "" : "/api/comments";
  var cache = [], subs = [];

  // read ?k= and ?as= once, keep them, and remove them from the address bar
  (function () {
    try {
      var p = new URLSearchParams(location.search), k = p.get("k"), as = p.get("as");
      if (k || as) {
        var a = JSON.parse(localStorage.getItem(AK) || "{}");
        if (k) a.key = k;
        if (as) a.name = as.slice(0, 40);
        localStorage.setItem(AK, JSON.stringify(a));
        p.delete("k"); p.delete("as");
        var q = p.toString();
        history.replaceState(null, "", location.pathname + (q ? "?" + q : "") + location.hash);
      }
    } catch (e) {}
  })();
  function auth() { try { return JSON.parse(localStorage.getItem(AK) || "{}"); } catch (e) { return {}; } }
  function uid() { return "c" + Date.now().toString(36) + Math.random().toString(36).slice(2, 8); }
  function emit() { subs.forEach(function (f) { try { f(cache); } catch (e) {} }); }
  function readLocal() { try { return JSON.parse(localStorage.getItem(LK) || "[]"); } catch (e) { return []; } }
  function writeLocal() { try { localStorage.setItem(LK, JSON.stringify(cache)); } catch (e) {} }

  function call(action, body) {
    var p = { action: action, key: auth().key || "" };
    for (var k in body) p[k] = body[k];
    return fetch(API, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(p), cache: "no-store" })
      .then(function (r) { return r.json().catch(function () { return { ok: false, error: "server" }; }); })
      .then(function (j) { if (!j.ok) throw new Error(j.error || "failed"); return j; });
  }
  function fail(e) { S.error = e.message === "key" ? "no-key" : "failed"; emit(); }

  var S = {
    shared: !!API,
    error: null,
    items: function (page) { return page ? cache.filter(function (c) { return c.page === page; }) : cache.slice(); },
    on: function (f) { subs.push(f); },
    name: function () { return auth().name || (API ? "Guest" : "You"); },
    refresh: function () {
      if (!API) { cache = readLocal(); emit(); return Promise.resolve(); }
      return call("list", {}).then(function (j) { cache = j.items || []; S.error = null; emit(); }).catch(fail);
    },
    add: function (c) {
      var item = { id: uid(), page: c.page, key: c.key, label: c.label, idx: c.idx || 0, author: S.name(), text: c.text, created: new Date().toISOString(), status: "open", fixedAt: "" };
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
    problem: function () {
      return S.error === "no-key" ? "Comments are switched off in this browser. Open the review link you were sent." :
             S.error ? "Could not reach the comment store. Your last change may not be saved." : "";
    }
  };
  w.ReviewStore = S;
  S.refresh();
  setInterval(function () { if (!document.hidden) S.refresh(); }, 25000);
  w.addEventListener("focus", function () { S.refresh(); });
})(window);
