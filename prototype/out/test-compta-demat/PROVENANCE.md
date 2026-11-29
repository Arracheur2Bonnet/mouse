# Test Compta Demat — running Acme's fictitious FEC through the official DGFiP tester

## Result
- PDF report produced by the tester itself: `rapport-officiel-testeur.pdf` (screenshots `rapport-officiel-p1..3.png`).
- Verdict in the report: "The structure of the accounting entries file submitted **appears compliant** with the provisions of article A.47 A-1 of the Livre des procédures fiscales (LPF, tax procedures code)." The report itself adds that this structural compliance says nothing about whether the accounts are correct and is not a certificate.
- Raw tester log (`log-passage-acme.tsv`):
  - 18 fields out of 18 recognised, in the right format;
  - 14 619 lines, header included;
  - **0 errors (E), 0 warnings (A, avertissement), 0 missing mandatory fields (O)**;
  - total debits = total credits = 105 874 537,03 €.
- Independent cross-check: summing the Debit and Credit columns of the FEC (standard accounting entries file) in Python gives 105 874 537,03 € on each side, to the cent.

## Negative controls (the harness does detect errors)
| Control | Injected defect | Tester's response |
|---|---|---|
| t1 | Header: `Debit` renamed `DebitX` | 1 missing mandatory field (O) and 1 unknown field (S) |
| t2 | 2 invalid entry dates (`20271345`); 3 lines with both debit and credit filled in | **2 blocking errors (E)** on the dates; 2 warnings (A) for debit/credit on the same line (the 3rd line had no debit, so it stayed correct) |

Control files and logs: folder `temoins/`.

## Provenance and method
- **Tester sources**: https://github.com/DISIC/Test-Compta-Demat, commit `35ab77cd0ea009e12cd14fcc1585fb2cd3d3c9fa` (18/06/2019). CeCILL V2.1 licence, © DGFiP 2014. Internal version `1_00_06`.
- **Interpreter**: Strawberry Perl 5.42.3 portable, with DBI and DBD::SQLite (bundled), Net::LDAP and PDF::API2 (installed from CPAN). **PDF::Table 0.9.10** is also needed: `alto2_pdf.pl` uses the API of that period.
- **Tester code: no line changed.** The harness `harnais/tcd_harness.pl` repeats the non-graphical steps of `init.pl`:
  1. creation of the log (`init_dossier`, exact copy of lines 629 to 679);
  2. copy of the FEC into `temp/`;
  3. call to the official function `sub_entete`, which maps the FEC header to column names;
  4. run of `trt_txt.pl` as is, with the parameters "PCG" and "BIC/IS" and the "CTL" (control) mode.
- **Only replacement**: the Tk graphical module is replaced by an 8-line dummy module (`harnais/stub/`). No window opens, and in the normal case the tester does not open one before producing the PDF.
- **`alpage` parameter**: in the interface, it is empty in tester mode, which shifts the arguments of the command line built by `init.pl`. The harness passes `testeur`, which puts each argument at the position `trt_txt.pl` expects.

## Limitations
- The public sources are version **1_00_06**. The Windows executable currently distributed on economie.gouv.fr is version 1.00.10b; it was not run here, because automated download is blocked and it only works through the graphical interface. To do it, a team member only needs to run it on `prototype/out/data/530000001FEC20270831.txt` and attach its PDF.
- The tester checks the **structure** (fields, formats, dates, amounts), not whether the accounts are correct.

## Earlier attempt, discarded
A first run in batch mode had skipped the `sub_entete` step. The tester then reported the mandatory fields as missing and read totals of 0. That run is not evidence and was discarded; only the run above counts.

## Reproduce
```
perl harnais/tcd_harness.pl <src/testeur folder of the repository> prototype/out/data/530000001FEC20270831.txt PCG BIC
```
The PDF is written to `../rapports/`, and the log to `<testeur>/log/altoweb2.db` (read it with `harnais/summarize.py`).
