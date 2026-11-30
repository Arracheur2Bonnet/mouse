# Mouse — pitch (5 minutes + Q&A)

Deck: `slides/index.html` (present in full screen with **F**; **N** shows the speaker notes and a timer). PDF copy: `slides/Mouse-slides.pdf`.

**Format: under 3 minutes of slides + a 2-minute demo video.** We present **8 slides**; slide 4 plays the video, a silent recording of the Mouse interface prototype; Alexandre talks over it (text below and in `video/VIDEO-SCRIPT.md`). Then slide 9 ("Thank you — Questions?"). The appendix (A1 to A8) comes after it and is only opened if a juror asks; its index slide is clickable.

Five people speak, with four hand-overs; Alexandre only introduces the video. **Mizaan** runs the clicker and takes data questions in the Q&A. The split is a proposal: change speakers freely, the text does not depend on it.

Timing: 316 spoken words on the slides (about 2 min 40) + the 2:00 video = about 4 min 40, which leaves a little margin under 5 minutes.

**How to use this file.** For each slide you get:
- **Say**: the script, as it is in the speaker notes.
- **The point**: the one idea the jury must leave the slide with. If you rewrite your lines, keep this.
- **Background**: what is behind the slide, taken from the project document (`MOUSE-project.md`, section in brackets), so you can rephrase or answer a follow-up.
- **Don't say**: wording that would contradict the project or hand the jury an easy objection.

---

## Script

### Slide 1 · Mouse — Nawfel (0:00–0:05)
**Say:** Good morning. We're Team 01, and this is Mouse.

**The point:** a name and a promise, "audit-ready by design". Nothing else; the problem comes next.

### Slide 2 · The administration receives your invoices — Nawfel (0:05–0:30)
**Say:** Since September, French companies exchange their invoices through approved platforms, so the tax administration sees VAT data almost in real time. And it already chooses whom to audit with data: fifty-six percent of company audits in 2024. Yet most companies still check their VAT once a year, by hand.

**The point:** the administration now sees the company's VAT data continuously; the company still looks at it once a year. That asymmetry is the problem.

**Background** (§2, §3):
- VAT is moving from a self-declared tax to a tax driven by systems and checked almost in real time, eventually with a pre-filled return.
- Calendar: since 1 September 2026, every company must receive e-invoices; large companies and mid-sized companies (ETI) must issue them and do e-reporting. SMEs follow on 1 September 2027.
- What the administration sees: the VAT returns (CA3), the e-invoicing and e-reporting flows, and the accounting file (FEC) as soon as an audit starts.
- 56 % of company tax audits were selected with AI and data-mining in 2024 (52 % in 2022, target 50 %). Source: DGFiP annual performance report 2024.
- Today the pre-audit review is a one-off, manual engagement, often started once the audit notice has arrived. Result: reassessments, interest, fines, weeks of urgent work.

**Don't say:** "Mouse predicts audits" or "we reverse-engineer the administration's algorithm". We do neither.

### Slide 3 · Mouse rebuilds the VAT return — Nawfel (0:30–0:55)
**Say:** Our insight: don't guess the administration's algorithm. Rebuild, from your own e-invoices, the VAT return it can rebuild, and compare it with what you filed and what you booked. That's Mouse, a KPMG Digital Gateway module: it finds each gap, explains it, and a KPMG lawyer signs the fix.

**The point:** Mouse recalculates what the administration can already recalculate (the "mirror" VAT return) and compares three sources: invoices, VAT return, accounts. Every gap between them is something the administration could see too.

**Background** (§1, §3, §4):
- The mirror VAT return is rebuilt from the e-invoicing and e-reporting flows, then reconciled with the filed return (CA3) and the accounting file (FEC).
- It applies the real VAT timing rules: goods taxed on delivery, services on payment unless the supplier opted for invoicing; it reads payment dates from e-reporting.
- It shows coverage: until September 2027 some SME suppliers are still on paper, so their purchases are taken from the FEC to avoid false alarms.
- Anticipate = run the tests every month; Explain = link each gap to its dated legal basis; Fix = a correction route provided by law, validated by a lawyer.
- Mouse is a module of KPMG Digital Gateway, run by the Indirect Tax & Tax Transformation team. It turns the analyses the team already does once per engagement into checks that run continuously, for every client concerned.

**Don't say:** "Mouse tells you if you are compliant." It never says "compliant" or "low risk"; it shows what was tested.

### Slide 4 · Demo video — Alexandre (0:55–3:00)
**Say, before the click:** Here is Mouse on Acme, a fictitious company with files in the real formats.

*(Click or press → once: the video starts. It is silent, so Alexandre talks over it, following the visual cue of each scene. If he is a few seconds early or late, that is fine; the cues keep him on track.)*

#### 0:00–0:14 · Title card, then "Data sources"
*Cue: the MOUSE title card, then the screen with the file counts and green ticks.*

> This is Mouse, a module of KPMG Digital Gateway. Acme, a fictitious manufacturer, has connected its files in the real formats: two thousand six hundred e-invoices, its accounting file and its twelve VAT returns, all checked.

#### 0:14–0:30 · Overview and the monthly chart
*Cue: the overview with the chart; the cursor goes to the pink February bar.*

> Every month, Mouse rebuilds the VAT return the administration can rebuild from the invoices, and compares it with what Acme filed and booked. February stands out: one hundred and eighty-two thousand euros deducted, with no invoice behind it.

#### 0:30–0:47 · The gap, client view
*Cue: the big "+182,000 €" with the three figures; the cursor clicks "Send to my KPMG lawyer".*

> The client sees only the gap: the figures and the missing documents, no legal label. One click, and it goes to its KPMG lawyer.

#### 0:47–1:08 · The lawyer view
*Cue: the switch to "KPMG lawyer view", the review queue, then the gap with its rule, legal basis and qualification form; the cursor clicks "Validate".*

> The lawyer sees the rule and its version, the documents and the dated legal basis. The lawyer qualifies it, a deduction without an invoice, to be repaid with interest, and validates. The client sees the new status.

#### 1:08–1:22 · Action plan
*Cue: back to the client view, the "Action plan" with three amounts and the status columns.*

> Over the year, the action plan shows one hundred and eighty-two thousand euros to repay, two point one million of EU purchases never self-assessed, and nine thousand and ninety euros Acme can recover. Each gap keeps its status until it is fixed.

#### 1:22–1:44 · VAT test library
*Cue: the lawyer view again, "VAT test library", the "Change detected" banner, the AI draft with code, then the two signatures and "Deploy".*

> When the law changes, the AI drafts the new test. On a real VAT rule, it took two minutes, passed twelve test cases, and found to the euro an anomaly our own engine had got wrong. A lawyer and a data analyst sign it, then it is deployed.

#### 1:44–1:53 · Audit file
*Cue: "Audit file", the cursor clicks "Generate the audit file", the steps tick one by one.*

> And if an audit notice arrives, the audit file is ready in one click.

#### 1:53–2:00 · End card
*Cue: the MOUSE end card with the repository link.*

> Every figure you saw comes from our prototype. Mouse: audit-ready by design.

**The point:** the jury sees Mouse as a product KPMG can sell: a client view that shows facts, a lawyer view that qualifies and signs, a test library that follows the law, and an audit file in one click. Every figure on screen comes from the prototype.

**If asked "does this interface exist?":** it is a clickable prototype (`app/index.html`, in the repository). Its figures come from the real engine; the screens and the workflow are not built yet. The engine and the 11 tests are what runs today.

**Background for questions on the demo** (the presenters should know this, the video only shows it):

#### Mirror return and February
**The point:** the mirror return finds a big, concrete gap that a human would only find by chance: 182,000 € of VAT deducted in February with no invoice behind it.

**Background** (§4 example, §9):
- Acme Industrie SAS is fictitious: a mid-sized manufacturer, financial year 1 Sept 2026 to 31 Aug 2027, first year under e-invoicing. 14,618 FEC lines, 2,609 e-invoices, 12 VAT returns, all in real formats.
- The amounts are calculated by the prototype, not typed into the slide.
- February: filed deductible VAT 371,977 €, mirror 189,977 €, gap +182,000 €. The lawyer will have to decide whether it is a timing difference (interest only) or tax really due (deduction without invoice, credit note not adjusted…).
- Each other bar is one of the 15 injected anomalies (codes A04 to A15 on the chart), traced to its invoices and entries in the report.

**Don't say:** "Acme is a real client" or "we used client data". Everything is fictitious; no client data is used.

#### Client view and lawyer view
**The point:** two views of the same gap. The client gets facts; the legal qualification stays with the KPMG lawyer and is a privileged opinion.

**Background** (§4, §14):
- Client view: the gap and its amount, with no legal qualification. Lawyer view: the rule and its version (T02, 2027.01-v0.1), the source documents, the dated legal basis (CIBS L. 221-2 and L. 222-2, formerly CGI art. 271), then validate, amend or reject.
- The qualification, the exposure and the plan are a lawyer's opinion (law 71-1130, art. 66-5). The log keeps only a status per gap, never the legal reasoning.
- Why it matters: a report saying "risk accepted" could be used against the client in an audit. Mouse is designed so that this cannot happen.
- These two screens are scripted (the lawyer screen is not built yet); the figures on them are computed.

**Don't say:** "Mouse automatically qualifies the gap" or "the AI decides". The lawyer decides.

#### Three findings
**The point:** Mouse finds money in both directions: VAT to repay before an audit finds it, a fine to avoid, and VAT the company can recover.

**Background** (§4, §10):
- 2.1 M€ of purchases from other EU countries were not self-assessed (reverse charge). The VAT itself would be neutral if deductible, but the fine is 5 % of the VAT not self-assessed: about 21,000 € (CGI art. 1788 A-4).
- 9,090 € of VAT to recover: invoices received on the platform but never booked, a purchase booked too late for its VAT to be deducted, and a credit note issued but not taken into account (VAT over-declared). Omitted VAT can be claimed on a later return until 31 December of the second year after the omission (CGI annex II art. 208).
- Statuses: to review, qualified, fixed (or documented, or disputed). Nothing stays "pending" without a reason.

**Don't say:** "Mouse avoids the 40 % penalty." That penalty only applies to deliberate failures; it is not a selling point.

#### Law to test
**The point:** this is the innovation. A lawyer's knowledge becomes a test that runs continuously for every client, and the AI makes that fast. One lawyer hour becomes a check applied to hundreds of companies.

**Background** (§5):
- Real text used: CGI art. 269-2 d, when VAT on purchases from other EU countries becomes due. From the text and the data contract alone, the AI produced a test sheet, executable code and 12 test cases in 2 min 12 s.
- The code was accepted without change by the team. It found an anomaly from the blind test (C01, −7,700 €) at the exact amount, where our own engine had a wrong amount, and it did not fall into the trap that had caused a false alarm.
- Then 10 more real rules (e-invoicing fines, timing of VAT on services, the art. 208 deadline, gift threshold, late-payment interest, reverse-charge fine, EU supplies, FEC fine), with test cases frozen before the AI wrote anything: 10 of 10 rules, 44 of 44 cases.
- Nothing ships without a double sign-off: the lawyer validates the rule and its legal basis, a data analyst validates the code.
- Limit, if asked: the rules were summarised and the cases written by us, not by a lawyer. Doing it with lawyers is the first next step.

**Don't say:** "the AI writes the law" or "no human in the loop".

### Slide 5 · Tested on our data, then blind — Paul-Élie (3:00–3:35)
**Say:** What you just saw runs. On our own test set, Mouse finds all fifteen anomalies with no false alarm; a classic review misses seven. But we wrote that set ourselves. So we froze the engine and had independent AI agents write blind tests, with no access to our code. First version: four out of ten. We fixed every miss, froze it again: nine out of twelve on a new blind test.

**The point:** it is real and measured honestly. We say ourselves that 15/15 on our own data proves little, which is why we ran blind tests we did not write.

**Background** (§8, §9):
- Reference set: 15 injected anomalies and more than 190 legitimate traps. Mouse finds 15/15 with 0 false alarms in about a second. The classic review (books against VAT returns, without the e-invoices) misses 7 of them.
- Without our VAT rules (timing, supplier coverage, later corrections, voluntary non-deduction): 154 false alarms. That shows the rules matter, not just the reconciliation.
- Blind tests: the engine is frozen first (SHA-256 fingerprint); then an independent AI agent, with no access to the code, the tests or the project document, designs anomalies and traps. Strict scoring: a detection counts only at the exact amount.
- V0: 4 of 10. Every miss was analysed: 6 fixes and 3 new tests gave V0.1, frozen again. New blind test, new agent: 9 of 12, precision 82 % (95 % confidence interval 59–94 %).
- Formats: 2,609 e-invoices valid against UBL 2.1 and the European EN 16931 rules; the FEC passes the DGFiP's official tester.

**Don't say:** "100 % accuracy" or "tested by independent reviewers" (they were independent AI agents, say so).

### Slide 6 · Value — Bryan (3:35–4:00)
**Say:** For the client, a 12,500-euro Check returns about 2.8 times its price on Acme. For KPMG, subscriptions from 15 to 70 thousand euros a year, around 80 percent gross margin, and break-even in year two. And the asset a software vendor can't copy: a VAT test library signed by KPMG lawyers.

**The point:** it pays for the client and for KPMG, and the lasting advantage is the lawyers' test library, not the software.

**Background** (§10):
- Offer: Mouse Check, a one-off review of a financial year (10–15 k€, 12,500 € used in the case); Mouse Readiness, a subscription priced by number of French VAT numbers (15, 40 or 70 k€ a year).
- Client value on Acme, conservative: 34,594 € (9,090 € VAT recovered, 14,845 € interest avoided by correcting at about 3 months instead of about 24, about 10,660 € of finance team time). The Check alone returns 2.8 times its price; Check plus first-year subscription 1.3 times.
- KPMG: build 657 k€; library upkeep about 210 k€ a year; gross margin 79–84 % depending on lawyer review time; cumulative result −544 k€ in year 1, +655 k€ in year 2 (break-even), +4.1 M€ in year 3 (central case: 15, 60, then 150 subscribers).
- Stop criteria: fewer than 70 % of findings judged relevant in the beta, review over 20 minutes per finding, or fewer than 2 paying pilots.
- A vendor can copy an interface, not a team of lawyers' audit practice.

**Don't say:** "we guarantee savings" or "fees as a percentage of VAT recovered" (contingency fees are banned).

### Slide 7 · What Mouse will never do — Julien (4:00–4:20)
**Say:** Mouse will never train on client data, never predict an audit or call a company compliant, and never qualify a gap without a KPMG lawyer. And it's not sold to public-interest entities audited by KPMG.

**The point:** the limits are design choices that protect the client and KPMG. They answer the jury's ethics questions before they are asked.

**Background** (§6, §14):
- Data: models only learn from public or purchased data. Client data is used only to run that client's checks, in its own partition.
- No audit probability, no "low risk" or "compliant" label: Mouse lists the tests run, their results and what is not covered.
- Every legal qualification is a lawyer's opinion.
- Independence: Mouse is a tax service under art. 5 of Regulation 537/2014. KPMG-audited public-interest entities are excluded; for other audited clients, prior approval by Risk Management. Priority target: companies not audited by KPMG.
- Every gap is settled through a route the law provides: voluntary correction (right to make mistakes), later return, ruling, documentation, tax compliance review.

**Don't say:** anything that sounds like helping a company avoid an audit. Mouse is about compliance and preparation.

### Slide 8 · Our ask and next steps — Julien (4:20–4:40)
**Say:** Our ask: a beta with three of your e-invoicing clients from the second quarter of 2027, starting with your lawyers reviewing our test sheets. It all runs, and it's on our GitHub. Mouse: audit-ready by design. Thank you.

**The point:** a concrete, small next step the sponsor can say yes to, and proof that the work is real.

**Background** (§16, §17):
- Roadmap: proof of concept Q1 2027 (recall ≥ 90 %, exact citations ≥ 95 %, review ≤ 10 minutes per finding), beta Q2–Q3 2027 with 3 e-invoicing clients not audited by KPMG (≥ 70 % of findings judged relevant), Digital Gateway Q4 2027, then other taxes and the KPMG network in 2028.
- Next steps on the slide: lawyers review and sign the 11 test sheets; time a real manual VAT review with the team; 3 to 5 interviews with client finance teams; 300 real expense labels tagged by two lawyers; the law-to-test chain on 10 raw legal texts with cases written by lawyers; engine V0.2 and a new blind test.
- The repository: github.com/Arracheur2Bonnet/mouse. `python prototype/run.py evaluate` runs the reference test in about a second.

### Slide 9 · Thank you — Questions?
Stay on this slide for the Q&A. Jump to the appendix only when a question calls for it.

**If you run long in rehearsal:** cut the last sentence of slide 6 (the test library), then "starting with your lawyers reviewing our test sheets" on slide 8. Never cut the video.

**Three numbers to remember:** 9 of 12 on the blind test · a Check worth about 2.8 times its price · KPMG break-even in year 2.

---

## Who answers what in the Q&A

- **VAT, tax law, how gaps are corrected:** Nawfel
- **AI, data, how the prototype was evaluated:** Paul-Élie
- **Business case, offer, market:** Bryan
- **Ethics, independence, GDPR, AI Act:** Julien
- **Digital Gateway integration, data chain:** Mizaan
- **Demo and product:** Alexandre

---

## Likely questions (answer in about 20 seconds, then show the slide)

### Tax and legal

**"My team already does FEC reviews and audit support. What do you add?"**
We start from your tests and make them run continuously, on the e-invoicing flows, for every client concerned, with dated law and the lawyer's opinion. It is a recurring product built from your existing offer. → *A1*

**"How do you handle when VAT on services becomes due?"**
Goods at delivery, services at payment unless the supplier opted for invoicing. We read payments from e-reporting and the matching in the FEC. Without that data, the gap is "not verifiable" and is not shown. Without this rule, 10 more false alarms. → *A2*

**"What about SMEs still on paper until 2027?"**
A coverage filter per supplier: their purchases are taken from the FEC. Without it, 142 false alarms. → *A2*

**"Doesn't your tool help companies dodge the tax authority?"**
No. We recalculate what the administration can already recalculate, and each gap is settled through a route the law provides: correction, ruling, or the ECF tax review. → *project document §14*

**"Can the report be seized?"**
The client only sees data gaps. The qualification is a lawyer's opinion. The log keeps statuses only. Knowing without acting is exactly what the tool prevents. → *A8*

**"Are the articles up to date, including the new CIBS code?"**
The sheets already cite the CGI for 2026 and the CIBS for 2027, from the official concordance table. In the target version (not built in V0), legal search uses a dated corpus and checks every citation automatically. → *A4*

**"What if the client is reassessed anyway?"**
Mouse never says "compliant". The opinion covers a stated scope, under professional liability insurance. → *A8*

**"Can you sell it to audit clients?"**
Not to public-interest entities audited by KPMG (Regulation 537/2014, art. 5). For others, an independence check before subscription. → *A8*

### AI and evaluation

**"Without labels, what do you measure?"**
Nothing predictive: data gaps. It is a measurable expert system: recall and precision on 15 injected anomalies, 25 generated datasets, and blind tests written after the code was frozen. → *A3*

**"Isn't your 100 % circular?"**
Yes, on our own test set, and we say so. That is why we froze the engine and had two blind tests written by independent AI agents with no access to our code: V0 found 4 of 10; after fixes and a new freeze, V0.1 found 9 of 12 with 82 % precision. Remaining misses are listed. The real measure will be relevance judged by lawyers in the beta, target 70 % or more. → *A3*

**"Where exactly is the AI?"**
Where rules fail: messy expense labels, dated legal sources, document drafts, turning a legal text into a test. All reconciliation is deterministic. On expense labels, keywords reach 37 % recall and the LLM 100 % on our set; on an independent set, 17 % and 97 %. Next: 300 real labels tagged by two lawyers. → *A5*

**"Have you actually done the law-to-test chain?"**
Yes, on a real text: when VAT on EU purchases becomes due (CGI art. 269-2 d). Test drafted in 2 minutes, accepted unchanged, and it found to the euro an anomaly our engine had wrong, with no false alarm. Then 10 more real rules with cases frozen beforehand: 10 of 10, 44 of 44 cases. Limit: we wrote the rules and cases, not a lawyer; that is the exit criterion of the proof of concept. → *report §5 ter*

### Business

**"How much does one analysis cost?"**
V0 uses no LLM. Target: under 2 € per VAT return (to be measured in the proof of concept), plus about 20 minutes of lawyer time per return and 3 hours of opinion per client per quarter. Gross margin 79 to 84 % depending on review time. → *A6*

**"Who maintains the rules, and at what cost?"**
One lawyer in charge per tax, a review at each finance act, a double signature by a lawyer and a data analyst: about 210 k€ a year. → *A6*

**"When would you stop?"**
If fewer than 70 % of gaps are judged relevant in the beta, if review takes more than 20 minutes per gap, or if fewer than 2 pilot clients will pay. → *A6*

**"Why not a software vendor?"**
A vendor can copy the interface, not a test library written and signed by lawyers. → *slide 6*

### Data and product

**"What really exists?"**
The engine and its 11 tests run. Data is fictitious but in real formats. The platform connector and the lawyer screen are scripted. → *A3*

**"What data contract do you need?"**
FEC, e-invoices, e-reporting, VAT returns and the platform directory: fields, matching keys and quality rules fit on one page. The e-invoice flow exists in the real format: 2,609 invoices in UBL 2.1, valid against the official schema and the EN 16931 rules, read back identically, same findings. → *A7*

**"How do you trace a gap back to its source?"**
Each gap carries its documents, entry number, validation date, the VAT return line, the rule and its version. → *A3*

---

## Technical plan B
- The PDF (`slides/Mouse-slides.pdf`) if the browser fails.
- The demo video as a separate MP4 next to the deck, if it does not play inside the slide.
- The prototype can be run live during the Q&A: `python prototype/run.py evaluate` takes about one second, with no setup.

## Rehearsals
Time three full runs and note who runs over and what you cut.
