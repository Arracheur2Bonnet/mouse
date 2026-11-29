# Mouse — pitch (5 minutes + Q&A)

Deck: `slides/index.html` (present in full screen with **F**; **N** shows the speaker notes and a timer). PDF copy: `slides/Mouse-slides.pdf`.

We present **11 slides**, then slide 12 ("Thank you — Questions?"). The appendix (A1 to A8) comes after it and is only opened if a juror asks; its index slide is clickable.

Five people speak, with four hand-overs. **Mizaan** runs the clicker and takes data questions in the Q&A. The split is a proposal: change speakers freely, the text does not depend on it.

Script: 547 words, about 4 min 15 at a normal speaking pace, which leaves about 25 seconds for the demo pauses.

---

## Script

### Slide 1 · Mouse — Nawfel (0:00–0:05)
Good morning. We're Team 01, and this is Mouse.

### Slide 2 · The administration receives your invoices — Nawfel (0:05–0:35)
Since September, large and mid-sized French companies send their invoices through approved platforms, and every company receives them that way. So the tax administration now sees VAT data almost in real time. And it already uses data to choose its targets: in 2024, fifty-six percent of company tax audits were selected with AI and data-mining. Yet most companies still check their VAT once a year, by hand.

### Slide 3 · Mouse rebuilds the VAT return — Nawfel (0:35–1:05)
Our insight: you don't need to guess the administration's algorithm. From your own e-invoices, you can rebuild the VAT return the administration can rebuild, and compare it with what you filed and what you booked. That's Mouse, a module for KPMG Digital Gateway. It anticipates the gaps, explains each one, and a KPMG lawyer signs the fix.

### Slide 4 · Demo: February — Alexandre (1:05–1:30)
Let's look at Acme: a fictitious company, but files in the real formats. Mouse rebuilds the deductible VAT for every month. In February, the filed return deducts 182,000 euros more than the invoices and the books support. Every other bar is a known anomaly, traced to its invoices.

### Slide 5 · Demo: client and lawyer — Alexandre (1:30–1:50)
The client only sees the data gap: no legal label, no risk score. One click, and the lawyer sees the rule, the sources and the legal basis, and qualifies it. That part is a privileged legal opinion.

### Slide 6 · Demo: three findings — Alexandre (1:50–2:10)
Over one year at Acme: 182,000 euros to repay, 2.1 million of EU purchases never self-assessed, and 9,090 euros of VAT Acme can get back. Each gap keeps a status until it's fixed.

### Slide 7 · Demo: law to test — Alexandre (2:10–2:35)
When the law changes, the AI drafts the new test. We tried it on a real VAT rule: two minutes, and it caught, to the euro, an anomaly our own engine had got wrong. A lawyer and a data analyst sign it before it runs. We repeated it on ten more rules: ten out of ten.

### Slide 8 · Tested on our data, then blind — Paul-Élie (2:35–3:15)
The prototype runs. On our own test set, it finds all fifteen anomalies, with no false alarm. A classic review, books against returns, misses seven. Without our VAT rules, you'd get 154 false alarms. But we wrote that test set ourselves. So we froze the engine and had independent AI agents write blind tests, with no access to our code. First version: four out of ten. We analysed every miss, fixed the engine, froze it again, and a new blind test gave nine out of twelve.

### Slide 9 · Value — Bryan (3:15–3:45)
For the client, a Check costs 12,500 euros. On Acme, it returns about 2.8 times its price: VAT recovered, interest avoided, time saved. For KPMG, subscriptions from 15 to 70 thousand euros a year, a gross margin around 80 percent, and break-even in year two. And what a software vendor can't copy: a VAT test library signed by KPMG lawyers.

### Slide 10 · What Mouse will never do — Julien (3:45–4:10)
Three things Mouse will never do. Train on client data. Predict an audit, or call a company compliant: it shows what was tested, and what wasn't. And qualify a gap without a KPMG lawyer. It's also never sold to public-interest entities audited by KPMG.

### Slide 11 · Our ask and next steps — Julien (4:10–4:35)
Our ask: a beta with three of your e-invoicing clients, from the second quarter of 2027. Before that, your lawyers review our test sheets, and we time a real VAT review with your team. Everything we showed runs, and it's all on our GitHub. Mouse: audit-ready by design. Thank you.

### Slide 12 · Thank you — Questions?
Stay on this slide for the Q&A. Jump to the appendix only when a question calls for it.

**If you run long in rehearsal:** cut "We repeated it on ten more rules" (slide 7), then the last sentence of slide 9.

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
A vendor can copy the interface, not a test library written and signed by lawyers. → *slide 9*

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
- The prototype can be run live during the Q&A: `python prototype/run.py evaluate` takes about one second, with no setup.

## Rehearsals
Time three full runs and note who runs over and what you cut.
