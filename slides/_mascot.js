/* ═════════ Mascot: the inspector mouse ═════════
   Humanoid pixel art (66 × 81): blue skin, beige trench coat, brown fedora.
   Drawn from geometric shapes (ellipses, segments, rectangles) on a grid 1.5 × finer than the reference drawing,
   with a one-pixel outline.
   data-anim: scan (magnifier sweeps) · found (jump + "!") · stamp · wave · idle · peek (head over an edge)
              point · clipboard (ticks a box) · carry (holds a sheet) · read (book) · no (arms crossed, shakes head)
              think (hand on chin). */
Object.assign(C, { T: '#B08A57', U: '#8C6A3D', H: '#6B4123', h: '#86552F', D: '#3E2614', L: '#DDF1FB' });
GEN.detective = ds => {
  const S = 1.5, W = 66, H = 81, anim = ds.anim || 'idle';
  const E = (cx, cy, rx, ry) => (x, y) => ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1;
  const Seg = (x1, y1, x2, y2, r) => (x, y) => {
    const dx = x2 - x1, dy = y2 - y1, t = Math.max(0, Math.min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)));
    return Math.hypot(x - x1 - t * dx, y - y1 - t * dy) <= r;
  };
  const Rect = (x0, y0, x1, y1) => (x, y) => x >= x0 && x <= x1 && y >= y0 && y <= y1;
  const Or = (...f) => (x, y) => f.some(g => g(x, y));

  function sprite(st) {
    const buf = new Array(W * H).fill(null), oy = 5 - (st.jump || 0), ox = st.dx || 0, hx0 = st.hx || 0;
    let head = false;   // head layers move with the head shake (hx0)
    const layer = (inside, fill, edge) => {
      const sx = ox + (head ? hx0 : 0);
      const inn = (px, py) => px >= 0 && py >= 0 && px < W && py < H && inside((px + .5) / S - sx, (py + .5) / S - oy);
      for (let py = 0; py < H; py++) for (let px = 0; px < W; px++) {
        if (!inn(px, py)) continue;
        const e = edge && (!inn(px - 1, py) || !inn(px + 1, py) || !inn(px, py - 1) || !inn(px, py + 1));
        buf[py * W + px] = e ? edge : (typeof fill === 'function' ? fill((px + .5) / S - sx, (py + .5) / S - oy) : fill);
      }
    };
    const peek = st.pose === 'peek';
    if (!peek) {
      layer(E(17.5, 45.3, 8.5, 1.1), C.P);                                   // shadow
      layer(Or(Seg(10.5, 37.5, 8, 39.6, .55), Seg(8, 39.6, 5.6, 38.4, .55), Seg(5.6, 38.4, 5.4, 35.6, .55)), C.p);   // tail
      layer(Or(Rect(13, 38.4, 15.9, 43.6), Rect(19.2, 38.4, 22.1, 43.6)), C.H, C.D);   // trousers
      layer(Or(E(14.1, 44.4, 2.9, 1.15), E(21.1, 44.4, 2.9, 1.15)), C.K);              // shoes
      const coat = (x, y) => y >= 22 && y <= 39 && Math.abs(x - 17.5) <= 6.4 + (y - 22) * .14;
      layer(coat, (x, y) => {
        const c = Math.abs(x - 17.5);
        if (y <= 27.6 && c < (28 - y) * .62) return (c < .75 && y >= 23 && y <= 27.4) ? C.B : C.W;
        if (y >= 31.5 && y <= 32.7) return c < 1.1 ? C.h : C.U;
        if (y >= 28 && x >= 17.8 && x <= 18.4) return C.U;
        if (E(16.1, 30, .5, .5)(x, y) || E(16.1, 35.2, .5, .5)(x, y)) return C.D;
        if (Rect(12.3, 34.2, 14.6, 35.2)(x, y) || Rect(20.4, 34.2, 22.7, 35.2)(x, y)) return C.U;
        return C.T;
      }, C.D);
      layer(Or(Seg(14.2, 22.2, 17.5, 27.6, .3), Seg(20.8, 22.2, 17.5, 27.6, .3)), C.U);
    }
    // left arm
    const larm = st.larm || 'down';
    if (!peek && larm !== 'cross' && larm !== 'book') {
      const paw = larm === 'wave1' ? [6.2, 17.8] : larm === 'wave2' ? [4.4, 18.6] : larm === 'chin' ? [15.4, 21.6] : [9.6, 34];
      layer(Seg(10.4, 24, paw[0], paw[1], 1.35), C.T, C.D);
      layer(E(paw[0], paw[1] + (larm.startsWith('wave') ? -.9 : larm === 'chin' ? 0 : .8), 1.45, 1.3), C.S, C.N);
    }
    // head
    head = true;
    const lx = st.twitch ? 7.4 : 8, ly = st.twitch ? 10.8 : 11.5;
    layer(E(lx, ly, 3.9, 3.9), (x, y) => E(lx, ly + .3, 2.2, 2.2)(x, y) ? C.p : C.S, C.N);
    layer(E(27, 11.5, 3.9, 3.9), (x, y) => E(27, 11.8, 2.2, 2.2)(x, y) ? C.p : C.S, C.N);
    layer(E(17.5, 15.2, 8.8, 6.9), (x, y) => E(17.5, 19.3, 3.7, 2.3)(x, y) ? C.W : C.S, C.N);
    layer(Or(E(11.9, 18.3, 1.2, .7), E(23.1, 18.3, 1.2, .7)), C.p);
    const lk = st.look || 0, ld = st.down ? .8 : 0;
    if (st.blink) layer(Or(Seg(12.7 + lk, 14.8 + ld, 15.1 + lk, 14.8 + ld, .32), Seg(19.9 + lk, 14.8 + ld, 22.3 + lk, 14.8 + ld, .32)), C.K);
    else {
      const ry = st.wide ? 2.05 : 1.75;
      layer(Or(E(13.9 + lk, 14.4 + ld, 1.3, ry), E(21.1 + lk, 14.4 + ld, 1.3, ry)), C.K);
      layer(Or(E(13.4 + lk, 13.6 + ld, .5, .55), E(20.6 + lk, 13.6 + ld, .5, .55)), C.W);
    }
    layer(E(17.5, 18.2, 1.3, .9), C.R);
    if (st.mouth === 'o') layer(E(17.5, 20.7, .7, .6), C.N);
    else layer(Or(Seg(16.3, 20.2, 17.5, 21, .28), Seg(17.5, 21, 18.7, 20.2, .28)), C.N);
    layer((x, y) => y >= 2.2 && y <= 8.8 && Math.abs(x - 17.5) <= 5.4 + (y - 2.2) * .18 && !(y < 3.4 && Math.abs(x - 17.5) < 1.6),
          (x, y) => (y >= 6.6 && y <= 8) ? C.D : C.H, C.D);
    layer(E(17.5, 9.1, 11.2, 1.5), C.H, C.D);
    head = false;
    if (peek) layer(Or(E(12, 23.2, 1.7, 1.2), E(23, 23.2, 1.7, 1.2)), C.S, C.N);   // paws resting on the edge
    // right arm and tool
    const tool = st.tool || 'none';
    if (!peek) {
      if (tool === 'lens') {
        const a = (st.ang ?? -50) * Math.PI / 180, hx = 29.8, hy = 26.4, ux = Math.cos(a), uy = Math.sin(a);
        const ex = hx + ux * 3.6, ey = hy + uy * 3.6, cx = hx + ux * 7.4, cy = hy + uy * 7.4;
        layer(Seg(25, 24, hx - .6, hy, 1.25), C.T, C.D);
        layer(Seg(hx, hy, ex, ey, .8), C.D);
        layer((x, y) => E(cx, cy, 4, 4)(x, y) && !E(cx, cy, 2.9, 2.9)(x, y), C.N);
        layer(E(cx, cy, 2.9, 2.9), (x, y) => (st.glint && E(cx - 1, cy - 1, .9, .6)(x, y)) ? C.W : C.L);
        layer(E(hx, hy, 1.4, 1.25), C.S, C.N);
      } else if (tool === 'stamp') {
        const sy = st.sy || 0;
        layer(Seg(25, 24, 29.4, 26.4 + sy * .4, 1.25), C.T, C.D);
        layer(Or(Rect(28.9, 21.4 + sy, 30.1, 26.4 + sy), E(29.5, 21 + sy, 1.5, 1.05)), C.H, C.D);
        layer(E(29.6, 26.6 + sy, 1.4, 1.2), C.S, C.N);
        layer(Rect(26.8, 27.4 + sy, 32.2, 29.8 + sy), C.D);
        layer(Rect(26.8, 29.8 + sy, 32.2, 30.6 + sy), C.R);
        if (st.mark) layer(Or(Seg(33.2, 40.6, 35.2, 42.8, .55), Seg(35.2, 42.8, 39.8, 38.2, .55)), C.R);
      } else if (tool === 'point') {
        const b = st.bob || 0;
        layer(Seg(25, 24, 32.5, 22.5 + b, 1.25), C.T, C.D);
        layer(E(33.4, 22.4 + b, 1.4, 1.2), C.S, C.N);
        layer(Seg(34.4, 22.1 + b, 36.4, 21.7 + b, .42), C.S);
      } else if (tool === 'clip') {
        layer(Seg(25, 24, 25.5, 29.5, 1.25), C.T, C.D);
        layer(Rect(19.5, 25.5, 27.5, 34.5), C.W, C.N);
        layer(Rect(22, 24.8, 25, 26), C.D);
        layer(Or(Rect(21, 28, 26, 28.5), Rect(21, 30.4, 26, 30.9), Rect(21, 32.8, 26, 33.3)), C.P);
        if (st.tick) layer(Or(Seg(21, 31.6, 22, 32.6, .35), Seg(22, 32.6, 24.2, 30, .35)), C.R);
        layer(E(25.3, 30, 1.4, 1.2), C.S, C.N);
      } else if (tool === 'paper') {
        const b = st.bob || 0;
        layer(Seg(25, 24, 29, 19.5 + b, 1.25), C.T, C.D);
        layer(Rect(27.5, 11.5 + b, 34.5, 19.5 + b), C.W, C.N);
        layer(Or(Rect(28.8, 13.5 + b, 33.2, 14 + b), Rect(28.8, 15.5 + b, 33.2, 16 + b), Rect(28.8, 17.5 + b, 31.5, 18 + b)), C.M);
        layer(E(29.2, 19.3 + b, 1.4, 1.2), C.S, C.N);
      } else if (tool === 'book') {
        layer(Or(Seg(10.4, 24, 13.5, 30, 1.3), Seg(24.6, 24, 21.5, 30, 1.3)), C.T, C.D);
        layer(Rect(11.5, 27.5, 23.5, 32.5), (x) => Math.abs(x - 17.5) < .4 ? C.D : C.W, C.H);
        layer(Or(Rect(12.8, 29, 16.5, 29.4), Rect(12.8, 30.6, 16.5, 31), Rect(18.5, 29, 22.2, 29.4), Rect(18.5, 30.6, 22.2, 31)), C.P);
        layer(Or(E(12.6, 31.2, 1.3, 1.1), E(22.4, 31.2, 1.3, 1.1)), C.S, C.N);
      } else if (tool === 'cross') {
        layer(Seg(10.6, 25, 22, 29.5, 1.35), C.T, C.D);
        layer(Seg(24.4, 25, 13, 29.5, 1.35), C.T, C.D);
        layer(Or(E(22.4, 29.2, 1.3, 1.1), E(12.6, 29.2, 1.3, 1.1)), C.S, C.N);
      } else {
        layer(Seg(24.6, 24, 25.4, 33.5, 1.35), C.T, C.D);
        layer(E(25.4, 34.3, 1.45, 1.3), C.S, C.N);
      }
    }
    if (st.bang) layer(Or(Rect(35.9, -5, 37.5, -1.6), E(36.7, -.2, .8, .8)), C.R);
    const out = [];
    for (let i = 0; i < buf.length; i++) if (buf[i]) out.push([i % W, (i / W) | 0, buf[i]]);
    return out;
  }

  const TOOL = { scan: 'lens', found: 'lens', idle: 'lens', wave: 'lens', stamp: 'stamp', point: 'point',
                 clipboard: 'clip', carry: 'paper', read: 'book', no: 'cross', think: 'none', peek: 'none' };
  const state = t => {
    const st = { tool: TOOL[anim] || 'lens', blink: (t % 3400) < 140, twitch: (t % 5200) < 180, glint: Math.sin(t * .004) > 0 };
    if (anim === 'peek') { st.pose = 'peek'; st.wide = true; st.look = Math.sin(t * .0015) > 0 ? .6 : -.6; st.mouth = 'o'; }
    if (anim === 'scan') { st.ang = -55 + 22 * Math.sin(t * .0024); st.look = Math.sin(t * .0024) > 0 ? .6 : -.3; }
    if (anim === 'found') { const ph = t % 2200; st.jump = ph < 320 ? 3 * Math.sin(ph / 320 * Math.PI) : 0; st.bang = ph < 1500; st.look = .6; st.ang = -62; st.wide = true; st.mouth = 'o'; }
    if (anim === 'stamp') { const ph = t % 1700; st.sy = ph < 380 ? 9 * ph / 380 : ph < 620 ? 9 : ph < 1000 ? 9 * (1 - (ph - 620) / 380) : 0; st.mark = t > 380; }
    if (anim === 'wave') st.larm = Math.floor(t / 320) % 2 ? 'wave1' : 'wave2';
    if (anim === 'point') { st.bob = Math.sin(t * .006) > .3 ? -.6 : 0; st.look = .6; }
    if (anim === 'clipboard') { st.tick = (t % 2400) > 900; st.down = true; }
    if (anim === 'carry') { const ph = t % 500; st.jump = ph < 250 ? 1 : 0; st.bob = ph < 250 ? -.5 : 0; st.look = .6; }
    if (anim === 'read') { st.larm = 'book'; st.down = true; st.blink = (t % 2600) < 160; }
    if (anim === 'no') { st.larm = 'cross'; const ph = t % 2400; st.hx = ph < 700 ? (Math.floor(ph / 120) % 2 ? .9 : -.9) : 0; }
    if (anim === 'think') { st.larm = 'chin'; st.look = -.4; }
    return st;
  };
  const R = rng(9);
  const cells = sprite(state(500)).map(([x, y, c]) => ({ x, y, c, d: y * 11 + R() * 140 }));
  const idle = (ctx, t) => {
    ctx.clearRect(0, 0, W, H);
    for (const [x, y, c] of sprite(state(t))) { ctx.fillStyle = c; ctx.fillRect(x, y, 1, 1); }
  };
  return { w: W, h: H, cells, idle };
};

/* small mouse pointer for the "one click" demo */
GEN.arrow = () => {
  const m = ['N.......', 'NN......', 'NWN.....', 'NWWN....', 'NWWWN...', 'NWWWWN..', 'NWWWWWN.', 'NWWWNNNN', 'NWNWN...', 'NN.NWN..', 'N...NWN.', '.....NN.'];
  const cells = []; m.forEach((row, y) => [...row].forEach((ch, x) => { if (ch !== '.') cells.push({ x, y, c: C[ch], d: 0 }); }));
  return { w: 8, h: 12, cells };
};

/* MOUSE written in chunky pixel letters, with colour bands from sky blue to KPMG navy and a pale drop shadow */
GEN.word = ds => {
  const F = {
    M: ['X...X', 'XX.XX', 'X.X.X', 'X.X.X', 'X...X', 'X...X', 'X...X'],
    O: ['.XXX.', 'X...X', 'X...X', 'X...X', 'X...X', 'X...X', '.XXX.'],
    U: ['X...X', 'X...X', 'X...X', 'X...X', 'X...X', 'X...X', '.XXX.'],
    S: ['.XXXX', 'X....', 'X....', '.XXX.', '....X', '....X', 'XXXX.'],
    E: ['XXXXX', 'X....', 'X....', 'XXXX.', 'X....', 'X....', 'XXXXX'],
  };
  const word = (ds.text || 'MOUSE').split(''), band = [C.S, C.S, C.M, C.M, C.B, C.B, C.N];
  const solid = [], cells = [], R = rng(31);
  // each glyph pixel becomes a 2 × 2 block; the shadow is the same shape shifted by one small cell
  word.forEach((ch, i) => (F[ch] || F.O).forEach((row, y) => [...row].forEach((v, x) => {
    if (v === 'X') for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) solid.push([i * 12 + x * 2 + a, y * 2 + b, i, y]);
  })));
  const w = word.length * 12, h = 15;
  solid.forEach(([x, y, i, gy]) => cells.push({ x: x + 1, y: y + 1, c: C.P, d: i * 120 + gy * 40 + 260 }));
  solid.forEach(([x, y, i, gy]) => cells.push({ x, y, c: band[gy], d: i * 120 + gy * 40 + R() * 60 }));
  const tw = solid.filter(() => R() < .06).map(([x, y]) => ({ x, y, ph: R() * 6.28 }));
  const idle = (ctx, t) => { ctx.fillStyle = C.W; for (const c of tw) if (Math.sin(t * .003 + c.ph) > .92) ctx.fillRect(c.x, c.y, 1, 1); };
  return { w: w + 1, h, cells, idle };
};
