# Mouse — business case (computed)

> All values are computed by `business/business_case.py` from the prototype gaps (fictitious Acme data) and from **named assumptions** at the top of the script. The assumptions must be validated with the Indirect Tax team; none is presented as a fact. CA3 is the French VAT return; FEC is the statutory accounting entries file.

## 1. Value for the client: Acme (financial year 01/09/2026–31/08/2027)

The **tax due** is not a saving: it is owed in any case. The value comes from the VAT recovered, the interest avoided thanks to a quick correction, the time saved and, where relevant, the fines avoided.

| Anomaly | Nature | Amount |
|---|---|---|
| A01 Sales invoice (goods) missing from the CA3 | tax due | €1,830 |
| A03 Invoice issued in the flow, missing from the FEC and the CA3 | tax due | €4,300 |
| A08 Purchase entry with VAT deducted, supplier covered by e-invoicing, no electronic invoice | tax due | €2,550 |
| A10 40 output VAT entries for June 2027 posted after the CA3 was filed, not adjusted | tax due | €150,026 |
| A13 VAT deducted on staff accommodation | tax due | €840 |
| A14 VAT deducted on client gifts (per-recipient threshold to be checked) | tax due | €1,250 |
| A04 Deductible VAT for February 2027: CA3 higher than the FEC by €182,000 (deduction without a supporting document) | tax due | €182,000 |
| A05 Credit note received in the flow, neither booked nor adjusted | tax due | €1,880 |
| A12 Exempt intra-EU supplies to a VAT number that is invalid in VIES | tax due (if the exemption is challenged) | €8,773 |
| A02, A06, A07, A11 | **Recoverable VAT** (over-declaration, missed deductions) | **€9,090** |
| A09 | 5% fine on intra-EU acquisitions not self-assessed (CGI art. 1788 A-4 🔎), VAT neutral | €21,000 |
| A15 | deduction timing shift (interest only) | base €6,800 |

Tax due at stake: €353,449. Late-payment interest (0.20%/month): €16,966 if the gap is found in an audit after ~24 months (assumption), €2,121 if it is dealt with after ~3 months with Mouse.

| Value component | Amount |
|---|---|
| VAT recovered | €9,090 |
| Late-payment interest avoided | €14,845 |
| Finance team time saved (review and audit file, assumption) | €10,660 |
| **Prudent value (without fine)** | **€34,594** |
| High value (with the AIC fine avoided) | €55,594 |
| Price, year 1 (Check €12,500 + Readiness 1 VAT number €15,000) | €27,500 |
| **Value / price ratio, year 1 (Check + Readiness)** | **1.3** (prudent) · 2.0 (high) |
| **Ratio for the Check alone** (€12,500, which finds the gaps of the past financial year) | **2.8** (prudent) · 4.4 (high) |
| Readiness ratio in the following years, **if** a comparable volume of gaps recurs (assumption) | 2.3 (prudent) |

**Effect on the price.** With an entry tier at €25k, the first year came to €37,500 for a prudent value of €34,594 (ratio 0.9). The entry tier (1 VAT number) is therefore lowered to **€15,000**. Tiers kept: 1 number €15k · 2 to 5 numbers €40k · 6 to 10 numbers €70k · decreasing above that.

Honest reading: on Acme, the prudent value depends mostly on the interest avoided, so on the amount of tax due at stake and on how long it takes to find the gap. The ratio is not guaranteed: it rises with the size of the gaps and falls for a company whose books are already well kept. The Check is there precisely to measure it before the subscription.

## 2. KPMG profit and loss over 3 years

Assumptions: average basket €40k per subscriber (3 VAT numbers); lawyer time = review of findings + drafting of the quarterly consultation (3 h per client) + delivery of the Checks (10 h each); sales costs 10% of revenue; platform €150k/year; Check at €12.5k; lawyer review of 5 findings per entity per quarter; full cost of a lawyer hour from €180 to €250 (middle of the range); LLM and infrastructure ≤ €2 per return; support €1.5k per subscriber per year. All these values are assumptions.

**Build cost**

| Item | FTE | Months | Cost |
|---|---|---|---|
| POC: data engineers | 2 | 3 | €84,000 |
| POC: VAT lawyers (half-time) | 1 | 3 | €90,000 |
| Beta: data engineers | 2 | 6 | €168,000 |
| Beta: VAT lawyers (half-time) | 1 | 6 | €180,000 |
| Digital Gateway industrialisation (integration, security, DPIA) | 3 | 3 | €135,000 |
| **Total** | | | **€657,000** |

**Annual maintenance of the Library**

| Item | Annual cost |
|---|---|
| VAT lead lawyer (0.3 FTE) | €108,000 |
| Data analyst, double sign-off and non-regression (0.5 FTE) | €84,000 |
| Review of finance laws / BOFiP (40 lawyer hours × 2 per year) | €17,200 |
| **Total** | **€209,200** |

**Scenarios, review at 10 min per finding**

| Scenario | Year | Subscribers (end) | Revenue | Operating costs (lawyer, LLM, support) | Gross margin | Gross margin % | Result (after maintenance, sales, platform) | Cumulative after build |
|---|---|---|---|---|---|---|---|---|
| low | Y1 | 8 | €347,500 | €60,506 | €286,994 | 83% | -€106,956 | -€763,956 |
| low | Y2 | 30 | €1,072,500 | €178,567 | €893,933 | 83% | €427,483 | -€336,473 |
| low | Y3 | 70 | €2,500,000 | €409,227 | €2,090,773 | 84% | €1,481,573 | €1,145,101 |
| central | Y1 | 15 | €650,000 | €113,154 | €536,846 | 83% | €112,646 | -€544,354 |
| central | Y2 | 60 | €2,125,000 | €353,983 | €1,771,017 | 83% | €1,199,317 | €654,963 |
| central | Y3 | 150 | €5,200,000 | €849,963 | €4,350,037 | 84% | €3,470,837 | €4,125,800 |
| high | Y1 | 25 | €1,000,000 | €172,902 | €827,098 | 83% | €367,898 | -€289,102 |
| high | Y2 | 100 | €3,500,000 | €582,128 | €2,917,872 | 83% | €2,208,672 | €1,919,570 |
| high | Y3 | 250 | €8,500,000 | €1,385,230 | €7,114,770 | 84% | €5,905,570 | €7,825,140 |

**Scenarios, review at 20 min per finding**

| Scenario | Year | Subscribers (end) | Revenue | Operating costs (lawyer, LLM, support) | Gross margin | Gross margin % | Result (after maintenance, sales, platform) | Cumulative after build |
|---|---|---|---|---|---|---|---|---|
| low | Y1 | 8 | €347,500 | €71,793 | €275,707 | 79% | -€118,243 | -€775,243 |
| low | Y2 | 30 | €1,072,500 | €223,896 | €848,604 | 79% | €382,154 | -€393,089 |
| low | Y3 | 70 | €2,500,000 | €523,893 | €1,976,107 | 79% | €1,366,907 | €973,817 |
| central | Y1 | 15 | €650,000 | €134,295 | €515,705 | 79% | €91,505 | -€565,495 |
| central | Y2 | 60 | €2,125,000 | €443,567 | €1,681,433 | 79% | €1,109,733 | €544,238 |
| central | Y3 | 150 | €5,200,000 | €1,090,047 | €4,109,953 | 79% | €3,230,753 | €3,774,991 |
| high | Y1 | 25 | €1,000,000 | €206,943 | €793,057 | 79% | €333,857 | -€323,143 |
| high | Y2 | 100 | €3,500,000 | €730,837 | €2,769,163 | 79% | €2,059,963 | €1,736,820 |
| high | Y3 | 250 | €8,500,000 | €1,782,980 | €6,717,020 | 79% | €5,507,820 | €7,244,640 |

**Proposed stop criteria**:
- in the beta, less than 70% of findings judged relevant by the lawyer;
- a review time above 20 min per qualified finding;
- fewer than 2 pilot clients ready to pay.

## 3. Market, built in both directions

**Top-down** (named assumptions): 7,442 mid-sized companies (ETI) in France in 2023 (INSEE Focus no. 372), all required to issue electronic invoices since 01/09/2026 → about 85% not audited by the KPMG network (assumption) ≈ 6,300 → about 30% reachable by the Indirect Tax team and its partners (assumption) ≈ 1,900 addressable companies. Target for year 3: 150 subscribers, i.e. about 8% of the addressable companies.

**Bottom-up** (named assumptions): more than 100 clients supported on e-invoicing by the team → about 70% after the independence filter (assumption) ≈ 70 → 40% buy a Check (assumption) ≈ 28 Checks in year 1 → 50% move on to Readiness (assumption) ≈ 14 subscribers at the end of year 1, consistent with the 15 of the central scenario.

**Value for KPMG beyond subscriptions** (assumption): about 40 engagements per year of FEC review or audit assistance × 20 h saved × €250 rate = **about €200k of capacity freed per year**, which can be reassigned to other engagements. Not included in the profit and loss above.

