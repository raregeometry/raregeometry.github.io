/* The Foldline: one strip of paper that runs through the Rare Geometry site.
   It unrolls into the logo, runs down the page and folds into a small paper model for every product.
   Real geometry, real hinges, one soft lamp. WebGL2, no libraries. Without WebGL2 the page simply has no strip. */
(function () {
  "use strict";
  const root = document.documentElement;
  const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
  const lerp = (a, b, t) => a + (b - a) * t;
  const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
  const out = (t, p = 3) => 1 - Math.pow(1 - clamp(t), p);
  // a sheet falling open: quick to leave, slow to land, never bounces
  const swing = (t) => { t = clamp(t); const a = 0.36, m = 0.3; return t < a ? m * Math.pow(t / a, 1.9) : 1 - (1 - m) * Math.pow((1 - t) / (1 - a), 2.5); };
  // small settle for the moving parts (lever, needle)
  const spring = (s, to, dt, k = 130, c = 17) => { const n = Math.max(1, Math.ceil(dt / 0.008)), h = dt / n; for (let i = 0; i < n; i++) { s.v += ((to - s.x) * k - s.v * c) * h; s.x += s.v * h; } return Math.abs(to - s.x) + Math.abs(s.v) * 0.05 > 0.0006; };

  // ------------------------------------------------------------------ 3 x 4 matrices
  const I = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0];
  const mul = (a, b) => {
    const r = new Array(12);
    for (let i = 0; i < 3; i++) {
      const o = i * 4, x = a[o], y = a[o + 1], z = a[o + 2];
      r[o] = x * b[0] + y * b[4] + z * b[8]; r[o + 1] = x * b[1] + y * b[5] + z * b[9]; r[o + 2] = x * b[2] + y * b[6] + z * b[10];
      r[o + 3] = x * b[3] + y * b[7] + z * b[11] + a[o + 3];
    }
    return r;
  };
  // turn by an angle about the line through (px, py) along (dx, dy), at a small height
  const hinge = (px, py, dx, dy, lift, ang) => {
    const c = Math.cos(ang), s = Math.sin(ang), t = 1 - c;
    const m = [t * dx * dx + c, t * dx * dy, s * dy, 0, t * dx * dy, t * dy * dy + c, -s * dx, 0, -s * dy, s * dx, c, 0];
    m[3] = px - (m[0] * px + m[1] * py + m[2] * lift); m[7] = py - (m[4] * px + m[5] * py + m[6] * lift); m[11] = lift - (m[8] * px + m[9] * py + m[10] * lift);
    return m;
  };
  const spin = (x, y, a, z = 0) => { const c = Math.cos(a), s = Math.sin(a); return [c, -s, 0, x - c * x + s * y, s, c, 0, y - s * x - c * y, 0, 0, 1, z]; };
  const shift = (x, y, z = 0) => [1, 0, 0, x, 0, 1, 0, y, 0, 0, 1, z];

  // ------------------------------------------------------------------ folded shapes
  // A vertex is [x, y, height, end]: "end" says which end of the crease it belongs to (0 start, 1 finish, 2 its own).
  const P = (x, y, z = 0, end = 2) => [x, y, z, end];
  function side(edge, a, b) {
    let j = 0, best = -1; const t = [];
    for (let k = 0; k < edge.length - 1; k++) { const l = Math.hypot(edge[k + 1][0] - edge[k][0], edge[k + 1][1] - edge[k][1]); if (l > best) { best = l; j = k; } }
    for (let k = 0; k < edge.length - 1; k++) { if (k < j) t.push([edge[k], edge[k + 1], a]); else if (k > j) t.push([edge[k], edge[k + 1], b]); else t.push([edge[k], edge[k + 1], b], [edge[k], b, a]); }
    return t;
  }
  // both ends of the crease are marked 0, the outline 1, so the shader knows how far it is to either
  const gable = (left, right, a, b) => {
    a = [a[0], a[1], a[2], 0]; b = [b[0], b[1], b[2], 0]; const L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, off = (p) => Math.abs((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / L;
    return [left, right].flatMap((edge, k) => { const far = Math.max(...edge.map(off)) || 1; return side(edge.map((p) => [p[0], p[1], p[2] || Math.max(0, (a[2] + b[2]) / 2 * (1 - off(p) / far)), 1]), a, b).map((t) => { t.face = k; return t; }); });
  };
  const peak = (poly, apex) => poly.map((p, i) => [p, poly[(i + 1) % poly.length], apex]);
  const flat = (poly) => poly.slice(1, -1).map((p, i) => [poly[0], p, poly[i + 2]]);
  // a kite with one crease from end to end: needles, shards
  const kite = (x, y, ang, r0, r1, hw, at, H) => { const c = Math.cos(ang), s = Math.sin(ang), q = (r, n, z = 0, e = 2) => P(x + c * r - s * n, y + s * r + c * n, z, e), m = r0 + (r1 - r0) * at; const a = q(r0, 0), b = q(r1, 0), l = q(m, hw), r = q(m, -hw), t = q(m, 0, H); return [[a, l, t], [l, b, t], [a, t, r], [r, t, b]]; };

  // a strip along a line of points: one piece per run, mitred where it turns, creased where the run is long
  function strip(pts, w, o = {}) {
    const H = o.h === undefined ? w * 0.2 : o.h, max = o.max || w * 3, n = pts.length, list = [];
    const dir = (i) => { const a = pts[i], b = pts[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l, l]; };
    const cut = (i) => { const d0 = dir(Math.max(0, i - 1)), d1 = dir(Math.min(n - 2, i)), ax = d0[1], ay = -d0[0], bx = d1[1], by = -d1[0], k = w / 2 / Math.max(0.35, 1 + ax * bx + ay * by); return [(ax + bx) * k, (ay + by) * k]; };
    for (let i = 0; i < n - 1; i++) {
      const [dx, dy, len] = dir(i), a = pts[i], m0 = cut(i), m1 = cut(i + 1), parts = Math.max(1, Math.round(len / max)), nx = dy * w / 2, ny = -dx * w / 2;
      for (let k = 0; k < parts; k++) {
        const s = len * k / parts, e = len * (k + 1) / parts, c0 = [a[0] + dx * s, a[1] + dy * s], c1 = [a[0] + dx * e, a[1] + dy * e];
        const u = k === 0 ? m0 : [nx, ny], v = k === parts - 1 ? m1 : [nx, ny];
        const l0 = P(c0[0] + u[0], c0[1] + u[1]), r0 = P(c0[0] - u[0], c0[1] - u[1]), l1 = P(c1[0] + v[0], c1[1] + v[1]), r1 = P(c1[0] - v[0], c1[1] - v[1]);
        list.push({ at: list.length ? list.length - 1 : null, hinge: [l0[0], l0[1], r0[0], r0[1]], f: gable([l0, l1], [r0, r1], [c0[0], c0[1], H], [c1[0], c1[1], H]), len: e - s });
      }
    }
    return list;
  }

  // The Rare Geometry monogram, from the brand's own vector (794.5 x 634), cut where the ribbon folds.
  const RG = (function () {
    const H = 19, R = (x, y) => P(x, y, H);
    const v0 = R(36, 54.5), m1 = R(300, 54.5), v1 = R(598.6, 54.5), v2 = R(700.4, 158.3), m2 = R(495, 303.5), v3 = R(290.4, 448.8), v4 = R(421.6, 580), v5 = R(736, 580), v6 = R(736, 401.5), v7 = R(563, 401.5), s0 = R(89.3, 634), s1 = R(89.3, 237), s2 = R(364, 237);
    const g = (l, r, a, b) => gable(l.map((p) => P(...p)), r.map((p) => P(...p)), a, b);
    return [
      { at: null, hinge: [1, 0.5, 63, 96], f: g([[1, 0.5], [300, 0.5]], [[63, 96], [79, 108.5], [300, 108.5]], v0, m1).concat([[P(1, 0.5), P(63, 96), [v0[0], v0[1], v0[2], 0]]]) },
      { at: 0, hinge: [300, 0.5, 300, 108.5], f: g([[300, 0.5], [586, 0.5], [612, 6]], [[300, 108.5], [569, 109], [580, 113]], m1, v1) },
      { at: 1, hinge: [612, 6, 580, 113], f: g([[612, 6], [642, 22], [741, 123], [747, 134], [750, 158]], [[580, 113], [596, 126], [602, 153]], v1, v2) },
      { at: 2, hinge: [750, 158, 602, 153], f: g([[750, 158], [740, 186], [727, 202], [562, 319]], [[602, 153], [586, 177], [428, 287.6]], v2, m2) },
      { at: 3, hinge: [562, 319, 428, 287.6], f: g([[562, 319], [387, 443], [382, 452]], [[428, 287.6], [203, 445], [203, 449]], m2, v3) },
      { at: 4, hinge: [382, 452, 203, 449], f: g([[382, 452], [451, 521], [458, 525.5]], [[203, 449], [214, 460], [364, 610], [389, 627]], v3, v4) },
      { at: 5, hinge: [458, 525.5, 389, 627], f: g([[458, 525.5], [464, 527], [672, 526], [677.5, 522]], [[389, 627], [414, 633.5], [723, 633.5], [755, 623], [769, 611]], v4, v5) },
      { at: 6, hinge: [677.5, 522, 769, 611], f: g([[677.5, 522], [678.5, 516], [678.5, 454]], [[769, 611], [780, 599], [791, 575], [794, 544], [793.5, 365], [790, 356]], v5, v6) },
      { at: 7, hinge: [678.5, 454, 790, 356], f: g([[678.5, 454], [512, 453]], [[790, 356], [781, 349.5], [617, 349.5]], v6, v7) },
      { at: null, late: 1, hinge: [300, 292.5, 427, 181.5], f: g([[73, 216], [97, 198], [118, 188], [144, 181.5], [427, 181.5]], [[151, 306], [159, 299], [183, 293], [300, 292.5]], s1, s2) },
      { at: 9, hinge: [73, 216, 151, 306], f: g([[73, 216], [47, 250], [38, 271], [30.5, 298], [30.5, 634]], [[151, 306], [148, 332], [148, 634]], s1, s0) },
    ];
  })();

  // Six paper models, all standing on the same line. 360 units wide, the line's centre is at y = 223 and it is 30 wide.
  const LINE = 30, GROUND = 223, TOP = GROUND - LINE / 2;
  const octagon = (x, y, r) => Array.from({ length: 8 }, (_, i) => { const a = (i + 0.5) * Math.PI / 4 + Math.PI / 2; return [x + r * Math.cos(a), y + r * Math.sin(a)]; });
  // a wall folded once like an open card. The outline lies on the page, the crease stands H high at the top and hardly at all at its foot, so the model sits on the line
  const card = (xl, yl, xm, ym, xr, yr, H, b = 3, foot = TOP) => {
    const at = (x, y, z, e, v) => P(x, lerp(y, foot, v), z, e), N = foot - ym > 60 ? 3 : 1, list = [];
    [[xl, yl], [xr, yr]].forEach(([x, y], k) => { for (let i = 0; i < N; i++) { const v = i / N, w = (i + 1) / N, l0 = at(x, y, 0, 1, v), l1 = at(x, y, 0, 1, w), m0 = at(xm, ym, lerp(H, b, v), 0, v), m1 = at(xm, ym, lerp(H, b, w), 0, w); list.push([[l0, l1, m1], k], [[l0, m1, m0], k]); } });
    return list.map(([t, k]) => { t.face = k; return t; });
  };
  // a flat patch lying on such a card: doors and windows
  const patch = (c, x0, y0, x1, y1, foot = TOP) => {
    const [xl, yl, xm, ym, xr, yr, H, b] = c, z = (x, y) => { const left = x < xm, u = left ? (x - xl) / (xm - xl) : (xr - x) / (xr - xm), top = lerp(left ? yl : yr, ym, u); return u * lerp(H, b, clamp((y - top) / (foot - top))); };
    const q = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]].map(([x, y]) => P(x, y, z(x, y), 0.5)), id = Math.round(x0 * 10 + y0 * 7000);
    return [[q[0], q[1], q[2]], [q[0], q[2], q[3]]].map((t) => { t.face = id; return t; });
  };
  const plain = (...pts) => flat(pts.map((p) => P(p[0], p[1], p[2] || 0, 0.5))).map((t) => { t.face = 0; return t; });
  // Snapbuild's street: the house first, then as many neighbours as there is room for (far = how much of the line they need)
  const street = () => {
    const L = [], add = (p) => L.push(p) - 1, foot = (a, b) => [a, TOP, b, TOP];
    const house = [104, 92, 195, 22, 286, 92, 24, 4];
    add({ hinge: foot(104, 286), tone: 0, b: 0, cx: 195, f: card(...house) });
    add({ hinge: foot(128, 168), tone: 1, after: 0.36, wait: 0.34, b: 0, cx: 195, lift: 1.5, f: patch(house, 126, 138, 166, TOP) });
    add({ hinge: [216, 152, 262, 152], tone: 1, after: 0.42, wait: 0.38, b: 0, cx: 195, lift: 1.5, f: [[214, 112], [239, 112], [214, 134], [239, 134]].flatMap(([x, y]) => patch(house, x, y, x + 22, y + 19)) });
    add({ hinge: [240, 60, 264, 60], tone: 0, after: 0.3, wait: 0.24, b: 0, cx: 195, f: card(241, -10, 252, -10, 263, -10, 5, 5, 62) });
    add({ hinge: [236, -4, 268, -4], tone: 2, after: 0.36, wait: 0.28, b: 0, cx: 195, lift: 3, f: card(236, -20, 252, -20, 268, -20, 6, 6, -8) });
    const roof = add({ hinge: [66, 116, 195, 4], tone: 1, after: 0.16, wait: 0.17, b: 0, cx: 195, lift: 6, f: plain([56, 102, 3], [195, -18, 26], [195, 26, 26], [74, 130, 3]) });
    add({ hinge: [195, -18, 195, 26], at: roof, tone: 1, after: 0.3, wait: 0.17, b: 0, cx: 195, lift: 6, f: plain([195, -18, 26], [334, 102, 3], [316, 130, 3], [195, 26, 26]) });
    const tree = (cx, h, w, after, b, far) => {
      add({ hinge: foot(cx - 5, cx + 5), tone: 2, after, wait: 0, b, cx, far, f: card(cx - 5, TOP - h * 0.2, cx, TOP - h * 0.2, cx + 5, TOP - h * 0.2, 5) });
      [0, 1, 2].forEach((i) => { const y1 = TOP - h * (0.13 + i * 0.235), y0 = y1 - h * (0.45 - i * 0.03), q = w * (1 - i * 0.23), z = 13 - i * 2; add({ hinge: [cx - q, y1, cx + q, y1], tone: i === 1 ? 2 : 0, after: after + 0.1 + i * 0.08, wait: 0.06 + i * 0.07, b, cx, far, lift: 2 + i * 5, f: [[P(cx, y0, 2, 0), P(cx - q, y1 - 3, 0, 1), P(cx, y1 + 3, z, 0)], [P(cx, y0, 2, 0), P(cx, y1 + 3, z, 0), P(cx + q, y1 - 3, 0, 1)]].map((t, k) => { t.face = k; return t; }) }); });
    };
    const tower = (x0, x1, y, after, b, far, cols, rows) => {
      const xm = (x0 + x1) / 2, c = [x0, y, xm, y, x1, y, 17, 3], t = add({ hinge: foot(x0, x1), tone: 0, after, wait: 0, b, cx: xm, far, f: card(...c) });
      const panes = [], gx = (xm - x0) / cols, gy = (TOP - 16 - y - 24) / rows; for (let r = 0; r < rows; r++) for (let k = 0; k < cols * 2; k++) panes.push(...patch(c, x0 + k * gx + gx * 0.24, y + 24 + r * gy, x0 + (k + 1) * gx - gx * 0.24, y + 24 + r * gy + gy * 0.56));
      add({ at: t, tone: 1, after: after + 0.4, wait: 0, b, cx: xm, far, lift: 1.5, f: panes });
      add({ hinge: [x0 - 6, y + 8, x1 + 6, y + 8], tone: 1, after: after + 0.24, wait: 0.2, b, cx: xm, far, lift: 5, f: card(x0 - 6, y - 7, xm, y - 7, x1 + 6, y - 7, 19, 19, y + 9) });
    };
    tree(366, 118, 30, 0.42, 1, 402);
    tower(404, 478, 6, 0.5, 2, 492, 2, 5);
    tree(514, 86, 23, 0.7, 3, 546);
    tower(552, 612, 74, 0.8, 4, 628, 2, 3);
    return L;
  };
  // Shipready's sea: a row of small folds in front of the hull
  const waves = (y, h) => Array.from({ length: 7 }, (_, i) => { const x = 58 + i * 42, a = x + 15; return [[P(x, TOP, 0, 0.5), P(a, y, h, 0.5), P(a, TOP, 3, 0.5)], [P(a, y, h, 0.5), P(x + 42, TOP, 0, 0.5), P(a, TOP, 3, 0.5)]]; }).flat();
  const MODELS = {
    sail: { parts: [
      { hinge: [92, TOP, 322, TOP], tone: 0, f: [[P(84, 166), P(330, 166), P(276, 184, 13)], [P(84, 166), P(276, 184, 13), P(134, 184, 13)], [P(330, 166), P(288, TOP), P(276, 184, 13)], [P(288, TOP), P(126, TOP), P(134, 184, 13)], [P(288, TOP), P(134, 184, 13), P(276, 184, 13)], [P(126, TOP), P(84, 166), P(134, 184, 13)]] },
      { hinge: [210, 156, 326, 156], tone: 1, after: 0.16, tag: "main", f: peak([P(212, -8), P(326, 156), P(212, 156)], P(238, 116, 17)) },
      { hinge: [98, 156, 196, 156], tone: 0, after: 0.26, tag: "jib", f: peak([P(198, 26), P(198, 156), P(98, 156)], P(176, 126, 13)) },
      { hinge: [202, 168, 208, 168], tone: 2, after: 0.1, tag: "mast", f: card(202, -26, 205, -26, 208, -26, 4, 4, 170) },
      { hinge: [208, -26, 208, -6], tone: 1, after: 0.62, tag: "flag", lift: 3, f: [[P(208, -26, 1, 0.5), P(246, -15, 5, 0.5), P(208, -16, 5, 0.5)], [P(208, -16, 5, 0.5), P(246, -15, 5, 0.5), P(208, -6, 1, 0.5)]] },
      { hinge: [58, TOP, 352, TOP], tone: 1, after: 0.4, tag: "wave", lift: 0.5, f: waves(186, 17) },
    ] },
    house: { parts: street() },
    compass: { parts: [
      ...(() => { const o = octagon(195, 104, 88), r = strip([o[7], ...o, o[0], o[1]], 30, { max: 999 }).slice(1, 9); r[0].hinge = [o[0][0], TOP, o[1][0], TOP]; return r.map((p, i) => ({ ...p, at: i ? i - 1 : null, tone: 0, after: i * 0.075, tag: "ring" })); })(),
      { tone: 1, after: 0.62, tag: "needle", turn: [195, 104], lift: 5, f: [[P(178, 104), P(195, 38), P(195, 104, 13)], [P(195, 38), P(212, 104), P(195, 104, 13)]] },
      { tone: 2, after: 0.62, tag: "needle", turn: [195, 104], lift: 5, f: [[P(178, 104), P(195, 104, 13), P(195, 170)], [P(195, 104, 13), P(212, 104), P(195, 170)]] },
    ] },
    lever: { parts: [
      { hinge: [86, TOP, 304, TOP], tone: 0, f: [[P(116, 146), P(274, 146), P(256, 176, 17)], [P(116, 146), P(256, 176, 17), P(134, 176, 17)], [P(274, 146), P(304, TOP), P(256, 176, 17)], [P(304, TOP), P(86, TOP), P(134, 176, 17)], [P(304, TOP), P(134, 176, 17), P(256, 176, 17)], [P(86, TOP), P(116, 146), P(134, 176, 17)]] },
      { hinge: [175, 176, 215, 176], tone: 1, after: 0.22, tag: "arm", turn: [195, 176], lift: 12, f: strip([[195, 176], [195, 34]], 24, { max: 999, h: 8 })[0].f.concat(peak(octagon(195, 20, 31).map((p) => P(...p, 3)), P(195, 20, 17))) },
      { hinge: [175, 176, 215, 176], tone: 0, after: 0.3, lift: 20, f: peak(octagon(195, 176, 21).map((p) => P(...p, 1)), P(195, 176, 9)) },
    ] },
    impact: { parts: [[-79, 44, 128, 13, 0], [-53, 40, 176, 17, 1], [-26, 46, 150, 14, 0], [2, 40, 214, 20, 1], [29, 46, 156, 14, 0], [55, 40, 184, 17, 1], [80, 44, 122, 13, 0]].map(([a, r0, r1, hw, tone], i) => ({ tone, after: 0.05 + Math.abs(i - 3) * 0.05, tag: "shard", ray: (a - 90) * Math.PI / 180, from: [195, TOP - 4], f: kite(195, TOP - 4, (a - 90) * Math.PI / 180, r0, r1, hw, 0.34, 13) })) },
    frame: { parts: [
      { hinge: [80, TOP, 310, TOP], tone: 0, tag: "bottom", f: gable([P(80, TOP), P(310, TOP)], [P(108, 156), P(282, 156)], [96, 182, 14], [294, 182, 14]).concat([[P(80, TOP), P(108, 156), P(96, 182, 14)], [P(310, TOP), P(282, 156), P(294, 182, 14)]]) },
      { at: 0, hinge: [80, TOP, 108, 156], tone: 0, after: 0.1, f: gable([P(80, TOP), P(80, -6)], [P(108, 156), P(108, 22)], [96, 182, 14], [94, 8, 10]) },
      { at: 1, hinge: [80, -6, 108, 22], tone: 0, after: 0.2, f: gable([P(80, -6), P(310, -6)], [P(108, 22), P(282, 22)], [94, 8, 10], [296, 8, 10]) },
      { at: 2, hinge: [310, -6, 282, 22], tone: 0, after: 0.3, f: gable([P(310, -6), P(310, TOP)], [P(282, 22), P(282, 156)], [296, 8, 10], [294, 182, 14]) },
      { hinge: [108, 156, 236, 156], tone: 1, after: 0.42, tag: "hill", f: [[P(112, 156), P(164, 64, 8), P(172, 156, 4)], [P(164, 64, 8), P(230, 156), P(172, 156, 4)]] },
      { hinge: [196, 156, 280, 156], tone: 2, after: 0.5, tag: "hill", f: [[P(188, 156), P(234, 98, 7), P(240, 156, 3)], [P(234, 98, 7), P(280, 156), P(240, 156, 3)]] },
    ] },
  };

  // ------------------------------------------------------------------ shaders
  const COMMON = (n, sky) => `
  const int KEYS = ${n - sky};
  precision highp float; precision highp sampler2DArrayShadow;
  uniform sampler2DArrayShadow uMap; uniform vec4 uView; uniform float uTop; uniform vec4 uL[${n}]; uniform float uTexel;
  float vis(int i, vec3 p, float bias){
    vec3 l = uL[i].xyz; vec2 q = (p.xy - p.z/(1.+max(p.z,0.)/64.)*l.xy/l.z - uView.xy)/uView.zw;
    float d = 1. - clamp((p.z+bias)/uTop,0.,1.); vec2 e = uTexel*vec2(1.,uView.z/uView.w); float a = float(i)*2.4 + 6.2832*fract(52.98292*fract(dot(gl_FragCoord.xy, vec2(.0671106,.0058372)))); vec2 r = vec2(cos(a),sin(a))*e*(i < KEYS ? 1.7 : 9.), s = vec2(-r.y,r.x); float f = float(i);
    return .25*(texture(uMap, vec4(q+r,f,d)) + texture(uMap, vec4(q-r,f,d)) + texture(uMap, vec4(q+s,f,d)) + texture(uMap, vec4(q-s,f,d)));
  }`;
  const VS_SHADOW = `#version 300 es
  layout(location=0) in vec3 p; uniform vec4 uView; uniform vec2 uShear; uniform float uTop;
  void main(){ vec2 q = p.xy - p.z/(1.+max(p.z,0.)/64.)*uShear; q = (q - uView.xy)/uView.zw; gl_Position = vec4(q*2.-1., 1.-2.*clamp(p.z/uTop,0.,1.), 1.); }`;
  const VS = `#version 300 es
  layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec4 c; layout(location=3) in vec4 b; layout(location=4) in vec3 g;
  uniform vec4 uCam; uniform vec2 uEye; uniform float uDist; uniform vec2 uSize; uniform float uTop; out vec3 vp; out vec3 vn; out vec4 vc; out vec4 vb; out vec3 vg;
  void main(){ vp=p; vn=n; vc=c; vb=b; vg=g; float k = uDist/(uDist-max(0.,p.z-b.a)); vec2 q = uEye + (p.xy-uEye)*k; q = (q-uCam.xy)/uSize; gl_Position = vec4(q.x*2.-1., 1.-q.y*2., 1.-2.*clamp((p.z+4.)/(uTop+8.),0.,1.), 1.); }`;
  const FS = (n, sky) => `#version 300 es
  ${COMMON(n, sky)}
  in vec3 vp; in vec3 vn; in vec4 vc; in vec4 vb; in vec3 vg; out vec4 o; uniform vec3 uAmb; uniform vec3 uKey; uniform sampler2D uGrain;
  vec3 enc(vec3 c){ return mix(12.92*c, 1.055*pow(max(c,0.),vec3(1./2.4))-.055, step(.0031308,c)); }
  void main(){
    vec3 n = normalize(vn); float side = n.z < 0. ? -1. : 1.; n *= side; vec3 alb = side > 0. ? vc.rgb : vb.rgb;
    vec3 gr = texture(uGrain, vp.xy/256.).rgb*2.-1., g2 = texture(uGrain, vp.xy/907.+.37).rgb*2.-1.;
    n = normalize(n + vec3(gr.xy*.13 + g2.xy*.05, 0.)); alb *= 1. + gr.z*.05 + g2.z*.03;
    vec3 sum = vec3(0.);
    for(int i=0;i<${n};i++){ vec3 l = uL[i].xyz; float nl = max(dot(n,l),0.); if(nl>0.) sum += (i<${n - sky} ? uKey : uAmb) * uL[i].w*nl*vis(i, vp+n*1.2, .8); }
    float down = clamp((1.-n.z)*1.1,0.,1.); sum += vg*down*.6 + uAmb*.58;
    float fw = max(fwidth(vc.a),1e-5), crease = 1.-smoothstep(.3,1.2,vc.a/fw), rim = 1.-smoothstep(.5,1.6,(1.-vc.a)/fw);
    vec2 gd = vec2(dFdx(vc.a), -dFdy(vc.a)); float to = dot(gd/max(length(gd),1e-6), normalize(uL[0].xy));
    vec3 col = alb*sum; col = mix(col, alb*(uKey*.98+uAmb*.34), crease*.5); col = mix(col, to > 0. ? alb*(uKey*1.04+uAmb*.4) : col*.66, rim*min(1.,abs(to)*1.6)*(to > 0. ? .7 : .55)); o = vec4(enc(col),1.);
  }`;
  const VS_PAGE = `#version 300 es
  layout(location=0) in vec2 p; uniform vec4 uCam; uniform vec2 uSize; out vec3 vp;
  void main(){ vp = vec3(p,0.); vec2 q=(p-uCam.xy)/uSize; gl_Position=vec4(q.x*2.-1.,1.-q.y*2.,.999,1.); }`;
  const FS_PAGE = (n, sky) => `#version 300 es
  ${COMMON(n, sky)}
  in vec3 vp; out vec4 o; uniform float uStrength;
  void main(){ float s=0., t=0.; for(int i=0;i<${n};i++){ float w=uL[i].w*uL[i].z; t+=w; s+=w*vis(i,vp,.6); } o=vec4(0.,0.,0.,(1.-s/t)*uStrength); }`;

  const lin = (hex) => { const v = parseInt(hex.replace("#", ""), 16); return [v >> 16, (v >> 8) & 255, v & 255].map((c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }); };

  // ------------------------------------------------------------------ the renderer
  const STRIDE = 17;
  function Engine(canvas, low) {
    const gl = canvas.getContext("webgl2", { antialias: true, alpha: true, premultipliedAlpha: true, powerPreference: "high-performance" });
    if (!gl) return null;
    const SKY = low ? 3 : 5, LIGHTS = low ? 9 : 14, SM = low ? 768 : 1152, REACH = 460;
    const prog = (v, f) => {
      const p = gl.createProgram();
      for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const sh = gl.createShader(t); gl.shaderSource(sh, s); gl.compileShader(sh); gl.attachShader(p, sh); }
      gl.linkProgram(p); return { p, u: null };
    };
    const fetchUniforms = (g) => { if (!gl.getProgramParameter(g.p, gl.LINK_STATUS)) throw new Error("fold: " + gl.getProgramInfoLog(g.p)); g.u = {}; const n = gl.getProgramParameter(g.p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(g.p, i); g.u[a.name.replace("[0]", "")] = gl.getUniformLocation(g.p, a.name); } };
    const shadow = prog(VS_SHADOW, "#version 300 es\nprecision highp float; void main(){}"), main = prog(VS, FS(LIGHTS, SKY)), ground = prog(VS_PAGE, FS_PAGE(LIGHTS, SKY));
    const map = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D_ARRAY, map); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 1, gl.DEPTH_COMPONENT16, SM, SM, LIGHTS);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]]) gl.texParameteri(gl.TEXTURE_2D_ARRAY, k, v);
    const fbs = Array.from({ length: LIGHTS }, (_, i) => { const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, map, 0, i); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE); return f; });
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    const G = 512, grain = new Uint8Array(G * G * 4); {
      let s = 7; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647), h = new Float32Array(G * G), at = (x, y) => ((y + G) % G) * G + ((x + G) % G);
      for (let i = 0; i < G * G; i++) h[i] = (r() - 0.5) * 0.5;
      for (let i = 0; i < 9000; i++) { let x = r() * G, y = r() * G, a = r() * 6.2832; const n = 10 + r() * 26, v = (r() - 0.45) * 0.62, bend = (r() - 0.5) * 0.09; for (let k = 0; k < n; k++) { const e = v * Math.sin((k / n) * 3.1416); h[at(Math.floor(x), Math.floor(y))] += e; h[at(Math.floor(x + 0.6), Math.floor(y + 0.6))] += e * 0.5; x += Math.cos(a); y += Math.sin(a); a += bend; } }
      const m = (x, y) => (h[at(x, y)] * 2 + h[at(x - 1, y)] + h[at(x + 1, y)] + h[at(x, y - 1)] + h[at(x, y + 1)]) / 6;
      for (let y = 0; y < G; y++) for (let x = 0; x < G; x++) { const o = (y * G + x) * 4; grain[o] = 255 * clamp(0.5 + (m(x - 1, y) - m(x + 1, y)) * 0.55); grain[o + 1] = 255 * clamp(0.5 + (m(x, y - 1) - m(x, y + 1)) * 0.55); grain[o + 2] = 255 * clamp(0.5 + m(x, y) * 0.45); grain[o + 3] = 255; }
    }
    const tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, G, G, 0, gl.RGBA, gl.UNSIGNED_BYTE, grain); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    const data = new Float32Array(7200 * STRIDE), vbo = gl.createBuffer(), vao = gl.createVertexArray();
    gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, vbo); gl.bufferData(gl.ARRAY_BUFFER, data.byteLength, gl.DYNAMIC_DRAW);
    [[0, 3, 0], [1, 3, 3], [2, 4, 6], [3, 4, 10], [4, 3, 14]].forEach(([l, n, o]) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, gl.FLOAT, false, STRIDE * 4, o * 4); });
    const pv = gl.createBuffer(), pva = gl.createVertexArray(); gl.bindVertexArray(pva); gl.bindBuffer(gl.ARRAY_BUFFER, pv); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindVertexArray(null);
    const self = { gl, data, light: [-0.56, -0.6, 0.72], key: [0.9, 0.85, 0.775], amb: [0.212, 0.211, 0.222], strength: 0.6 };
    const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    const U = new Float32Array(LIGHTS * 4), par = gl.getExtension("KHR_parallel_shader_compile"), all = [shadow, main, ground];
    self.ready = () => { if (all[0].u) return true; if (par && !all.every((g) => gl.getProgramParameter(g.p, par.COMPLETION_STATUS_KHR))) return false; all.forEach(fetchUniforms); return true; };
    self.render = function (count, view) {
      if (!self.ready()) return;
      const pw = Math.round(view.w * view.dpr), ph = Math.round(view.h * view.dpr);
      if (canvas.width !== pw || canvas.height !== ph) { canvas.width = pw; canvas.height = ph; }
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, pw, ph); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      if (!count) return;
      gl.bindBuffer(gl.ARRAY_BUFFER, vbo); gl.bufferSubData(gl.ARRAY_BUFFER, 0, data.subarray(0, count * STRIDE));
      const L = self.light, ln = Math.hypot(...L), l = L.map((v) => v / ln); let t = cross([0, 0, 1], l); const tl = Math.hypot(...t) || 1; t = t.map((v) => v / tl); const bt = cross(l, t), K = LIGHTS - SKY;
      for (let i = 0; i < LIGHTS; i++) {
        let d, w;
        if (i < K) { const r = 0.23 * Math.sqrt((i + 0.5) / K), a = i * 2.39996, u = r * Math.cos(a), v = r * Math.sin(a); d = [0, 1, 2].map((k) => l[k] + t[k] * u + bt[k] * v); w = 1 / K; }
        else { const a = (i - K) / SKY * 6.2832 + 0.4; d = [Math.cos(a) * 0.78, Math.sin(a) * 0.78, 0.62]; w = 1 / SKY; }
        const n = Math.hypot(...d); U.set([d[0] / n, d[1] / n, d[2] / n, w], i * 4);
      }
      const m = 60, V = [view.x - m, view.y - m, view.w + 2 * m, view.h + 2 * m];
      gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE);
      gl.useProgram(shadow.p); gl.viewport(0, 0, SM, SM); gl.bindVertexArray(vao); gl.uniform4fv(shadow.u.uView, V); gl.uniform1f(shadow.u.uTop, REACH); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 2);
      for (let i = 0; i < LIGHTS; i++) { gl.bindFramebuffer(gl.FRAMEBUFFER, fbs[i]); gl.clear(gl.DEPTH_BUFFER_BIT); gl.uniform2f(shadow.u.uShear, U[i * 4] / U[i * 4 + 2], U[i * 4 + 1] / U[i * 4 + 2]); gl.drawArrays(gl.TRIANGLES, 0, count); }
      gl.disable(gl.POLYGON_OFFSET_FILL); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, pw, ph);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, map); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, tex);
      const common = (p) => { gl.useProgram(p.p); gl.uniform1i(p.u.uMap, 0); gl.uniform4fv(p.u.uView, V); gl.uniform1f(p.u.uTop, REACH); gl.uniform4fv(p.u.uL, U); gl.uniform1f(p.u.uTexel, 1 / SM); gl.uniform4f(p.u.uCam, view.x, view.y, 0, 0); gl.uniform2f(p.u.uSize, view.w, view.h); };
      // the shadow on the page: only where there is paper nearby
      const tile = 96, set = new Set(), quads = [];
      for (let i = 0; i < count; i += 3) { const o = i * STRIDE; let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, z = 0; for (let k = 0; k < 3; k++) { const q = o + k * STRIDE; x0 = Math.min(x0, data[q]); x1 = Math.max(x1, data[q]); y0 = Math.min(y0, data[q + 1]); y1 = Math.max(y1, data[q + 1]); z = Math.max(z, data[q + 2]); } const g = 10 + z * 1.7; for (let a = Math.floor((x0 - g) / tile); a <= Math.floor((x1 + g) / tile); a++) for (let b = Math.floor((y0 - g) / tile); b <= Math.floor((y1 + g) / tile); b++) set.add(a * 65536 + b); }
      set.forEach((k) => { const a = Math.round(k / 65536), b = k - a * 65536, x = a * tile, y = b * tile; quads.push(x, y, x + tile, y, x, y + tile, x + tile, y, x + tile, y + tile, x, y + tile); });
      common(ground); gl.uniform1f(ground.u.uStrength, self.strength); gl.bindVertexArray(pva); gl.bindBuffer(gl.ARRAY_BUFFER, pv); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(quads), gl.DYNAMIC_DRAW); gl.depthMask(false); gl.drawArrays(gl.TRIANGLES, 0, quads.length / 2); gl.depthMask(true);
      common(main); gl.uniform1i(main.u.uGrain, 1); gl.uniform2f(main.u.uEye, view.ex, view.ey); gl.uniform1f(main.u.uDist, 1500); gl.uniform3fv(main.u.uKey, self.key); gl.uniform3fv(main.u.uAmb, self.amb); gl.bindVertexArray(vao); gl.drawArrays(gl.TRIANGLES, 0, count); gl.bindVertexArray(null);
    };
    return self;
  }

  // ------------------------------------------------------------------ sheets: pieces placed on the page
  // piece: tris, hinge, sign, parent, move, front/back/page colours, e (0 folded .. 1 open), k (0 flat .. 1 creased)
  function sheet(list, x, y, s, flip, look) {
    const X = (v) => x + (flip ? -v : v) * s, Y = (v) => y + v * s, pcs = [];
    for (const d of list) {
      const pc = { tris: d.f.map((t) => { const q = t.map((p) => [X(p[0]), Y(p[1]), p[2] * s, p[3] === undefined ? 2 : p[3]]); q.face = t.face; return q; }), rest: 0, front: look.tones[d.tone || 0], back: look.back(pcs.length), page: look.page, e: 0, k: 0, tag: d.tag, after: d.after || 0, dur: d.dur || 0.5, len: (d.len || 0) * s, lift: (d.lift || 0) * s, src: d };
      for (const t of pc.tris) for (const v of t) pc.rest = Math.max(pc.rest, v[2] + pc.lift);
      if (typeof d.at === "number") { pc.parent = pcs[d.at]; pc.parent.child = pc; }
      if (d.hinge) {
        pc.hinge = [X(d.hinge[0]), Y(d.hinge[1]), X(d.hinge[2]), Y(d.hinge[3])];
        const [x0, y0, x1, y1] = pc.hinge; let cx = 0, cy = 0, n = 0; for (const t of pc.tris) for (const v of t) { cx += v[0]; cy += v[1]; n++; }
        pc.sign = (x1 - x0) * (cy / n - y0) - (y1 - y0) * (cx / n - x0) > 0 ? 1 : -1;
      }
      let y0 = 1e9, y1 = -1e9; for (const t of pc.tris) for (const v of t) { y0 = Math.min(y0, v[1]); y1 = Math.max(y1, v[1]); } pc.y0 = y0; pc.y1 = y1; pc.reach = Math.max(80, (y1 - y0));
      pcs.push(pc);
    }
    return pcs;
  }

  // write one piece into the vertex buffer
  function emit(pc, buf, o) {
    const still = pc.e >= 1 && pc.k >= 1 && !pc.move && (!pc.parent || pc.parent.still);
    if (still && pc.cache) { pc.M = I; pc.still = true; buf.set(pc.cache, o); return o + pc.cache.length; }
    pc.still = still; const start = o;
    let M = pc.parent ? pc.parent.M : I; if (!M || (pc.e <= 0 && !(pc.parent && pc.parent.e > 0.02))) { pc.M = null; return o; }
    if (pc.move) M = mul(M, pc.move);
    if (pc.hinge && pc.e < 1) { const [x0, y0, x1, y1] = pc.hinge, L = Math.hypot(x1 - x0, y1 - y0) || 1; M = mul(M, hinge(x0, y0, (x1 - x0) / L, (y1 - y0) / L, 0.9 + pc.lift, (1 - swing(pc.e)) * (pc.span || 3.09) * pc.sign)); }
    pc.M = M;
    const F = pc.front, B = pc.back, C = pc.page, q = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], faces = {};
    const put = (t) => { for (let i = 0; i < 3; i++) { const v = t[i], z = v[2] * pc.k + pc.lift, w = q[i]; w[0] = M[0] * v[0] + M[1] * v[1] + M[2] * z + M[3]; w[1] = M[4] * v[0] + M[5] * v[1] + M[6] * z + M[7]; w[2] = M[8] * v[0] + M[9] * v[1] + M[10] * z + M[11]; } };
    const across = (t) => { const [a, b, c] = q, ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2], s = (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]) > 0 ? 1 : -1; return [(uy * vz - uz * vy) * s, (uz * vx - ux * vz) * s, (ux * vy - uy * vx) * s]; };
    for (const t of pc.tris) if (t.face !== undefined) { put(t); const n = across(t), f = faces[t.face] || (faces[t.face] = [0, 0, 0]); f[0] += n[0]; f[1] += n[1]; f[2] += n[2]; }
    for (const t of pc.tris) {
      put(t); let [nx, ny, nz] = t.face === undefined ? across(t) : faces[t.face]; const l = Math.hypot(nx, ny, nz) || 1, top = Math.max(t[0][2], t[1][2], t[2][2]) || 1, low = Math.min(t[0][2], t[1][2], t[2][2]);
      nx /= l; ny /= l; nz /= l;
      for (let i = 0; i < 3; i++) {
        const v = q[i]; buf[o] = v[0]; buf[o + 1] = v[1]; buf[o + 2] = v[2] + 0.4; buf[o + 3] = nx; buf[o + 4] = ny; buf[o + 5] = nz; buf[o + 6] = F[0]; buf[o + 7] = F[1]; buf[o + 8] = F[2]; buf[o + 9] = t.face !== undefined ? t[i][3] : top - low < 0.01 ? 0.5 : 1 - (t[i][2] - low) / (top - low);
        buf[o + 10] = B[0]; buf[o + 11] = B[1]; buf[o + 12] = B[2]; buf[o + 13] = pc.rest + 1.5; buf[o + 14] = C[0]; buf[o + 15] = C[1]; buf[o + 16] = C[2]; o += STRIDE;
      }
    }
    if (still) pc.cache = buf.slice(start, o);
    return o;
  }

  // ------------------------------------------------------------------ on the page
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const SIX = ["#69BAEE", "#FFD34F", "#42D6C5", "#FF9B54", "#FF6673", "#B7A0FF"].map(lin), IVORY = lin("#F5F1E8"), SAND = lin("#DAD3C5");
  function Strip(stage) {
    const canvas = document.createElement("canvas"); canvas.className = "fold"; canvas.setAttribute("aria-hidden", "true");
    const touch = matchMedia("(pointer: coarse)").matches, low = touch || (navigator.hardwareConcurrency || 8) < 4;
    let eng = null; try { eng = Engine(canvas, low); } catch (e) { /* no strip then */ }
    if (!eng) { root.classList.add("no-fold"); return null; }
    stage.prepend(canvas);
    const S = { groups: [], eng, quality: 1, fine: false };
    let W = 0, H = 0, vh = 0, view = null, sharp = 1, need = true, raf = 0, last = 0, begin = 0, dead = false, slow = 0;
    const light = { x: { x: -0.56, v: 0 }, y: { x: -0.6, v: 0 }, tx: -0.56, ty: -0.6 };
    const box = (el) => { const a = el.getBoundingClientRect(), b = stage.getBoundingClientRect(); return { x: a.left - b.left, y: a.top - b.top, w: a.width, h: a.height, r: a.right - b.left, b: a.bottom - b.top }; };
    const find = (sel, near) => (sel ? (near.closest("section") || stage).querySelector(sel) || stage.querySelector(sel) : null);

    // measure the slots and lay the paper out again; whatever was open stays open
    function lay() {
      W = root.clientWidth; vh = innerHeight; H = stage.offsetHeight; const old = new Map(S.groups.map((g) => [g.id, g])); S.groups = [];
      stage.querySelectorAll("[data-fold]").forEach((el, i) => {
        const kind = el.dataset.fold, r = box(el); if (!r.w || getComputedStyle(el).visibility === "hidden") return;
        const page = lin(el.dataset.page || "#14181F"), accent = el.dataset.accent ? lin(el.dataset.accent) : SIX[0], g = { id: kind + i, el, kind, chain: [], parts: [] };
        const look = { tones: [IVORY, accent, SAND], back: () => accent, page };
        if (kind === "rg") {
          const s = r.w / 794.5, six = { tones: [IVORY], back: (k) => SIX[k % 6], page }, logo = sheet(RG, r.x, r.y, s, false, six);
          logo.forEach((p, k) => { p.after = k < 9 ? k * 0.095 : 0.5 + (k - 9) * 0.13; p.dur = 0.56; }); logo[9].span = 1.6; g.parts = logo; g.lead = 0.05;
          const to = find(el.dataset.to, el);
          if (to) {
            const end = W > 900 ? box(to).y + Math.min(120, box(to).h * 0.3) : box(el.closest("section")).b, n = [[89.25, 634], [89.25, (end - r.y) / s]], tail = sheet(strip(n, 117.5, { h: 19, max: 300 }), r.x, r.y, s, false, { ...six, page });
            tail[0].parent = logo[10]; logo[10].child = tail[0]; g.chain = tail; g.wait = 0.86;
          }
        } else if (kind === "close") {
          // the end of the page: the strip comes in from the left and folds itself back into the logo
          const s = r.w / 794.5, six = { tones: [IVORY], back: (k) => SIX[k % 6], page }, run = sheet(strip([[-(r.x + 30) / s, 54.5], [300, 54.5]], 108, { h: 19, max: W > 900 ? 330 : 200 }), r.x, r.y, s, false, six);
          const logo = sheet(RG.slice(1).map((d, k) => ({ ...d, at: k === 0 || d.late ? null : typeof d.at === "number" ? d.at - 1 : null })), r.x, r.y, s, false, { ...six, back: (k) => SIX[(k + run.length) % 6] });
          logo[0].parent = run[run.length - 1]; run[run.length - 1].child = logo[0]; logo.forEach((p, k) => { p.after = k < 8 ? k * 0.095 : 0.42 + (k - 8) * 0.13; p.dur = 0.56; }); logo[8].span = 1.6;
          g.chain = run; g.parts = logo; g.floor = run.length - 2; g.first = true;
        } else if (kind === "rule") {
          // the strip's last run: down from the last chapter, then across the page as the line above the list
          const a = find(el.dataset.from, el), top = !a && W > 900, y0 = a ? box(a).b - 46 : -60, w = r.h, flip = !top && (W <= 900 || el.dataset.side === "right"), x = flip ? r.r - w / 2 : top ? Math.max(w * 0.7, r.x - w * 1.35) : r.x + w / 2, back = el.dataset.accent ? look.back : (k) => SIX[k % 6];
          g.chain = a || top ? sheet(strip([[0, y0 - r.y - w / 2], [0, 0], [(flip ? r.r : W - r.x) + 90, 0]], w, { max: 150 }), x, r.y + w / 2, 1, flip, { ...look, back }) : sheet(strip([[-60, 0], [W + 60, 0]], w, { max: 150 }), 0, r.y + w / 2, 1, false, { ...look, back });
        } else {
          const s = r.w / 360, flip = el.dataset.side === "right" || W <= 900, ox = flip ? r.r : r.x, from = find(el.dataset.from, el), to = find(el.dataset.to, el);
          const y0 = (from ? box(from).b - 46 : r.y - 200) - r.y, t = to ? box(to) : null, beside = t && (flip ? t.r < r.r - 40 : t.x > r.x + 40) && W > 900;
          const x1 = beside ? (flip ? r.r - t.r : t.x - r.x) + 90 : (flip ? r.r : W - r.x) + 24;
          const edge = el.dataset.from === "edge";
          g.chain = sheet(strip(edge ? [[-((flip ? W - r.r : r.x) + 24) / s, GROUND], [x1 / s, GROUND]] : [[LINE / 2, y0 / s], [LINE / 2, GROUND], [x1 / s, GROUND]], LINE, { max: 124 }), ox, r.y, s, flip, look);
          const floor = edge ? g.chain.findIndex((p) => p.src.hinge[0] > -10) : g.chain.findIndex((p) => p.src.hinge[1] !== p.src.hinge[3] && p.src.at !== null); g.floor = Math.max(0, floor);
          g.tape = edge ? (el.closest("section") || stage).querySelector(".tape") : null;
          let free = 360; const by = W > 900 && el.dataset.room ? find(el.dataset.room, el) : null;
          if (by) { const q = document.createRange(); q.selectNodeContents(by); const b = q.getBoundingClientRect(), z = stage.getBoundingClientRect(); free = (flip ? r.r - (b.right - z.left) : b.left - z.left - r.x) / s - 30; }
          g.parts = sheet(MODELS[kind].parts.filter((d) => !d.far || d.far < free).map((d) => ({ at: null, ...d })), ox, r.y, s, flip, look); g.s = s; g.ox = ox; g.oy = r.y; g.flip = flip;
          g.parts.forEach((p) => { if (!p.parent) p.span = p.hinge ? 1.9 : 0; });
        }
        g.all = g.first ? [...g.chain, ...g.parts] : [...g.parts, ...g.chain]; g.y0 = Math.min(...g.all.map((p) => p.y0)); g.y1 = Math.max(...g.all.map((p) => p.y1));
        const o = old.get(g.id); if (o) { g.state = o.state; g.begun = o.begun; g.floorAt = o.floorAt; if (o.all.length === g.all.length) g.all.forEach((p, k) => { p.e = o.all[k].e; p.k = o.all[k].k; p.t0 = o.all[k].t0; }); else if (o.begun) g.all.forEach((p) => { p.e = p.k = 1; p.t0 = -1; }); }
        g.state = g.state || {}; if (MOVE[kind]) MOVE[kind](g, g.state, 0); S.groups.push(g);
      });
      place(true); need = true; wake();
    }

    // the canvas is a window that travels with the page: it scrolls natively and is only redrawn when it has to move
    function place(force) {
      const y = scrollY - (stage.getBoundingClientRect().top + scrollY), over = Math.round(vh * (low ? 0.4 : 0.6)), h = Math.min(H, vh + 2 * over);
      if (!force && view && view.h === h && view.w === W && (y - view.y > over * 0.3 || view.y <= 0) && (view.y + view.h - y - vh > over * 0.3 || view.y + view.h >= H - 1)) return;
      const top = clamp(Math.round(y - over), 0, Math.max(0, H - h)), cap = low ? 3.2e6 : 9e6;
      sharp = Math.min(Math.max(devicePixelRatio || 1, 1.5), low ? 1.75 : 2, Math.sqrt(cap / (W * h))) * (S.fine ? 1 : S.quality);
      view = { x: 0, y: top, w: W, h, dpr: sharp }; canvas.style.width = W + "px"; canvas.style.height = h + "px"; canvas.style.transform = `translate3d(0,${top}px,0)`; need = true;
    }

    // ---- what each model does when its product does something
    const MOVE = {
      lever(g, st, dt) { st.a = st.a || { x: -0.56, v: 0 }; const on = dt ? spring(st.a, st.on ? 0.56 : -0.56, dt, 260, 20) : false; arm(g, "arm", st.a.x); return on; },
      compass(g, st, dt) { st.a = st.a || { x: 0, v: 0 }; const on = dt ? spring(st.a, st.to === undefined ? 0 : st.to, dt, 90, 12) : false; arm(g, "needle", g.flip ? -st.a.x : st.a.x); return on; },
      impact(g, st, dt) { const t = st.t === undefined ? 9 : (st.t += dt); g.parts.forEach((p, i) => { const u = t - Math.abs(i - 3) * 0.012, d = u < 0 ? 0 : u < 0.09 ? out(u / 0.09, 2) : 1 - smooth((u - 0.16) / 0.55), a = p.src.ray; p.cache = null; const m = (g.flip ? -1 : 1); p.move = d > 0.001 ? shift(Math.cos(a) * d * 30 * g.s * m, Math.sin(a) * d * 30 * g.s, d * 34 * g.s) : null; }); return t < 0.85; },
      sail(g, st, dt) {
        const t = st.t === undefined ? 9 : (st.t += dt), m = g.flip ? -1 : 1, d = Math.sin(Math.min(1, t / 0.9) * Math.PI * 3) * Math.exp(-t * 3.4) * 0.5, roll = Math.sin(t * 6.2) * Math.exp(-t * 1.9) * 0.085, X = (v) => g.ox + m * v * g.s, deck = Math.abs(roll) > 0.0008 ? spin(X(207), g.oy + (TOP + 26) * g.s, roll * m) : null;
        g.parts.forEach((p) => {
          p.cache = null; if (p.tag === "wave") { const w = Math.sin(t * 5.2) * Math.exp(-t * 1.8) * 13 * g.s; p.move = Math.abs(w) > 0.1 ? shift(w * m, 0) : null; return; }
          const x = p.tag === "main" ? 212 : p.tag === "jib" ? 198 : p.tag === "flag" ? 208 : 0, turn = x && Math.abs(d) > 0.002 ? hinge(X(x), 0, 0, 1, 1, (p.tag === "jib" ? 1 : -1) * Math.abs(d) * (p.tag === "flag" ? 1.6 : 1) * m) : null;
          p.move = deck && turn ? mul(deck, turn) : deck || turn;
        });
        return t < 2.6;
      },
      house(g, st, dt) {
        const t = st.t === undefined ? 9 : (st.t += dt); if (!st.how) return false;
        const m = g.flip ? -1 : 1, foot = g.oy + TOP * g.s; let last = 0;
        g.parts.forEach((p) => {
          const at = 0.06 + p.src.b * 0.13 + p.src.wait, long = st.how === "drop" ? 0.42 : 0.5, u = clamp((t - at) / long); last = Math.max(last, at + long); p.cache = null;
          if (st.how === "rise") { p.move = null; p.e = t < 0.05 ? 0 : u; p.k = smooth((u - 0.5) / 0.5); return; }
          if (p.parent) { p.e = p.parent.e; p.k = 1; p.move = null; return; }
          p.e = u > 0 ? 1 : 0; p.k = 1;
          if (st.how === "drop") { const f = 1 - u * u; p.move = u < 1 ? shift(0, -70 * f * g.s, 190 * f * g.s) : null; }
          else { const q = u <= 0 ? 0 : 1 + 2.2 * Math.pow(u - 1, 3) + 1.2 * Math.pow(u - 1, 2), cx = g.ox + m * p.src.cx * g.s; p.move = u < 1 ? [q, 0, 0, cx - cx * q, 0, q, 0, foot - foot * q, 0, 0, Math.max(0.05, q), 0] : null; }
        });
        if (t > last) { st.how = null; g.parts.forEach((p) => { p.e = p.k = 1; p.move = null; p.cache = null; }); } return t <= last;
      },
      frame(g, st, dt) { const t = st.t === undefined ? 9 : (st.t += dt); if (t < 1.6) g.parts.forEach((p) => { if (p.tag !== "hill") return; const u = clamp((t - 0.12 - (p.src.tone === 2 ? 0.14 : 0)) / 0.62); p.cache = null; p.e = t < 0.1 ? 1 - t / 0.1 : Math.max(0.001, u); p.k = t < 0.1 ? 1 : smooth((u - 0.5) / 0.5); }); return t < 1; },
    };
    const arm = (g, tag, a) => g.parts.forEach((p) => { if (p.tag !== tag) return; p.cache = null; const t = p.src.turn; p.move = spin(g.ox + (g.flip ? -1 : 1) * t[0] * g.s, g.oy + t[1] * g.s, g.flip ? -a : a); });
    S.refold = (el) => { const g = S.groups.find((x) => x.el === el); if (!g || calm.matches || g.shut !== undefined || g.parts.some((p) => p.e < 1)) return; if (g.kind === "rg" && g.chain[0]) g.chain[0].parent = null; g.shut = performance.now() / 1000; need = true; wake(); };
    S.play = (kind, v) => { const g = S.groups.find((x) => x.kind === kind); if (!g) return; const st = g.state; if (kind === "lever") st.on = v; else if (kind === "compass") st.to = v; else { if (kind === "house") { st.how = v || "rise"; } st.t = 0; } if (calm.matches) { st.t = undefined; st.how = null; if (st.a) { st.a.x = kind === "lever" ? (v ? 0.56 : -0.56) : v; st.a.v = 0; } if (MOVE[kind]) MOVE[kind](g, st, 0); need = true; } g.live = true; wake(); };

    // ---- opening: a piece starts when its hinge has scrolled into view and the piece before it is on its way
    function open(g, now, line, above) {
      let busy = false; const go = (p, t) => { if (p.t0 === undefined) p.t0 = t; const e = clamp((now - p.t0) / p.dur), c = p.child, at = c ? (c.t0 === undefined ? now + 9 : c.t0 + c.dur * 0.42) : p.t0 + p.dur * 0.6, k = smooth((now - at) / (p.dur * 0.55)); if (e !== p.e || k !== p.k) { p.e = e; p.k = k; p.cache = null; busy = true; } };
      if (g.shut !== undefined) {
        const n = g.parts.length; let left = false; g.parts.forEach((p, i) => { const u = clamp((now - g.shut - (n - 1 - i) * 0.035) / 0.3); p.e = 1 - u; p.k = 1 - smooth(u * 1.5); p.cache = null; if (u < 1) left = true; });
        if (left) return true; g.shut = undefined; g.parts.forEach((p) => { p.e = p.k = 0; p.t0 = undefined; }); if (g.kind === "rg") g.begun = now; else { const f = g.chain[g.chain.length - 1]; f.t0 = now - 0.1; f.e = f.k = 1; f.dur = 0.02; }
      }
      if (g.kind === "rg") { if (!g.begun) { if (g.y0 > line) return false; g.begun = now + g.lead; } g.parts.forEach((p) => go(p, g.begun + p.after)); let t = g.begun + (g.wait || 0); g.chain.forEach((p) => { if (p.t0 === undefined && (now < t || p.y0 > line || (p.parent && p.parent.t0 === undefined))) { t = now + 0.11; if (now < t && p.y0 <= line) busy = true; return; } go(p, now); t = p.t0 + 0.13; }); return busy; }
      let t = 0, wait = false;
      g.chain.forEach((p) => { if (wait) return; if (p.t0 === undefined && (now < t || p.y0 > line)) { wait = true; if (p.y0 <= line) busy = true; return; } go(p, now); t = p.t0 + 0.105; });
      const f = g.chain[Math.min(g.chain.length - 1, (g.floor || 0) + 1)];
      if (f && f.t0 !== undefined && g.parts.length) g.parts.forEach((p) => { const at = f.t0 + 0.1 + p.after; if (now >= at) go(p, at); else busy = true; });
      return busy;
    }
    const finish = (g) => { g.all.forEach((p) => { p.e = p.k = 1; p.t0 = -9; p.cache = null; }); g.begun = -9; };

    function frame(ms) {
      raf = 0; if (dead) return; const now = ms / 1000, dt = Math.min(0.05, last ? now - last : 0.016); let more = false; if (!eng.ready()) { last = now; raf = requestAnimationFrame(frame); return; }
      if (!begin) { begin = now; root.classList.add("has-fold"); }
      place(false); const y = scrollY - (stage.getBoundingClientRect().top + scrollY), line = y + vh * (y < 60 ? 0.97 : 0.86);
      for (const g of S.groups) {
        if (calm.matches || g.y1 < y - 80) { if (!g.all.every((p) => p.e === 1)) { finish(g); need = true; } }
        else if (g.y0 < line && open(g, now, line)) { more = true; need = true; }
        if (g.tape && need) { let far = 0; g.chain.forEach((p) => { if (p.e > 0) far += p.len * swing(p.e); }); g.tape.style.clipPath = far >= W ? "" : g.flip ? `inset(0 0 0 ${W - far}px)` : `inset(0 ${W - far}px 0 0)`; }
        if (g.live && g.y1 > y - 200 && g.y0 < y + vh + 200) { if (g.parts.every((p) => p.e >= 1) || g.state.t !== undefined) { if (MOVE[g.kind](g, g.state, dt)) more = true; else g.live = false; need = true; } else more = true; }
      }
      const a = spring(light.x, light.tx, dt, 60, 15), b = spring(light.y, light.ty, dt, 60, 15); if (a || b) { more = true; need = true; eng.light = [light.x.x, light.y.x, 0.72]; }
      if (S.quality < 1 && S.fine === more) { S.fine = !more; place(true); }
      if (need) {
        let o = 0; const y0 = view.y - 40, y1 = view.y + view.h + 40, buf = eng.data;
        for (const g of S.groups) { if (g.y1 < y0 || g.y0 > y1) continue; for (const p of g.all) { if (o > buf.length - 800) break; if ((p.y1 + p.reach < y0 || p.y0 - p.reach > y1) && p.e >= 1) { p.M = I; continue; } o = emit(p, buf, o); } }
        view.ex = W / 2; view.ey = y + vh / 2; eng.render(o / STRIDE, view); need = false;
        // if this computer cannot keep up, draw fewer pixels
        if (more && last) { slow = slow * 0.92 + (now - last) * 0.08; if (slow > 0.026 && S.quality > 0.5) { S.quality *= 0.78; slow = 0.016; place(true); } }
      }
      last = more ? now : 0; if (more) raf = requestAnimationFrame(frame);
    }
    function wake() { if (!raf && !dead) raf = requestAnimationFrame(frame); }
    addEventListener("scroll", wake, { passive: true });
    let size = 0; const again = () => { clearTimeout(size); size = setTimeout(lay, 60); };
    new ResizeObserver(() => { if (root.clientWidth !== W || Math.abs(stage.offsetHeight - H) > 1) { cancelAnimationFrame(size); size = requestAnimationFrame(lay); } }).observe(stage);
    addEventListener("resize", () => { if (root.clientWidth !== W || Math.abs(innerHeight - vh) > 160) again(); });
    if (!touch) addEventListener("pointermove", (e) => { if (calm.matches || e.pointerType === "touch") return; light.tx = -0.36 + (e.clientX / innerWidth - 0.5) * 1.2; light.ty = -0.62 + (e.clientY / innerHeight - 0.5) * 0.5; wake(); }, { passive: true });
    calm.addEventListener("change", () => { need = true; wake(); });
    canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); dead = true; canvas.remove(); root.classList.remove("has-fold"); root.classList.add("no-fold"); });
    lay(); S.lay = lay; S.wake = wake; return S;
  }

  window.Fold = { Engine, Strip, sheet, emit, strip, RG, MODELS, LINE, GROUND, lin, clamp, lerp, smooth, out, swing, spring, spin, shift, octagon, STRIDE };
  const stage = document.querySelector("[data-fold-stage]");
  if (stage) window.Fold.site = Strip(stage);
})();
