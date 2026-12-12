/* ============================================================
   تشخيص أعطال المركبة — app
   GET /health · GET /symptoms(?q=) · POST /diagnose · GET /rules
   ============================================================ */
(function () {
  "use strict";

  var qs = new URLSearchParams(location.search);
  var CFG = window.CONFIG || {};
  var API = (qs.get("api") || CFG.API_BASE || "").replace(/\/+$/, "");
  var TOP_N = Number(CFG.TOP_N) || 5;
  var TIMEOUT = Number(CFG.TIMEOUT_MS) || 20000;

  var $ = function (id) { return document.getElementById(id); };

  var el = {
    status: $("status"), dot: $("status").querySelector("[data-dot]"),
    health: $("status").querySelector("[data-health]"),
    railCount: $("railCount"), q: $("q"), qClear: $("qClear"),
    picked: $("picked"), pickedList: $("pickedList"), pickedN: $("pickedN"),
    clearAll: $("clearAll"), list: $("list"), run: $("run"), runN: $("runN"),
    steps: $("steps"),
    idle: $("sIdle"), loading: $("sLoading"), error: $("sError"),
    empty: $("sEmpty"), results: $("sResults"),
    skel: $("skel"), errCode: $("errCode"), errMsg: $("errMsg"),
    retry: $("retry"), backToPick: $("backToPick"),
    rows: $("rows"), resultsMeta: $("resultsMeta"), unknown: $("unknown"),
    rules: $("rules"), viewDiagnose: $("viewDiagnose"), viewRules: $("viewRules"),
    panelBody: $("panelBody"), rail: $("rail")
  };

  var state = {
    all: [],            // [{name, idx}]
    shown: [],          // currently rendered list
    picked: new Map(),  // name -> idx
    query: "",
    searchSeq: 0,
    cache: new Map(),
    rules: null,
    lastResults: null,
    view: "diagnose",
    busy: false
  };

  /* ---------------- fetch ---------------- */
  function req(path, opts) {
    opts = opts || {};
    var ctrl = new AbortController();
    var t = setTimeout(function () { ctrl.abort(); }, TIMEOUT);
    return fetch(API + path, {
      method: opts.method || "GET",
      headers: opts.body ? { "Content-Type": "application/json" } : undefined,
      body: opts.body ? JSON.stringify(opts.body) : undefined,
      signal: ctrl.signal
    }).then(function (res) {
      clearTimeout(t);
      return res.text().then(function (txt) {
        var data = null;
        try { data = txt ? JSON.parse(txt) : null; } catch (e) { data = null; }
        if (!res.ok) {
          var err = new Error("HTTP " + res.status);
          err.status = res.status;
          err.data = data;
          throw err;
        }
        return data;
      });
    }, function (e) {
      clearTimeout(t);
      var err = new Error(e && e.name === "AbortError" ? "timeout" : "network");
      err.status = 0;
      throw err;
    });
  }

  /* ---------------- health ---------------- */
  function health() {
    return req("/health").then(function (d) {
      el.status.classList.add("is-ok");
      el.status.classList.remove("is-bad");
      el.health.textContent = "متصل · " + d.symptoms + " عرض";
    }).catch(function () {
      el.status.classList.add("is-bad");
      el.status.classList.remove("is-ok");
      el.health.textContent = "مفيش اتصال";
    });
  }

  /* ---------------- symptoms ---------------- */
  function loadSymptoms() {
    return req("/symptoms").then(function (d) {
      var list = (d && d.symptoms) || [];
      state.all = list.map(function (n, i) { return { name: n, idx: i + 1 }; });
      el.railCount.textContent = list.length + " عرض";
      state.cache.set("", state.all);
      renderList(state.all);
    }).catch(function (e) {
      el.railCount.textContent = "—";
      el.list.innerHTML = '<p class="list-empty">تعذّر تحميل قائمة الأعراض. أعد تحميل الصفحة.</p>';
      throw e;
    });
  }

  function search(q) {
    var key = q.trim().toLowerCase();
    if (state.cache.has(key)) { renderList(state.cache.get(key)); return; }
    var seq = ++state.searchSeq;
    req("/symptoms?q=" + encodeURIComponent(q)).then(function (d) {
      if (seq !== state.searchSeq) return;
      var names = (d && d.symptoms) || [];
      var idxOf = new Map(state.all.map(function (s) { return [s.name, s.idx]; }));
      var items = names.map(function (n, i) { return { name: n, idx: idxOf.get(n) || i + 1 }; });
      state.cache.set(key, items);
      renderList(items);
    }).catch(function () { /* keep current list on a failed search */ });
  }

  var tmr;
  el.q.addEventListener("input", function () {
    var v = el.q.value;
    el.qClear.hidden = !v;
    state.query = v;
    clearTimeout(tmr);
    tmr = setTimeout(function () {
      if (v.trim()) { search(v); } else { renderList(state.all); }
      paintStrip();
    }, 220);
  });
  el.qClear.addEventListener("click", function () {
    el.q.value = ""; el.qClear.hidden = true; state.query = "";
    renderList(state.all); paintStrip(); el.q.focus();
  });

  var CHECK = '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M1.5 5.4 4 7.9 8.6 2.2" fill="none" stroke="#D9982E" stroke-width="1.6"/></svg>';

  function renderList(items) {
    state.shown = items;
    if (!items.length) {
      el.list.innerHTML = '<p class="list-empty">مفيش عرض بالاسم ده.</p>';
      return;
    }
    var pad = function (n) { return String(n).padStart(3, "0"); };
    var frag = document.createDocumentFragment();
    items.forEach(function (s) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "sym-row" + (state.picked.has(s.name) ? " is-on" : "");
      b.dataset.name = s.name;
      b.setAttribute("aria-pressed", state.picked.has(s.name) ? "true" : "false");
      b.innerHTML =
        '<span class="box">' + CHECK + "</span>" +
        '<span class="nm" dir="ltr">' + esc(s.name) + "</span>" +
        '<span class="idx mono">' + pad(s.idx) + "</span>";
      frag.appendChild(b);
    });
    el.list.innerHTML = "";
    el.list.appendChild(frag);
  }

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  el.list.addEventListener("click", function (ev) {
    var row = ev.target.closest(".sym-row");
    if (!row) return;
    var name = row.dataset.name;
    if (state.picked.has(name)) {
      state.picked.delete(name);
      row.classList.remove("is-on");
      row.setAttribute("aria-pressed", "false");
    } else {
      var item = null;
      for (var i = 0; i < state.shown.length; i++) { if (state.shown[i].name === name) { item = state.shown[i]; break; } }
      state.picked.set(name, item ? item.idx : 0);
      row.classList.add("is-on");
      row.setAttribute("aria-pressed", "true");
    }
    paintPicked();
  });

  function paintPicked() {
    var n = state.picked.size;
    el.picked.hidden = n === 0;
    el.pickedN.textContent = n;
    el.runN.textContent = n;
    el.run.disabled = n === 0 || state.busy;
    el.pickedList.innerHTML = "";
    state.picked.forEach(function (idx, name) {
      var li = document.createElement("li");
      li.innerHTML =
        '<span class="idx mono">' + String(idx).padStart(3, "0") + "</span>" +
        '<span class="nm" dir="ltr">' + esc(name) + "</span>" +
        '<button type="button" aria-label="شيل" data-name="' + esc(name) + '">&times;</button>';
      el.pickedList.appendChild(li);
    });
    paintStrip();
  }

  el.pickedList.addEventListener("click", function (ev) {
    var b = ev.target.closest("button[data-name]");
    if (!b) return;
    var name = b.dataset.name;
    state.picked.delete(name);
    var row = el.list.querySelector('.sym-row[data-name="' + cssEsc(name) + '"]');
    if (row) { row.classList.remove("is-on"); row.setAttribute("aria-pressed", "false"); }
    paintPicked();
  });

  function cssEsc(s) { return String(s).replace(/["\\]/g, "\\$&"); }

  el.clearAll.addEventListener("click", function () {
    state.picked.clear();
    el.list.querySelectorAll(".sym-row.is-on").forEach(function (r) {
      r.classList.remove("is-on"); r.setAttribute("aria-pressed", "false");
    });
    paintPicked();
  });

  /* ---------------- strip / steps ---------------- */
  function paintStrip(step) {
    var s = step || (state.busy ? 2 : state.lastResults ? 3 : 1);
    Array.prototype.forEach.call(el.steps.children, function (li) {
      var n = Number(li.dataset.s);
      li.classList.toggle("is-on", n === s);
      li.classList.toggle("is-done", n < s);
    });
  }

  /* ---------------- states ---------------- */
  function show(which) {
    document.body.classList.toggle("has-results", which === "results" || which === "error" || which === "empty");
    el.idle.hidden = which !== "idle";
    el.loading.hidden = which !== "loading";
    el.error.hidden = which !== "error";
    el.empty.hidden = which !== "empty";
    el.results.hidden = which !== "results";
  }

  /* ---------------- diagnose ---------------- */
  function diagnose() {
    if (!state.picked.size || state.busy) return;
    state.busy = true;
    el.run.disabled = true;
    show("loading");
    paintStrip(2);
    skeleton(TOP_N);
    if (window.innerWidth < 900) { show("loading"); }

    var body = { symptoms: Array.from(state.picked.keys()), top_n: TOP_N };

    req("/diagnose", { method: "POST", body: body }).then(function (d) {
      state.busy = false;
      state.lastResults = d;
      el.run.disabled = false;
      if (!d || !d.results || !d.results.length) {
        show("empty"); paintStrip(3); return;
      }
      renderResults(d);
      show("results");
      paintStrip(3);
      if (el.status.classList.contains("is-bad")) health();
      el.panelBody.scrollTop = 0;
    }).catch(function (e) {
      state.busy = false;
      state.lastResults = null;
      el.run.disabled = false;
      paintError(e);
      show("error");
      paintStrip(1);
    });
  }

  function skeleton(n) {
    var pad = function (i) { return String(i + 1).padStart(2, "0"); };
    var html = "";
    for (var i = 0; i < Math.max(3, Math.min(n, 5)); i++) {
      html += '<div class="skel-row"><span class="mono sk-n">' + pad(i) + "</span>" +
        '<span class="sk"><i style="width:' + (34 + ((i * 11) % 22)) + '%"></i>' +
        '<i style="width:' + (18 + ((i * 7) % 12)) + '%"></i></span>' +
        '<span class="skel-num"></span></div>';
    }
    el.skel.innerHTML = html;
  }

  function paintError(e) {
    var st = e && e.status;
    var d = e && e.data;
    el.errCode.textContent = st ? "خطأ " + st : (e && e.message === "timeout" ? "انتهت مدة الانتظار" : "مفيش اتصال");
    if (!st) {
      el.errMsg.textContent = e && e.message === "timeout"
        ? "السيرفر اتأخر في الرد."
        : "مفيش اتصال بالسيرفر.";
    } else if (st === 422) {
      el.errMsg.textContent = "الأعراض المختارة مرفوضة من السيرفر. غيّر الاختيار وجرّب تاني.";
    } else if (st >= 500) {
      el.errMsg.textContent = "السيرفر مش بترد. جرّب تاني بعد شوية.";
    } else {
      el.errMsg.textContent = "الطلب مرفوض.";
    }
    if (d && d.detail && !Array.isArray(d.detail) && d.detail.message) {
      el.errMsg.textContent = "الأعراض المختارة مش معروفة للسيرفر.";
    }
    if (!st) {
      el.status.classList.add("is-bad");
      el.status.classList.remove("is-ok");
      el.health.textContent = "مفيش اتصال";
    }
  }

  el.retry.addEventListener("click", diagnose);
  el.run.addEventListener("click", diagnose);
  $("backPick").addEventListener("click", function () {
    show("idle"); paintStrip(1);
    document.body.classList.remove("has-results");
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  el.backToPick.addEventListener("click", function () {
    show("idle"); paintStrip(1);
    if (window.innerWidth < 900) el.rail.scrollIntoView({ behavior: "smooth", block: "start" });
  });

  /* ---------------- results ---------------- */
  function renderResults(d) {
    var res = d.results || [];
    var lvl = { high: "مطابقة كاملة", medium: "مطابقة جزئية", low: "مطابقة ضعيفة" };
    el.resultsMeta.textContent = res.length + " نتيجة";

    el.unknown.hidden = !(d.unknown_symptoms && d.unknown_symptoms.length);
    if (!el.unknown.hidden) {
      el.unknown.innerHTML = "<b>أعراض اتجاهلت (مش في القاعدة):</b>" +
        d.unknown_symptoms.map(function (s) { return '<span class="ltr">' + esc(s) + "</span>"; }).join("");
    }

    el.rows.innerHTML = "";
    res.forEach(function (r, i) {
      var level = r.match_level || (r.score >= 1 ? "high" : "medium");
      var det = document.createElement("details");
      det.className = "row" + (level === "high" ? " is-high" : "");
      det.dataset.comp = r.component_id || "";

      var matched = (r.matched_symptoms || []).map(function (s) {
        return '<li dir="ltr">' + esc(s) + "</li>";
      }).join("") || '<li class="none" style="padding:0">—</li>';

      var others = (r.other_known_symptoms || []).map(function (s) {
        return '<li dir="ltr">' + esc(s) + "</li>";
      }).join("");

      var procs = (r.procedures || []).map(function (p) {
        var outs = (p.possible_results || []).map(function (o) {
          return '<li dir="ltr">' + esc(o) + "</li>";
        }).join("");
        return '<li class="proc"><span class="pid mono">' + esc(p.id || "") +
          '</span><span class="pname" dir="ltr">' + esc(p.name) + "</span>" +
          (outs ? '<ul class="out">' + outs + "</ul>" : "") + "</li>";
      }).join("") || '<li class="none">—</li>';

      var fired = (r.rules_fired || []).map(function (x) { return "<span>" + esc(x) + "</span>"; }).join("");

      det.innerHTML =
        '<summary class="row-sum">' +
          '<span class="rank mono">' + String(i + 1).padStart(2, "0") + '<span class="tw"></span></span>' +
          '<span class="comp" dir="ltr">' + esc(r.component) + "</span>" +
          '<span class="sys"><span class="sysname" dir="ltr">' + esc(r.system) + "</span>" +
            '<span class="codes mono" dir="ltr">' + esc(r.system_id || "") + " · " + esc(r.component_id || "") + "</span></span>" +
          '<span class="frac mono"><b>' + (r.matched_symptoms || []).length + "</b>/" +
            ((r.matched_symptoms || []).length + (r.other_known_symptoms || []).length) + "</span>" +
          '<span class="score"><span class="num mono">' + Number(r.score).toFixed(1) + "</span>" +
            '<span class="bar"><i style="width:' + Math.max(2, Math.round(r.score * 100)) + '%"></i></span>' +
            '<span class="lvl">' + (lvl[level] || level) + "</span></span>" +
        "</summary>" +
        '<div class="row-body">' +
          '<div class="colA">' +
            '<div class="block"><h4>أعراض مطابقة <span class="mono">' +
              (r.matched_symptoms || []).length + "/" + ((r.matched_symptoms || []).length + (r.other_known_symptoms || []).length) +
              "</span></h4><ul class=\"symlist\">" + matched + "</ul></div>" +
            (others ? '<div class="block"><h4>أعراض معروفة أخرى</h4><ul class="symlist is-dim">' + others + "</ul></div>" : "") +
          "</div>" +
          '<div class="colB"><div class="block"><h4>فحوصات مقترحة <span class="mono">' + (r.procedures || []).length + "</span></h4>" +
            '<ol class="procs">' + procs + "</ol></div></div>" +
          '<div class="block block-why"><details class="why"><summary><span>ليه النتيجة دي؟</span>' +
            (fired ? '<span class="rchips">' + fired + "</span>" : "") + "</summary>" +
            '<div class="why-inner"><p dir="ltr">' + esc(r.explanation || "") + "</p></div></details></div>" +
        "</div>";

      el.rows.appendChild(det);
    });

  }

  /* ---------------- rules ---------------- */
  var GLOSS = {
    R1: "العرض → المكوّن",
    R2: "المكوّن → الفحوصات",
    R3: "الفحص → النتايج",
    R4: "المكوّن → النظام"
  };

  function renderRules() {
    var fired = {};
    if (state.lastResults && state.lastResults.results) {
      state.lastResults.results.forEach(function (r) {
        (r.rules_fired || []).forEach(function (x) { fired[x] = true; });
      });
    }
    el.rules.innerHTML = (state.rules || []).map(function (r) {
      return '<div class="rule' + (fired[r.id] ? " is-fired" : "") + '">' +
        '<div><span class="rid mono">' + esc(r.id) + "</span>" +
        (fired[r.id] ? '<span class="rflag">اتطبقت</span>' : "") + "</div>" +
        '<div><p class="rtext" dir="ltr">' + esc(r.description) + "</p>" +
        '<p class="rgloss">' + (GLOSS[r.id] || "") + "</p></div></div>";
    }).join("");
  }

  function openView(v) {
    state.view = v;
    el.viewDiagnose.hidden = v !== "diagnose";
    el.viewRules.hidden = v !== "rules";
    Array.prototype.forEach.call(document.querySelectorAll(".tab"), function (t) {
      t.classList.toggle("is-on", t.dataset.view === v);
    });
    if (v === "rules") {
      if (state.rules) { renderRules(); return; }
      el.rules.innerHTML = '<p class="list-empty">…</p>';
      req("/rules").then(function (d) {
        state.rules = (d && d.rules) || [];
        renderRules();
      }).catch(function () {
        el.rules.innerHTML = '<p class="list-empty">تعذّر تحميل القواعد.</p>';
      });
    }
  }

  document.querySelectorAll(".tab").forEach(function (t) {
    t.addEventListener("click", function () { openView(t.dataset.view); });
  });

  /* ---------------- boot ---------------- */
  health();
  loadSymptoms().then(paintStrip).catch(function () { paintStrip(); });
  paintStrip(1);
  paintPicked();
})();
