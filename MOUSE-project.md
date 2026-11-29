# MOUSE — working document (project substance)

> KPMG Hackathon · Topic 02 · KPMG Lawyers · Team 01
> Tagline: *Audit-ready by design.*
> Version 5.4: real prototype, blind test sets, law → test chain exercised on 11 real rules, UBL flow validated against EN 16931, FEC (fichier des écritures comptables, the standard accounting entries file) validated by the official tester of the DGFiP (French tax authority), independent entry-description set, business case recalculated, primary sources checked.

**In 30 seconds**
- **What**: a KPMG Digital Gateway module that continuously rereads a company's VAT data (e-invoicing flows, CA3 [monthly VAT return], FEC) the way the tax authority will read them, and turns each gap into a remediation signed by a lawyer.
- **New**: the "law → executable test" chain, the mirror CA3, Mouse Dossier.
- **Safeguards**:
  - no client data used for training;
  - no audit probability;
  - every qualification by a lawyer;
  - public-interest entities audited by KPMG excluded.
- **Value**: VAT recovered, exposure closed, time saved.
- **Offer**: Check 10–15 k€ · Readiness 15–70 k€/year.
- **Proof**: a real prototype runs on Acme's fictitious data (14,618 FEC lines, 2,609 invoices). On the reference set, it finds 15 anomalies out of 15, with 0 false alerts; the classic FEC ↔ CA3 review misses 7. **Blind** (anomalies designed by an independent AI agent, engine frozen), V0.1 finds **9 out of 12, with 82% precision** (§9).

**Attachments**

| Item | File |
|---|---|
| Prototype and evaluation report (traceability, comparison with the classic review, ablations, robustness, blind set) | `prototype/` · `prototype/out/REPORT.md` |
| Data contract | `prototype/DATA-CONTRACT.md` |
| 8 sheets from the VAT Test Library | `vat-test-library/TEST-SHEETS-T01-T08.md` |
| Calculated business case (Acme ROI, 3-year P&L, build, break-even, sensitivity, market) | `business/BUSINESS-CASE.md` |
| Sheets added in V0.1 (duplicates, credit notes received, EU services) | `vat-test-library/TEST-SHEETS-T09-T11.md` |
| Primary sources checked; CIBS table | `sources/VERIFIED-SOURCES.md` · `sources/CIBS-CONCORDANCE.md` |
| System card | `docs/SYSTEM-CARD.md` |
| Digital Gateway integration (existing / to be built) | `docs/INTEGRATION-DIGITAL-GATEWAY.md` |
| Pitch script, slide by slide, and answers to likely questions | `slides/PITCH.md` |

**How to use this doc.** ✅ decided · ⚠️ open · 🔎 to be checked. Open items: [§17](#17-what-remains-to-be-done).

---

## 1. The idea

✅ *« Mouse continuously checks a company's VAT data the way the tax authority will read it — e-invoicing flows, VAT returns and the accounting file — and turns each gap into a lawyer-signed remediation. »*

Mouse rereads a company's VAT data the way the tax authority will read them:
- e-invoicing and e-reporting (reporting of transaction and payment data not covered by domestic B2B e-invoices) flows, every day;
- VAT returns, every period;
- the FEC, for the financial year.

It flags each gap, links it to the applicable text and turns it, with a KPMG lawyer, into a remediation plan.

**Anticipate · Explain · Fix.**

✅ **What Mouse is not.**
- It does not rebuild the tax authority's targeting algorithm (CFVR).
- It does not predict whether a company will be audited.
- It applies consistency tests written by KPMG lawyers.
- Its goal is compliance and preparation, never audit avoidance.
- It fits within the **relationship of trust** sought by the tax authority: right to make mistakes (ESSOC law), tax support (accompagnement fiscal), tax compliance review (examen de conformité fiscale).

✅ **Where it lives.**
- Mouse is a **module of KPMG Digital Gateway**, run by the Indirect Tax & Tax Transformation team at KPMG Avocats.
- It starts from the VAT data analyses the team performs today on engagements, as one-off work, file by file. It **makes them executable continuously, on e-invoicing flows, for all relevant clients**.
- It is a named, priced offer (§10).

---

## 2. The problem

- VAT is moving from a self-declared tax to a tax **driven by systems and audited in near real time**, eventually with a pre-filled return. The tax authority receives the flows continuously; the company does not reread them with the same eye.
- Tax teams are small compared with the mass of rules: CGI (Code général des impôts, the French tax code), BOFiP (official tax doctrine), case law, and the **recodification of VAT into the CIBS (Code des impositions sur les biens et services) on 1 January 2027** (Ordinance no. 2025-1247).
- The pre-audit review (FEC review, VAT reconciliations) is a **one-off, manual engagement**, often triggered when the audit notice has already arrived.
- Consequence: tax reassessments, late-payment interest, fines, and weeks of urgent work to rebuild supporting documents.

---

## 3. The insight

- In 2024, **56% of tax audits of companies were scheduled using AI and data mining** (52% in 2022), above the 50% target (DGFiP, 2024 annual performance report, programme 156).
- What the tax authority sees of the company:
  - **the returns**: CA3, EC Sales List (état récapitulatif des livraisons intracommunautaires);
  - **since 1 September 2026, e-invoicing and e-reporting flows**. Receipt is mandatory for all companies. Issuance and e-reporting are mandatory for large companies and ETIs (entreprises de taille intermédiaire, mid-sized companies). SMEs and micro-enterprises follow on 1 September 2027 (decree 2024-266, art. 2; arrêté of 27 July 2026).
  - **the FEC**, which is not sent continuously: it is handed over at the start of audit operations, and the tax authority can immediately sort and recalculate it (LPF, the tax procedure code, art. L.47 A; 15 days in an examen de comptabilité [remote accounting review], art. L.47 AA).
- **The insight**: the company does not need to guess the algorithm. It can:
  - **recalculate what the tax authority can recalculate from its flows**;
  - reconcile it with what it has declared and booked;
  - run on its FEC the tests that the tax inspector will run on day one.

---

## 4. The solution

| | What Mouse does | What the client sees |
|---|---|---|
| **Anticipate** | Runs the consistency tests continuously (§8), including the mirror CA3 | The **data gaps**, each with its **gap amount** (e.g. "Deductible VAT: CA3 − FEC = 182 k€"), **with no legal qualification** |
| **Explain** | Links each gap to its **dated** legal basis: text in force at the chargeable event, CGI ↔ CIBS correspondence, BOFiP, case law | In the **legal opinion validated by the lawyer**: qualification, **exposure** (tax, interest, any fines, with a range depending on the qualification assumptions), citations, scope not covered, rules version |
| **Fix** | Proposes a remediation route provided by law (§14) and draft documentation, validated by a lawyer | **Readiness index 0–100** (weighted share of gaps remediated, documented or disputed; its range reflects sensitivity to the weightings), plan, deadlines, owners |

✅ **The mirror CA3**
- From the e-invoicing and e-reporting flows, Mouse rebuilds the VAT return that the tax authority can recalculate on its side. It reconciles it with the **filed CA3** and the **FEC**. Each gap between these three becomes a finding.
- **It applies the chargeability rules.** For supplies of goods, VAT is chargeable on delivery. For supplies of services, it is chargeable on payment, unless the supplier has opted to account for VAT on invoicing (option pour les débits) (CGI art. 269-2 a and c; CIBS art. L. 214-2, L. 214-6 and L. 214-9 from 2027). For services, Mouse therefore relies on the **payment data** in e-reporting and on the "collected" (encaissée) lifecycle status sent by the platform. 🔎 For deductible VAT on services, it relies on payments recorded in the FEC (matched supplier accounts) and on the "option pour le paiement d'après les débits" mention on the invoice. Without these data, the gap is marked "chargeability not verifiable" and is not published as an anomaly.
- **Coverage shown.** For each period, Mouse shows the share of purchases and sales covered by electronic flows. Until 1 September 2027, part of the purchases from SMEs remains outside the flows. The test "purchase entry without an e-invoice" is then limited to suppliers that already issue electronically, to avoid false positives.
- This is the concrete way to "see your data as the tax authority sees them", without guessing its algorithm. It is also direct preparation for the future pre-filled return.

✅ **What Mouse never shows**
- A probability of being audited. The published audit rate for the company's category appears only as context.
- "Low risk" or "compliant". Mouse shows the tests run, their results and what is not covered.
- An automatically calculated tax exposure. Quantifying tax due already means qualifying the gap: that belongs in the lawyer's opinion.

✅ **Mouse Dossier**
- On receipt of an audit notice, Mouse generates the starting file in one click:
  - FEC checked against the format of art. A.47 A-1 LPF;
  - flows ↔ CA3 ↔ FEC reconciliations;
  - gaps and their status;
  - indexed supporting documents;
  - references of the opinions issued.
- It also prepares a VAT credit refund claim, which often triggers a review.
- **This is an internal working document.** Nothing is sent automatically to the inspector: the lawyer assisting the client (separate engagement) chooses what is disclosed.

**Example (fictitious, "Acme Industrie SAS", ETI, financial year 01/09/2026 to 31/08/2027, first year under e-invoicing).** The amounts below are **calculated by the prototype** (§9).

| Gap found (what the client sees) | What the opinion will need to qualify | Basis |
|---|---|---|
| February 2027 deductible VAT: the CA3 exceeds the FEC and the flows by 182,000 € | Chargeability timing difference (interest only), or definitive tax due (credit note received but not adjusted, deduction without an invoice, non-deductible VAT) | 2027 period: **CIBS art. L. 221-2 and L. 222-2** (formerly CGI art. 271 II-1 and I-2, official concordance table; `sources/CIBS-CONCORDANCE.md`) |
| 2.1 M€ of intra-EU acquisitions of goods not reverse-charged | VAT neutral if it was deductible, but **fine of 5% of the VAT not reverse-charged** (about 21 k€) | CGI art. 256 bis (2026 periods); CIBS art. L. 211-5 (2027 periods); fine CGI art. 1788 A-4 (5% of the deductible VAT not reverse-charged; stays in the CGI) |
| 40 output VAT entries for June 2027 (150,026 €) posted after the CA3 was filed and not picked up as an adjustment | Consistency between accounts and return; reliability of the accounts | C. com. (Commercial Code) art. L.123-12 et seq. 🔎 |
| Invoices received on the platform in April and May 2027 with no purchase entry (VAT of 2,960 € and 2,697 €) | Missed deduction (in the client's favour) or unrecorded transaction | E-invoicing flows ↔ FEC |
| Year-end transfer pricing adjustments with no VAT treatment or contractual basis (*not covered by the V0 prototype*) | An adjustment can be consideration for a taxable supply of services; deduction requires proof that the services were real | CJEU, 4 Sept. 2025, Arcomet Towercranes, C-726/23 |

Readiness index: *illustrative, not calculated in V0* (e.g. 38/100, sensitivity to weightings 31–45).

---

## 5. The asset: the KPMG Avocats VAT Test Library

✅ This is the central asset of the project, and what sets Mouse apart from a software vendor's tool. A vendor can copy an interface, not a team of lawyers' tax audit practice.

✅ **The "law → executable test" chain**
1. A text is published: finance law, BOFiP update, court decision. Daily monitoring (BOFiP, Légifrance, Judilibre, administrative courts, DGFiP, CNIL) picks it up.
2. AI (DG GenAI) proposes:
   - the relevant sheet and the rule change;
   - the executable test (query on flows, CA3, FEC);
   - synthetic test cases.
3. **Dual sign-off**:
   - the **responsible lawyer** validates the rule and its legal basis;
   - a member of the **Data Analytics** team validates the test code (code review, synthetic cases passed, non-regression).
4. **Gradual rollout**: first in observation mode for exposed subscribers, then publication of gaps once the rejection rate is under control.

**One lawyer hour becomes a check applied continuously to hundreds of entities.** Knowledge is no longer delivered once in a memo: it runs, it is versioned and it is measured. This is Mouse's answer to the brief's question.

✅ **Exercised once on a real text** (`prototype/law_to_test/`): from the text of art. 269-2 d alone (chargeability of AIC [acquisitions intracommunautaires, intra-EU acquisitions of goods], CIBS art. L. 214-3) and the data contract, the AI produced in **2 min 12 s** a sheet, an executable test and 12 unit cases. The code was accepted without change **by the project team** (the lawyer + data analyst dual sign-off is still to be done). Run on the data:
- it finds exactly anomaly A09 of the reference set;
- it detects **at the exact amount** anomaly C01 of blind set no. 2, which the V0.1 engine flagged only with a wrong amount;
- **it does not get caught** by the trap that caused a V0.1 false alert.

The three legal uncertainties that the AI itself flagged remain for the lawyer to decide.

✅ **Then on 10 real rules, with cases frozen before generation** (e-invoicing and e-reporting fines, chargeability of services, art. 208 time limit, gifts threshold, late-payment interest and its reductions, reverse-charge fine, LIC [intra-EU supplies], FEC fine): **10 rules out of 10 and 44 cases out of 44 passed**, code written in about 1 minute. The AI flagged, on its own, substantive questions for the lawyer to decide (for example whether the late-payment interest reduction of art. 1727 V can be combined with that of art. L.62, or whether fine caps apply per calendar year).

Limits: statements summarised by the team, mostly arithmetic rules, cases written by the team and not by a lawyer. POC exit criterion: 10 raw texts, cases written by the lawyer, dual sign-off.

**One sheet per test**, structured and versioned:
- indicator and thresholds;
- dated legal basis (CGI / CIBS, LPF), BOFiP, case law;
- standard correction and remediation route;
- documentation note template.

One lawyer is responsible per tax. Sheets are reviewed at each finance law and each major BOFiP update.

**Internal sources**, with no client file data at all:
- the team's VAT tests and analysis scripts, **cleaned of any client-specific parameter** before entering the Library (🔎 inventory with the Data Analytics team);
- templates for opinions, rulings and notes;
- the team's publications and training;
- VAT content from the KPMG network.

**Origin of each rule**: a text, doctrine, case law or lawyers' general practice, never a client file. Each version is signed by a partner.

**Feedback**: the lawyer's validations and rejections are used only as **aggregated metrics per test** (rejection rate, review time). A test rejected too often is revised. No model learns from these decisions.

✅ **Three building blocks, several offers.** The Library, the engine and the lawyer screen produce:
- **Mouse Check**;
- **Mouse Readiness**;
- **Check M&A**;
- **Mouse Dossier**;
- an **internal tool**: the team's existing engagements run on the same engine, faster.

**Extensions**
- **By tax**: transfer pricing, corporate income tax (IS), Pillar 2 / CbCR.
- **Legal, on the same flows**: e-invoicing data also make it possible to test **payment terms** (C. com. art. L.441-10; administrative fine of up to 2 M€ for a legal entity, art. L.441-16) and **mandatory invoice mentions** (art. L.441-9 🔎). Same Library, same chain, with sheets written by the business law team: the architecture serves *Tax & Legal*.
- **Network**: mandatory e-invoicing is spreading across Europe (ViDA, Poland, Belgium, Germany… 🔎). Each KPMG firm can write its country's Library on the same engine. France serves as the **pilot country**.

---

## 6. Data — ✅ firm decision

**Rule: what feeds the rules and the corpus is public or purchased. The subscriber's data are used only to analyse that subscriber.**
KPMG Avocats does not allow itself to use its clients' data to train models. Pooling between subscribers is also ruled out by professional secrecy.

| | Source | Use | Conditions |
|---|---|---|---|
| ✅ | **Texts, doctrine, case law**: Légifrance (PISTE API), BOFiP (history), Judilibre, **administrative courts open data** (CE, CAA, TA, which have jurisdiction over VAT and IS), licensed databases | RAG corpus, sheets | Official texts: public domain, Licence Ouverte. Private databases: licence + TDM clauses (directive 2019/790) |
| ✅ | **Open data** DGFiP, INSEE (ESANE by NAF code) | Sector context | Licence Ouverte 2.0 |
| ✅ | **Public CbCR** (EU directive 2021/2101) | Transfer pricing extension | Groups with revenue above 750 M€ |
| ✅ | **Purchased private data**: annual accounts, registers | Peer ratios | Licence that **permits this use** 🔎 |
| ✅ | **KPMG internal knowledge** (§5) | Sheets | No client file data |
| ⛔ | **KPMG client files** | None | Excluded on principle |
| ⛔ training / ✅ analysis | **Subscriber data**: e-invoicing and e-reporting flows, CA3, FEC, customs data, intra-group agreements | Analysis of this subscriber only, in its partition | Never pooled; retention limited to the engagement; Mouse is not an archiving system (client's 10-year retention obligation) 🔎 |

✅ **No peer comparison of VAT data.** These data are covered by tax secrecy and are not available anywhere. Comparisons are limited to public ratios.

---

## 7. How it works: a control chain, with AI in its proper place

```
E-invoicing / e-reporting flows · CA3 · FEC · customs data · intra-group agreements
   │
   ▼
[1] Ingestion and quality ── deterministic
[2] Reconciliations and tests (including mirror CA3) ── deterministic, Library
[3] AI where it adds something ── entry descriptions, contracts, sources, drafting
[4] Lawyer review ── all tax qualification
[5] Output in Digital Gateway ── gaps, opinion, index, plan, status, Dossier
```

1. **Ingestion and quality** (deterministic):
   - e-invoicing and e-reporting flows, as a daily or weekly export from the client's plateforme agréée (approved e-invoicing platform). Factur-X, UBL and CII formats, lifecycle statuses, payment data; Digital Gateway connector 🔎;
   - CA3 and EC Sales List, each period;
   - FEC (art. A.47 A-1 LPF), for the financial year;
   - format and completeness checks.
2. **Reconciliations and tests** (deterministic): mirror CA3, history N / N-1 / N-2, Library sheets (§8).
3. **Generative AI, only for what is heterogeneous** (DG GenAI, Claude in Digital Gateway):
   - **reading entry descriptions**, to spot non-recoverable VAT (gifts above the threshold, passenger vehicles, accommodation, CGI ann. II art. 206 IV);
   - **reading intra-group agreements** with **Contract AI**, for the VAT × transfer pricing test;
   - **dated legal RAG**: text in force at the chargeable event (CGI ↔ CIBS, dated BOFiP, enforceability of doctrine under LPF art. L.80 A), with an automatic check that the cited passage supports the rule. No citation, no answer;
   - **drafts** of documentation notes, rulings or remediation memos, and preparation for the meeting with the inspector. **Every fact mentioned points to an existing document**; otherwise the draft marks it as "missing document" and never replaces it with a written assumption.
4. **Lawyer review**, according to the matrix below, with:
   - a full quarterly review;
   - escalation within 10 working days above an amount threshold.
   Basis: reserved scope of legal advice (law 71-1130, art. 54 et seq.), the lawyer's liability, human oversight (AI Act art. 14) applied voluntarily.
5. **Output in Digital Gateway**: gaps, opinions, index, plan, deadlines, status per gap (§14), Mouse Dossier.

✅ **Autonomy matrix**

| Action | Who | Autonomy | Hands back when |
|---|---|---|---|
| Ingestion, format, reconciliations | Deterministic code | Full | File rejected or incomplete |
| Publishing a data gap | Engine | Full, with no qualification | Above the threshold: lawyer escalation; chargeability not verifiable: no publication |
| Classifying entry descriptions | LLM | Proposes | Low confidence: review queue |
| Reading contracts | Contract AI | Proposes | Ambiguous clause: lawyer |
| Source search and verification | LLM + automatic citation check | Proposes | Passage does not match: abstention |
| New test from monitoring | LLM | Proposes | Always: lawyer + Data Analytics dual sign-off |
| Draft documents | LLM | Draft in the lawyer's workspace | Never delivered without signature |
| Tax qualification, exposure, remediation route | Lawyer | — | Always human |
| Status of each gap | Client, on advice | — | Deadline passed: reminder |

✅ **Existing technical base.** Mouse reuses:
- Digital Gateway (Azure, DG GenAI / Claude, Contract AI);
- the KPMG Trusted AI framework;
- client access management.

It adds three building blocks: the VAT test engine, the Library, the lawyer review screen. 🔎 Inventory what Digital Gateway already does, to orchestrate it rather than rebuild it.

**Security and professional secrecy**
- Raw files are processed only by deterministic code, in the client's partition.
- The language model receives only aggregates and **pseudonymised** extracts, including in entry descriptions.
- Model provider: **zero retention and no training** contract 🔎. The rule "never train on client data" covers the whole subcontracting chain.
- Encryption, per-client keys, tamper-proof access logs, verifiable deletion at the end of the engagement.

---

## 8. Method and validation

✅ **Mouse is a measurable expert system, not a supervised model.** Nobody knows which companies were audited: there are no labels.

**Three families of tests, depending on the data actually available**

1. **Internal consistency** (subscriber data only):
   - mirror CA3: flows ↔ CA3 ↔ FEC, with chargeability rules;
   - invoices received with no purchase entry; purchase entries with no e-invoice (covered suppliers);
   - output VAT vs revenue; deductible VAT vs purchases and mandatory invoice mentions;
   - **reverse charges**:
     - intra-EU acquisitions of goods (CGI art. 256 bis);
     - services from non-established suppliers (CGI art. 283-2);
     - construction subcontracting (CGI art. 283-2 nonies);
     - **imports** (CGI art. 1695 II until 31/12/2026, then CIBS; customs data ↔ CA3);
   - exempt intra-EU supplies to VAT numbers invalid in VIES (CGI art. 262 ter I);
   - EC Sales List (CGI art. 289 B) ↔ CA3 and, as a cross-check, EMEBI (statistical survey on intra-EU trade in goods);
   - deduction coefficient and annual adjustments for partially exempt taxpayers (CGI ann. II art. 205 et seq.);
   - invoices issued outside an approved platform (50 € per invoice, capped at 15,000 € per year, CGI art. 1737 III) and missing e-reporting (500 € per transmission, capped at 15,000 € per year, CGI art. 1788 D); the first offence remedied within 30 days is exempt;
   - VAT entries posted after the return for the period was filed and not picked up as an adjustment;
   - FEC format compliance (failure to provide a compliant file: 5,000 € or 10% of the tax due, CGI art. 1729 D).
2. **Subscriber history** (N vs N-1 and N-2): VAT credits and refund claims, intra-group charges and transfer pricing adjustments, margin.
3. **Peers, on public data only**: INSEE ESANE ratios, published annual accounts. They serve as context, with at most an indicative percentile.

**Prioritisation**: weightings are **elicited from lawyers**. Several lawyers score separately; the scores are aggregated and their dispersion is measured. Weightings are versioned.

**Validation, with no client data at all**
- Synthetic data (FEC, CA3, flows) built by the team, with **injected, known anomalies**, and **blind sets** designed by independent AI agents (later by lawyers): recall and precision, with confidence intervals.
- **Inter-rater agreement** (kappa) on the qualification and ranking of gaps.
- **RAG evaluation**: a set of 30 to 100 VAT questions with the expected article. We measure citation accuracy, faithfulness and abstention rate.
- **Stability** from one rules version to the next.
- **Never recalibrate on the outcome of audits undergone by subscribers**: that would mean training on their data.
- Rules change through the §5 chain, never through automatic retraining.

---

## 9. Prototype

✅ **Two complementary pieces.**
1. A **real prototype**, which computes: the engine, the mirror CA3 and the 11 tests (8 in V0, 3 added in V0.1 after blind set no. 1).
2. A **motion design demo (HTML)**, scripted end to end, which shows the whole product journey. All its figures come from the prototype.

**The real prototype** (`prototype/`, one command per step, results in `prototype/out/REPORT.md`)
- **Fictitious data in real format**: 14,618-line FEC (art. A.47 A-1 LPF), 2,609 e-invoices, e-reporting (payments and intra-EU), 12 CA3s with adjustments, coverage directory, simulated VIES. The data contract is in `prototype/DATA-CONTRACT.md`.
- **15 injected anomalies** (including the lines of the Acme example in §4), and more than 190 legitimate trap situations:
  - services paid later;
  - paper invoices from SMEs outside the flows;
  - late entries that were adjusted;
  - expenses booked including VAT;
  - correct reverse charges.
- **Results on the reference set**:
  - **100% recall and 100% precision** (31 findings, 0 false positives), in under one second;
  - the **classic FEC ↔ CA3 review**, without the flows, **misses 7 anomalies out of 15**.
- **What each rule prevents** (ablations):
  - without the coverage filter: 142 false alerts;
  - without chargeability: 10;
  - without taking adjustments into account: 4;
  - without taking the deduction choice into account: 2.
- **Robustness**: 25 generated sets (20 seeds, plus a service-provider profile), identical results.
- **Blind sets** (the measure that counts): engine frozen (SHA-256 fingerprint), then anomalies and traps designed by an independent AI agent (a language model run in a separate context) that saw neither the code nor this document. Strict scoring: a detection is credited only if the added gap equals the anomaly amount.
  - **Set no. 1, V0 engine**: **4 anomalies out of 10** at the exact amount, precision 67%. Failure analysis gave six fixes and three new tests (duplicates, credit notes received without reversal, EU services not reverse-charged): this is **V0.1**.
  - **Set no. 2, frozen V0.1 engine, second independent AI agent**: **9 anomalies out of 12** at the exact amount (75%, Wilson 95% CI: 47–91%), one more flagged with a wrong amount, precision **82%** (14/17, 95% CI: 59–94%). With so few cases, these intervals are wide, and we show them. Robustness over 25 seeds varies the noise, not the difficulty: only the blind sets measure generalisation.
  - **What is still missed, and why**: a wrong VAT rate (requires an item master, out of scope); an invoice addressed to another group company; chargeability of AIC invoiced after delivery. This is the V0.2 backlog.
  - **The loop itself is the result**: measure blind, analyse, fix, re-measure on a new set. This is the governance planned for the Library (§5, §8).
- **Entry descriptions: keywords vs LLM** (300 labelled heterogeneous entry descriptions):
  - first set (300 descriptions generated by the team): keywords **37%** recall, LLM (Claude, zero-shot) **100%**;
  - **independent set** (100 realistic descriptions written by an independent AI agent that saw neither the prompt nor the first set; same prompt, not adapted): keywords **17%** recall and 75% precision, LLM **97% recall and 100% precision**. Its only "error" concerns a 6-seat mixed-use vehicle, whose label is itself debatable (BOI-TVA-DED-30-30-20).
  - Limit: synthetic sets. POC exit criterion: 300 **real** anonymised descriptions, labelled by two lawyers.
- **Traceability**: each finding carries its documents, `EcritureNum`, `ValidDate`, the CA3 line, the rule and its version, and points to a Library sheet.
- **Flows in real format**: the 2,609 invoices in Acme's flow were converted to **UBL 2.1**. All are **valid against the official OASIS schema**, read back identically field by field, and the engine gives **identical findings** on the read-back flow (`prototype/ubl/`). **EN 16931 semantic validation** (official CEN schematron, version 1.3.17): **2,609 documents with no fatal error or warning**, after adding the addresses and VAT numbers that the first pass (0/200) required. Limit: the French profile of the reform is not checked.
- **Real / simulated**: the engine, the tests, the UBL conversion and the entry-description classifications are real. The connector to the approved platform, the RAG, the lawyer screen and the Dossier are not built; the LLM is evaluated outside the engine and is not integrated. **A recall measured on synthetic data is not real-world performance**: the real measure is relevance as judged by the lawyer in beta (target ≥ 70%).
- **FEC**: run through **Test Compta Demat**, the DGFiP's official tester (public sources, version 1_00_06), whose code is run **without any modification**; only the graphical interface is replaced by an empty module. The tester's PDF report concludes that the file structure "**appears compliant** with the provisions of article A.47 A-1 of the LPF". The 18 fields are recognised. The tester reports **0 errors, 0 warnings**. Debit and credit each total 105,874,537.03 €, an amount we find again by recalculating independently. Two negative controls (renamed column, invalid dates) are correctly rejected. Limit: the current Windows executable (1.00.10b) was not run. Evidence: `prototype/out/test-compta-demat/` (PDF, raw log, harness, controls, provenance).

**The motion design demo**: nothing runs live, so nothing can break. It walks through the journey below.

Demo journey, styled as a Digital Gateway module:
1. **Fictitious data in real format**:
   - a 14,618-line FEC;
   - 12 CA3s;
   - e-invoicing and e-reporting flows (2,609 invoices, with payment data).
   They contain **15 injected anomalies**; 7 are visible only with the flows (the classic review misses them).
2. **Engine**: mirror CA3 and the 11 VAT tests.
3. **Dated RAG** on CGI, LPF and BOFiP VAT, with citation check and CIBS correspondence on at least one finding.
4. **Reading entry descriptions** by LLM on a sample.
5. **Lawyer screen**:
   - validate, amend or reject each finding;
   - log and **review time shown as a POC target** (≤ 10 min per finding);
   - autonomy matrix as a banner.
6. **Export** of an opinion in the KPMG Avocats format.
7. **The "law → test" chain, on the real, calculated case**: the text of art. 269-2 d (chargeability of AIC) → the AI proposes the sheet, the test and its cases in 2 minutes → validation → the test runs and brings up gap C01 of −7,700 € in May 2027, which the V0.1 engine flagged only with a wrong amount (`prototype/law_to_test/`).
8. **Mouse Dossier** on receipt of a fictitious audit notice: the file is assembled in one click.

**Demo honesty rule**
- Acme's data are fictitious, and the demo says so.
- The gaps, amounts and articles cited must be **correct**: a VAT partner will read them as real ones.
- The engine's recall and precision are presented as **measured on synthetic data**, with the warning above. Citation accuracy and review time remain **POC targets** (§16), since the RAG and the lawyer screen are not built.
- Each screen carries the label "scripted mock-up" or "calculated by the prototype".
- In Q&A, we show the prototype report and a complete test sheet, and we can rerun `python prototype/run.py evaluate` (about 1 second).

---

## 10. The offer, the value and the business model

✅ Mouse is a **KPMG Digital Gateway module**, run by the Indirect Tax team at KPMG Avocats.

| Offer | Indicative price | Role |
|---|---|---|
| **Mouse Check**: consistency review of one financial year, or at e-invoicing go-live | fixed fee 10–15 k€ | Entry point: "your flows are running, here is what they say about you" |
| **Mouse Readiness**: subscription | tiers based on the **number of French VAT numbers**: 1 number 15 k€ · 2 to 5 numbers 40 k€ · 6 to 10 numbers 70 k€ per year · decreasing beyond that. The entry tier was lowered from 25 to 15 k€ after the ROI calculation (`business/BUSINESS-CASE.md`) | Recurring revenue. Includes the quarterly review, escalations and Mouse Dossier |
| **Check M&A** | fixed fee | Target's VAT exposure over the non-time-barred period |
| **Assistance**: remediation, ruling, documentation, audit | separate engagement letter, time-based | **Only at the client's request** |

✅ **Ethical safeguards**
- Same method and thresholds for all subscribers, independent of any commercial offer.
- Mouse never automatically proposes an engagement; the client freely chooses its adviser.
- **Never fees based solely on a percentage of VAT recovered.** Contingency fee agreements (pacte de quota litis) are prohibited (law 71-1130, art. 10, which covers court outcomes). We apply the same rule to advisory work: a success fee is possible only on top of a fee for the work done that is not trivial, and it is excluded for clients audited by the network.
- Revenue never comes from selling or pooling data.
- **Benchmarking**:
  - never between subscribers: professional secrecy forbids it, and it is a selling point;
  - benchmarks offered: public sector context, and a maturity framework (index, deadlines) whose targets are **set by expert judgement**, never calculated on client data.

**Value for the client: three measurable amounts**
1. **VAT to recover**: gaps in the client's favour (missed deduction, invoices received but not booked, reverse charge not deducted). They are recovered by offset on a CA3 filed before 31 December of the 2nd year following the omission, with a separate entry (CGI ann. II art. 208) or, after that deadline, by a claim (LPF art. L.190 and R*196-1). This is cash, measured without a counterfactual.
2. **Exposure closed**: amount of gaps remediated or documented. An untreated gap costs:
   - the tax due, unless it is only a timing difference;
   - late-payment interest (0.20% per month, CGI art. 1727, i.e. about 7.2% over 3 years);
   - where applicable, formal fines (5% for reverse charge, CGI art. 1788 A-4; 50 € per invoice outside the platform and 500 € per missing transmission, CGI art. 1737 and 1788 D).
   The 40% penalty applies only to deliberate failure (CGI art. 1729): it is not a selling point.
3. **Time**: duration of a Check and of a Mouse Dossier, compared with today's manual review. Measured from the POC.

**Beta KPIs**, without a counterfactual:
1. VAT recovered;
2. time between detection and status;
3. share of gaps closed;
4. time to assemble the file;
5. review time per qualified finding;
6. voluntary adjustments.

We do not promise "penalties avoided".

**Unit economics.** Unit: **the VAT return analysed** (one VAT number × one period). Assumptions to be measured in POC and beta:
- **LLM and infrastructure**: under 2 € per return (assumption, to be measured in the POC).
- **Lawyer review**: 10 min per qualified finding, about 5 findings per entity per quarter, i.e. **about 20 min per return analysed** for monthly CA3 filers (about 1 h per entity per quarter).
- **Calculated gross margin**: 79 to 84% depending on review time (10 or 20 min per finding). It includes drafting the quarterly opinion (3 h per client) and delivering Checks (10 h each), with a lawyer hour at 180–250 € fully loaded cost (assumptions).

**Client ROI calculated on Acme** (`business/BUSINESS-CASE.md`)
- **Components**: 9,090 € of recoverable VAT; 14,845 € of late-payment interest avoided (remediation at about 3 months instead of discovery at about 24 months, in an audit or through the future pre-filled CA3: assumptions); about 10,660 € of finance team time saved. This gives a **conservative value of 34,594 €**. The tax itself is due in any case: it is not a saving.
- **Ratios**:
  - **the Check alone returns 2.8 times its price** (conservative), 4.4 times with the AIC fine avoided;
  - the first year (Check + Readiness at 15 k€): 1.3 times;
  - Readiness in the following years: 2.3 times, if a comparable volume of gaps recurs.
- **Stated conclusion**: the value depends on the size of the gaps. The Check is used to measure it before the subscription.

**KPMG 3-year P&L** (central scenario: 15, 60 then 150 subscribers; review at 10 min per finding)
- **Build**: 657 k€ (POC, beta, industrialisation).
- **Library maintenance**: about 210 k€ per year. Sales costs: 10% of revenue. Platform: 150 k€ per year.
- **Result**:
  - **cumulative −544 k€ in year 1, +655 k€ in year 2 (break-even), +4.1 M€ in year 3** (28 Checks in year 1, as in the bottom-up calculation);
  - low scenario: +1.1 M€ cumulative over 3 years; high: +7.8 M€;
  - at 20 min per finding, the margin stays at 79%, and break-even stays in year 2.
- **Stop criteria**: relevance < 70% in beta, review > 20 min per finding, or fewer than 2 pilot clients ready to pay.
- **Margin lever**: lower review time per finding as the rules stabilise, not removing validation.
- **Adoption**: share of gaps handled within the deadline, quarterly usage.

**Market**: about 7,400 ETIs in France in 2023 (INSEE Focus no. 372). Year 3 assumption: 150 subscribers not audited by KPMG, average contract value of 40 k€, i.e. about 6 M€ of annualised recurring revenue at the end of year 3 (year 3 revenue: 5.2 M€). Market built both ways (`business/BUSINESS-CASE.md` §3):
- **top-down**: 7,442 ETIs → about 85% not audited by KPMG → about 30% reachable, i.e. about 1,900 addressable; the 150-subscriber target is about 8% of these;
- **bottom-up**: more than 100 e-invoicing clients of the team → about 70 after the independence filter → about 28 Checks → about 14 subscribers at the end of year 1, consistent with the central scenario.

All these steps are named assumptions, to be confirmed with the team. **Value for KPMG beyond subscriptions** (assumption): about 200 k€ per year of capacity freed on existing engagements.

**Cannibalisation**: the Check replaces a manual, low-margin pre-audit review. Remediation and assistance engagements stay time-based. Existing engagements save time on the same engine.

---

## 11. Targets and triggers

| Segment | Pain | Buyer | Trigger | Offer |
|---|---|---|---|---|
| **ETIs not audited by KPMG (core)** | The audit comes as a surprise; small tax team | CFO, tax director | E-invoicing go-live, change of CFO | Check then Readiness |
| **E-invoicing clients of the Indirect Tax team** and of KPMG Advisory's E-invoicing Recovery programme, **after an independence check** | The flows run, but nobody checks what they say | Tax director | End of the e-invoicing project | Check |
| **Large groups** | Audit almost certain: the question is **on what** | Tax director | Tax partnership (partenariat fiscal), public CbCR, Pillar 2 | Readiness, then extensions |
| **M&A, funds** | Hidden risk at the target | Deal team | Due diligence | Check M&A (non-time-barred period: LPF art. L.176) |

Use cases:
- audit preparation;
- voluntary remediation and VAT recovery;
- **quantifying exposure** for uncertain tax positions (IFRIC 23 for IS, IAS 37 for other taxes: what matters is the exposure, not a probability of audit);
- audit committee reporting;
- due diligence.

---

## 12. Competition and positioning

| Player | What it does | What is missing |
|---|---|---|
| **KPMG Avocats today**: VAT analyses on engagements, FEC review, audit assistance, e-invoicing, Digital Gateway | Recognised expertise | One-off analyses, redone for each file, that do not run on the flows. **Mouse makes them executable continuously** and links them to dated law and to the legal opinion |
| Other firms (e.g. Deloitte Avocats: "VAT scoping" engagements and preparation for the data consistency checks linked to e-invoicing, presented on its blog) | Expertise and scoping engagements | One-off engagements, with no public continuous product identified in our research (monitoring November 2026; to be completed) |
| **E-invoicing reconciliation vendors** (e.g. VATCalc "E-Reconciliation", ClearTax, Cygnet) | **Already reconcile ERP, invoices and VAT return before filing** | No dated legal qualification, no lawyers' Library, no legal opinion, no chargeability or coverage treated as legal rules |
| DGFiP: Test Compta Demat | Formal FEC compliance, free | No consistency analysis and no advice |
| FEC analysis tools / pre-audits | Accounting anomalies | No dated legal qualification, one-off |
| Legal AI (Lefebvre Dalloz, LexisNexis, Doctrine, Harvey) | Research with citations | Do not read the company's data |
| Approved platforms, tax software vendors (Vertex, Avalara, Sovos, ONESOURCE) | Transmission, calculation, filing | No three-way reconciliation and no advice |
| **Mouse** | Flows × returns × FEC × KPMG Library × dated law × lawyer's opinion, continuously | France and VAT in V1 |

**What is not new, and we say so**: reconciling invoices, accounts and the VAT return. Vendors already offer it, and firms do it on engagements.

**What is new** (details in §4 and §5):
1. **the "law → executable test" chain**: lawyers' knowledge becomes a continuous check, under dual sign-off, and each gap traces back to its dated legal basis. Exercised on art. 269-2 d: a test produced in 2 min, which fixes a measured weakness of the engine (§5);
2. **a mirror CA3 that applies the law**, not just a reconciliation of amounts: chargeability of services, flow coverage, adjustments, deduction choice. Measured, this avoids 154 false alerts on Acme;
3. **qualification by a lawyer** and **Mouse Dossier**, integrated into Digital Gateway, where the sponsor's team already works.

Monitoring sources: [Deloitte Avocats, data consistency checks](https://blog.avocats.deloitte.fr/reforme-de-la-facturation-electronique-comment-se-preparer-a-l-augmentation-des-controles-de-coherence-de-donnees/) · [VATCalc](https://www.vatcalc.com/?p=52040) · [ClearTax, e-invoicing ↔ CA3 reconciliation](https://www.cleartax.com/fr/en/france-einvoicing-vat-reconciliation-automation) · [Cygnet](https://www.cygnet.one/products/cygnet-tax/e-invoicing/france/).

---

## 13. Accepted limits

- France and VAT in V1; the Legal component (payment terms) comes as an extension.
- Partial flow coverage until 1 September 2027; it is shown per period.
- Chargeability not verifiable without payment data: these gaps are not published.
- No audit prediction.
- Margin and market size are still hypothetical: they are measured in POC and beta.

---

## 14. Legal framework and professional ethics

**Independence (product rule)** ✅
- Mouse, and in particular Mouse Dossier, falls within the tax services governed by art. 5 of Regulation (EU) 537/2014 ("support regarding tax inspections", art. 5(1)(a)(v)). These rules apply to the statutory auditor of a PIE (public-interest entity, EIP in French) **and to any member of its network**.
- Rules:
  1. independence and conflict check before any subscription, built into the sign-up journey;
  2. PIEs audited by KPMG excluded by default;
  3. for other audited clients, prior approval from Risk Management and, where applicable, the audit committee;
  4. SEC/PCAOB rules for the groups concerned.
- Priority target: companies **not audited by KPMG**.
- 🔎 French option under art. 5(3) and H2A doctrine: to be validated by Risk Management.

**Status of deliverables and professional secrecy** ✅
- **Data gaps must not be presumed to be covered** by secrecy: they are the client's data.
- The **qualification, exposure and plan** are a **lawyer's legal opinion** (law 71-1130, art. 66-5), under an engagement letter and marked as such. Limit: in tax fraud matters (CGI art. 1741 and 1743), advisory secrecy cannot be invoked against investigations when the documents were used to commit or facilitate the offence (CPP, the Code of Criminal Procedure, art. 56-1-2).
- **The log records only a status** per gap (remediated, documented, disputed, in progress) and the opinion reference.
- The **legal reasoning** appears only in the opinion. There is no "risk accepted without reason" status.
- A known gap left unaddressed can ground a penalty for deliberate failure (CGI art. 1729): the product prevents this. Mouse is never used to document a choice of non-compliance.

**Remediation routes** (the Fix)
- voluntary remediation or corrective return (right to make mistakes, ESSOC law): late-payment interest reduced by 50% if the correction is voluntary and accompanied by payment (CGI art. 1727 V, subject to conditions);
- offset of the omitted VAT on a later return, with a separate entry (CGI ann. II art. 208), then a claim (LPF art. L.190 and R*196-1);
- remediation during an audit, with late-payment interest reduced to 70% (LPF art. L.62);
- ruling (rescrit, LPF art. L.80 B);
- documentation (e.g. transfer pricing, LPF art. L.13 AA);
- tax compliance review (decree 2021-25) or tax support by the DGFiP 🔎 eligibility.

The choice of route is a matter for the lawyer's advice.

**GDPR**
- GDPR applies to personal data present in the flows and the FEC: minimisation and pseudonymisation (§7).
- Mouse makes **no decision concerning a natural person**: art. 22 is not engaged.
- **KPMG Avocats is the data controller** for the advice. The host and the model provider are its processors (art. 28), with no retention or reuse. 🔎 Qualification to be confirmed with the DPO.
- AIPD/DPIA (art. 35), data subject rights, breach notification within 72 h.

**EU AI Act (Regulation 2024/1689)**
- Mouse is probably not high-risk (Annex III; tax authorities' own tools are themselves excluded, recital 59).
- High-risk standard applied **voluntarily**: data governance (art. 10), human oversight (art. 14, autonomy matrix), logging, documentation.
- Objective factors only, no profiling (art. 5).
- Annex III high-risk obligations postponed to **2 December 2027** by the Digital Omnibus on AI (adopted in 2026).

**Liability** ✅
- The opinion covers a **defined and displayed scope**: tests, taxes, periods, rules version, data date.
- It is covered by the firm's professional liability insurance (RCP).
- The engagement letter states that Mouse is a consistency review, not a guarantee against an audit.

**Copyright and data**: see §6.

**Engagement letter** ⚠️ To be drafted. It must cover:
- processing only to provide the service;
- no training;
- the client owns its data;
- the controller / processors split;
- the scope of the opinion;
- the mandatory status per gap;
- retention;
- fee arrangements (no quota litis).

---

## 15. Risks and responses

| Risk | Response |
|---|---|
| Image: "KPMG helps companies outwit the tax authority" | Mouse recalculates what the tax authority can already recalculate; legal remediation routes; no rebuilt algorithm |
| The report becomes evidence against the client | Gaps without qualification; exposure and reasoning in the opinion; log limited to statuses; internal Dossier |
| Tax error in a test | Lawyer + Data Analytics dual sign-off, rollout in observation mode, injected anomalies, never "green" |
| Hallucination or outdated citation | Dated RAG (CGI ↔ CIBS), passage check, abstention, "missing document" |
| False gaps (chargeability, partial flows) | Chargeability rules, coverage shown, tests filtered by supplier |
| Duplication with the team's existing tools | Mouse starts from the team's tests and orchestrates existing Digital Gateway building blocks |
| Use for evasion | Compliance positioning, refusal of evasion requests, logging |
| Cost of lawyer review | Pivot metric measured from the POC; it falls as the rules stabilise |

---

## 16. Roadmap

| Stage | When | Exit criterion (proposed thresholds, to be calibrated) |
|---|---|---|
| **1. VAT POC** | Q1 2027 | Recall ≥ 90% on injected anomalies; exact citations ≥ 95%; review ≤ 10 min per qualified finding; review by 2 partners |
| **2. Beta**: 3 ETI e-invoicing clients, not audited by KPMG | Q2–Q3 2027 | ≥ 70% of findings judged relevant by the lawyer; VAT recovered and review time measured; DPIA and independence review approved; at least 2 clients ready to pay |
| **3. Industrialisation in Digital Gateway** | Q4 2027 | Rules governance and dual sign-off in place; KPMG Trusted AI; AI Act high-risk standard applied; full coverage of domestic B2B flows (September 2027); international purchases via e-reporting and customs data |
| **4. Extension** | 2028 | Transfer pricing, IS, Pillar 2 / CbCR; Legal component (payment terms); KPMG network, country by country. Same exit criteria |

---

## 17. What remains to be done

**Done**:
- prototype and report: reference set, blind sets, law → test chain, UBL flow validated against EN 16931; FEC validated by the official DGFiP tester;
- 11 sheets; calculated business case; data contract; system card; Digital Gateway integration;
- pitch deck with the demo built in (`slides/`);
- primary sources checked; CIBS table.

**Before the oral presentation**

| # | To do | Who | Status |
|---|---|---|---|
| 1 | Test Compta Demat: done with the unmodified official tester (compliant structure, 0 errors, 0 warnings). Optionally, rerun with the Windows executable 1.00.10b and attach its PDF | Team | ✅ (option open) |
| 2 | Pitch deck on the current version (11 slides + appendix) | Project | ✅ |
| 3 | Timed rehearsals (script of about 4 min 15, 5 speakers) | Team | ⚠️ |

**After the hackathon: next project steps** (they complement the §16 roadmap)

| # | Step | Why | When |
|---|---|---|---|
| 4 | Review and dual sign-off of the 11 sheets (VAT lawyer + data analyst); check on Légifrance of the CIBS numbers still marked 🔎 | No rule goes to a client without sign-off | POC launch |
| 5 | Inventory of existing Digital Gateway building blocks with Tax Transformation & Technology | Orchestrate what exists rather than rebuild it; refine person-days | POC launch |
| 6 | 3 to 5 interviews (tax directors, partners) and actual duration of a manual FEC / VAT review | Confirm purchase intent, market rates and the time saved in the ROI | During the POC |
| 7 | V0.2 engine: chargeability of AIC invoiced after delivery, sales outside the flows with VAT, AIC lines of the CA3, acquirer identifier; integration of the law → test tests; then a new blind set | Fix the failures measured blind | POC |
| 8 | Law → test protocol on 10 raw texts, cases written by the lawyer | POC exit criterion | POC |
| 9 | 300 real anonymised entry descriptions, labelled by two lawyers | Measure the LLM on real data | POC |
| 10 | Draft the engagement letter clause (§14) | Contractual framework for the beta | Before the beta |
| 11 | 🔎 Still to be checked: French option under art. 5(3) of Regulation 537/2014; C. com. L.441-9 and L.123-12; 10-year retention; providers of the tax compliance review; scope of "infraction exclusive de bonne foi" (offence excluding good faith) (1727 V); decree 2026-692 on R*196-1; non-retention by Digital Gateway / the model; French profile of the reform for UBL | Cite nothing that has not been read | Before the beta |
