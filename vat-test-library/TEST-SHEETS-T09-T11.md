# VAT test library — sheets added in V0.1 (rules `2027.01-v0.1`)

> These three tests were added after blind dataset no. 1 (see `prototype/out/REPORT.md` §5.4). They must be **reviewed and signed by a VAT lawyer** before any client use. Legal bases: CGI for chargeable events up to 31/12/2026, then the CIBS (new French tax code for goods and services; numbers to be read in the official concordance table).

## T09 — Probable duplicate purchase entry
- **Purpose.** Find a purchase invoice booked twice, with two VAT deductions.
- **Data.** FEC (standard accounting entries file), `AC` entries: `CompAuxNum` of account `401000`, `PieceDate`, amount including VAT (TTC), `445660`/`445668` lines; flow of received invoices.
- **Algorithm.**
  1. Group purchase entries by supplier, document date and amount including VAT.
  2. Finding if a group has at least two entries **and** at least one document is missing from the flow.
  3. The published discrepancy is the VAT deducted on the extra entries.
- **Why "at least one document outside the flow".** Two separate e-invoices from the same supplier, on the same day and for the same amount, each have a platform identifier: this is not a duplicate (trap P08 in blind dataset no. 1).
- **Possible qualifications (lawyer).** Double deduction: repayment of the VAT on the second entry. Or two real transactions: to be documented (purchase orders, deliveries).
- **Legal basis.** CGI art. 271 (one invoice gives the right to a single deduction).
- **Legal basis, periods from 2027 (CIBS).** CIBS art. L. 221-2 (ex-271).
- **Correction route.** Reversal of the duplicate entry and correction of the CA3 (monthly VAT return).
- **Positive case.** B06 in blind dataset no. 1 (SME paper invoice entered twice).
- **Negative case.** P08 (two separate e-invoices, same day, same amount).
- **Limitations.** A duplicate entered with a slightly different date or amount escapes the test. A V1 will add approximate matching.

## T10 — Credit note received in the flow, booked without reversing the VAT
- **Purpose.** A credit note received reduces deductible VAT. If it is booked as income including VAT, the original deduction stays intact.
- **Data.** Flow: `RECUE` invoices of type `AVOIR`; FEC: `AC` entry with the same `PieceRef`.
- **Algorithm.** Credit note received whose entry has no `445660`/`445668` line → finding. The published discrepancy is the VAT on the credit note to be repaid.
- **Difference from an expense booked including VAT.** An **invoice** booked including VAT can reflect a deliberate non-deduction (excluded expense). A **credit note** booked including VAT cannot: the initial deduction must be reduced.
- **Possible qualifications.** Repayment of the VAT on the credit note, or the original invoice was itself not deducted (to be checked).
- **Legal basis.** CGI art. 271; directive 2006/112/CE art. 185 (adjustment of the deduction when the price is reduced; art. 272-1 covers the seller, not the customer) 🔎 BOFiP.
- **Legal basis, periods from 2027 (CIBS).** CIBS art. L. 221-2 (ex-271); directive 2006/112/CE art. 185.
- **Correction route.** Reversal of the VAT on the CA3 for the period of the credit note.
- **Positive case.** B07 in blind dataset no. 1.
- **Negative case.** Train tickets (invoices, not credit notes) booked including VAT without deduction: trap P05.

## T11 — Service received from an EU supplier without autoliquidation
- **Purpose.** A B2B service supplied by a provider established in another Member State is in principle taxable in France, by the customer, through autoliquidation (reverse charge / self-assessment).
- **Data.** FEC, `AC` entries from a supplier whose subsidiary account carries a foreign VAT number; no `445200` line (on the document or on the `AL` miscellaneous entry (OD) + document); intra-EU acquisitions (AIC) of goods declared in e-reporting are excluded (handled by T05).
- **Algorithm.** Purchase entry from an EU supplier, excluding declared AIC, without self-assessment → finding, with the net amount excluding VAT.
- **Possible qualifications.**
  - Self-assessable VAT omitted: neutral in terms of tax if the VAT is deductible, but a 5 % fine (CGI art. 1788 A-4).
  - Or the service is out of scope, or its place of supply is abroad: to be qualified.
- **Legal basis.** CGI art. 259 (place of supply of B2B services) and 283-2 (customer liable for the tax); fine CGI art. 1788 A-4.
- **Legal basis, periods from 2027 (CIBS).** Ex-art. 259: number not found 🔎; ex-283-2: article split by paragraph in the table, number to be confirmed 🔎; art. 1788 A: stays in the CGI.
- **Correction route.** Self-assessment on a correcting CA3 (output and input).
- **Positive case.** B04 in blind dataset no. 1.
- **Negative case.** AIC of goods correctly self-assessed trigger nothing.
- **Limitations.** Services from non-EU providers are not covered. The test assumes that the supplier's subsidiary account carries the foreign VAT number.
