### "Law → test" chain run on a real text: exigibilité (when VAT becomes due) of intra-EU acquisitions (AIC) (CGI art. 269-2 d; CIBS art. L. 214-3)

**Protocol**
1. **Input**: the text of art. 269-2 d (version 2023–2026) and the data contract, nothing else. An LLM agent (Claude) saw neither the engine, nor the other sheets, nor the data.
2. **AI proposal**, produced in **2 min 12 s** (13:49:58 → 13:52:10): a complete test sheet with its uncertainties, an exigibilité function, a test on the data, and 12 unit cases that pass.
3. **Review** by the project team, not by a lawyer: to be redone by the responsible lawyer and a data analyst (dual sign-off). The code was **accepted without modification** and run on three datasets.

**Results**

| Dataset | Findings of the generated test | Reading |
|---|---|---|
| Reference | 5 months at −84 000 € (Sept. 2026, Dec. 2026, March, June and August 2027) | These are exactly the 5 AIC not self-assessed (autoliquidation, reverse charge) in anomaly A09. No false alerts. |
| Blind no. 2, base | the same 5 months | Base anomaly A09. |
| Blind no. 2, data | the same + **May 2027: −7 700 €** | **C01 detected at the exact amount**, whereas V0.1 only flagged it with a wrong amount. **No false alert on trap P07** (AIC delivered in December, invoiced in January, declared in January: correct). This is precisely the trap that produced the ±8 237 € false alert in V0.1. |

**What the review leaves open** (for the lawyer to decide, flagged by the AI itself)
- Does an invoice dated **before** delivery make the tax due from the invoice date? The test uses delivery by default; the option is configurable.
- The "issue" of the invoice is approximated by the FEC (standard accounting entries file) `PieceDate`.
- The scope of the art. 1788 A-4 fine when the only issue is a shift of period.

**What this shows, and what it does not show**
- **Shown**: on a real text, the AI produces in a few minutes an executable test, correct on the cases tested, that fixes a measured weakness of the engine. The lawyer only has to decide the uncertainties the AI listed itself.
- **Not shown**: a success rate. This is **a single case** (n = 1). The target protocol, an exit criterion for the POC, covers 10 real, past changes to legal texts, with cases written **before** generation, and publishes the share of tests accepted, modified or rejected.
- The test is **not integrated** into the frozen V0.1 engine, so as not to distort the blind measurement. It goes into V0.2.
