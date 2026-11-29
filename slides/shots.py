"""Capture each slide (final state of animations) to _apercu/NN.png and report JS errors and overflow."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
only = [int(x) for x in sys.argv[1:]]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1920, "height": 1080})
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
    pg.add_init_script("document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='#cursor,#hint,#notes{display:none!important}';document.head.appendChild(s);});")
    pg.goto((HERE / "index.html").as_uri() + "#1"); pg.wait_for_timeout(500)
    n = pg.evaluate("document.querySelectorAll('.slide').length")
    for i in range(1, n + 1):
        if only and i not in only: continue
        pg.goto((HERE / "index.html").as_uri() + f"#{i}"); pg.reload(); pg.mouse.move(1910, 1075); pg.wait_for_timeout(4600)
        pg.screenshot(path=str(HERE / "_apercu" / f"{i:02d}.png"))
        over = pg.evaluate("""() => { const s=document.querySelector('.slide.is-active'); const out=[];
          s.querySelectorAll('*').forEach(e=>{ const r=e.getBoundingClientRect(); if(!r.width) return;
            if(e.scrollWidth>e.clientWidth+2 && getComputedStyle(e).overflow!=='visible' && e.clientWidth) out.push('scroll:'+e.className);
            if(r.right>1922||r.bottom>1082) out.push('out:'+(e.className||e.tagName)+':'+Math.round(r.right)+'x'+Math.round(r.bottom)); });
          return [...new Set(out)].slice(0,6); }""")
        print(i, pg.evaluate("document.querySelector('.slide.is-active').id"), over)
    print("errors:", errs[:5]); b.close()
