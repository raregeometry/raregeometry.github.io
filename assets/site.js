/* The Rare Geometry site's own script. It runs on its own, loads nothing from anyone else and sends nothing anywhere.
   Every page works without it: it adds the folding posters, the product demos and the way things arrive. */
(function () {
  "use strict";
  const doc = document, root = doc.documentElement;
  const $ = (s, e = doc) => e.querySelector(s), $$ = (s, e = doc) => [...e.querySelectorAll(s)];
  const calm = matchMedia("(prefers-reduced-motion: reduce)"), wide = matchMedia("(min-width: 901px)");
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const paper = (kind, value) => { const s = window.Fold && window.Fold.site; if (s) s.play(kind, value); };
  addEventListener("load", () => setTimeout(() => root.classList.add("is-ready"), 150));
  const thrifty = navigator.connection && navigator.connection.saveData;

  // ---------- things below the first screen arrive as they are reached
  if (!calm.matches && "IntersectionObserver" in window) {
    const seen = new IntersectionObserver((list) => list.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("is-in"); seen.unobserve(e.target); } }), { rootMargin: "0px 0px -9% 0px" });
    const wait = (el, how) => { if (el.getBoundingClientRect().top > innerHeight * 0.96) { el.classList.add(how); seen.observe(el); } };
    $$("[data-in], .features .section-head > *, .versions .section-head > *, .film-section .section-head > *, .shots .section-head > *, .plate-text, .steps > li, .spec-grid > *").forEach((el) => wait(el, "will-in"));
    $$(".steps > li").forEach((li, i) => li.style.setProperty("--i", i * 1.6));
    // pictures unroll from the top, then the clipping goes away so shadows and paper corners show
    const open = $$(".plate > figure, .mosaic > figure, .plate > .spread, .chapter .view, .film .view"); open.forEach((el) => { wait(el, "will-open"); el.addEventListener("transitionend", (e) => { if (e.target === el && e.propertyName === "clip-path") el.classList.remove("will-open", "is-in"); }); });
  }

  const chapters = $$(".chapter");

  // ---------- the header takes the colour of the sheet under it
  const head = $(".site-header");
  if (head && "IntersectionObserver" in window) {
    const sheets = $$("[data-sheet]"), bar = $('meta[name="theme-color"]'); let marks = null, watch = null;
    if (chapters.length) {
      marks = doc.createElement("ul"); marks.className = "marks"; marks.setAttribute("aria-label", "Products on this page");
      chapters.forEach((c) => { const li = doc.createElement("li"), a = doc.createElement("a"), i = doc.createElement("span"); a.href = "#" + c.id; a.title = c.dataset.name; a.setAttribute("aria-label", c.dataset.name); i.style.setProperty("--c", c.dataset.accent); a.append(i); li.append(a); marks.append(li); });
      $(".header-row").append(marks);
    }
    const under = (el) => {
      const s = getComputedStyle(el); head.style.setProperty("--head", s.backgroundColor); head.style.setProperty("--head-text", s.color); if (bar) bar.content = s.backgroundColor;
      if (marks) { const at = chapters.indexOf(el); marks.classList.toggle("is-on", at >= 0); $$("a", marks).forEach((a, i) => (i === at ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current"))); }
    };
    const line = () => { if (watch) watch.disconnect(); const h = head.offsetHeight, y = Math.round(h * 0.6); watch = new IntersectionObserver((l) => l.forEach((e) => { if (e.isIntersecting) under(e.target); }), { rootMargin: `-${y}px 0px -${Math.max(0, innerHeight - y - 1)}px 0px` }); sheets.forEach((s) => watch.observe(s)); };
    line(); let t = 0; addEventListener("resize", () => { clearTimeout(t); t = setTimeout(line, 120); });
  }

  // ---------- six posters on one folded strip
  const fan = $(".fan");
  if (fan) (function () {
    const items = $$("li", fan), n = items.length, roomy = matchMedia("(min-width: 1181px)"); let open = -1, raf = 0, last = 0, W = 0, H = 0, live = false, arrived = calm.matches, u = { x: calm.matches ? 1 : 0.3, v: 0 };
    const w = items.map(() => ({ x: 1 / n, v: 0 }));
    const step = (s, to, dt, k, c) => { const m = Math.max(1, Math.ceil(dt / 0.008)), h = dt / m; for (let i = 0; i < m; i++) { s.v += ((to - s.x) * k - s.v * c) * h; s.x += s.v * h; } return Math.abs(to - s.x) + Math.abs(s.v) * 0.05 > 0.0003; };
    const draw = () => {
      const each = W / n, rest = 0.4 * each, len = Math.hypot(each, rest), spread = Math.min(1, u.x), depth = spread > 0.998 ? rest * (open < 0 ? 1 : 0.86) : Math.sqrt(Math.max(rest * rest, len * len - each * each * spread * spread)); let x = 0;
      items.forEach((li, i) => {
        const wi = w[i].x * W * spread, z0 = i % 2 ? -depth : 0, z1 = i % 2 ? 0 : -depth, l = Math.hypot(wi, depth), a = Math.asin((z0 - z1) / l);
        li.style.width = l.toFixed(2) + "px"; li.style.transform = `translate3d(${x.toFixed(2)}px,0,${z0.toFixed(2)}px) rotateY(${a.toFixed(4)}rad)`; li.style.setProperty("--shade", clamp(0.04 + Math.sin(a) * 0.72, 0, 0.62).toFixed(3)); x += wi;
      });
    };
    const tick = (ms) => {
      raf = 0; const now = ms / 1000, dt = Math.min(0.05, last ? now - last : 0.016); let more = false; const wide0 = Math.min((H * 2) / 3, W * 0.3) / W;
      if (arrived) more = step(u, 1, dt, 34, 11.5) || more;
      const at = u.x > 0.9 ? open : -1; items.forEach((_, i) => { more = step(w[i], at < 0 ? 1 / n : i === at ? wide0 : (1 - wide0) / (n - 1), dt, 170, 25) || more; });
      const sum = w.reduce((a, s) => a + s.x, 0); w.forEach((s) => (s.x /= sum)); draw(); last = more ? now : 0; if (more) raf = requestAnimationFrame(tick);
    };
    const go = () => { if (!live) return; if (calm.matches) { u.x = 1; const wide0 = Math.min((H * 2) / 3, W * 0.3) / W; w.forEach((s, i) => { s.x = open < 0 ? 1 / n : i === open ? wide0 : (1 - wide0) / (n - 1); s.v = 0; }); draw(); return; } if (!raf) raf = requestAnimationFrame(tick); };
    const pick = (i) => { if (open === i) return; open = i; items.forEach((li, k) => li.classList.toggle("is-open", k === i)); if (live) go(); };
    const size = () => { const on = roomy.matches; if (!on) { live = false; fan.classList.remove("is-live"); fan.style.removeProperty("--closed"); items.forEach((li) => { li.style.cssText = ""; }); return; } W = fan.clientWidth; H = fan.clientHeight; fan.style.setProperty("--closed", Math.floor((W - Math.min((H * 2) / 3, W * 0.3)) / (n - 1)) + "px"); live = true; fan.classList.add("is-live"); draw(); go(); };
    let leave = 0; items.forEach((li, i) => { li.addEventListener("pointerenter", (e) => { if (e.pointerType !== "touch") { clearTimeout(leave); pick(i); } }); li.addEventListener("focusin", () => { clearTimeout(leave); pick(i); }); });
    const rest = () => { clearTimeout(leave); leave = setTimeout(() => { if (!fan.matches(":hover, :focus-within")) pick(-1); }, 160); }; fan.addEventListener("pointerleave", rest); fan.addEventListener("focusout", rest);
    new ResizeObserver(size).observe(fan); size();
    new IntersectionObserver((l, o) => { if (l.some((e) => e.isIntersecting)) { o.disconnect(); arrived = true; go(); } }, { threshold: 0.35 }).observe(fan);
    // on phones they are a row to swipe: say which one it is
    const at = document.createElement("div"), word = document.createElement("b"); at.className = "fan-at"; at.setAttribute("aria-hidden", "true"); const marks = items.map((li) => { const i = document.createElement("i"); i.className = li.className; return at.appendChild(i); }); at.append(word); fan.after(at); let seen = -1;
    const where = () => { const each = items[1].offsetLeft - items[0].offsetLeft, end = fan.scrollWidth - fan.clientWidth, i = fan.scrollLeft > end - 4 && end > 0 ? n - 1 : clamp(Math.round(fan.scrollLeft / (each || 1)), 0, n - 1); if (i === seen) return; if (seen >= 0) marks[seen].classList.remove("is-on"); marks[seen = i].classList.add("is-on"); word.textContent = `${i + 1} of ${n}`; };
    fan.addEventListener("scroll", where, { passive: true }); where();
  })();

  // ---------- press the paper logo and it folds itself again
  $$('[data-fold="rg"], [data-fold="close"]').forEach((el) => { const b = $(".nudge", el); if (b) b.addEventListener("click", () => { const s = window.Fold && window.Fold.site; if (s) s.refold(el); }); });

  // ---------- the product demos: real recordings that answer to you
  const near = (el, run, margin = "90% 0px") => new IntersectionObserver((l, o) => { if (l.some((e) => e.isIntersecting)) { o.disconnect(); run(); } }, { rootMargin: margin }).observe(el);
  const reached = (el, run, wait = 700) => { if (calm.matches || thrifty) return; let t = 0; const o = new IntersectionObserver((l) => { clearTimeout(t); if (l[l.length - 1].isIntersecting) t = setTimeout(() => { o.disconnect(); run(); }, wait); }, { threshold: 0.6 }); o.observe(el); };

  $$("video[data-poster]").forEach((v) => near(v, () => { v.poster = v.dataset.poster; }, "170% 0px"));

  // a stack of clips in one frame: only one shows, each starts from its own first picture
  function reel(view) {
    const clips = {}; $$("video", view).forEach((v) => { v.muted = true; clips[v.dataset.clip] = v; });
    const load = () => Object.values(clips).forEach((v) => { if (!v.src) { v.src = v.dataset.src; v.preload = "auto"; v.load(); } });
    const show = (name) => Object.entries(clips).forEach(([k, v]) => { v.style.visibility = k === name ? "visible" : "hidden"; if (k !== name) v.pause(); });
    let stop = 0;
    const play = (name, from = 0, to = 0) => new Promise((done) => {
      load(); const v = clips[name], id = ++stop; const begin = () => { if (id !== stop) return; show(name); v.play().catch(() => {}); };
      if (Math.abs(v.currentTime - from) > 0.02) { v.addEventListener("seeked", begin, { once: true }); v.currentTime = from; } else begin();
      v.onended = () => { if (id === stop) done(true); };
      const look = () => { if (id !== stop) return done(false); if (to && v.currentTime >= to - 0.012) { v.pause(); return done(true); } if (!v.ended) next(); }, next = () => (v.requestVideoFrameCallback ? v.requestVideoFrameCallback(look) : requestAnimationFrame(look)); if (to) next();
    });
    return { clips, load, show, play };
  }
  const press = (row, name) => $$("button", row).forEach((b) => b.setAttribute("aria-pressed", String(b.value === name)));
  const invite = (view, on) => view.classList.toggle("is-inviting", on && !calm.matches);
  const nudge = (stage, run) => { const b = $(".nudge", stage.closest("section")); if (b && run) b.addEventListener("click", run); return b; };

  const DEMOS = {
    // Shipready: the menu itself, from captures of every page
    menu(stage, view) {
      const src = view.dataset.pages, S = 1600, T = 900, spot = (x, y, w, h, label, to, state) => ({ x, y, w, h, label, to, state });
      const main = ["Continue", "New Game", "Load Game", "Settings", "Credits"], pause = ["Resume", "Save Game", "Settings", "Main Menu"], tabs = ["Display", "Graphics", "Audio", "Controls", "Accessibility", "Gameplay"];
      const PAGES = {
        title: { img: "title", spots: [spot(800, 450, 1600, 900, "Press any key to start", "menu")] },
        menu: { img: "menu-1", set: "menu", box: [556, 180, 488, 540], back: "title", spots: main.map((t, i) => spot(800, [437, 494, 550, 607, 664][i], 424, 54, t, ["game", "game", "load", "settings", "credits"][i], i + 1)) },
        settings: { img: "set-1", set: "set", box: [276, 200, 1048, 546], back: "menu", spots: [...tabs.map((t, i) => spot([392, 555, 718, 882, 1045, 1208][i], 237, 160, 56, t, "", i + 1)), spot(509, 779, 164, 52, "Apply", "back"), spot(688, 779, 164, 52, "Cancel", "back")] },
        load: { img: "load", back: "menu", spots: [spot(1165, 243, 112, 56, "Load slot 1", "game"), spot(1307, 101, 128, 56, "Back", "menu")] },
        credits: { img: "credits", back: "menu", spots: [spot(800, 733, 200, 62, "Back", "menu")] },
        game: { img: "game", back: "pause", spots: [spot(800, 450, 1600, 900, "Pause the game", "pause")] },
        pause: { img: "pause-1", set: "pause", box: [575, 280, 450, 340], back: "game", spots: pause.map((t, i) => spot(800, [397, 453, 510, 567][i], 392, 54, t, ["game", "save", "settings", "menu"][i], i + 1)) },
        save: { img: "save-1", set: "save", box: [195, 40, 1210, 810], back: "pause", spots: [spot(1282, 243, 112, 56, "Save to slot 1", "", 2), spot(1307, 101, 128, 56, "Back", "pause")] },
      };
      const say = $("[data-say]", stage), words = { title: "The title screen. Press it to start.", menu: "The main menu. Pick anything.", settings: "Settings: six tabs, 92 settings.", load: "Load Game, with the slot saved a moment ago.", credits: "Credits.", game: "In the game. Press it to pause.", pause: "Paused. Save, or go back.", save: "Save Game: pick a slot." };
      let at = "", from = "menu"; const first = $("img", view);
      Object.entries(PAGES).forEach(([name, p]) => {
        const el = doc.createElement("div"); el.className = "menu-page"; p.el = el; const img = doc.createElement("img"); img.alt = ""; img.decoding = "async"; img.dataset.src = src + p.img + ".webp"; el.append(img); p.imgs = [img]; p.states = {};
        if (p.set) { const list = name === "settings" ? [2, 3, 4, 5, 6] : name === "menu" ? [2, 3, 4, 5] : name === "pause" ? [2, 3, 4] : [2]; list.forEach((k) => { const s = doc.createElement("img"); s.alt = ""; s.className = "state"; s.dataset.src = src + p.set + "-" + k + ".webp"; const [x, y, w, h] = p.box; s.style.cssText = `left:${(x / S) * 100}%;top:${(y / T) * 100}%;width:${(w / S) * 100}%;height:${(h / T) * 100}%`; el.append(s); p.imgs.push(s); p.states[k] = s; }); }
        const light = (k) => Object.entries(p.states).forEach(([n, s]) => s.classList.toggle("is-on", +n === k)); p.light = light;
        p.spots.forEach((s) => {
          const b = doc.createElement("button"); b.type = "button"; b.className = "spot"; b.setAttribute("aria-label", s.label); b.style.cssText = `left:${((s.x - s.w / 2) / S) * 100}%;top:${((s.y - s.h / 2) / T) * 100}%;width:${(s.w / S) * 100}%;height:${(s.h / T) * 100}%`;
          if (s.state && name !== "settings" && name !== "save") { b.addEventListener("pointerenter", () => light(s.state)); b.addEventListener("focus", () => light(s.state)); }
          b.addEventListener("click", () => { paper("sail"); if (s.to) { if (s.to === "settings") from = name; go(s.to === "back" ? from : s.to, b === doc.activeElement); } else { light(s.state); if (name === "save" && say) say.textContent = "Saved to slot 1, with a picture and the play time."; if (name === "settings" && say) say.textContent = s.label + " settings."; } });
          el.append(b);
        });
        view.append(el);
      });
      const fetchAll = () => Object.values(PAGES).forEach((p) => p.imgs.forEach((i) => { if (!i.src) i.src = i.dataset.src; }));
      const go = (name, focus) => { const p = PAGES[name]; if (!p) return; fetchAll(); if (at) PAGES[at].el.classList.remove("is-on"); at = name; if (name !== "settings" || true) p.light(name === "save" || name === "settings" ? 0 : 1); p.el.classList.add("is-on"); if (say) say.textContent = words[name]; if (focus) { const b = $("button", p.el); if (b) b.focus({ preventScroll: true }); } };
      view.addEventListener("keydown", (e) => { const p = PAGES[at], list = $$("button", p.el), i = list.indexOf(doc.activeElement); if (e.key === "Escape" && p.back) { e.preventDefault(); go(p.back === "menu" && at === "settings" ? from : p.back, true); } else if (/^Arrow(Down|Right|Up|Left)$/.test(e.key) && i >= 0) { e.preventDefault(); list[(i + (/Down|Right/.test(e.key) ? 1 : -1) + list.length) % list.length].focus({ preventScroll: true }); } });
      nudge(stage, () => paper("sail"));
      near(view, () => { fetchAll(); const im = PAGES.menu.imgs[0]; const ready = () => { go(calm.matches || thrifty ? "menu" : "title"); if (first) setTimeout(() => (first.style.visibility = "hidden"), 400); }; im.decode ? im.decode().then(ready, ready) : ready(); });
      reached(view, () => { if (at === "title") { paper("sail"); go("menu"); } }, 1500);
    },

    // Snapbuild: the same street, put together three ways
    street(stage, view) {
      const r = reel(view), row = $(".picks", stage), WAYS = ["rise", "drop", "pop"]; let way = 0; const run = (how) => { way = WAYS.indexOf(how); press(row, how); paper("house", how); r.play("snap-" + how); }; nudge(stage, () => run(WAYS[(way + 1) % 3]));
      near(view, r.load); $$("button", row).forEach((b) => b.addEventListener("click", () => run(b.value))); reached(view, () => run("rise"), 900);
    },

    // Bearing: turn on the spot by dragging the picture
    turn(stage, view) {
      const tape = $(".tape", stage.closest("section")); let slide = () => {};
      if (tape) {
        const roll = doc.createElement("div"), mark = doc.createElement("i"), NAMES = { 0: "N", 45: "NE", 90: "E", 135: "SE", 180: "S", 225: "SW", 270: "W", 315: "NW" }; let ppd = 12, at = 0; roll.className = "roll"; mark.className = "tape-mark";
        for (let d = -180; d < 540; d += 15) { const k = (d + 360) % 360, m = doc.createElement(NAMES[k] ? "b" : "span"); m.textContent = NAMES[k] || k; m.style.setProperty("--d", d); roll.append(m); }
        tape.append(roll, mark); slide = (s) => { at = s; roll.style.transform = `translate3d(${(-ppd * ((((s / 7.5) * 360) % 360 + 360) % 360)).toFixed(2)}px,0,0)`; };
        new ResizeObserver(() => { ppd = view.clientWidth / 120; roll.style.setProperty("--ppd", ppd); slide(at); }).observe(view); // one degree on the strip is one degree in the picture
      }
      const v = $("video", view), LEN = 7.5; let t = 0, x = 0, vel = 0, raf = 0, idle = 0, held = false, last = 0; v.muted = true; v.loop = true;
      const load = () => { if (!v.src) { v.src = v.dataset.src; v.preload = "auto"; v.load(); } }, needle = (s) => { paper("compass", -(s / LEN) * Math.PI * 2); slide(s); }; // the recording starts facing north and turns clockwise; the paper needle keeps pointing north
      const mod = (s) => ((s % LEN) + LEN) % LEN; let turns = 0, before = 0;
      const seek = () => { if (!v.seeking && Math.abs(v.currentTime - mod(t)) > 0.008) v.currentTime = Math.min(LEN - 0.017, mod(t)); };
      const loop = (ms) => { raf = 0; const dt = Math.min(0.05, last ? (ms - last) / 1000 : 0.016); last = ms; if (!held) { t += vel * dt; vel *= Math.exp(-dt * 3.2); } seek(); needle(t); if (held || Math.abs(vel) > 0.02 || Math.abs(v.currentTime - mod(t)) > 0.02) raf = requestAnimationFrame(loop); else { last = 0; } };
      const wake = () => { if (!raf) { last = 0; raf = requestAnimationFrame(loop); } };
      const stopAuto = () => { if (idle) { idle = 0; v.pause(); t = v.currentTime + turns * LEN; } };
      const auto = () => { if (calm.matches || idle) return; load(); idle = 1; turns = 0; before = mod(t); v.playbackRate = 0.72; if (Math.abs(v.currentTime - before) > 0.03) v.currentTime = before; v.play().catch(() => {}); const start = before; const follow = () => { if (!idle) return; if (v.currentTime + 0.5 < before) turns++; before = v.currentTime; needle(before + turns * LEN); if (turns * LEN + before - start >= LEN - 0.05) { stopAuto(); return; } requestAnimationFrame(follow); }; follow(); };
      const drop = () => { if (!held) return; held = false; vel = clamp(vel, -4, 4); for (const el of [view, tape]) if (el) el.classList.remove("is-dragging"); wake(); };
      for (const el of [view, tape]) if (el) { // take hold of the picture or of the strip: both stay under the finger
        el.addEventListener("pointerdown", (e) => { if (e.button) return; load(); stopAuto(); held = true; x = e.clientX; vel = 0; el.setPointerCapture(e.pointerId); el.classList.add("is-dragging"); invite(view, false); wake(); });
        el.addEventListener("pointermove", (e) => { if (!held) return; const d = ((x - e.clientX) / view.clientWidth) * (LEN / 3); x = e.clientX; t += d; vel = vel * 0.6 + (d / 0.016) * 0.4; wake(); });
        el.addEventListener("pointerup", drop); el.addEventListener("pointercancel", drop);
      }
      view.addEventListener("keydown", (e) => { const k = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (!k) return; e.preventDefault(); load(); stopAuto(); if (calm.matches) { t += k * 0.25; vel = 0; } else vel = clamp(vel + k * 0.9, -3, 3); wake(); });
      const hand = nudge(stage); let grip = 0; const angle = (e) => { const r = hand.getBoundingClientRect(); return Math.atan2(e.clientY - r.top - r.height * 0.5, e.clientX - r.left - r.width * (wide.matches ? 0.542 : 0.458)); };
      if (hand) {
        hand.addEventListener("pointerdown", (e) => { if (e.button) return; load(); stopAuto(); held = true; vel = 0; grip = angle(e); hand.setPointerCapture(e.pointerId); wake(); });
        hand.addEventListener("pointermove", (e) => { if (!held) return; const a = angle(e); let d = a - grip; if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; grip = a; const s = (-d / (Math.PI * 2)) * LEN; t += s; vel = vel * 0.6 + (s / 0.016) * 0.4; wake(); });
        hand.addEventListener("pointerup", drop); hand.addEventListener("pointercancel", drop);
      }
      near(view, load); reached(view, auto, 700);
    },

    // Interactra: pull the lever
    lever(stage, view) {
      const r = reel(view), b = $(".spot", view), say = $("[data-say]", stage); let on = false, busy = false;
      const pull = async () => { if (busy) return; busy = true; invite(view, false); on = !on; b.setAttribute("aria-pressed", String(on)); setTimeout(() => paper("lever", on), 40); await r.play(on ? "int-on" : "int-off"); if (say) say.textContent = on ? "Lamp on, door open." : "Lamp off, door shut."; busy = false; };
      near(view, r.load); nudge(stage, pull); b.addEventListener("click", pull); reached(view, () => { if (!on && !busy) pull().then(() => invite(view, true)); }, 900); if (thrifty || calm.matches) invite(view, true);
    },

    // Responsive FX: one swing, three surfaces, side by side
    strike(stage, view) {
      const cuts = $$(".cut", view), HIT = { wood: 0.28, armour: 0.24, glass: 0.24 }, film = (c) => $("video", c); let at = 0, free = !calm.matches && !thrifty, run = [];
      const load = () => cuts.forEach((c) => { const v = film(c); if (!v.src) { v.muted = true; v.src = v.dataset.src; v.preload = "auto"; v.load(); } });
      const hit = (c) => { load(); at = cuts.indexOf(c); cuts.forEach((o) => o.classList.toggle("is-on", o === c)); const v = film(c), go = () => { v.play().catch(() => {}); setTimeout(() => paper("impact"), HIT[c.value] * 1000); }; v.pause(); if (v.currentTime > 0.02) { v.addEventListener("seeked", go, { once: true }); v.currentTime = 0; } else go(); };
      const stop = () => { run.forEach(clearTimeout); run = []; free = false; };
      cuts.forEach((c) => { c.addEventListener("click", () => { stop(); hit(c); }); c.addEventListener("pointerenter", (e) => { if (e.pointerType === "touch" || c.classList.contains("is-on") || run.length) return; hit(c); }); });
      nudge(stage, () => { stop(); hit(cuts[(at + 1) % 3]); });
      near(view, load); reached(view, () => { if (free) run = cuts.map((c, i) => setTimeout(() => { hit(c); if (i === 2) run = []; }, i * 950)); }, 600);
    },

    // Photoworthy: press the shutter on the instant camera
    shutter(stage, view) {
      const r = reel(view), b = $(".spot", view), say = $("[data-say]", stage), SHOTS = [["pho-a", 0.56, 3.2, "Caught mid-air: Gold, 89 points."], ["pho-b", 0.18, 2.78, "Facing away and off centre: Gold, 70 points."]]; let k = 0, busy = false;
      const snap = async (whole) => { if (busy) return; busy = true; invite(view, false); const [name, from, hold, words] = SHOTS[k++ % 2]; if (say) say.textContent = "Developing."; setTimeout(() => paper("frame"), whole ? 700 : 140); await r.play(name, whole ? 0 : from, hold); if (say) say.textContent = words; busy = false; };
      near(view, r.load); nudge(stage, () => snap(false)); b.addEventListener("click", () => snap(false)); reached(view, () => { if (!k) snap(true).then(() => invite(view, true)); }, 800); if (thrifty || calm.matches) invite(view, true);
    },

    // One view in several versions: each new one is wiped in behind a paper edge
    swap(stage, view) {
      const leaves = $$(".leaf", view), row = $(".picks", stage), buttons = $$("button", row), say = $("[data-say]", stage), edge = $(".crease", view), LEAN = 6, W = 0.7; let at = 0, turn = 0;
      const mark = () => { const b = buttons[at]; row.style.cssText = `--x:${b.offsetLeft}px;--y:${b.offsetTop}px;--w:${b.offsetWidth}px;--h:${b.offsetHeight}px`; };
      const used = (i) => getComputedStyle(i).display !== "none"; // phones leave the editor window out
      const load = (leaf) => Promise.all($$("img", leaf).filter(used).map((i) => { if (i.dataset.src) { if (i.dataset.srcset) i.srcset = i.dataset.srcset; i.src = i.dataset.src; delete i.dataset.src; } i.loading = "eager"; return Promise.race([i.decode().catch(() => {}), new Promise((r) => setTimeout(r, 2500))]); }));
      const show = async (k) => {
        if (k === at) return; const id = ++turn, back = k < at, old = leaves[at], leaf = leaves[k]; at = k; press(row, leaf.dataset.leaf); mark(); if (say) say.textContent = leaf.dataset.line;
        await load(leaf); if (id !== turn) return;
        leaves.forEach((l) => (l.style.zIndex = l === leaf ? 2 : l === old ? 1 : 0)); leaf.classList.add("is-on");
        const rest = () => { if (id === turn) leaves.forEach((l) => l.classList.toggle("is-on", l === leaf)); };
        if (calm.matches) return rest();
        const from = back ? -LEAN - W : 100 + LEAN + W, to = back ? 100 + LEAN + W : -LEAN - W, time = { duration: 620, easing: "cubic-bezier(0.3,0.85,0.3,1)" };
        const cut = (x) => (back ? `polygon(-40% 0, ${x + LEAN}% 0, ${x - LEAN}% 100%, -40% 100%)` : `polygon(${x + LEAN}% 0, 140% 0, 140% 100%, ${x - LEAN}% 100%)`), strip = (x) => `polygon(${x + LEAN - W}% 0, ${x + LEAN + W}% 0, ${x - LEAN + W}% 100%, ${x - LEAN - W}% 100%)`;
        edge.animate([{ clipPath: strip(from), opacity: 1 }, { clipPath: strip(to), opacity: 1 }], time); leaf.animate([{ clipPath: cut(from) }, { clipPath: cut(to) }], time).finished.then(rest, () => {});
      };
      buttons.forEach((b, k) => b.addEventListener("click", () => show(k)));
      row.addEventListener("keydown", (e) => { const d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key]; if (!d) return; e.preventDefault(); const k = (buttons.indexOf(doc.activeElement) + d + buttons.length) % buttons.length; buttons[k].focus({ preventScroll: true }); show(k); });
      new ResizeObserver(() => { mark(); load(leaves[at]); }).observe(row); mark(); requestAnimationFrame(() => row.classList.add("is-live")); if (!thrifty) near(view, () => leaves.forEach(load), "60% 0px");
    },

    // Two captures of one view: the fold between them follows the pointer, a finger or the arrow keys
    compare(stage, view) {
      const r = $("input", view), set = (v) => stage.style.setProperty("--at", v); r.addEventListener("input", () => { stage.classList.remove("is-easing"); set(r.value); });
      if (calm.matches || thrifty) return; set(100); let touched = false; r.addEventListener("input", () => (touched = true), { once: true });
      new IntersectionObserver((l, o) => { if (l.some((e) => e.isIntersecting)) { o.disconnect(); setTimeout(() => { if (!touched) { stage.classList.add("is-easing"); set(r.defaultValue); } }, 420); } }, { threshold: 0.6 }).observe(view);
    },

    // One moment, picture by picture
    scrub(stage, view) {
      const r = $("input", stage), pics = $$("img", view), set = (k) => { pics.forEach((p, i) => p.classList.toggle("is-on", i === k)); stage.style.setProperty("--at", (k / (pics.length - 1)) * 100); }; let run = 0;
      r.addEventListener("input", () => { clearInterval(run); set(+r.value); }); set(0);
      reached(view, () => { let k = 0; run = setInterval(() => { r.value = ++k; set(k); if (k >= pics.length - 1) clearInterval(run); }, 190); }, 500);
    },
  };
  $$("[data-demo]").forEach((stage) => { const view = $(".view", stage), run = DEMOS[stage.dataset.demo]; if (view && run) run(stage, view); });

  // ---------- the paper remembers: every demo you try leaves its colour in the logo at the end of the page (kept in this tab only)
  const note = $(".tried");
  if (note && chapters.length) (function () {
    const ids = chapters.map((c) => c.id), names = chapters.map((c) => c.dataset.name); let tried = []; try { tried = (JSON.parse(sessionStorage.getItem("tried")) || []).filter((i) => ids.includes(i)); } catch (e) { /* then only until the page closes */ }
    const tell = () => {
      const on = ids.map((id, i) => i).filter((i) => tried.includes(ids[i])), s = window.Fold && window.Fold.site; if (s) s.ink(on); if (!on.length) return;
      const list = on.map((i) => names[i]), last = list.pop(); note.textContent = on.length === ids.length ? "You tried all six, and the logo wears every colour." : `The logo took its colour from ${on.length === 1 ? "the demo" : "each demo"} you tried: ${list.length ? list.join(", ") + " and " : ""}${last}.`;
    };
    const use = (e) => { const c = e.currentTarget; if (!e.isTrusted || tried.includes(c.id) || !e.target.closest(".stage, .nudge") || (e.type === "keydown" && !/^(Enter| |Arrow)/.test(e.key))) return; tried.push(c.id); try { sessionStorage.setItem("tried", JSON.stringify(tried)); } catch (x) { /* private window */ } tell(); };
    chapters.forEach((c) => { c.addEventListener("pointerup", use); c.addEventListener("keydown", use); }); doc.addEventListener("fold", tell); tell();
  })();

  // ---------- between a chapter and its product's page, the picture and the name travel with you
  const travel = (e, url) => {
    if (e.viewTransition) e.viewTransition.ready.catch(() => {}); // a browser may drop the journey; the page is there either way
    if (!e.viewTransition || calm.matches || !url) return; const slug = new URL(url).pathname.replace(/index\.html$/, "").split("/").filter(Boolean).pop() || "", part = doc.getElementById(slug); if (!part || !part.classList.contains("chapter")) return; // the product page names its own parts in styles.css
    const list = [[$(".view", part), "product-view"], [$(".wordmark", part), "product-name"]].filter(([el]) => { if (!el) return false; const r = el.getBoundingClientRect(); return r.bottom > 60 && r.top < innerHeight; }); list.forEach(([el, name]) => (el.style.viewTransitionName = name));
    const clear = () => list.forEach(([el]) => (el.style.viewTransitionName = "")); e.viewTransition.finished.then(clear, clear);
  };
  addEventListener("pageswap", (e) => travel(e, e.activation && e.activation.entry && e.activation.entry.url));
  addEventListener("pagereveal", (e) => travel(e, window.navigation && navigation.activation && navigation.activation.from && navigation.activation.from.url));

  // ---------- short recordings that loop while they are on screen
  $$("video[data-loop]").forEach((v) => { v.muted = true; if (calm.matches || thrifty || !("IntersectionObserver" in window)) { v.controls = true; return; } new IntersectionObserver((l) => l.forEach((e) => { if (e.isIntersecting) v.play().catch(() => {}); else v.pause(); }), { threshold: 0.35 }).observe(v); });

  // ---------- the trailer plays in its own frame, from this site. Without this script its picture is a link to YouTube
  $$(".film-open").forEach((open) => {
    const view = open.parentElement, ways = [open, ...$$('a[href="#trailer"]')]; let film = null;
    const still = () => new Promise((done) => { let y = NaN, since = 0; (function look(now) { if (scrollY !== y) { y = scrollY; since = now; } if (now - since > 140) done(); else requestAnimationFrame(look); })(performance.now()); });
    const make = () => {
      film = doc.createElement("video"); film.controls = film.playsInline = true; film.width = 1920; film.height = 1080; film.tabIndex = 0; film.src = open.dataset.film; film.setAttribute("aria-label", open.dataset.name);
      open.before(film); film.load(); view.classList.add("is-waiting"); // asked for during the press itself, so that it may start with sound
      film.addEventListener("playing", () => { const mine = [doc.body, ...ways].includes(doc.activeElement); view.classList.replace("is-waiting", "is-playing"); if (mine) film.focus({ preventScroll: true }); }, { once: true });
      film.addEventListener("error", () => location.assign(open.href), { once: true });
      if ("IntersectionObserver" in window) new IntersectionObserver((l) => { if (!l[l.length - 1].isIntersecting && doc.pictureInPictureElement !== film) film.pause(); }).observe(film); // it stops when the visitor moves on
    };
    const play = (e) => {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || e.button) return;
      e.preventDefault(); if (!film) make();
      const r = view.getBoundingClientRect(); if (r.top < 68 || r.bottom > innerHeight) view.scrollIntoView({ block: r.height > innerHeight * 0.6 ? "start" : "center", behavior: calm.matches ? "instant" : "smooth" });
      still().then(() => film.play()).catch(() => view.classList.replace("is-waiting", "is-playing")); // a browser that wants one more press shows its own play button
    };
    ways.forEach((a) => a.addEventListener("click", play));
  });

  // ---------- real captures open full size
  const pictures = $$("a[data-view]");
  if (pictures.length && window.HTMLDialogElement) (function () {
    const box = doc.createElement("dialog"), button = (cls, label) => `<button type="button" class="${cls}" aria-label="${label}"><i></i></button>`; box.className = "viewer"; box.tabIndex = -1; box.setAttribute("aria-label", "Pictures");
    box.innerHTML = `<div class="viewer-stage"><img alt=""></div><div class="viewer-bar"><p aria-live="polite"></p><span></span>${button("viewer-prev", "Previous picture")}${button("viewer-next", "Next picture")}${button("viewer-close", "Close")}</div>`; doc.body.append(box);
    const img = $("img", box), words = $("p", box), count = $("span", box); let set = [], at = 0, id = 0;
    const fill = (k, dir) => {
      at = (k + set.length) % set.length; const a = set[at], t = $("img", a), me = ++id, w = +t.getAttribute("width"), h = +t.getAttribute("height"); img.style.setProperty("--ratio", w / h); img.style.maxWidth = Math.min(w, 1920) + "px"; img.style.aspectRatio = `${w} / ${h}`;
      img.alt = t.alt; img.src = t.currentSrc || t.src; words.textContent = a.dataset.view; count.textContent = `${at + 1} of ${set.length}`; const full = new Image(); full.src = a.href; full.decode().then(() => { if (me === id) img.src = a.href; }, () => {});
      if (dir && !calm.matches) img.animate([{ opacity: 0, transform: `translateX(${dir * 28}px)` }, { opacity: 1, transform: "none" }], { duration: 300, easing: "cubic-bezier(0.22,1,0.36,1)" });
    };
    const morph = (from, to, run) => { if (calm.matches || !doc.startViewTransition || !from) return run(); from.style.viewTransitionName = "shot"; const t = doc.startViewTransition(() => { from.style.viewTransitionName = ""; run(); if (to) to.style.viewTransitionName = "shot"; }); t.ready.catch(() => {}); t.finished.finally(() => { if (to) to.style.viewTransitionName = ""; }); };
    const open = (a) => { const home = a.closest(".section") || doc; set = pictures.filter((p) => home.contains(p)); const thumb = $("img", a); morph(thumb, img, () => { fill(set.indexOf(a)); box.showModal(); box.focus(); }); };
    const close = () => { const a = set[at], thumb = $("img", a), r = thumb.getBoundingClientRect(); if (r.bottom < 80 || r.top > innerHeight - 40) a.scrollIntoView({ block: "center", behavior: "instant" }); morph(img, thumb, () => { box.close(); a.focus({ preventScroll: true }); }); };
    pictures.forEach((a) => a.addEventListener("click", (e) => { if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || e.button) return; e.preventDefault(); open(a); }));
    $(".viewer-prev", box).addEventListener("click", () => fill(at - 1, -1)); $(".viewer-next", box).addEventListener("click", () => fill(at + 1, 1)); $(".viewer-close", box).addEventListener("click", close);
    box.addEventListener("cancel", (e) => { e.preventDefault(); close(); }); box.addEventListener("click", (e) => { if (e.target === box || e.target.classList.contains("viewer-stage")) close(); });
    box.addEventListener("keydown", (e) => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d) { e.preventDefault(); fill(at + d, d); } }); box.addEventListener("wheel", (e) => e.preventDefault(), { passive: false });
    let x = null; box.addEventListener("pointerdown", (e) => { x = e.pointerType === "mouse" ? null : e.clientX; }); box.addEventListener("pointerup", (e) => { if (x === null) return; const d = e.clientX - x; x = null; if (Math.abs(d) > 44) fill(at + (d < 0 ? 1 : -1), d < 0 ? 1 : -1); });
  })();
})();
