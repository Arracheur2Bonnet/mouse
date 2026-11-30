# Mouse — audit-ready by design

**KPMG Hackathon · Topic 02 · KPMG Lawyers**

*Mouse continuously checks a company's VAT data the way the tax authority will read it, and turns each gap into a lawyer-signed remediation.*

Since 1 September 2026, French B2B e-invoicing has given the tax administration near real-time visibility over VAT. Mouse is a KPMG Digital Gateway module. From a company's own e-invoices, it rebuilds a **mirror VAT return** and reconciles three sources: e-invoicing flows ↔ filed VAT returns (CA3) ↔ accounting file (FEC). Each gap is then qualified by a KPMG lawyer.

> All data in this repository is **fictitious** (a synthetic mid-cap, "Acme"). No client data is used, and no model is trained on client data.

---

## Key results (computed by the prototype)

| What | Result | Where |
|---|---|---|
| Reference set (15 injected anomalies) | **15/15 found, 0 false alarms**, in about 0.1 s | [`REPORT.md` §3](prototype/out/REPORT.md) |
| Classic review (FEC ↔ VAT return, no flows) | misses **7 of 15** | same |
| Without our exigibility, coverage and adjustment rules | **154 false alarms** | same (ablations) |
| Blind set #1, frozen engine V0 | 4/10 at the exact amount | [`REPORT.md` §5](prototype/out/REPORT.md) |
| Blind set #2, frozen engine V0.1 | **9/12** at the exact amount, **82 % precision** (Wilson 95 % CI shown) | same |
| Law → test chain (AI drafts an executable test from a legal text) | real VAT rule: test drafted in 2 min 12 s ; 10 real rules: 10/10, 44/44 cases | [`REPORT.md` §5 ter](prototype/out/REPORT.md) |
| E-invoicing flow in real format | 2,609 UBL 2.1 documents, valid against OASIS XSD **and** the EN 16931 schematron | [`out/ubl/`](prototype/out/ubl/) |
| Accounting file (FEC) | DGFiP's official tester: structure "appears compliant", 0 error, 0 warning | [`out/test-compta-demat/`](prototype/out/test-compta-demat/PROVENANCE.md) |

**How the blind sets were made.** The engine was frozen first, and its SHA-256 recorded in [`FREEZE-REGISTER.txt`](prototype/out/FREEZE-REGISTER.txt). Anomalies and traps were then designed by **independent AI agents**: language models run in a separate context, with no access to the code, the tests or the project document. Scoring is strict: a detection counts only if the gap it adds equals the anomaly amount. Set #1 found 4 of 10; the misses were analysed and fixed, which gave V0.1. V0.1 was then frozen again and measured on set #2, built by a new agent with a new seed.

## What is real, what is scripted

| Component | Status |
|---|---|
| Reconciliation engine (mirror VAT return) and 11 VAT tests | **Real**, runs in this repo |
| FEC, e-invoicing, e-reporting, VAT returns | Real formats, fictitious content |
| Connector to the approved e-invoicing platform, VIES | Simulated |
| Dated legal search, lawyer screen, legal opinion, audit file | Not built: scripted screens in the [slides](slides/index.html) |

## Run it

Python 3.11+, no dependencies for the core.

```bash
python prototype/run.py evaluate   # reference set, ~1 s
python prototype/run.py all        # data, robustness (25 seeds), blind sets, report (~1 min)
```

Optional:
- The prototype's French accounting data (entry labels, the FEC itself) stays in French on purpose: it is what a French company produces. Frozen files (`engine*.py`, `evaluate.py`, the `eval10` cases) also keep their original French comments, since changing them would break their recorded SHA-256.
- `pip install lxml`, then `python prototype/ubl/ubl_roundtrip.py` for the UBL 2.1 round-trip. You also need the OASIS UBL 2.1 XSD in `prototype/ubl/schema/`.
- `pip install saxonche`, then `python prototype/ubl/en16931_validate.py` for the EN 16931 schematron. Put the CEN validation artefacts in `prototype/ubl/en16931/`.

## Repository map

| Path | Content |
|---|---|
| [`app/index.html`](app/index.html) | Clickable interface prototype of Mouse in KPMG Digital Gateway (client view and KPMG lawyer view). Open it in a browser; its figures come from the engine (`app/export_data.py`) |
| [`video/Mouse-demo.mp4`](video/Mouse-demo.mp4) | The 2-minute demo: a silent recording of the interface prototype, narrated live |
| [`video/VIDEO-SCRIPT.md`](video/VIDEO-SCRIPT.md) | Script of the 2-minute demo video, scene by scene, with the voice-over |
| [`slides/PITCH.md`](slides/PITCH.md) | The 5-minute pitch script (who says what, slide by slide) and answers to likely questions |
| [`MOUSE-project.md`](MOUSE-project.md) | The full project: problem, solution, data, architecture, evaluation, business, ethics, roadmap |
| [`slides/`](slides/) | The pitch deck: [`index.html`](slides/index.html) (open in a browser, F for full screen) and [`Mouse-slides.pdf`](slides/Mouse-slides.pdf). Built from the sources in the same folder (`python slides/assemble.py && python slides/build.py --pdf`) |
| [`prototype/`](prototype/) | Engines (`engine_v0.py` frozen, `engine.py` = V0.1), synthetic data generator, evaluation, blind sets, law → test chain, label classification, UBL |
| [`prototype/out/REPORT.md`](prototype/out/REPORT.md) | Full evaluation report with traceability of every anomaly |
| [`vat-test-library/`](vat-test-library/) | The KPMG VAT test library: one sheet per test, with legal bases (French tax code until 2026, new CIBS code from 2027) |
| [`business/`](business/) | Business case: script and results (client ROI, P&L, break-even) |
| [`docs/`](docs/) | System card, Digital Gateway integration |
| [`prototype/DATA-CONTRACT.md`](prototype/DATA-CONTRACT.md) | Data contract |
| [`sources/`](sources/) | Verified primary sources, CGI → CIBS concordance |

## Guardrails

- No training on client data: any training uses public or purchased data only.
- No audit prediction, and Mouse never says "compliant": it shows what was tested and what was not covered.
- Every legal qualification is signed by a KPMG lawyer. Mouse is not sold to public-interest entities audited by KPMG.
