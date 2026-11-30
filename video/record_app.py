"""Records the 2-minute demo video by driving the Mouse web app (app/index.html) like a user would.

    python video/record_app.py --stills 10 31 65 100   -> video/stills/app_t*.jpg (check frames)
    python video/record_app.py --mp4                   -> video/Mouse-demo.mp4 (1920 x 1080, 30 fps, silent)

A scripted timeline (TIMELINE below) clicks through the app, moves a visible cursor and zooms a "camera" onto the
part of the screen being discussed. Each frame is set up, then captured, so the timing is exact on any machine.
The app is the real prototype interface; its figures come from the engine's results (app/data.js).
"""
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app" / "index.html"
HERE = Path(__file__).resolve().parent
FPS, DUR = 30, 120
VW, VH = 1600, 900          # browser window; captured at 1.2x = 1920 x 1080

# ── overlay injected into the page: cursor, click ripple, camera, title and end cards ──
OVERLAY = r"""
(() => {
  const css = document.createElement('style');
  css.textContent = `
    ::-webkit-scrollbar{display:none}
    html{overflow:hidden;background:#F5F8FC}
    body{transform-origin:0 0;will-change:transform}
    #vcur{position:fixed;left:0;top:0;width:34px;height:34px;z-index:100000;pointer-events:none;filter:drop-shadow(0 3px 4px rgba(0,0,0,.25))}
    #vrip{position:fixed;left:0;top:0;width:70px;height:70px;margin:-35px 0 0 -35px;border-radius:50%;border:4px solid #00A3E0;z-index:99999;pointer-events:none;opacity:0}
    #vcard{position:fixed;inset:0;z-index:99998;background:#FBFCFE;display:flex;align-items:center;justify-content:center;opacity:0;pointer-events:none;
      background-image:linear-gradient(rgba(0,51,141,.045) 1px,transparent 1px),linear-gradient(90deg,rgba(0,51,141,.045) 1px,transparent 1px);background-size:40px 40px}
    #vcard .in{display:flex;align-items:center;gap:70px}
    #vcard canvas{width:250px;image-rendering:pixelated}
    #vcard h1{font-family:'Silkscreen',monospace;font-weight:400;font-size:124px;color:#00338D;line-height:1;letter-spacing:.02em}
    #vcard p{font-family:'Archivo',Arial,sans-serif;font-size:34px;color:#0B1A3A;margin-top:18px}
    #vcard p em{font-style:normal;color:#0091DA}
    #vcard small{display:block;font-family:'Archivo',Arial,sans-serif;font-size:24px;color:#5B6680;margin-top:22px}
    #vcard code{display:block;font-family:'JetBrains Mono',monospace;font-size:28px;color:#00338D;margin-top:14px}`;
  document.head.appendChild(css);
  const root = document.documentElement;
  root.insertAdjacentHTML('beforeend', `
    <svg id="vcur" viewBox="0 0 24 24"><path d="M3 2 L3 19 L8 14.5 L11.5 22 L14.5 20.6 L11 13.4 L17.5 13.4 Z" fill="#0B1A3A" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>
    <div id="vrip"></div><div id="vcard"><div class="in"><canvas id="vlogo"></canvas><div id="vtxt"></div></div></div>`);
  logo(document.getElementById('vlogo'));
  window.__center = sel => {           // centre of an element in un-zoomed page coordinates
    const b = document.body, tr = b.style.transform; b.style.transform = 'none';
    const el = document.querySelector(sel); const r = el ? el.getBoundingClientRect() : null;
    b.style.transform = tr;
    return r ? [r.left + r.width / 2, r.top + r.height / 2] : null;
  };
  window.__screen = sel => {           // centre of an element on screen (with the current zoom)
    const el = document.querySelector(sel); if (!el) return null;
    const r = el.getBoundingClientRect(); return [r.left + Math.min(r.width / 2, 60), r.top + r.height / 2];
  };
  window.__cam = (s, cx, cy) => {
    let tx = 800 - cx * s, ty = 450 - cy * s;
    tx = Math.min(0, Math.max(1600 - 1600 * s, tx)); ty = Math.min(0, Math.max(900 - 900 * s, ty));
    document.body.style.transform = s === 1 ? 'none' : `translate(${tx}px,${ty}px) scale(${s})`;
  };
  window.__cur = (x, y, o, rip, rx, ry) => {
    const c = document.getElementById('vcur'); c.style.transform = `translate(${x}px,${y}px)`; c.style.opacity = o;
    const r = document.getElementById('vrip'); r.style.opacity = rip > 0 && rip < 1 ? (1 - rip) : 0;
    r.style.transform = `translate(${rx}px,${ry}px) scale(${.3 + 1.2 * rip})`;
  };
  window.__card = (o, html) => { const c = document.getElementById('vcard'); c.style.opacity = o; if (html !== undefined) document.getElementById('vtxt').innerHTML = html; };
})();
"""

TITLE = "<h1>MOUSE</h1><p>A VAT module for <em>KPMG Digital Gateway</em></p><small>Interface prototype · Acme, a fictitious company in real file formats</small>"
END = ("<h1>MOUSE</h1><p>Audit-ready <em>by design.</em></p><small>Every figure in this demo is computed by our prototype on fictitious data.</small>"
       "<code>github.com/Arracheur2Bonnet/mouse</code>")

# ── timeline ──
# actions: (time, kind, arg)   kinds: hash, click (CSS selector), js, card (title/end/off)
ACTIONS = [
    (0.0, "hash", "#/data"), (0.0, "card", "title"),
    (13.9, "click", '#side a[href="#/overview"]'),
    (30.0, "click", '#chart .b.hot'),
    (43.0, "click", "#send"),
    (48.0, "click", '#persona button[data-p="lawyer"]'),
    (53.0, "click", 'tr[data-go="#/review/G12"]'),
    (65.0, "click", "#val"),
    (69.5, "click", '#persona button[data-p="client"]'),
    (72.0, "click", '#side a[href="#/plan"]'),
    (83.5, "click", '#persona button[data-p="lawyer"]'),
    (86.5, "click", '#side a[href="#/library"]'),
    (91.0, "click", "#open"),
    (99.0, "click", "#s1"), (101.0, "click", "#s2"), (103.0, "click", "#dep"),
    (106.0, "click", '#side a[href="#/dossier"]'),
    (108.0, "js", "window.__demo.dossier(0)"), (108.6, "js", "window.__demo.dossier(1)"), (109.2, "js", "window.__demo.dossier(2)"),
    (109.8, "js", "window.__demo.dossier(3)"), (110.4, "js", "window.__demo.dossier(4)"), (111.0, "js", "window.__demo.dossier(5)"),
    (113.0, "card", "end"),
]
# camera keyframes: (time, scale, target)  target = CSS selector or (x, y) in page coordinates
C0 = (800, 450)
CAMERA = [
    (0, 1, C0), (5.5, 1, C0), (7.5, 1.35, "#main .grid .card:nth-child(1)"), (9.5, 1.35, "#main .grid .card:nth-child(1)"),
    (11.5, 1.35, "#main .grid .card:nth-child(2)"), (13.2, 1, C0),
    (14.5, 1, C0), (17, 1.15, "#chart"), (29.5, 1.15, "#chart"), (30.3, 1, C0),
    (31, 1, C0), (33.5, 1.4, "#main .big"), (39, 1.4, "#main .big"), (41, 1, C0),
    (47.8, 1, C0), (53.5, 1, C0), (55.5, 1.35, "#main .kv"), (61, 1.35, "#main .kv"), (63, 1.2, "#val"), (66.5, 1.2, "#val"), (67.8, 1, C0),
    (72.3, 1, C0), (74, 1.2, "#main .grid.g3"), (78.5, 1.2, "#main .grid.g3"), (80, 1, C0),
    (86.8, 1, C0), (88, 1.3, "#main .alert"), (90.6, 1.3, "#main .alert"), (91.5, 1, C0), (92.5, 1.3, "pre.code"), (96, 1.3, "pre.code"),
    (97.5, 1.25, "#main .grid.g2 .card:nth-child(2)"), (103.6, 1.25, "#main .grid.g2 .card:nth-child(2)"), (105, 1, C0),
    (106.4, 1, C0), (108.4, 1.3, "#main .card"), (112, 1.3, "#main .card"), (113, 1, C0), (120, 1, C0),
]
# cursor moves: (t0, t1, target)  target = CSS selector (resolved on screen at t0) or (x, y)
CURSOR = [
    (4.5, 6.5, "#main .grid .card:nth-child(1) .ok-line"), (9.0, 10.6, "#main .grid .card:nth-child(2) .ok-line"),
    (12.4, 13.8, '#side a[href="#/overview"]'),
    (21, 23.5, ".tabs"), (25, 28.5, "#chart .b.hot"),
    (40.5, 42.8, "#send"),
    (45.5, 47.8, '#persona button[data-p="lawyer"]'), (50, 52.6, 'tr[data-go="#/review/G12"]'),
    (59, 61, "#qsel"), (62.8, 64.8, "#val"),
    (68, 69.4, '#persona button[data-p="client"]'), (70.3, 71.8, '#side a[href="#/plan"]'),
    (81.8, 83.4, '#persona button[data-p="lawyer"]'), (84.6, 86.3, '#side a[href="#/library"]'),
    (89, 90.8, "#open"), (97.4, 98.8, "#s1"), (99.4, 100.8, "#s2"), (101.4, 102.8, "#dep"),
    (104.2, 105.8, '#side a[href="#/dossier"]'), (106.4, 107.8, "#gen"),
]
CLICKS = sorted({round(t, 2) for t, k, _ in ACTIONS if k == "click"} | {108.0})


def ffmpeg():
    import shutil
    exe = shutil.which("ffmpeg")
    if not exe:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
    return exe


def eio(x):
    x = max(0.0, min(1.0, x))
    return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def main():
    from playwright.sync_api import sync_playwright
    stills = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1:]] if "--stills" in sys.argv else None
    times = stills if stills else [i / FPS for i in range(DUR * FPS)]
    proc = None
    if "--mp4" in sys.argv:
        proc = subprocess.Popen([ffmpeg(), "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                                 "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                                 str(HERE / "Mouse-demo.mp4")], stdin=subprocess.PIPE)
    (HERE / "stills").mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": VW, "height": VH}, device_scale_factor=1.2)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(APP.as_uri() + "#/data")
        page.evaluate("localStorage.clear()")
        page.reload()
        page.wait_for_function("document.fonts.status === 'loaded'")
        page.evaluate(OVERLAY)
        ai, cache, cur = 0, {}, [1250.0, 700.0]
        cur_from = {}

        def center(target, t):
            if isinstance(target, tuple):
                return target
            key = (target, t)
            if key not in cache:
                cache[key] = page.evaluate(f"__center({target!r})") or C0
            return cache[key]

        def run_until(t):
            nonlocal ai
            while ai < len(ACTIONS) and ACTIONS[ai][0] <= t + 1e-6:
                _, kind, arg = ACTIONS[ai]
                if kind == "hash":
                    page.evaluate(f"location.hash = {arg!r}")
                elif kind == "click":
                    page.evaluate(f"(document.querySelector({arg!r}) || {{click(){{}}}}).click()")
                elif kind == "js":
                    page.evaluate(arg)
                ai += 1
                page.wait_for_timeout(60)

        for t in (times if stills is None else sorted(times)):
            if stills is not None:     # stills: replay every action up to t
                run_until(t)
            else:
                run_until(t)
            # camera
            k = max(i for i, kf in enumerate(CAMERA) if kf[0] <= t)
            a, b = CAMERA[k], CAMERA[min(k + 1, len(CAMERA) - 1)]
            ca, cb = center(a[2], a[0]), center(b[2], b[0]) if b[0] <= t + 3 else center(a[2], a[0])
            e = eio((t - a[0]) / (b[0] - a[0])) if b[0] > a[0] else 1
            s = a[1] + (b[1] - a[1]) * e
            cx, cy = ca[0] + (cb[0] - ca[0]) * e, ca[1] + (cb[1] - ca[1]) * e
            page.evaluate(f"__cam({s:.4f},{cx:.1f},{cy:.1f})")
            # cursor
            vis = 1.0 if 4.5 <= t < 112.6 else 0.0
            for i, (t0, t1, target) in enumerate(CURSOR):
                if t0 <= t:
                    if i not in cur_from:
                        dest = target if isinstance(target, tuple) else (page.evaluate(f"__screen({target!r})") or cur)
                        cur_from[i] = (tuple(cur), tuple(dest))
                    (fx, fy), (dx, dy) = cur_from[i]
                    f = eio((t - t0) / (t1 - t0))
                    cur = [fx + (dx - fx) * f, fy + (dy - fy) * f]
            rip = 0.0
            for c in CLICKS:
                if c <= t < c + 0.6:
                    rip = (t - c) / 0.6
            page.evaluate(f"__cur({cur[0]:.1f},{cur[1]:.1f},{vis},{rip:.3f},{cur[0] + 8:.1f},{cur[1] + 10:.1f})")
            # cards
            if t < 4.5:
                page.evaluate(f"__card({1 - eio((t - 3.6) / 0.9) if t > 3.6 else 1}, {TITLE!r})")
            elif t >= 113:
                page.evaluate(f"__card({eio((t - 113) / 0.9)}, {END!r})")
            else:
                page.evaluate("__card(0)")
            jpg = page.screenshot(type="jpeg", quality=92)
            if proc:
                proc.stdin.write(jpg)
                if int(t * FPS) % (10 * FPS) == 0:
                    print(f"  {t:5.0f} s", flush=True)
            else:
                (HERE / "stills" / f"app_t{t:06.1f}.jpg").write_bytes(jpg)
        browser.close()
        if errors:
            print("page errors:", errors[:3])
    if proc:
        proc.stdin.close()
        proc.wait()
        print("Mouse-demo.mp4", round((HERE / "Mouse-demo.mp4").stat().st_size / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
