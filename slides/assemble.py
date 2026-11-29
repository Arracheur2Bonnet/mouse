"""Assemble deck.src.html: the deck engine (engine-base.html) + the Mouse slides (_slides.html), with engine patches.

    python assemble.py   ->  deck.src.html   (then: python build.py [--pdf])
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
# engine-base.html = the v1 deck engine only: head and generic CSS, then /*ENGINE-SPLIT*/, then the JS engine
base_head, base_js = (HERE / "engine-base.html").read_text(encoding="utf-8").split("\n/*ENGINE-SPLIT*/\n")
slides = (HERE / "_slides.html").read_text(encoding="utf-8")
extra_js = [(HERE / "_transition.js").read_text(encoding="utf-8")]
mascot = (HERE / "_mascot.js").read_text(encoding="utf-8")

head = base_head
js = base_js  # patched below

NL = "\n"
PATCHES = [
    # counters with thousands separators (data-sep)
    ("const fmt = v => pre + v.toFixed(dec) + suf;",
     "const sep = el.dataset.sep !== undefined;" + NL +
     "    const fmt = v => el.dataset.clock !== undefined ? `${Math.floor(v / 60)} min ${String(Math.round(v % 60)).padStart(2, '0')} s` : pre + (sep ? v.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec }) : v.toFixed(dec)) + suf;"),
    # footer: repository chip on technical slides (data-repo)
    ("Team 01 · Topic 02 · KPMG Lawyers</span>` +",
     "Team 01 · Topic 02 · KPMG Lawyers</span>` +" + NL +
     "      (s.dataset.repo ? `<span class=\"repo\"><i></i>github.com/Arracheur2Bonnet/mouse<b>/${s.dataset.repo}</b></span>` : '') +"),
    # transition: the v1 full-screen pixel wipe is kept under another name, the soft one comes from _transition.js
    ("function transition(dir, mid, done) {", NL.join(extra_js) + NL + "function transitionPixel(dir, mid, done) {"),
    ("transition(n > cur ? 1 : -1, () => activate(n), () => { busy = false; });",
     "transition(n > cur ? 1 : -1, () => activate(n), () => { busy = false; }, cur, n);"),
    # mascot generator (detective mouse), registered in GEN before the pixel canvases are created
    ("/* Speed of idle animation loops", mascot + NL + "/* Speed of idle animation loops"),
    # appendix index: click to jump
    ("const next = () => go(cur + 1), prev = () => go(cur - 1);",
     "const next = () => go(cur + 1), prev = () => go(cur - 1);" + NL +
     "$$('[data-go]').forEach(a => a.addEventListener('click', e => { e.stopPropagation();" + NL +
     "  go(slides.findIndex(s => s.id === a.dataset.go)); }));"),
]
for a, b in PATCHES:
    assert js.count(a) == 1, a[:60]
    js = js.replace(a, b)

(HERE / "deck.src.html").write_text(head + "\n</style>\n" + slides + "\n" + js, encoding="utf-8")
print("deck.src.html assembled")
