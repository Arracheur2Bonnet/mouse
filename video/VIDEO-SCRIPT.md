# Mouse — demo video script (2:00)

The video plays on slide 4 of the deck ("Mouse on Acme, in two minutes"). It is a **silent screen recording of the Mouse interface prototype** (`app/index.html`), used like a real product: a cursor clicks through the client view and the KPMG lawyer view, and the camera zooms on what matters. A team member reads the text below live, scene by scene. Each scene starts with a **visual cue**, so the reader can follow the image rather than a stopwatch.

**Files:** `Mouse-demo.mp4` (the video, 1920 × 1080, 30 fps) · `record_app.py` (drives the app and records it) · the app itself in `app/` (open `app/index.html` in a browser to click through it live).

**Honesty:** a banner stays on screen the whole time: "Interface prototype · every figure is computed by the Mouse prototype on fictitious data (Acme Industrie SAS) · screens and workflow are scripted". If a juror asks whether the interface exists: it is a clickable prototype; its figures come from the real engine (`app/export_data.py`); the screens and the workflow are not built yet.

---

## Text to read, scene by scene (about 230 words, calm pace)

### 0:00–0:14 · Title card, then "Data sources"
*Cue: the MOUSE title card, then the screen with the file counts and green ticks.*

> This is Mouse, a module of KPMG Digital Gateway. Acme, a fictitious manufacturer, has connected its files in the real formats: two thousand six hundred e-invoices, its accounting file and its twelve VAT returns, all checked.

### 0:14–0:30 · Overview and the monthly chart
*Cue: the overview with the chart; the cursor goes to the pink February bar.*

> Every month, Mouse rebuilds the VAT return the administration can rebuild from the invoices, and compares it with what Acme filed and booked. February stands out: one hundred and eighty-two thousand euros deducted, with no invoice behind it.

### 0:30–0:47 · The gap, client view
*Cue: the big "+182,000 €" with the three figures; the cursor clicks "Send to my KPMG lawyer".*

> The client sees only the gap: the figures and the missing documents, no legal label. One click, and it goes to its KPMG lawyer.

### 0:47–1:08 · The lawyer view
*Cue: the switch to "KPMG lawyer view", the review queue, then the gap with its rule, legal basis and qualification form; the cursor clicks "Validate".*

> The lawyer sees the rule and its version, the documents and the dated legal basis. The lawyer qualifies it, a deduction without an invoice, to be repaid with interest, and validates. The client sees the new status.

### 1:08–1:22 · Action plan
*Cue: back to the client view, the "Action plan" with three amounts and the status columns.*

> Over the year, the action plan shows one hundred and eighty-two thousand euros to repay, two point one million of EU purchases never self-assessed, and nine thousand and ninety euros Acme can recover. Each gap keeps its status until it is fixed.

### 1:22–1:44 · VAT test library
*Cue: the lawyer view again, "VAT test library", the "Change detected" banner, the AI draft with code, then the two signatures and "Deploy".*

> When the law changes, the AI drafts the new test. On a real VAT rule, it took two minutes, passed twelve test cases, and found to the euro an anomaly our own engine had got wrong. A lawyer and a data analyst sign it, then it is deployed.

### 1:44–1:53 · Audit file
*Cue: "Audit file", the cursor clicks "Generate the audit file", the steps tick one by one.*

> And if an audit notice arrives, the audit file is ready in one click.

### 1:53–2:00 · End card
*Cue: the MOUSE end card with the repository link.*

> Every figure you saw comes from our prototype. Mouse: audit-ready by design.

---

## Where the figures come from
- File counts, the 31 gaps, their amounts, documents and legal bases: the engine's results on Acme's fictitious data, exported by `app/export_data.py` (same results as `prototype/out/REPORT.md`).
- The three amounts of the action plan (182,000 €, 2.1 M€ and a fine of about 21,000 €, 9,090 €): `business/BUSINESS-CASE.md`.
- The law-to-test figures (2 min 12 s, 12 cases, −7,700 €): `prototype/law_to_test/RESULT.md`. The code shown is an excerpt of the test the AI wrote, with names and comments translated into English.
- Scripted, not computed: the starting statuses of the gaps, the signatures and deployment, the audit-file steps.

## Production
- `python app/export_data.py` refreshes the app's data from the engine.
- `python video/record_app.py --stills 30 60` saves still frames to check.
- `python video/record_app.py --mp4` records `Mouse-demo.mp4` frame by frame (about 10 minutes). The timeline (clicks, camera, cursor) is at the top of the script: change a time there to retime a scene.
