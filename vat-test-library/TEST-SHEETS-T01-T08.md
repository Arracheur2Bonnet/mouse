# VAT test library — V0 sheets (rules `2027.01-v0`)

> These sheets map one to one to the prototype tests (`prototype/engine.py`). They were written by the project team from the legal texts; **they must be reviewed and signed by a VAT lawyer** (dual sign-off, see MOUSE-project.md §5) before any client use. 🔎 = reference to be confirmed, in particular the mapping to the CIBS (new French tax code for goods and services).
>
> Legal bases: CGI for chargeable events up to 31/12/2026; CIBS from 01/01/2027 (ordonnance n° 2025-1247). CIBS article numbers still need to be read in the official concordance table. Unit: one monthly CA3 return (CA3 = monthly VAT return; one VAT number × one period).
>
> **Common principle.** The test publishes a **data discrepancy** (amount, documents, period), **without legal qualification**. The "possible qualifications" and "correction route" sections guide the lawyer's review; they are never shown to the client as they are.

---

## T01 — Mirror CA3: output VAT (flows ↔ CA3 ↔ FEC)

- **Purpose.** From the e-invoices issued, recalculate the output VAT that becomes due each month, then reconcile it with the filed CA3 and with the FEC (standard accounting entries file).
- **Data.**
  - `einvoicing.csv` (`EMISE` invoices): `date`, `nature`, `tva`, `option_debits`, `lifecycle_status`;
  - `ereporting_paiements.csv`: `date_paiement`;
  - FEC: accounts `445710`, lettrage (matching of invoices and payments) on `411000` (`DateLet`);
  - `ca3.csv`: `tva_collectee`; `ca3_regul.csv`.
- **Algorithm.**
  1. For each invoice issued, the month of exigibilité (when VAT becomes due) is:
     - for goods, or for services under the option débits (option to account for VAT on invoicing): the invoice month;
     - for other services: the month of receipt of payment (e-reporting, or failing that the FEC lettrage date);
     - with no payment data at all: "cannot be checked".
  2. Mirror(m) = Σ VAT due in m.
  3. Declared(m) = CA3(m) + corrections declared later for m.
  4. FEC(m) = credit balance of `445710` on entries dated m.
  5. Finding if |mirror − declared| > 1 € or |FEC − declared| > 1 €.
  6. If the discrepancy is smaller than the VAT whose payment date is unknown, and the FEC matches the CA3, the finding is "exigibilité cannot be checked" and is **not published**.
- **Publication threshold.** 1 €. Threshold for escalation to the lawyer: to be set by the team (proposal: 50 k€).
- **What the client sees.** "Output VAT for [month]: CA3 declared [x] €, recalculated from your flows [y] €, FEC [z] €. Candidate documents: [flow invoices missing from the FEC]; [entries validated after filing]."
- **Possible qualifications (lawyer).**
  - Failure to declare: tax + late-payment interest.
  - Exigibilité timing difference: interest only.
  - Over-declaration: VAT recoverable.
  - Credit note issued but not booked against the return.
- **Legal basis.**
  - Exigibilité: CGI art. 269-2 a) for supplies of goods, c) for supplies of services (receipt of payment, unless the option for débits is taken).
  - Return: CGI art. 287.
  - Late-payment interest: CGI art. 1727.
  - 🔎 CIBS mapping.
- **Legal basis, periods from 2027 (CIBS).** CIBS art. L. 214-2 (ex-269-2 a), L. 214-6 and L. 214-9 (ex-269-2 c, option débits); return (ex-art. 287): number not found 🔎; art. 1727: stays in the CGI.
- **Correction route.**
  - Amended return or correction on a later CA3 (right to make mistakes, ESSOC law): 50 % reduction of late-payment interest for a spontaneous correction accompanied by payment (CGI art. 1727 V, subject to conditions); during a tax audit, interest is reduced to 70 % (LPF art. L.62).
- **Positive case** (reference dataset): A01 (omitted invoice, −1 830 €), A02 (credit note not booked, +916 €), A03 (invoice missing from the FEC), A10 (40 entries validated after filing, −150 026 €).
- **Negative case (trap)**: 12 + 8 entries validated after filing but **picked up in the following CA3** (corrections) → no finding. Services paid later, declared in the right month → no finding.
- **Known false positives and limitations.**
  - Without payment data for services, exigibilité cannot be checked.
  - B2C sales and exports (outside the flows) are not handled yet.
  - Reduced rates: the rate check is not done here.

## T02 — Mirror CA3: input VAT (flows ↔ CA3 ↔ FEC)

- **Purpose.** Recalculate deductible VAT for each month from the e-invoices received, from international e-reporting (autoliquidation, i.e. reverse charge / self-assessment) and, for suppliers not yet covered, from the FEC. Reconcile it with the CA3 and the FEC.
- **Data.**
  - `einvoicing.csv` (`RECUE` invoices); `ereporting_international.csv` (`AIC`);
  - FEC: accounts `445660`, `445668`, lettrage on `401000`;
  - `annuaire.csv`; `ca3.csv`: `tva_deductible`.
- **Algorithm.**
  1. A received invoice booked **without** a deductible VAT line is excluded: the expense is booked including VAT (TTC), and the VAT is deliberately not deducted.
  2. Deduction month:
     - for goods, services under the option débits, or an invoice not booked: the invoice month;
     - for other services: the payment month (lettrage on `401`).
  3. Add the self-assessable VAT on intra-EU acquisitions (AIC) from e-reporting.
  4. Add the VAT deducted in the FEC for suppliers not covered (directory = 0).
  5. Finding if |mirror − declared| > 1 € or |FEC − declared| > 1 €.
- **What the client sees.** Same presentation as T01, with the share of purchases covered by the flows.
- **Possible qualifications.**
  - Deduction without a supporting document: tax.
  - Early deduction on services: interest.
  - Credit note received but not corrected: tax.
  - Omitted deduction: VAT recoverable.
  - AIC not self-assessed: see T05.
- **Legal basis.**
  - Right to deduct: CGI art. 271 I (it arises when the tax becomes due from the person liable for it, art. 271 I-2) and 271 II-1-a (holding an invoice).
  - Booking an omitted deduction: CGI annex II art. 208 (until 31 December of the 2nd year following the omission, **with a separate entry**).
  - Claim: LPF art. L.190 and R*196-1.
- **Legal basis, periods from 2027 (CIBS).** CIBS art. L. 222-2 and L. 222-3 (ex-271 I-2), L. 221-2 (ex-271 II-1), L. 214-6 (ex-269-2 c), L. 226-11 (ex-annex II art. 208, later returns) and L. 226-12 (time limit), according to the official concordance table. These regulatory articles become L. (legislative) articles: read the text on Légifrance before citing it orally.
- **Correction route.**
  - Repayment through a correction on the CA3 (tax + interest).
  - Booking the omitted VAT on a later CA3.
  - Out of time: claim.
- **Positive case**: A04 (CA3 > FEC by 182 000 € in February 2027), A05 (credit note received, not corrected), A06 and A07 (received invoices not booked: VAT recoverable), A08, A11, A15 (deduction at invoice date for a service paid two months later).
- **Negative case**:
  - 140 paper invoices from SMEs not covered, taken from the FEC, trigger nothing (coverage filter);
  - two expenses booked including VAT (hotel, gifts) trigger nothing (deduction choice).
- **Known false positives and limitations.**
  - Incomplete coverage directory: risk of false "purchase without e-invoice" findings.
  - Partially taxable persons (deduction coefficient) are not handled in V0.
  - Limitation on AIC: exigibilité of AIC follows art. 269-2 d (the 15th of the month following the chargeable event, or the invoice date if earlier); V0 uses the invoice month.

## T03 — Flow invoice with no accounting entry

- **Purpose.** Every e-invoice issued or received must have an entry (`VT` / `AC`) with the same `PieceRef`.
- **Algorithm.** Flow invoice missing from the FEC documents in the expected journal → finding, with the invoice VAT.
- **What the client sees.** "Invoice [no.] of [date], [issued/received], VAT [x] €, with no accounting entry."
- **Possible qualifications.**
  - Issued: sale neither recorded nor declared (tax, evidential value of the accounts).
  - Received: forgotten deduction (VAT recoverable) or disputed invoice.
  - Credit note received and not booked: deduction to be repaid.
- **Legal basis.**
  - Invoicing obligation: CGI art. 289; e-invoicing: CGI art. 289 bis 🔎.
  - Deduction: CGI art. 271; accounting: C. com. (Commercial Code) art. L.123-12 et seq.
- **Legal basis, periods from 2027 (CIBS).** CIBS art. L. 216-36 and L. 216-37 (ex-289 bis), L. 221-2 (ex-271).
- **Correction route.** Book the entry, then correct the CA3 (see T01/T02).
- **Positive case**: A03, A05, A06, A07.
- **Negative case**: flow invoices that are correctly booked (more than 2 500) trigger nothing.
- **Limitations.** Matching by invoice number assumes a reliable `PieceRef`. A V1 will add approximate matching (amount, date, counterparty).

## T04 — Purchase entry with VAT deducted, without an e-invoice (covered supplier)

- **Purpose.** A purchase entry with VAT deducted, from a supplier that already issues e-invoices, must match a flow invoice.
- **Algorithm.** `AC` entry with a `445660` or `445668` line, supplier in the directory with `emet = 1`, `PieceRef` missing from the received invoices → finding.
- **Possible qualifications.**
  - Paper invoice from a supplier subject to the obligation (value of the document to be assessed).
  - Invoice from another supplier.
  - Entry without a supporting document: deduction to be repaid.
- **Legal basis.**
  - CGI art. 271 II-1-a (deduction requires a compliant invoice).
  - CGI art. 289 bis (e-invoicing obligation); the issuer is liable to the fine in art. 1737 III (50 € per invoice, capped at 15 000 € per year); the effect on the recipient's right to deduct is for the lawyer's review.
- **Legal basis, periods from 2027 (CIBS).** CIBS art. L. 221-2 (ex-271 II-1), L. 216-36 (ex-289 bis); art. 1737: stays in the CGI.
- **Correction route.** Obtain the e-invoice, or repay the VAT deducted.
- **Positive case**: A08.
- **Negative case**: the 140 paper invoices from SMEs **not covered before 01/09/2027** trigger nothing. Without the coverage filter: 142 false positives (report, ablation).
- **Limitations.** Depends on the quality of the directory. Foreign suppliers are excluded (see T05).

## T05 — Intra-EU acquisition without autoliquidation

- **Purpose.** Each intra-EU acquisition (AIC) declared in e-reporting must be self-assessed in the FEC (account `445200`) and therefore in the CA3.
- **Algorithm.** AIC in `ereporting_international.csv` with no `445200` line on the document or on `AL` + document → finding, with the net amount (excluding VAT) and the self-assessable VAT.
- **Possible qualifications.** If the VAT was fully deductible, the transaction is neutral in terms of tax, but a **fine of 5 % of the VAT not self-assessed** applies. Otherwise: tax + interest.
- **Legal basis.**
  - AIC: CGI art. 256 bis.
  - Fine: CGI art. 1788 A-4 (5 % of the deductible VAT not self-assessed).
  - Exigibilité specific to AIC: the 15th of the month following the chargeable event, or the invoice date if earlier (CGI art. 269-2 d).
- **Legal basis, periods from 2027 (CIBS).** CIBS art. L. 211-5 (ex-256 bis I 1°), L. 214-3 (ex-269-2 d), L. 218-2 (ex-art. 1695, with no separate entry for II); art. 1788 A: stays in the CGI.
- **Correction route.** Self-assessment on the correcting CA3 (output and input); request for a reduction of the fine depending on the context.
- **Positive case**: A09 (5 acquisitions, 2,1 M€ excluding VAT, 420 000 € of VAT; theoretical fine 21 000 €).
- **Negative case**: 35 AIC correctly self-assessed trigger nothing.
- **Limitations.** Import self-assessment (CGI art. 1695 II until 31/12/2026, then CIBS; reconciliation with customs data) is not covered yet: sheet to be added.

## T06 — VAT entries validated after the CA3 was filed, not corrected

- **Purpose.** Find VAT entries for a period that were validated after the CA3 for that period was filed and were **not picked up** in a correction.
- **Algorithm.**
  1. `445710` and `445660` lines whose `ValidDate` is later than the filing date of the CA3 for the month of `EcritureDate`.
  2. Sum by period and box, minus the corrections declared for that period (`ca3_regul.csv`).
  3. Remainder > 1 € → finding, with the list of entries (`EcritureNum`, `ValidDate`).
- **Possible qualifications.**
  - Failure to declare.
  - Forgotten deduction.
  - A simple correcting entry already dealt with in another way (to be documented).
- **Legal basis.** CGI art. 287; evidential value of the accounts (C. com. art. L.123-12 et seq.).
- **Legal basis, periods from 2027 (CIBS).** Return (ex-art. 287): number not found 🔎; Commercial Code unchanged.
- **Correction route.** Correction on the following CA3, or amended return.
- **Positive case**: A10 (40 entries, 150 026 € of output VAT), A11.
- **Negative case**: 20 late entries **corrected** on the following CA3 trigger nothing. Without taking corrections into account: 4 false positives (ablation).
- **Limitations.** The filing date is the one in `ca3.csv`. Corrections are aggregated by period and box, not by entry.

## T07 — Exempt intra-EU supply to an invalid VAT number

- **Purpose.** The exemption of an intra-EU supply (LIC) requires the buyer to be identified for VAT in another Member State and to have provided its number.
- **Algorithm.** LIC in e-reporting whose `partner_vat` is invalid or unknown in VIES → finding, with the exempt net amount.
- **Possible qualifications.** Exemption challenged: French VAT due on the net amount. Or a wrong number to be corrected (proof of taxable-person status).
- **Legal basis.** CGI art. 262 ter I (substantive conditions, and provided the EC sales list is filed and complete); EC sales list (état récapitulatif): CGI art. 289 B.
- **Legal basis, periods from 2027 (CIBS).** CIBS art. L. 213-13 and L. 213-12 (ex-262 ter I), L. 216-46 (ex-289 B).
- **Correction route.** Obtain a valid number and proof; failing that, tax the supply and correct the CA3.
- **Positive case**: A12 (3 supplies to an invalid number).
- **Negative case**: 80 LIC to valid numbers trigger nothing.
- **Limitations.** VIES is simulated in the prototype; in production, a dated query to the VIES service and retention of the proof.

## T08 — VAT deducted on an expense excluded from the right to deduct (labels)

- **Purpose.** Find VAT deducted on excluded expenses: housing or accommodation, gifts above the threshold, passenger vehicles.
- **Algorithm.**
  - V0: rules on `EcritureLib` (accommodation, hotel, night; gift; passenger vehicle), **only if** the entry carries deducted VAT.
  - Target: LLM classification of labels, with an evaluation protocol (300 tagged labels; precision and recall compared with keywords).
- **Possible qualifications.**
  - Exclusion confirmed: repayment.
  - Deductible expense: re-invoiced accommodation, low-value gift under the per-recipient threshold, commercial vehicle.
- **Legal basis.** CGI annex II art. 206 IV-2 (exclusions) 🔎 paragraph numbering; threshold for very low-value gifts: 73 € including VAT per item, per year and per recipient (CGI annex IV art. 28-00 A).
- **Legal basis, periods from 2027 (CIBS).** CIBS art. L. 221-32 (ex-206 IV-2 1°, housing), L. 221-24 and L. 221-27 (ex-206 IV-2 3°, gifts and low value), L. 221-36 (ex-206 IV-2 6°, vehicles designed to carry people or for mixed use), L. 221-37 (ex-206 IV-2 7°, services relating to excluded goods: hire, maintenance, repair).
- **Correction route.** Repayment of the VAT wrongly deducted on a correcting CA3.
- **Positive case**: A13 (staff accommodation), A14 (client gifts).
- **Negative case**: a hotel and gifts booked including VAT (not deducted) trigger nothing.
- **Limitations.** Keywords are fragile with heterogeneous labels; this is exactly the LLM use case.

---

## Sheets to add (V1)

- Import self-assessment (CGI art. 1695 II; customs data ↔ CA3).
- EC sales list (CGI art. 289 B) ↔ CA3; EMEBI (EU trade-in-goods statistics survey) for cross-checking.
- Deduction coefficient and annual adjustments for partially taxable persons.
- Construction subcontracting (BTP) (CGI art. 283-2 nonies).
- Services from non-established providers (CGI art. 283-2).
- Mandatory particulars on e-invoices (new particulars under the reform 🔎).
- Penalties specific to e-invoicing and e-reporting: 50 € per invoice, capped at 15 000 € per year (CGI art. 1737 III); 500 € per transmission, capped at 15 000 € per year (CGI art. 1788 D); a first offence corrected within 30 days is not penalised.
- VAT and transfer pricing adjustments (CJEU, 4 Sept. 2025, Arcomet Towercranes, C-726/23; agreements read by Contract AI).
- Legal strand: payment terms (C. com. art. L.441-10, L.441-16); invoice particulars (art. L.441-9).
