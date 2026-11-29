# Mouse — system card (V0)

| | |
|---|---|
| **Purpose** | Continuously check the consistency of a company's VAT data (e-invoicing flows, CA3 (monthly VAT return), FEC (standard accounting entries file)) and turn each discrepancy into a correction validated by a lawyer. **No audit prediction, no automated decision about a person.** |
| **Users** | VAT lawyers at KPMG Avocats (qualification, review); client tax and finance departments (review of discrepancies, status of each discrepancy). |
| **Out of scope** | Avoiding tax audits; profiling of people; benchmarking between clients; any training on client data. |
| **Version** | Rules `2027.01-v0.1` (V0 archived in `engine_v0.py`); engine frozen (SHA-256 hash in `prototype/out/FREEZE-REGISTER.txt`). |

## Data
| Source | Use | Used to train a model? |
|---|---|---|
| Public legislation, administrative guidance, case law; licensed databases | Library sheets, RAG corpus (target) | No: reference and search, no training |
| Open data (INSEE, DGFiP), public CbCR, purchased licensed data | Sector context | No |
| General know-how of KPMG lawyers (cleaned of all engagement data) | Writing the sheets | No |
| **Subscriber data** (flows, CA3, FEC) | Analysis of that subscriber only, in its own partition | **Never** (KPMG Avocats rule, extended to subcontractors: zero retention) |
| KPMG client files | None | **Never** |

## Components
| Component | Type | Status |
|---|---|---|
| Ingestion, reconciliations, mirror CA3, 11 tests | **Deterministic** (versioned code) | Real (prototype) |
| Label classification | Rules in V0; LLM (DG GenAI / Claude) as target | Rules real; LLM evaluated outside the engine (labels), not integrated |
| Dated legal RAG, citation checking | LLM + automatic check | Target |
| "Law → test" chain | LLM proposes; lawyer + data analyst sign off | Exercised on art. 269-2 d (test generated in 2 min, correct on all 3 datasets), then on 10 real rules (10/10, 44/44 cases frozen before generation); statements and cases written by the team, not by a lawyer |
| Qualification, exposure, correction route | **Human (lawyer)** | Always |

## Evaluation (prototype, fictitious data)
- **Reference dataset** (15 anomalies, more than 190 trap situations):
  - recall 100 %, precision 100 %, 0 false positives;
  - the **classic FEC ↔ CA3 review misses 7 of the 15 anomalies**.
- **Ablations** (false positives avoided by each rule):
  - coverage filter: 142;
  - exigibilité (when VAT becomes due): 10;
  - corrections: 4;
  - deduction choice: 2.
- **Robustness**: 25 datasets (20 seeds, plus one service-provider profile), identical results. Robustness varies the noise, not the difficulty: only the blind datasets measure generalisation.
- **Blind datasets** (independent AI agents, frozen engine, strict scoring):
  - dataset no. 1, engine V0: 4 anomalies out of 10, precision 67 %;
  - dataset no. 2, engine V0.1: **9 out of 12 (Wilson 95 % CI: 47–91 %), precision 82 % (14/17, 95 % CI: 59–94 %)**.
  Failures and the V0.2 backlog are in `prototype/out/REPORT.md` §5.
- **Warning**: recall measured on synthetic data is not real-world performance. The real measure is the share of findings the lawyer judges relevant during the beta (target ≥ 70 %).
- **Labels, independent dataset (measured)**: 100 labels written by an independent AI agent; keywords 17 % recall, LLM 97 % recall and 100 % precision, with the same prompt.
- **UBL 2.1 flows**: 2 609 documents valid against the OASIS schema **and the EN 16931 schematron** (0 errors, 0 warnings), read back identically, identical engine findings.
- **FEC**: run through **Test Compta Demat**, the official DGFiP tester (public sources, version 1_00_06), whose code is executed **without any modification**; only the graphical interface is replaced by an empty module. The tester's PDF report concludes that the file structure "**appears compliant** with the provisions of article A.47 A-1 of the LPF". All 18 fields are recognised. The tester reports **0 errors, 0 warnings**. Debits and credits each total 105 874 537,03 €, an amount we also obtain by recalculating independently. Two negative controls (renamed column, invalid dates) are correctly rejected. Limitation: the current Windows executable (1.00.10b) was not run. Evidence: `prototype/out/test-compta-demat/` (PDF, raw log, harness, controls, provenance).
- **Labels, first dataset (measured)**: on 300 labelled synthetic labels, keywords reach 37 % recall and 77 % precision; the LLM (Claude, zero-shot, without the labels) 100 % and 100 %. The dataset was built from sentence templates by the same team that wrote the prompt: this result shows feasibility, not real-world performance.
- **Planned protocols for the LLM components**:
  - **labels**: 300 **real** anonymised labels, tagged by two lawyers; LLM precision and recall, compared with keywords;
  - **law → test**: 10 real, past changes to legal texts; share of proposals accepted as is, modified or rejected; time saved.

## Autonomy and human oversight
| Action | Who | Autonomy | Hands back to a human when |
|---|---|---|---|
| Ingestion, reconciliations, publishing a data discrepancy | Code | Full, **without qualification** | Discrepancy above the threshold: escalation to a lawyer; exigibilité cannot be checked: no publication |
| Label classification, source search, draft documents | LLM | Proposes only | Low confidence or citation does not match: review or abstention |
| New test from the regulatory watch | LLM | Proposes | Always: dual sign-off lawyer + data analyst, deployment in observation mode |
| Qualification, exposure, correction route | Lawyer | — | Always human |

## Known limitations
- France and VAT only in V0; no B2C, exports, imports or partially taxable persons.
- Partial coverage of flows before 01/09/2027 (paper invoices from SMEs, entries taken from the FEC).
- Depends on the quality of the coverage directory and of the FEC `PieceRef`.
- Keyword-based label classification is fragile.
- No real data tested.

## Governance
- **Rules**: versioned, one lawyer responsible per tax, reviewed at each finance act and each major BOFiP update, change log.
- **Test sign-off**: lawyer (rule) + data analyst (code, non-regression).
- **Stop criteria in beta**: relevance < 70 %; review > 20 min per finding; fewer than 2 clients ready to pay.
- **Compliance**:
  - AI Act: high-risk standard applied voluntarily (art. 10, 14, logging); no profiling (art. 5);
  - GDPR: DPIA, minimisation, pseudonymisation, data controller KPMG Avocats;
  - independence: PIEs (public-interest entities) audited by KPMG are excluded.
