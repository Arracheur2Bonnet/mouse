"""Builds index.html (self-contained, works offline) and optionally the PDF.

    python build.py          -> index.html
    python build.py --pdf    -> index.html + Mouse-slides.pdf + _apercu_pdf.png
"""
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
src = (HERE / "deck.src.html").read_text(encoding="utf-8")
fonts = (HERE / "fonts.css").read_text(encoding="utf-8")
out = HERE / "index.html"
out.write_text(src.replace("/*FONTS*/", fonts), encoding="utf-8")
print(out.name, round(out.stat().st_size / 1e3), "kB")

if "--pdf" in sys.argv:
    import fitz
    from PIL import Image
    from playwright.sync_api import sync_playwright

    target = HERE / "Mouse-slides.pdf"
    HIDE = "#cursor,#hint,#notes{display:none!important}"
    shots, texts = [], []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.add_init_script("document.addEventListener('DOMContentLoaded', () => { const s = document.createElement('style');"
                             f" s.textContent = {HIDE!r}; document.head.appendChild(s); }});")
        n, n_slides = 1, None
        while True:
            page.goto(f"{out.as_uri()}#{n}")
            page.reload()
            page.mouse.move(1910, 1075)
            if n_slides is None:
                n_slides = page.evaluate("document.querySelectorAll('.slide').length")
            page.wait_for_timeout(4600)
            shots.append(Image.open(io.BytesIO(page.screenshot())).convert("RGB"))
            texts.append(page.evaluate("document.querySelector('.slide.is-active').innerText"))
            if n == n_slides:
                break
            n += 1
        browser.close()

    doc = fitz.open()
    for image, text in zip(shots, texts):
        page = doc.new_page(width=960, height=540)
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=90)
        page.insert_image(page.rect, stream=buffer.getvalue())
        # invisible text layer, so that the PDF can be searched and its text copied
        page.insert_textbox(fitz.Rect(10, 10, 950, 530), " ".join(text.split()), fontsize=6, render_mode=3)
    doc.set_metadata({"title": "Mouse - Audit-ready by design", "author": "Team 01 - KPMG Hackathon"})
    doc.save(target, deflate=True)
    print(target.name, len(doc), "pages,", round(target.stat().st_size / 1e6, 1), "MB")
    sheet = Image.new("RGB", (480 * 3, 270 * ((len(shots) + 2) // 3)), "white")
    for i, image in enumerate(shots):
        sheet.paste(image.resize((480, 270), Image.LANCZOS), ((i % 3) * 480, (i // 3) * 270))
    sheet.save(HERE / "_apercu_pdf.png")
