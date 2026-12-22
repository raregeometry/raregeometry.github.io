/* The manuals: search, "on this page" and copy buttons. First-party, sends nothing anywhere.
   The pages work without it: the search box and the buttons only appear when this script runs. */
(() => {
  "use strict";
  const doc = document, $ = (s, e = doc) => e.querySelector(s), $$ = (s, e = doc) => [...e.querySelectorAll(s)];
  const box = $(".docs-search"), input = $("#docs-q"), results = $("#docs-results");

  // ---------- search: one manual (search-index.js is on the page), or all of them (loaded when the box is used)
  const all = box && box.dataset.manuals ? box.dataset.manuals.split(" ") : null;
  let index = [], ready = null, done = false, active = -1;
  const add = (list, slug, name) => list.forEach((e) => index.push({ u: slug ? `../${slug}/docs/${e.u}` : e.u, p: e.p, h: e.h, x: e.x, slug, name, lp: e.p.toLowerCase(), lh: e.h.toLowerCase(), lx: e.x.toLowerCase(), ln: name ? name.toLowerCase() : "" }));
  const load = () => (ready = ready || (all ? Promise.all(all.map((slug) => new Promise((next) => {
    const s = doc.createElement("script"); s.src = `../${slug}/docs/search-index.js`;
    s.onload = () => { add(window.DOCS_INDEX || [], slug, $(`#${slug}-manual img`).alt); next(); }; s.onerror = next; doc.head.append(s);
  }))) : Promise.resolve(add(window.DOCS_INDEX || []))).then(() => { done = true; }));

  if (box && input && results && (all || (window.DOCS_INDEX || []).length)) {
    box.hidden = false;
    const safe = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
    // marks every word in one go, so a second word never lands inside the first one's tag
    const mark = (text, words) => {
      const any = new RegExp("(" + words.map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).sort((a, b) => b.length - a.length).join("|") + ")", "ig");
      return text.split(any).map((part, i) => (i % 2 ? `<mark>${safe(part)}</mark>` : safe(part))).join("");
    };
    const snippet = (e, words) => {
      const at = Math.min(...words.map((w) => { const i = e.lx.indexOf(w); return i < 0 ? 1e9 : i; })), from = at >= 1e9 ? 0 : Math.max(0, at - 50);
      return (from ? "…" : "") + e.x.slice(from, from + 160) + (from + 160 < e.x.length ? "…" : "");
    };
    const search = (words) => {
      const hits = [];
      for (const e of index) {
        let score = 0, miss = false;
        for (const w of words) {
          const s = (e.lh.startsWith(w) ? 14 : e.lh.includes(w) ? 10 : 0) + (e.lp.includes(w) ? 4 : 0) + (e.ln.includes(w) ? 3 : 0) + (e.lx.includes(w) ? 1 : 0);
          if (!s) { miss = true; break; } score += s;
        }
        if (!miss) hits.push([score, e]);
      }
      return hits.sort((a, b) => b[0] - a[0]).slice(0, 9).map((h) => h[1]);
    };
    const open = (yes) => { results.hidden = !yes; input.setAttribute("aria-expanded", yes); if (!yes) input.removeAttribute("aria-activedescendant"); };
    const render = () => {
      const q = input.value.trim(), words = q.toLowerCase().split(/\s+/).filter(Boolean); active = -1;
      if (!words.length) { results.innerHTML = ""; return open(false); }
      const hits = search(words);
      results.innerHTML = hits.length ? hits.map((e, i) => `<a role="option" id="docs-r${i}" href="${safe(e.u)}"${e.slug ? ` style="--mark:var(--${e.slug})"` : ""}><strong>${mark(e.h === e.p ? e.p : `${e.p}: ${e.h}`, words)}</strong><span>${e.name ? `<em>${safe(e.name)}.</em> ` : ""}${mark(snippet(e, words), words)}</span></a>`).join("")
        : `<p class="docs-noresult">Nothing found for “${safe(q)}”. Try another word, or ask on the support page.</p>`;
      results.scrollTop = 0; open(true);
    };
    const show = () => {
      if (done || !input.value.trim()) return render();
      results.innerHTML = '<p class="docs-noresult">Opening the manuals…</p>'; open(true); load().then(render);
    };
    const move = (step) => {
      const links = $$("a", results); if (!links.length) return;
      active = active < 0 && step < 0 ? links.length - 1 : (active + step + links.length) % links.length;
      links.forEach((a, i) => { a.classList.toggle("is-active", i === active); a.setAttribute("aria-selected", i === active); });
      input.setAttribute("aria-activedescendant", links[active].id); links[active].scrollIntoView({ block: "nearest" });
    };
    if (!all) load();
    input.addEventListener("focus", () => { load(); if (input.value.trim()) show(); });
    input.addEventListener("input", show);
    input.addEventListener("keydown", (ev) => {
      if (ev.key === "ArrowDown") { ev.preventDefault(); move(1); }
      else if (ev.key === "ArrowUp") { ev.preventDefault(); move(-1); }
      else if (ev.key === "Enter") { const links = $$("a", results); if (links.length) { ev.preventDefault(); location.href = links[Math.max(active, 0)].href; } }
      else if (ev.key === "Escape") { input.value = ""; render(); input.blur(); }
    });
    doc.addEventListener("keydown", (ev) => { if (ev.key === "/" && !ev.ctrlKey && !ev.metaKey && !/INPUT|TEXTAREA|SELECT/.test(doc.activeElement.tagName)) { ev.preventDefault(); input.focus(); } });
    doc.addEventListener("click", (ev) => { if (!box.contains(ev.target)) open(false); });
    box.addEventListener("focusout", (ev) => { if (ev.relatedTarget && !box.contains(ev.relatedTarget)) open(false); });
  }

  // ---------- the list of pages opens at the page being read
  const nav = $(".docs-nav"), here = $('.docs-nav > .docs-links [aria-current="page"]');
  const atPage = () => {
    if (!here || nav.scrollHeight <= nav.clientHeight + 4) return;
    nav.scrollTop = 0; const top = nav.getBoundingClientRect().top, want = here.getBoundingClientRect().top - top - nav.clientHeight * 0.4;
    const first = $$(".docs-nav > .docs-links .label, .docs-nav > .docs-links a").map((a) => a.getBoundingClientRect().top - top).find((y) => y >= want);
    if (want > 0 && first) nav.scrollTop = first;  // whole lines at the top
  };
  atPage(); if (doc.fonts) doc.fonts.ready.then(atPage);

  // ---------- a copy button on every block of code
  if (navigator.clipboard) $$(".prose pre").forEach((pre) => {
    const wrap = doc.createElement("div"), b = doc.createElement("button"); wrap.className = "code"; b.className = "copy"; b.type = "button"; b.textContent = "Copy";
    pre.replaceWith(wrap); wrap.append(pre, b);
    b.addEventListener("click", () => navigator.clipboard.writeText(pre.innerText.replace(/\n$/, "")).then(() => { b.textContent = "Copied"; setTimeout(() => { b.textContent = "Copy"; }, 1600); }, () => {}));
  });

  // ---------- "On this page" follows the section being read
  const by = new Map($$(".docs-toc a").map((a) => [decodeURIComponent(a.getAttribute("href").slice(1)), a]));
  const heads = [...by.keys()].map((id) => doc.getElementById(id)).filter(Boolean);
  if (heads.length && "IntersectionObserver" in window) {
    let now = null;
    const watch = new IntersectionObserver(() => {
      let top = heads[0]; heads.forEach((h) => { if (h.getBoundingClientRect().top < 150) top = h; });
      if (scrollY + innerHeight > doc.documentElement.scrollHeight - 4) top = heads[heads.length - 1];
      if (top === now) return;
      if (now) by.get(now.id).classList.remove("is-current");
      by.get(top.id).classList.add("is-current"); now = top;
    }, { rootMargin: "0px 0px -70% 0px", threshold: [0, 1] });
    heads.forEach((h) => watch.observe(h));
  }
})();
