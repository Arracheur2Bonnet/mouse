### Mini-evaluation on 10 real tax rules (cases frozen before generation)

**Protocol** (`law_to_test/eval10/`)
1. The team summarises 10 rules from the verified primary sources (`ENONCES.md`):
   - e-invoicing and e-reporting fines (CGI 1737 III and V, 1788 D);
   - exigibilité (when VAT becomes due) for services (269-2 c);
   - time limit for booking a deduction (annex II art. 208);
   - gift threshold (73 € including VAT);
   - late-payment interest and its reductions (1727, 1727 V, LPF L.62);
   - autoliquidation (reverse charge / self-assessment) fine (1788 A-4);
   - exemption of intra-EU supplies (LIC) (262 ter I);
   - FEC (standard accounting entries file) fine (1729 D).
2. The team writes **44 expected cases** and **freezes them with a SHA-256 hash** before any generation (`GEL-CAS.txt`, 29/11/2026 13:02 UTC).
3. An LLM agent (Claude), which saw only the statements, writes the 10 functions **in about 1 minute**.

**Result**: **10 rules out of 10 fully correct, 44 cases out of 44** (`python cas_attendus.py proposition/regles.py`). No rule to modify or reject.

**Uncertainties flagged by the AI itself** (relevant, for the lawyer to decide):
- option débits (option to account for VAT on invoicing) when a down payment is received before the invoice;
- combining the art. 1727 V reduction with the L.62 reduction;
- caps per calendar year when the invoices span several years.

**Limitations, to be read with the result**
- The statements were **summarised by the team** from the texts: part of the interpretation was already done. These rules are also mostly arithmetic.
- The art. 269-2 d case (previous §), where the AI started from the text itself and produced a test on the data, is more demanding.
- Correctness is judged against cases written by the team, **not by a lawyer**.
- POC exit criterion: 10 **raw** texts, cases written by the responsible lawyer, dual sign-off.
