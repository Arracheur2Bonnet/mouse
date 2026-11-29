/* Soft transition: the slide fades in and slides slightly (CSS sl-f / sl-b);
   the small mouse runs along the progress bar, from the slide left to the next one. */
const MINI = ['.....HHH..', '....DDDDD.', '....NppN..', '..NNGGGGKN', 'NNGGGGGGGR', '..NNNNNNN.'];   // with the inspector's hat
const RW = 320, RH = 180; let runTok = 0;
function transition(dir, mid, done, from, to) {
  stage.dataset.dir = dir > 0 ? 'f' : 'b'; mid(); done();
  if (reduced || from < 0) return;
  wipe.width = RW; wipe.height = RH;
  const segX = i => (120 + (i + .5) * (1680 / N)) / 6, x1 = segX(from), x2 = segX(to), y0 = 161, w = MINI[0].length;
  const tok = ++runTok, T = 650, t0 = performance.now();
  const step = now => {
    if (tok !== runTok) return;
    const k = Math.min(1, (now - t0) / T), e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    wctx.clearRect(0, 0, RW, RH);
    if (k >= 1) return;
    const x0 = Math.round(x1 + (x2 - x1) * e - w / 2), fx = x => dir > 0 ? x0 + x : x0 + w - 1 - x;
    MINI.forEach((row, y) => [...row].forEach((ch, x) => { if (ch !== '.') { wctx.fillStyle = C[ch]; wctx.fillRect(fx(x), y0 + y, 1, 1); } }));
    const leg = Math.floor(now / 70) % 2;
    wctx.fillStyle = C.N; wctx.fillRect(fx(2 + leg), y0 + 6, 1, 1); wctx.fillRect(fx(6 - leg), y0 + 6, 1, 1);
    requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}
