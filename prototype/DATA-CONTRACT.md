# Data contract — Mouse prototype V0

This document describes the input files read by the engine, their fields, the reconciliation keys and the quality rules. It does not describe the tests.

**Real / simulated.** The files have the shape of real data, but all their content is **fictitious**. The FEC (standard accounting entries file) follows the format of LPF art. A.47 A-1. The e-invoicing flows are simplified as CSV: in reality, they come from the plateforme agréée (approved e-invoicing platform) in Factur-X, UBL or CII (EN 16931 standard), and the **connector to the platform is simulated**.

Fictitious company: **ACME INDUSTRIE SAS**, SIREN 530000001. Financial year from 01/09/2026 to 31/08/2027, monthly CA3 (monthly VAT return). All amounts in the CSV files are in **euro cents** (integers). FEC amounts are in euros, with a decimal comma.

## 1. FEC — `530000001FEC20270831.txt`
- Format: 18 columns, tab separator, UTF-8, header on the first line.
- Columns: `JournalCode, JournalLib, EcritureNum, EcritureDate, CompteNum, CompteLib, CompAuxNum, CompAuxLib, PieceRef, PieceDate, EcritureLib, Debit, Credit, EcritureLet, DateLet, ValidDate, Montantdevise, Idevise`.
- Dates: `AAAAMMJJ` (YYYYMMDD). An entry (`JournalCode` + `EcritureNum`) is balanced.
- Journals:
  - `VT` sales, `AC` purchases, `BQ` bank, `OD` miscellaneous entries.
- Accounts used:
  - `411000` customers; subsidiary account `C` + SIREN, or `C` + VAT number for an EU customer;
  - `401000` suppliers; subsidiary account `F` + SIREN, or `F` + VAT number for an EU supplier;
  - `512000` bank;
  - `445710` output VAT;
  - `445740` output VAT awaiting receipt of payment; it moves to `445710` through an OD entry (`PieceRef` = `EXI` + invoice no.) when payment is received;
  - `445660` deductible VAT on goods and services (ABS);
  - `445668` deductible VAT awaiting payment; it moves to `445660` through an OD entry (`DED` + invoice no.) on payment;
  - `445200` intra-EU VAT due; autoliquidation (reverse charge / self-assessment) is booked as an OD entry (`AL` + invoice no.): debit `445660`, credit `445200`;
  - income `70xxxx`, expenses `60xxxx` to `62xxxx`.
- Lettrage (matching of invoices and payments): the payment (`BQ`, `PieceRef` = `REG` + invoice no.) is matched with the `411`/`401` line of the invoice (`EcritureLet` + `DateLet` = payment date).
- Invoice `PieceRef` = invoice number (`FVxxxxxxx` issued, `FAxxxxxxx` received).

## 2. E-invoicing flow — `einvoicing.csv` (separator `;`)
- Fields:
  - `invoice_id`;
  - `direction` (`EMISE` / `RECUE`);
  - `type` (`FACTURE` / `AVOIR`, credit note amounts are negative);
  - `date` (ISO);
  - `seller_id`, `seller_name`, `buyer_id`, `buyer_name`;
  - `nature` (`BIENS` / `SERVICES`);
  - `ht`, `rate_bp` (rate in basis points: 2000 = 20 %), `tva`;
  - `option_debits` (1 if the option to pay VAT on the basis of invoicing (débits) is shown on the invoice);
  - `lifecycle_status` (`DEPOSEE`, `ENCAISSEE`).
- Scope: **domestic B2B** invoices. Suppliers that do not yet issue e-invoices (SMEs before September 2027) are not included.

## 3. Payment e-reporting — `ereporting_paiements.csv`
- Fields: `invoice_id`, `date_paiement`, `montant_ttc`.
- Payments received for services invoiced by Acme. They may be missing for some invoices (incomplete transmission).

## 4. International e-reporting — `ereporting_international.csv`
- Fields:
  - `invoice_id`;
  - `flux` (`LIC` intra-EU supply, `AIC` intra-EU acquisition);
  - `date`, `partner_vat`, `country`, `ht`;
  - `tva_autoliquidable` (VAT to self-assess for an AIC, 0 for an LIC).

## 5. CA3 — `ca3.csv` and `ca3_regul.csv`
- `ca3.csv` (one line per month):
  - `periode` (AAAA-MM, i.e. YYYY-MM), `date_depot`;
  - `tva_collectee`: output VAT for the period, excluding self-assessment;
  - `aic_base`, `aic_tva`;
  - `lic_base`;
  - `tva_deductible`: total deductible VAT, including self-assessment.
- `ca3_regul.csv`: corrections declared on a later CA3. Fields: `declaree_dans`, `periode_concernee`, `rubrique` (`collectee` / `deductible`), `montant`.

## 6. Reference data
- `annuaire.csv`: `siren`, `raison_sociale`, `emet_factures_electroniques` (1/0). It shows whether a supplier already issues e-invoices (flow coverage).
- `vies.csv`: `vat_number`, `valid` (1/0). Simulated result of checking intra-EU VAT numbers.

## 7. Reconciliation keys
| From | To | Key |
|---|---|---|
| Flow (invoice) | FEC (`VT` / `AC` entry) | `invoice_id` = `PieceRef` |
| Payment e-reporting | Flow | `invoice_id` |
| International e-reporting | FEC | `invoice_id` = `PieceRef` (invoice) or `AL` + `invoice_id` (self-assessment) |
| FEC (VAT line) | CA3 | month of `EcritureDate` = `periode`; corrections via `periode_concernee` |
| FEC (supplier) | Directory | `CompAuxNum` without the `F` prefix = `siren` |

## 8. Quality rules applied at ingestion
- The FEC has 18 columns; dates are valid; each entry is balanced.
- Flow amounts are consistent: `tva` = `ht` × rate, rounded to the cent.
- A flow invoice with no entry, or an entry with no invoice, is a finding, not a rejection.
- A period with no CA3 causes that period to be rejected, with a warning.
- Raw files are read in the client's partition; no content is sent to a language model in V0.
