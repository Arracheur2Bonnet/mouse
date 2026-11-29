> English translation of the frozen file `ENONCES.md` (French original, the exact text given to the LLM; its SHA-256 is recorded in `GEL-CAS.txt`).

# Ten real tax rules to translate into Python functions

Texts summarised from the verified primary sources (Légifrance, version in force in 2026). Amounts in **euro cents** (integers) unless stated otherwise. Dates: `datetime.date`. Periods: string `"AAAA-MM"` (YYYY-MM).

Write all the functions in a single file `regles.py`, standard library only, with exactly these names and signatures.

1. **`amende_facture_hors_plateforme(nb_factures, premiere_infraction, regularisee)`** → int (cents).
   CGI art. 1737 III: failure to issue an invoice in electronic form (via a plateforme agréée, i.e. an approved e-invoicing platform) is penalised by a fine of **50 € per invoice**, up to **15 000 € per calendar year**. CGI art. 1737 V: the fine does not apply to a **first offence** in the calendar year and the three previous years, when the offence has been **remedied spontaneously or within thirty days** of a first request from the tax authority. `premiere_infraction` and `regularisee` are booleans.
2. **`amende_ereporting(nb_transmissions, premiere_infraction, regularisee)`** → int (cents).
   CGI art. 1788 D: failure to transmit e-reporting data is penalised by a fine of **500 € per transmission**, up to **15 000 € per calendar year**. Same exemption as above for a first offence that has been corrected.
3. **`periode_exigibilite_service(date_facture, date_encaissement, option_debits)`** → str or None.
   CGI art. 269-2 c: for supplies of services, the tax becomes due (exigibilité) **on receipt** of down payments, of the price or of the consideration; at the **option** of the person liable, **on the basis of débits** (that is, at the invoice date). Returns the period in which the tax becomes due; `None` if the tax is not yet due (no payment received and no option).
4. **`date_limite_imputation(annee_omission)`** → `datetime.date`.
   CGI annex II art. 208: an omitted deduction may be included in later returns filed **before 31 December of the second year following the year of the omission**. Returns the deadline (the relevant 31 December).
5. **`cadeau_deductible(valeur_ttc_par_beneficiaire_par_an)`** → bool.
   CGI annex II art. 206 IV-2 3° and annex IV art. 28-00 A: VAT on goods given away without consideration is not deductible, except for goods of **very low value**, that is, with a unit value **not exceeding 73 € including VAT** per year and per recipient. Argument in cents.
6. **`interet_retard(droits, nb_mois, rectification_spontanee)`** → int (cents, rounded to the nearest cent).
   CGI art. 1727: late-payment interest is **0,20 % per month**. Art. 1727 V: the amount is **reduced by 50 %** when an amended return is filed spontaneously together with payment of the tax (the conditions are assumed to be met when `rectification_spontanee` is true).
7. **`interet_retard_regularisation_controle(droits, nb_mois)`** → int (cents, rounded to the nearest cent).
   LPF art. L.62: for a correction made during a tax audit (conditions assumed to be met), the amount of late-payment interest is **reduced by 30 %**.
8. **`amende_autoliquidation(tva_autoliquidable, coefficient_deduction)`** → int (cents, rounded to the nearest cent).
   CGI art. 1788 A-4: when the tax due was not shown on the return although the person liable was entitled to deduct it, a fine equal to **5 % of the deductible amount** applies. `coefficient_deduction` is a number between 0 and 1 (share of the VAT that is deductible).
9. **`lic_exoneree(numero_tva_valide, etat_recapitulatif_complet)`** → bool.
   CGI art. 262 ter I: an intra-EU supply (LIC) is exempt if the buyer is identified for VAT in another Member State and has provided a **valid number**. The exemption is **lost** if the EC sales list (état récapitulatif) has not been filed or is **incomplete** (unless justified, ignored here).
10. **`amende_fec_non_conforme(droits_rappeles)`** → int (cents).
    CGI art. 1729 D: failure to present the accounts in a compliant electronic form leads to a fine of **5 000 €** or, in the event of a reassessment and if the amount is higher, a **10 % surcharge** on the tax assessed. Returns the higher of the two.
