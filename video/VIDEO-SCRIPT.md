# Mouse — demo video script (2:00)

The video plays on slide 4 of the deck ("Mouse on Acme, in two minutes"). Alexandre introduces it in one sentence, then it runs on its own with its voice-over. Slides before and after it are in `slides/PITCH.md`.

## Specs
- **Length:** 2:00 exactly. **Format:** MP4 (H.264), 1920 × 1080, 30 fps, plus a copy without voice for safety.
- **Voice:** generated with ElevenLabs, English, one calm, clear voice (not a hype voice). About 230 words, so the pace stays slow enough for a jury reading the screen.
- **Captions:** burned in, at the bottom, so the video works with the sound off.
- **Sound:** soft background music at low volume; a few short pixel "blips" on key moments (the February spike, the stamp, the final logo). No sound effect over the voice.
- **Style:** the deck's style, so the video and the slides feel like one piece:
  - Archivo font, KPMG navy `#00338D`, sky blue `#00A3E0`, light backgrounds, pink `#E8458B` only for gaps and alerts;
  - the inspector mouse (blue skin, beige trench coat, brown fedora) as the guide, with its existing poses: magnifier, "found!", pointing, clipboard, carrying a sheet, stamp, wave;
  - pixel-art details, but readable screens: numbers big, one idea per scene.
- **Motion:** full motion design, fast but readable. Camera moves (zoom into the chart, pan from the client screen to the lawyer screen), elements built pixel by pixel, counters running, the mouse walking from one scene to the next as the transition. Each number stays on screen at least 2 seconds.
- **Honesty labels, always visible in a corner:** "Fictitious company · real file formats" on every scene; "Computed by the prototype" on scenes 2, 4, 5 and 6; "Scripted screens · computed figures" on scene 3.
- **Source material:** the demo scenes taken out of the deck (`slides/_demo-scenes.html`, same CSS as `slides/_slides.html`), the mascot (`slides/_mascot.js`), and a real run of the prototype (scene 6).

---

## Voice-over (to paste into ElevenLabs)

The `<break>` tags give ElevenLabs the pauses. 232 words, about 1:52 at a calm pace.

> This is Acme, a fictitious manufacturer. Its files are in the real formats: two thousand six hundred e-invoices, fourteen thousand accounting lines, twelve VAT returns. <break time="0.6s" />
>
> Mouse rebuilds, month by month, the VAT return the administration can rebuild from the invoices, and compares it with the return Acme filed and with its books. <break time="0.4s" /> February stands out: one hundred and eighty-two thousand euros of VAT deducted, with no invoice behind it. <break time="0.8s" />
>
> The client sees only the gap. No legal label, no risk score. <break time="0.4s" /> One click, and the KPMG lawyer sees the rule, the source documents and the dated legal basis, and qualifies it: a deduction without an invoice, to be repaid with interest. <break time="0.8s" />
>
> Over the year, Mouse also finds two point one million euros of European purchases never self-assessed, which means a fine of about twenty-one thousand euros, <break time="0.3s" /> and nine thousand and ninety euros of VAT that Acme can recover. Each gap keeps its status until it is fixed. <break time="0.8s" />
>
> When the law changes, the AI drafts the new test. On a real VAT rule, it wrote it in two minutes, and found, to the euro, an anomaly our own engine had got wrong. <break time="0.4s" /> A lawyer and a data analyst sign it before it runs for every client. <break time="0.8s" />
>
> And this is not an animation. The prototype runs: fifteen anomalies out of fifteen, no false alarm, in a fraction of a second. <break time="0.8s" />
>
> Mouse. Audit-ready by design.

---

## Scenes

### Scene 1 · Acme's files arrive (0:00–0:12)
- **Voice:** "This is Acme… twelve VAT returns."
- **On screen:** three file icons fly in and stack: "E-invoices · 2,609", "Accounting file (FEC) · 14,618 lines", "VAT returns (CA3) · 12". Counters run up. Title card "Acme Industrie SAS · fictitious · financial year 2026–2027".
- **Motion:** the files are pulled into a pixel "Mouse" box in the centre; the box opens into the next scene.
- **Mascot:** walks in from the left with its magnifier, looks at the files.
- **Numbers from:** `prototype/out/REPORT.md` §2.

### Scene 2 · The mirror return and February (0:12–0:40)
- **Voice:** "Mouse rebuilds, month by month… with no invoice behind it."
- **On screen:** the triangle "E-invoices / VAT return / Accounts" draws itself, "Mirror return" stamps in the centre; then the camera zooms into the monthly chart (filed return minus mirror, September to August). A scan band sweeps the months; small grey bars appear with their anomaly codes; February shoots up in pink: **+182,000 €**. Side panel: filed 371,977 €, mirror 189,977 €, gap +182,000 €.
- **Motion:** zoom from the triangle to the chart; the February bar grows with a short screen shake; the amount counts up.
- **Mascot:** "found!" pose next to the February bar, with the "!" bubble.
- **Label:** Computed by the prototype.
- **Numbers from:** `prototype/out/REPORT.md` (T02, anomaly A04); scene source in `slides/_demo-scenes.html` (section `s6`).

### Scene 3 · Client view, then lawyer view (0:40–1:05)
- **Voice:** "The client sees only the gap… to be repaid with interest."
- **On screen:** the client screen ("Your gaps this month": deductible VAT Feb 2027 +182,000 €; invoices found: none; entries found: none; status: with your KPMG lawyer). A cursor clicks the gap; the camera pans right to the lawyer screen: rule T02 version 2027.01-v0.1, sources, legal basis CIBS L. 221-2 and L. 222-2 (former CGI art. 271), qualification "deduction without invoice: repay with interest", buttons Validate / Amend / Reject. A small line: "Privileged legal opinion (law 71-1130, art. 66-5)".
- **Motion:** pan between the two screens; the "Validate" button gets pressed at the end.
- **Mascot:** points from one screen to the other.
- **Label:** Scripted screens · computed figures.
- **Scene source:** `slides/_demo-scenes.html` (section `s7`).

### Scene 4 · Three findings (1:05–1:25)
- **Voice:** "Over the year… until it is fixed."
- **On screen:** three cards flip in one after the other: 182,000 € deducted without an invoice (pink) · 2.1 M€ of EU purchases not self-assessed, fine of about 21,000 € · 9,090 € of VAT Acme can recover. Under them, the status track "To review → Qualified → Fixed" lights up step by step.
- **Motion:** counters on the three amounts; the status highlight moves along the track.
- **Mascot:** ticks the boxes on its clipboard.
- **Label:** Computed by the prototype.
- **Numbers from:** `business/BUSINESS-CASE.md` §1, `MOUSE-project.md` §4. Scene source: `slides/_demo-scenes.html` (section `s8`).

### Scene 5 · When the law changes (1:25–1:47)
- **Voice:** "When the law changes… before it runs for every client."
- **On screen:** four steps: the legal text (CGI art. 269-2 d) → the AI writes the test (a clock counts to **2 min 12 s**, lines of code type in) → two signatures (VAT lawyer, data analyst) → result **−7,700 €** found at the exact amount, "where our engine was wrong". Small line at the end: "Then 10 of 10 real rules, 44 of 44 cases".
- **Motion:** the mouse carries the sheet from step to step; each step lights up as it arrives; the signatures are drawn in.
- **Mascot:** "carry" pose (sheet held up).
- **Label:** Computed by the prototype.
- **Numbers from:** `prototype/law_to_test/RESULT.md`, `RESULT-EVAL10.md`. Scene source: `slides/_demo-scenes.html` (section `s9`).

### Scene 6 · The prototype runs (1:47–1:56)
- **Voice:** "And this is not an animation… in a fraction of a second."
- **On screen:** a real terminal recording: `python prototype/run.py evaluate`. The output appears (it is real and in English):
  ```
  Mouse                                    recall 100%  precision 100%  published   31  TP  31  FP    0  missed []
  Naive (no VAT rules)                     recall 100%  precision 17%  published  185  TP  31  FP  154  missed []
  Classic review (FEC ↔ CA3, no flows)     recall 53%  precision 100%  published   12  TP  12  FP    0  missed [...]
  ```
  The "Mouse" line gets highlighted; a callout "15/15 anomalies · 0 false alarm". Then a quick flash of the GitHub page and of `REPORT.md`.
- **Motion:** the terminal opens from the corner like a window; a highlight bar slides onto the first line.
- **Mascot:** stamps a check mark next to the terminal.
- **Label:** Real run of the prototype.

### Scene 7 · End card (1:56–2:00)
- **Voice:** "Mouse. Audit-ready by design."
- **On screen:** the pixel MOUSE logo builds itself, the tagline, the repository link `github.com/Arracheur2Bonnet/mouse`.
- **Mascot:** waves.

---

## Production steps
1. Lock the voice-over text above (edit it here first if the team changes a line).
2. Generate the voice in ElevenLabs, export a WAV, check the length is 1:50–1:55 (the last seconds are the end card).
3. Record the real terminal run (scene 6).
4. Build the motion design, timed on the voice track; add captions from the voice-over text.
5. Export the MP4 (with voice) and a copy without voice; check every number against the sources listed in each scene.
6. Put the video on slide 4 of the deck (it plays on click), and keep the MP4 next to the deck as a backup.
