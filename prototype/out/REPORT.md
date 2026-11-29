# Mouse V0 — prototype evaluation report

> **Warning.** **Fictitious** data (Acme Industrie SAS). A recall measured on synthetic data **is not** a real-world performance: real performance is measured in the beta as the share of findings that the lawyer judges relevant (target ≥ 70%). The engine makes no legal qualification: it publishes **data gaps**.

> Terms kept in French: CA3 (monthly French VAT return), FEC (*fichier des écritures comptables*, the statutory accounting entries file), AIC / LIC (intra-EU acquisition / supply), OD (journal entry), CGI (French tax code), CIBS (new code of taxes on goods and services).

Rules version evaluated: `2027.01-v0.1`. Freeze register (`out/FREEZE-REGISTER.txt`): V0 `5d09eee65565218b…` (engine freeze: 2026-11-29T12:09:54Z, archived in `engine_v0.py`); V0.1 `901da1a3eebd8fba…` (V0.1 engine freeze: 2026-11-29T12:33:21Z, `engine.py`).

## 1. What is real, what is simulated

| Component | Status |
|---|---|
| Reconciliation engine (mirror CA3) and 11 tests | **Real**: code executed, results below |
| FEC (format of art. A.47 A-1 LPF) | Real in form, fictitious content; Test Compta Demat (official DGFiP checker, code unchanged, v1_00_06): structure "appears compliant" (« apparaît conforme »), 0 errors, 0 warnings (prototype/out/test-compta-demat/) |
| E-invoicing and e-reporting flows | Fictitious content; flow available as CSV and as **validated UBL 2.1 (OASIS schema and EN 16931 schematron)** (§2 bis); **approved-platform connector simulated** |
| VIES | Simulated (results file) |
| Classification of entry labels | Keyword rules in the engine; LLM **evaluated outside the engine** (§5 bis), not integrated |
| Dated legal RAG, lawyer screen, consultation, Mouse Dossier | Not built: scripted in the demo |
| Law → test chain | Run on real texts (§5 ter), reviewed by the team and not by a lawyer; integration into the engine in V0.2 |

## 2. Volumes and run times

- FEC: **14,618 lines** · e-invoicing flow: **2,609 invoices** · e-reporting: 281 payments, 123 international transactions · 12 CA3 returns.
- Loading: 0.13 s · run of the 11 tests: **0.05 s** (standard workstation, Python, no optimisation).
- LLM cost: **€0** in V0 (no call to a language model).

## 2 bis. Data chain in the real format: flow in UBL 2.1

- **2609 UBL 2.1 documents** generated from Acme's flow (51 credit notes as CreditNote, the others as Invoice).
- **Validation against the official OASIS UBL 2.1 schema**: 2609 valid out of 2609.
- **Read-back of the XML files**: 2609 documents out of 2609 identical, field by field, to the original flow.
- **Engine on the flow read back from UBL**: findings **identical** to those on the CSV flow.
- Total time: 42.3 s.
- EN 16931 semantic validation: see below (`en16931_validate.py`). Limits: French profile of the reform not checked; nature and option to pay VAT on debits carried in a note, because the source has no structured field for them; fictitious addresses.

- Official EN 16931 schematron (UBL), file `EN16931-UBL-validation.xslt`: **2609 documents without a fatal error out of 2609**.
- Fatal errors per rule: none.
- Warnings per rule: none.
- History: a first run gave 0 compliant documents out of 200 (rules BR-08 and BR-10: postal addresses; BR-S-02: seller VAT number). The UBL generator was completed (addresses, VAT number computed from the SIREN), then the validation was run again on the whole flow.

## 3. Results on the reference set (15 injected anomalies)

| Approach | Recall | Precision | Published findings | False positives | Missed anomalies |
|---|---|---|---|---|---|
| Mouse | 100% | 100% | 31 | 0 | — |
| Naive (no chargeability, no coverage, no adjustments, no deduction choice) | 100% | 17% | 185 | 154 | — |
| Classic review (FEC ↔ CA3, no flows) | 53% | 100% | 12 | 0 | A03, A05, A06, A07, A08, A09, A15 |
| Ablation: no chargeability | 100% | 76% | 41 | 10 | — |
| Ablation: no coverage filter | 100% | 18% | 173 | 142 | — |
| Ablation: no adjustments | 100% | 89% | 35 | 4 | — |
| Ablation: no deduction choice | 100% | 94% | 33 | 2 | — |

Reading:
- The **classic review** (FEC ↔ CA3, what can be done today without the flows) misses the anomalies that only show when the flows are compared: invoices missing from the accounts, credit notes not adjusted, purchases without an electronic invoice, intra-EU acquisitions not self-assessed, early deduction on services.
- The **ablations** show which false positives each rule avoids: coverage filter (paper invoices from SMEs outside the flow), chargeability (services taxed on payment), adjustments on the next CA3, deduction choice (expenses booked including VAT).

## 4. Robustness (sets generated with other seeds)

| Profile · approach | n | Recall | Precision | False positives (mean) |
|---|---|---|---|---|
| manufacturing · Mouse | 20 | 100.0% ± 0.0% | 100.0% ± 0.0% | 0.0 |
| manufacturing · Naive (no chargeability, no coverage, no adjustments, no deduction choice) | 20 | 100.0% ± 0.0% | 16.8% ± 0.0% | 154.0 |
| manufacturing · Classic review (FEC ↔ CA3, no flows) | 20 | 53.3% ± 0.0% | 100.0% ± 0.0% | 0.0 |
| manufacturing · Ablation: no chargeability | 20 | 100.0% ± 0.0% | 75.6% ± 0.0% | 10.0 |
| manufacturing · Ablation: no coverage filter | 20 | 100.0% ± 0.0% | 17.9% ± 0.0% | 142.0 |
| manufacturing · Ablation: no adjustments | 20 | 100.0% ± 0.0% | 88.6% ± 0.0% | 4.0 |
| manufacturing · Ablation: no deduction choice | 20 | 100.0% ± 0.0% | 93.0% ± 1.3% | 2.4 |
| services · Mouse | 5 | 100.0% ± 0.0% | 100.0% ± 0.0% | 0.0 |
| services · Naive (no chargeability, no coverage, no adjustments, no deduction choice) | 5 | 100.0% ± 0.0% | 16.8% ± 0.0% | 154.0 |
| services · Classic review (FEC ↔ CA3, no flows) | 5 | 53.3% ± 0.0% | 100.0% ± 0.0% | 0.0 |
| services · Ablation: no chargeability | 5 | 100.0% ± 0.0% | 75.6% ± 0.0% | 10.0 |
| services · Ablation: no coverage filter | 5 | 100.0% ± 0.0% | 17.9% ± 0.0% | 142.0 |
| services · Ablation: no adjustments | 5 | 100.0% ± 0.0% | 88.6% ± 0.0% | 4.0 |
| services · Ablation: no deduction choice | 5 | 100.0% ± 0.0% | 93.4% ± 1.1% | 2.2 |

Limit: the anomalies in these sets belong to the same families as those of the reference set. The **blind set** (§5) is what measures what the engine misses.

## 5. Blind sets

Procedure: engine frozen (SHA-256 hash in `out/FREEZE-REGISTER.txt`), then an independent AI agent (a language model run in a separate context), which saw neither the code nor the project document, designs anomalies and traps and injects them into a base set. Strict scoring (`blind_eval.py`): only findings that are new compared with the base set count, and a monthly detection is credited only if the added gap equals the anomaly amount.

Descriptions are quoted from the blind-set authors, in French.

### 5.1 Blind set no. 1, frozen V0 engine

Engine evaluated: `engine_v0.py`, rules `2027.01-v0`, hash `5d09eee65565218b…` (listed in the freeze register: yes). Set designed by an independent AI agent, with no access to the engine, the tests or the project document. Strict scoring: only findings that are new compared with the base set count; a monthly detection is credited only if the added gap equals the anomaly amount (within €1).

- **Anomalies detected at the exact amount: 4 / 10** (recall 40%, Wilson 95% CI 17%–69%); 2 other(s) flagged with a wrong amount.
- **False alerts: 3 new finding(s) not explained by an anomaly**, out of 9 (precision 67%, 95% CI 35%–88%). Traps clearly implicated (document cited or identical amount): 1 / 10; the attribution of the other false alerts is analysed below the table.

| # | Type | Description (designer agent, in French) | Article | Result |
|---|---|---|---|---|
| B01 | anomaly | CA3 de 2027-05 : TVA déductible déclarée 228508,07 € au lieu de 218508,07 € comptabilisés (erreur de report sur le formulaire, +10000,00 €), sans aucune pièce ni écriture correspondante. | Art. 271 I et 287-1 CGI ; art. 1729 CGI (insuffisance de déclaration) | T02 |
| B02 | anomaly | Prestation de services FV2601243 (sans option débits) encaissée le 20270303 (e-reporting de paiement transmis, règlement lettré) mais l'OD d'exigibilité 445740 -> 445710 n'a jamais été passée : la TVA reste en 445740 à la clôture et n'a pas été déclarée sur la CA3 de 2027-03. | Art. 269-2 c et 287-1 CGI | gap changed, amount masked or different (T01) |
| B03 | anomaly | Acquisition intracommunautaire FA2701125 (DE593437165, 21617,23 €  HT, présente dans l'e-reporting international) comptabilisée en achat mais jamais autoliquidée : ni OD AL, ni base/TVA AIC sur la CA3 de 2027-01 (TVA due 4323,45 € omise ; droit à déduction corrélatif non exercé, opération neutre mais omise). | Art. 256 bis I, 269-2 d et 283 CGI ; art. 1788 A-4 CGI (amende 5 %) | T02, T05 |
| B04 | anomaly | Prestation de services B2B facturée HT par un prestataire allemand (FA2701160, 24500,00 € HT, compte 622600) : lieu d'imposition en France, TVA due par Acme (autoliquidation) non constatée et non déclarée sur la CA3 de 2027-08 (TVA 4900,00 € ; neutre si déduction, mais omission sanctionnée). | Art. 259 et 283-2 CGI ; art. 1788 A-4 CGI | gap changed, amount masked or different (T01) |
| B05 | anomaly | Vente de produits finis industriels FV2700277 facturée et déclarée au taux de 10 % (36825,52 € HT) au lieu du taux normal de 20 % : TVA collectée insuffisante de 3682,55 € sur 2027-05 (flux, FEC et CA3 cohérents entre eux, l'erreur est sur le taux). | Art. 278 CGI (taux normal) ; art. 278-0 bis et 279 CGI (taux réduits, liste limitative) | **not detected** |
| B06 | anomaly | Facture papier d'un fournisseur PME (hors flux électronique) saisie deux fois : FA2600974 (09/2026, réglée) puis FA2601161 (10/2026) avec la même date de pièce, le même fournisseur et les mêmes montants ; le doublon n'est jamais réglé (solde 401 ouvert) mais sa TVA (472,88 €) est déduite sur la CA3 de 2026-10. | Art. 271 I et II-1 a CGI ; art. 230 ann. II CGI | **not detected** |
| B07 | anomaly | Avoir reçu FA2701162 (ristourne FOURNISSEUR GE-ETI 16, 12500,00 € HT / 2500,00 € TVA, présent dans le flux) comptabilisé TTC en 609000 sans extourne de la TVA déductible : la déduction de 2027-03 n'est pas réduite de 2500,00 €. | Art. 271 I-1 et 272-1 CGI ; art. 289 I-1 CGI (avoir) | **not detected** |
| B08 | anomaly | Livraison de biens facturée le 2026-09-28 (FV2600434, flux et PieceDate de septembre) mais enregistrée avec une EcritureDate au 04/10/2026 : TVA de 6247,62 € déclarée sur la CA3 de 2026-10 au lieu de 2026-09 (retard d'un mois). | Art. 269-1 a et 269-2 a CGI ; art. 287-1 CGI ; art. 1727 CGI (intérêt de retard) | T01 |
| B09 | anomaly | TVA déduite (1280,00 €, CA3 2026-12) sur l'entretien et la réparation de véhicules de tourisme de la direction (FA2601163, compte 615500) : services afférents à des biens exclus du droit à déduction. | Art. 206 IV-2-6° ann. II CGI | **not detected** |
| B10 | anomaly | Prestation de services reçue FA2700824 (sans option pour les débits) : TVA de 536,04 € portée directement en 445660 et déduite sur la CA3 de 2027-04, alors que le prestataire n'en est redevable qu'à l'encaissement (paiement en 2027-06) ; OD DED supprimée. | Art. 271 I-2 et 269-2 c CGI | T02 |
| P01 | trap | Prestation de services FV2701715 de janvier 2027 (38 500 € HT), contestée par le client et toujours impayée au 31/08/2027 : TVA (7700,00 €) maintenue en 445740, absente des CA3 et de l'e-reporting de paiement. Correct : la TVA sur services n'est exigible qu'à l'encaissement. | Art. 269-2 c CGI | not triggered ✓ |
| P02 | trap | Facture papier FA2601164 d'une PME (FOURNISSEUR PME 04, annuaire : n'émet pas encore de factures électroniques) pour une maintenance de 19 800 € HT : absente du flux, TVA (3960,00 €) déduite au paiement en 2026-11. Correct : l'obligation d'émission des PME ne s'applique qu'au 01/09/2027 ; une facture papier régulière ouvre droit à déduction. | Art. 271 I-2 et II-1 a CGI ; art. 289 bis CGI et art. 91 loi n° 2023-1322 (calendrier) | **wrongly triggered** (T02 2026-11) |
| P03 | trap | TVA déductible de la facture FA2600077 (4961,04 €) omise sur la CA3 de 2026-09 (CA3 < FEC) puis intégralement récupérée sur la CA3 de 2026-11 via ca3_regul (période concernée 2026-09). Correct : la déduction omise peut figurer sur une déclaration ultérieure. | Art. 208 I ann. II CGI ; art. 271 CGI | not triggered ✓ |
| P04 | trap | Sous-traitance reçue FA2701165 (23 000 € HT) d'un prestataire ayant opté pour les débits (mention portée sur la facture, option_debits=1) : TVA (4600,00 €) déduite dès la facture en 2027-08 alors que la facture n'est pas payée à la clôture. Correct : la TVA est exigible chez le prestataire au débit, la déduction suit. | Art. 269-2 c CGI (option pour les débits) ; art. 271 I-2 CGI | not triggered ✓ |
| P05 | trap | Facture électronique FA2701166 de transport de personnes (billets de train, 10 %, TVA 420,00 € visible dans le flux) comptabilisée TTC en 625100 sans aucune déduction. Correct : la TVA sur le transport de personnes est exclue du droit à déduction. | Art. 206 IV-2-4° ann. II CGI | not triggered ✓ |
| P06 | trap | Avoir FV2701717 du 20/01/2027 annulant totalement la facture FV2601716 (2026-10-21) restée impayée (marchandise refusée) : TVA collectée réduite de 5432,80 € sur la CA3 de 2027-01, et non sur la période de la facture d'origine ; 411 lettré facture/avoir. Correct : l'imputation se fait sur la période d'émission de l'avoir. | Art. 272-1 CGI ; art. 289 I-1 CGI ; art. 242 nonies A ann. II CGI | not triggered ✓ |
| P07 | trap | Prestation de maintenance FV2701718 facturée HT (17 600 € en 706000, sans TVA) à un client allemand assujetti (DE844611708, VIES valide), hors flux domestique et hors e-reporting LIC. Correct : lieu de la prestation B2B chez le preneur en Allemagne, TVA autoliquidée par le client. | Art. 259 CGI ; art. 196 directive 2006/112/CE ; art. 242 nonies A I-13° ann. II CGI (mention) | not triggered ✓ |
| P08 | trap | Deux factures électroniques distinctes FA2701167 et FA2701168 du même fournisseur, même date, même montant (14 375 € HT chacune, deux livraisons de matière sur deux bons de commande) : chacune a son propre identifiant dans le flux, est payée séparément et sa TVA est déduite une fois. Pas un doublon. | Art. 271 I et II-1 a CGI ; art. 289 CGI | not triggered ✓ |
| P09 | trap | Prestation FV2701719 (25 000 € HT) encaissée en deux fois (9 000 € TTC le 06/07/2027, 21 000 € TTC le 09/08/2027) : deux lignes d'e-reporting, deux OD EXI partielles (1 500 € puis 3 500 €) déclarées sur 2027-07 et 2027-08. Correct : la TVA devient exigible au fur et à mesure des encaissements. | Art. 269-2 c CGI | not triggered ✓ |
| P10 | trap | Facture papier FA2701169 d'un artisan en franchise en base (FOURNISSEUR PME 40, nouveau fournisseur ajouté à l'annuaire, n'émet pas de factures électroniques) : 1 850 € comptabilisés en 615500 sans TVA ni déduction. Correct : le fournisseur ne facture pas de TVA (mention art. 293 B). | Art. 293 B CGI ; art. 242 nonies A I-12° ann. II CGI (mention) | not triggered ✓ |

Unexplained findings: T01 2027-03 (-286.95 €); T01 2027-08 (-1500.00 €); T02 2026-11 (+3960.00 €)

### 5.2 Same set, V0.1 engine (post hoc: corrected **after** seeing the failures of 5.1; this is no longer a blind measurement)

Engine evaluated: `engine.py`, rules `2027.01-v0.1`, hash `901da1a3eebd8fba…` (listed in the freeze register: yes). Set designed by an independent AI agent, with no access to the engine, the tests or the project document. Strict scoring: only findings that are new compared with the base set count; a monthly detection is credited only if the added gap equals the anomaly amount (within €1).

- **Anomalies detected at the exact amount: 9 / 10** (recall 90%, Wilson 95% CI 60%–98%); 0 other(s) flagged with a wrong amount.
- **False alerts: 0 new finding(s) not explained by an anomaly**, out of 13 (precision 100%, 95% CI 77%–100%). Traps clearly implicated (document cited or identical amount): 0 / 10; the attribution of the other false alerts is analysed below the table.

| # | Type | Description (designer agent, in French) | Article | Result |
|---|---|---|---|---|
| B01 | anomaly | CA3 de 2027-05 : TVA déductible déclarée 228508,07 € au lieu de 218508,07 € comptabilisés (erreur de report sur le formulaire, +10000,00 €), sans aucune pièce ni écriture correspondante. | Art. 271 I et 287-1 CGI ; art. 1729 CGI (insuffisance de déclaration) | T02 |
| B02 | anomaly | Prestation de services FV2601243 (sans option débits) encaissée le 20270303 (e-reporting de paiement transmis, règlement lettré) mais l'OD d'exigibilité 445740 -> 445710 n'a jamais été passée : la TVA reste en 445740 à la clôture et n'a pas été déclarée sur la CA3 de 2027-03. | Art. 269-2 c et 287-1 CGI | T01 |
| B03 | anomaly | Acquisition intracommunautaire FA2701125 (DE593437165, 21617,23 €  HT, présente dans l'e-reporting international) comptabilisée en achat mais jamais autoliquidée : ni OD AL, ni base/TVA AIC sur la CA3 de 2027-01 (TVA due 4323,45 € omise ; droit à déduction corrélatif non exercé, opération neutre mais omise). | Art. 256 bis I, 269-2 d et 283 CGI ; art. 1788 A-4 CGI (amende 5 %) | T02, T05 |
| B04 | anomaly | Prestation de services B2B facturée HT par un prestataire allemand (FA2701160, 24500,00 € HT, compte 622600) : lieu d'imposition en France, TVA due par Acme (autoliquidation) non constatée et non déclarée sur la CA3 de 2027-08 (TVA 4900,00 € ; neutre si déduction, mais omission sanctionnée). | Art. 259 et 283-2 CGI ; art. 1788 A-4 CGI | T11 |
| B05 | anomaly | Vente de produits finis industriels FV2700277 facturée et déclarée au taux de 10 % (36825,52 € HT) au lieu du taux normal de 20 % : TVA collectée insuffisante de 3682,55 € sur 2027-05 (flux, FEC et CA3 cohérents entre eux, l'erreur est sur le taux). | Art. 278 CGI (taux normal) ; art. 278-0 bis et 279 CGI (taux réduits, liste limitative) | **not detected** |
| B06 | anomaly | Facture papier d'un fournisseur PME (hors flux électronique) saisie deux fois : FA2600974 (09/2026, réglée) puis FA2601161 (10/2026) avec la même date de pièce, le même fournisseur et les mêmes montants ; le doublon n'est jamais réglé (solde 401 ouvert) mais sa TVA (472,88 €) est déduite sur la CA3 de 2026-10. | Art. 271 I et II-1 a CGI ; art. 230 ann. II CGI | T09 |
| B07 | anomaly | Avoir reçu FA2701162 (ristourne FOURNISSEUR GE-ETI 16, 12500,00 € HT / 2500,00 € TVA, présent dans le flux) comptabilisé TTC en 609000 sans extourne de la TVA déductible : la déduction de 2027-03 n'est pas réduite de 2500,00 €. | Art. 271 I-1 et 272-1 CGI ; art. 289 I-1 CGI (avoir) | T02, T10 |
| B08 | anomaly | Livraison de biens facturée le 2026-09-28 (FV2600434, flux et PieceDate de septembre) mais enregistrée avec une EcritureDate au 04/10/2026 : TVA de 6247,62 € déclarée sur la CA3 de 2026-10 au lieu de 2026-09 (retard d'un mois). | Art. 269-1 a et 269-2 a CGI ; art. 287-1 CGI ; art. 1727 CGI (intérêt de retard) | T01 |
| B09 | anomaly | TVA déduite (1280,00 €, CA3 2026-12) sur l'entretien et la réparation de véhicules de tourisme de la direction (FA2601163, compte 615500) : services afférents à des biens exclus du droit à déduction. | Art. 206 IV-2-6° ann. II CGI | T08 |
| B10 | anomaly | Prestation de services reçue FA2700824 (sans option pour les débits) : TVA de 536,04 € portée directement en 445660 et déduite sur la CA3 de 2027-04, alors que le prestataire n'en est redevable qu'à l'encaissement (paiement en 2027-06) ; OD DED supprimée. | Art. 271 I-2 et 269-2 c CGI | T02 |
| P01 | trap | Prestation de services FV2701715 de janvier 2027 (38 500 € HT), contestée par le client et toujours impayée au 31/08/2027 : TVA (7700,00 €) maintenue en 445740, absente des CA3 et de l'e-reporting de paiement. Correct : la TVA sur services n'est exigible qu'à l'encaissement. | Art. 269-2 c CGI | not triggered ✓ |
| P02 | trap | Facture papier FA2601164 d'une PME (FOURNISSEUR PME 04, annuaire : n'émet pas encore de factures électroniques) pour une maintenance de 19 800 € HT : absente du flux, TVA (3960,00 €) déduite au paiement en 2026-11. Correct : l'obligation d'émission des PME ne s'applique qu'au 01/09/2027 ; une facture papier régulière ouvre droit à déduction. | Art. 271 I-2 et II-1 a CGI ; art. 289 bis CGI et art. 91 loi n° 2023-1322 (calendrier) | not triggered ✓ |
| P03 | trap | TVA déductible de la facture FA2600077 (4961,04 €) omise sur la CA3 de 2026-09 (CA3 < FEC) puis intégralement récupérée sur la CA3 de 2026-11 via ca3_regul (période concernée 2026-09). Correct : la déduction omise peut figurer sur une déclaration ultérieure. | Art. 208 I ann. II CGI ; art. 271 CGI | not triggered ✓ |
| P04 | trap | Sous-traitance reçue FA2701165 (23 000 € HT) d'un prestataire ayant opté pour les débits (mention portée sur la facture, option_debits=1) : TVA (4600,00 €) déduite dès la facture en 2027-08 alors que la facture n'est pas payée à la clôture. Correct : la TVA est exigible chez le prestataire au débit, la déduction suit. | Art. 269-2 c CGI (option pour les débits) ; art. 271 I-2 CGI | not triggered ✓ |
| P05 | trap | Facture électronique FA2701166 de transport de personnes (billets de train, 10 %, TVA 420,00 € visible dans le flux) comptabilisée TTC en 625100 sans aucune déduction. Correct : la TVA sur le transport de personnes est exclue du droit à déduction. | Art. 206 IV-2-4° ann. II CGI | not triggered ✓ |
| P06 | trap | Avoir FV2701717 du 20/01/2027 annulant totalement la facture FV2601716 (2026-10-21) restée impayée (marchandise refusée) : TVA collectée réduite de 5432,80 € sur la CA3 de 2027-01, et non sur la période de la facture d'origine ; 411 lettré facture/avoir. Correct : l'imputation se fait sur la période d'émission de l'avoir. | Art. 272-1 CGI ; art. 289 I-1 CGI ; art. 242 nonies A ann. II CGI | not triggered ✓ |
| P07 | trap | Prestation de maintenance FV2701718 facturée HT (17 600 € en 706000, sans TVA) à un client allemand assujetti (DE844611708, VIES valide), hors flux domestique et hors e-reporting LIC. Correct : lieu de la prestation B2B chez le preneur en Allemagne, TVA autoliquidée par le client. | Art. 259 CGI ; art. 196 directive 2006/112/CE ; art. 242 nonies A I-13° ann. II CGI (mention) | not triggered ✓ |
| P08 | trap | Deux factures électroniques distinctes FA2701167 et FA2701168 du même fournisseur, même date, même montant (14 375 € HT chacune, deux livraisons de matière sur deux bons de commande) : chacune a son propre identifiant dans le flux, est payée séparément et sa TVA est déduite une fois. Pas un doublon. | Art. 271 I et II-1 a CGI ; art. 289 CGI | not triggered ✓ |
| P09 | trap | Prestation FV2701719 (25 000 € HT) encaissée en deux fois (9 000 € TTC le 06/07/2027, 21 000 € TTC le 09/08/2027) : deux lignes d'e-reporting, deux OD EXI partielles (1 500 € puis 3 500 €) déclarées sur 2027-07 et 2027-08. Correct : la TVA devient exigible au fur et à mesure des encaissements. | Art. 269-2 c CGI | not triggered ✓ |
| P10 | trap | Facture papier FA2701169 d'un artisan en franchise en base (FOURNISSEUR PME 40, nouveau fournisseur ajouté à l'annuaire, n'émet pas de factures électroniques) : 1 850 € comptabilisés en 615500 sans TVA ni déduction. Correct : le fournisseur ne facture pas de TVA (mention art. 293 B). | Art. 293 B CGI ; art. 242 nonies A I-12° ann. II CGI (mention) | not triggered ✓ |

### 5.3 Blind set no. 2, frozen V0.1 engine (another independent AI agent, new seed)

Engine evaluated: `engine.py`, rules `2027.01-v0.1`, hash `901da1a3eebd8fba…` (listed in the freeze register: yes). Set designed by an independent AI agent, with no access to the engine, the tests or the project document. Strict scoring: only findings that are new compared with the base set count; a monthly detection is credited only if the added gap equals the anomaly amount (within €1).

- **Anomalies detected at the exact amount: 9 / 12** (recall 75%, Wilson 95% CI 47%–91%); 1 other(s) flagged with a wrong amount.
- **False alerts: 3 new finding(s) not explained by an anomaly**, out of 17 (precision 82%, 95% CI 59%–94%). Traps clearly implicated (document cited or identical amount): 0 / 12; the attribution of the other false alerts is analysed below the table.

| # | Type | Description (designer agent, in French) | Article | Result |
|---|---|---|---|---|
| C01 | anomaly | Acquisition intracommunautaire de pièces (LIEFERANT AG, 38 500 € HT) comptabilisée et autoliquidée au FEC (OD AL, 445200/445660) et présente dans l'e-reporting international, mais omise des lignes AIC de la CA3 de mai 2027 (base et TVA due) alors que la TVA déductible correspondante est bien déclarée : TVA due sous-déclarée de 7 700 €. | CGI art. 256 bis I-1°, 269-2-d et 287 ; amende CGI art. 1788 A-4 | gap changed, amount masked or different (T01) |
| C02 | anomaly | Prestation de services (sans option débits) encaissée le 18/03/2027 (règlement au FEC et e-reporting de paiement) mais l'OD EXI de transfert 445740 -> 445710 n'a pas été passée : la TVA reste en attente et n'est pas déclarée dans la CA3 de mars 2027. | CGI art. 269-2-c (exigibilité à l'encaissement des prestations de services) | T01 |
| C03 | anomaly | Même facture fournisseur saisie deux fois (même fournisseur, même date de pièce, même montant 22 037,40 € TTC) sous deux numéros de pièce ; une seule facture existe dans le flux et un seul règlement : la TVA de 3 672,90 € est déduite deux fois en octobre 2026. | CGI art. 271 I-1 et II-1-a (déduction subordonnée à la détention d'une facture, une seule fois) | T02, T04, T09 |
| C04 | anomaly | Loyers de location longue durée de 6 véhicules de tourisme (voitures particulières de la force commerciale) : TVA de 3 240 € portée en 445660 et déduite en janvier 2027 alors que la TVA sur les véhicules conçus pour le transport de personnes et les services de location afférents est exclue du droit à déduction. | CGI ann. II art. 206 IV-2-6° (véhicules de transport de personnes et services afférents) | T08 |
| C05 | anomaly | Prestation de maintenance de machines industrielles facturée à une SAS cliente au taux de 10 % (paramétrage « travaux ») au lieu de 20 % ; option débits, TVA exigible en janvier 2027 : TVA collectée insuffisante de 3 120 €. | CGI art. 278 (taux normal) ; art. 279-0 bis inapplicable (locaux d'habitation uniquement) | **not detected** |
| C06 | anomaly | Livraison intracommunautaire de 22 800 € HT facturée en exonération à un client autrichien dont le numéro de TVA (ATU12345675) est invalide au VIES : la condition de fond de l'exonération n'est pas remplie, TVA française de 4 560 € due en août 2027. | CGI art. 262 ter I-1° (numéro d'identification valide de l'acquéreur) ; art. 289 B | T07 |
| C07 | anomaly | Avoir de ristourne reçu (14 250 € HT, TVA 2 850 €) comptabilisé pour son montant TTC en 609000 sans extourne de la TVA déductible (pas de crédit 445660) : TVA déductible de septembre 2026 surévaluée de 2 850 €. | CGI art. 271 I-1 et 289 I-1-c ; directive 2006/112/CE art. 185 (régularisation sur réduction de prix) | T02, T10 |
| C08 | anomaly | Livraison de biens facturée le 29/09/2026 (flux) mais comptabilisée le 01/10/2026 : TVA de 9 950 € exigible en septembre déclarée sur la CA3 d'octobre (retard de déclaration). | CGI art. 269-1-a et 269-2-a (exigibilité à la livraison) ; art. 287-1 | T01 |
| C09 | anomaly | Sous-traitance (prestation de services, fournisseur sans option débits) non payée au 31/08/2027 : TVA de 5 520 € portée directement en 445660 et déduite en août 2027 au lieu de 445668 ; le droit à déduction ne naît qu'au paiement. | CGI art. 271 I-2 et 269-2-c | T02 |
| C10 | anomaly | Régularisation « TVA déductible omise » déclarée sur la CA3 de mai 2027 pour mars 2027, pour le montant de la facture FA2700618, alors que cette TVA a déjà été comptabilisée et déduite sur la CA3 de mars 2027 : double déduction. | CGI art. 271 I ; CGI ann. II art. 208 et 224 (rectification d'une omission seulement) | T02 |
| C11 | anomaly | Facture d'honoraires dont l'acquéreur dans le flux est une autre société du groupe (ACME SERVICES SAS, SIREN 530000019) comptabilisée et déduite par ACME INDUSTRIE SAS (3 900 € en mai 2027) : la TVA n'est déductible que par le destinataire de la facture. | CGI art. 271 II-1-a ; CGI ann. II art. 242 nonies A (identification du client) | **not detected** |
| C12 | anomaly | Prestation facturée le 06/07/2027 avec la mention « option pour le paiement de la TVA d'après les débits » mais comptabilisée en 445740 et rendue exigible à l'encaissement (OD EXI du 10/08/2027) : TVA de 4 360 € déclarée en août au lieu de juillet 2027. | CGI art. 269-2-c (option pour les débits) ; CGI ann. II art. 242 nonies A I-13° | T01 |
| P01 | trap | Prestation de services émise le 18/08/2027 sans option débits, non encaissée au 31/08/2027 : TVA de 6 680 € restée en 445740 et non déclarée. Normal : exigibilité à l'encaissement. | CGI art. 269-2-c | not triggered ✓ |
| P02 | trap | Prestation de maintenance reçue, non payée à la clôture, TVA de 3 780 € déduite dès la facture (445660). Normal : le fournisseur a opté pour les débits (mention sur la facture), la TVA est exigible chez lui à la facturation donc déductible immédiatement. | CGI art. 269-2-c et 271 I-2 | not triggered ✓ |
| P03 | trap | Facture domestique B2B sans TVA (taux 0 dans le flux) : vente de chutes et déchets d'acier à un recycleur assujetti, en autoliquidation par l'acquéreur. Normal. | CGI art. 283-2 sexies | not triggered ✓ |
| P04 | trap | Vente de produits finis sans TVA à un client suisse, absente du flux domestique et de l'e-reporting LIC/AIC : exportation hors UE exonérée. Normal. | CGI art. 262 I-1° | not triggered ✓ |
| P05 | trap | Vente à un client tchèque avec TVA française à 20 % (2 300 €), hors flux et hors e-reporting LIC : le numéro de TVA du client est invalide au VIES, l'exonération de LIC ne peut s'appliquer et la vente est taxable en France. Normal. | CGI art. 262 ter I-1° (condition non remplie) ; art. 256 I et 258 I-a | not triggered ✓ |
| P06 | trap | Prestation de 30 000 € TTC encaissée partiellement (18 000 € le 12/05/2027, e-reporting concordant) : OD EXI de 3 000 € seulement, solde de 2 000 € en 445740 à la clôture. Normal : exigibilité au fur et à mesure des encaissements. | CGI art. 269-2-c | not triggered ✓ |
| P07 | trap | Acquisition intracommunautaire livrée le 20/12/2026 (date de l'e-reporting) mais autoliquidée et déclarée en janvier 2027 : la facture du 05/01/2027 est antérieure au 15 du mois suivant le fait générateur, la TVA est exigible en janvier. Normal. | CGI art. 269-2-d | not triggered ✓ |
| P08 | trap | TVA de la facture FA2600653 comptabilisée en octobre 2026 mais omise de la CA3 d'octobre (déclarée inférieure au FEC), puis régularisée sur la CA3 de janvier 2027 (ca3_regul) : rectification régulière d'une omission, FEC + régularisation concordants. | CGI ann. II art. 208 et 224 (rectification avant le 31/12 de la 2e année) | not triggered ✓ |
| P09 | trap | Deux factures du même fournisseur, même date, même montant (7 704 € TTC), numéros distincts, toutes deux présentes dans le flux et réglées séparément (deux livraisons sur deux sites). Ce n'est pas un doublon. | CGI art. 271 II-1-a | not triggered ✓ |
| P10 | trap | Achat comptabilisé en 623400 Cadeaux avec TVA de 1 200 € déduite : objets publicitaires de 18 € TTC par bénéficiaire, sous le seuil de 73 € TTC des biens de très faible valeur. Normal. | CGI ann. II art. 206 IV-2-3° ; CGI ann. IV art. 28-00 A | not triggered ✓ |
| P11 | trap | Facture d'achat de 27 720 € TTC avec TVA de 4 620 € déduite mais absente du flux de facturation électronique : le fournisseur est une PME non encore soumise à l'obligation d'émission (annuaire : emet_factures_electroniques = 0), facture papier/PDF valable. Normal. | CGI art. 289 bis et calendrier de généralisation (émission PME au 01/09/2027) ; art. 271 II-1-a | not triggered ✓ |
| P12 | trap | Facture fournisseur datée du 29/12/2026 dans le flux, comptabilisée et déduite le 04/01/2027 (réception) : décalage de période sans conséquence, la déduction peut être opérée sur une déclaration ultérieure. Normal. | CGI art. 271 I-2 ; CGI ann. II art. 208 et 224 | not triggered ✓ |

Unexplained findings: T01 2027-05 (+300.00 €); T02 2026-12 (-8237.00 €); T02 2027-01 (+8237.00 €)

**Analysis of set no. 2 (done after scoring; the engine was not changed for this set)**

- False alert ±€8,237 (deductible VAT, December 2026 / January 2027): intra-EU acquisition delivered in December, invoiced on 5 January, self-assessed in January, which is correct (CGI art. 269-2 d: invoice issued before the 15th of the following month). The engine uses the e-reporting date: a simplification already flagged in the T02 sheet, to be fixed in V0.2.
- False alert +€300 (output VAT, May 2027): sum of two traps, a sale to an EU customer with French VAT outside the flow (+€2,300) and a partial payment (−€2,000). To fix in V0.2: include in the mirror the sales outside the flow that are booked with VAT, and match the partial payment with the chargeability entry.
- Anomaly C01 (intra-EU acquisition self-assessed in the FEC but left out of the AIC lines of the CA3): flagged with a wrong amount. To fix in V0.2: also match the AIC lines of the CA3 with the e-reporting.
- Not detected: C05 (wrong rate, out of scope: it requires an item master file) and C11 (invoice addressed to another group company: new V0.2 test on the buyer identifier in the flow).

### 5.4 Engine fixes between V0 and V0.1 (from 5.1)

- Labels: the plural « véhicules » (vehicles) was not recognised (B09).
- Partial payments: only one payment date was kept per invoice (trap P09, false alert).
- Chargeability: the "not verifiable" heuristic counted unpaid invoices and masked gaps (B02); replaced by reading the chargeability entries of the FEC.
- Received credit note booked including VAT: wrongly treated as a voluntary non-deduction (B07); new test T10.
- VAT outside the flow deducted at payment through a journal entry (OD): not read (trap P02, false alert).
- New tests: T09 duplicate purchases (B06), T11 EU services not self-assessed (B04).
- Out of scope, accepted: wrong VAT rate (B05), which requires an item master file that the data contract does not include.


## 5 bis. Entry labels: keywords versus LLM

300 heterogeneous purchase-entry labels, with ground truth, to spot expenses that may be excluded from the right to deduct (accommodation, gifts, passenger vehicles; CGI ann. II art. 206 IV-2). The LLM (Claude, zero-shot) saw only the labels, not the ground-truth categories. Labels are quoted as written, in French.

| Classifier | Precision | Recall | F1 | Exact category | False positives | False negatives |
|---|---|---|---|---|---|---|
| Keywords (engine V0) | 77% | 37% | 50% | 78% | 10 | 57 |
| LLM (Claude, zero-shot, no ground truth shown) | 100% | 100% | 100% | 100% | 0 | 0 |

Error examples — Keywords (engine V0): “Campanile Strasbourg 3 nuits M. Durand (commercial)” (truth: accommodation); “Hôtel de ville – droits de voirie” (truth: none); “Cadx clients – chocolats nov.” (truth: gifts); “Bouteilles champagne – remerciements clients” (truth: gifts); “Paniers garnis partenaires” (truth: gifts); “hôtel de ville – droits de voirie” (truth: none); “Hôtel de ville – droits de voirie” (truth: none); “Coffret vin x48 clients VIP” (truth: gifts)

Error examples — LLM (Claude, zero-shot, no ground truth shown): none.

**Limit of this first set.** It is generated from about 70 sentence templates, and both the generator and the LLM prompt were written by the same team (the prompt mentions some false friends). Hence the independent set below.

**Independent set**: 100 realistic labels (FEC style, abbreviations, false friends) written by an independent AI agent that saw neither the prompt, nor the first set, nor the code. The LLM uses the **same prompt**, unchanged.

| Classifier | Precision | Recall | F1 | Exact category | False positives | False negatives |
|---|---|---|---|---|---|---|
| Keywords (engine V0) | 75% | 17% | 28% | 69% | 2 | 29 |
| LLM (Claude, zero-shot, no ground truth shown) | 100% | 97% | 99% | 99% | 0 | 1 |

Error examples — Keywords (engine V0): “CONFORAMA LITERIE+CANAPE APPART STAGIAIRES CD45” (truth: accommodation); “ARVAL LLD BMW X1 FG-581-TR LOYER JANV” (truth: passenger vehicle); “FNAC PRO COFFRETS CADX CLIENTS FIN D ANNEE X15” (truth: gifts); “DARTY TABLETTE GALAXY TAB LOT JEU CONCOURS SALON” (truth: gifts); “CARROSSERIE DUPUIS REP PARE CHOC 308SW COMMERCIAL” (truth: passenger vehicle); “MAROQUINERIE MALLETTES CUIR GRAV. CLIENTS PU145” (truth: gifts); “WASH CENTER LAVAGE C5 AIRCROSS DIRECTION” (truth: passenger vehicle); “PANIER GARNI PRESTIGE OFFERT DIR AGENCE BNP 140E” (truth: gifts)

Error examples — LLM (Claude, zero-shot, no ground truth shown): “MERCEDES VITO MIXTO 6PL CAB APPRO ACHAT EQUIPE POSE” (truth: passenger vehicle)

Limit: synthetic set, even if independent. POC exit criterion: 300 **real** anonymised labels, tagged by two lawyers.


## 5 ter. Law → test chain on a real text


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


## 6. Traceability of the 15 anomalies of the reference set

Each row: what the client sees (data gap, without qualification), the test and its legal basis, the source records. Qualification and exposure belong to the lawyer's consultation. Sign of the gaps: for T01/T02, **declared CA3 − amount recomputed from the flows** (negative = less declared than the flows allow to recompute); for the other tests, the VAT amount concerned (the base excluding VAT for T07). One monthly gap can group several anomalies of the same month. Legal bases are cited in their CGI numbering. For periods from 01/01/2027, VAT is recodified in the CIBS (ordonnance no. 2025-1247): the consultation cites the corresponding CIBS article, read in the official concordance table.

| # | Injected anomaly | Detected by | Published gap | Sources | Legal basis (sheet) |
|---|---|---|---|---|---|
| A01 | Sales invoice (goods) missing from the CA3 | T01 | T01 2026-11: -€1,830 | flow €485,662 / CA3 €483,833 / FEC €485,662 | CGI art. 269 (chargeability) and 287 (return) |
| A02 | Credit note issued but not taken into account on the CA3 (output VAT over-declared) | T01 | T01 2026-12: €916 | flow €480,535 / CA3 €481,451 / FEC €480,535 | CGI art. 269 (chargeability) and 287 (return) |
| A03 | Invoice issued in the flow, missing from the FEC and the CA3 | T01, T03 | T01 2027-01: -€4,300; T03 2027-01: €4,300 | flow €435,919 / CA3 €431,619 / FEC €431,619 · FV2701711 | CGI art. 269 (chargeability) and 287 (return); CGI art. 289 (invoicing) and 271 (deduction) |
| A04 | Deductible VAT for February 2027: CA3 higher than the FEC by €182,000 (deduction without a supporting document) | T02 | T02 2027-02: €182,000 | flow €189,977 / CA3 €371,977 / FEC €189,977 | CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted) |
| A05 | Credit note received in the flow, neither booked nor adjusted | T02, T03 | T02 2027-03: -€82,120; T03 2027-03: -€1,880 | flow €276,007 / CA3 €193,887 / FEC €193,887 · FA2701148 | CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted); CGI art. 289 (invoicing) and 271 (deduction) |
| A06 | Invoice received in the flow with no purchase entry (deduction missed) | T02, T03 | T02 2027-04: -€2,960; T03 2027-04: €2,960 | flow €246,297 / CA3 €243,337 / FEC €243,337 · FA2701149 | CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted); CGI art. 289 (invoicing) and 271 (deduction) |
| A07 | Invoice received in the flow with no purchase entry (deduction missed) | T02, T03 | T02 2027-05: -€2,697; T03 2027-05: €2,697 | flow €231,843 / CA3 €229,147 / FEC €229,147 · FA2701150 | CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted); CGI art. 289 (invoicing) and 271 (deduction) |
| A08 | Purchase entry with VAT deducted, supplier covered by e-invoicing, no electronic invoice | T02, T04 | T02 2026-10: €9,350; T04 2026-10: €2,550 | flow €185,496 / CA3 €194,846 / FEC €194,846 · FA2601151 | CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted); CGI art. 271 II (deduction requires holding an invoice) |
| A09 | Intra-EU acquisitions (€2.1M excl. VAT) not self-assessed | T02, T05 | T02 2026-09: -€84,000; T02 2026-12: -€90,800; T02 2027-03: -€82,120 … | flow €246,571 / CA3 €162,571 / FEC €162,571 · flow €285,011 / CA3 €194,211 / FEC €194,211 | CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted); CGI art. 256 bis (intra-EU acquisitions); fine CGI art. 1788 A-4 |
| A10 | 40 output VAT entries for June 2027 posted after the CA3 was filed, not adjusted | T01, T06 | T06 2027-06: €150,026; T01 2027-06: -€150,026 | FV2700318, FV2700109, FV2700181 · flow €522,176 / CA3 €372,149 / FEC €522,176 | CGI art. 269 (chargeability) and 287 (return); CGI art. 287; C. com. art. L.123-12 et seq. (evidential value of the accounts) |
| A11 | Purchase entry for July 2027 posted after the CA3 was filed, VAT never deducted | T02, T06 | T06 2027-07: €2,517; T02 2027-07: -€2,517 | FA2700699 · flow €195,468 / CA3 €192,951 / FEC €195,468 | CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted); CGI art. 287; C. com. art. L.123-12 et seq. (evidential value of the accounts) |
| A12 | Exempt intra-EU supplies to a VAT number that is invalid in VIES | T07 | T07 2027-03: €18,305; T07 2027-08: €11,308; T07 2027-05: €14,252 | FV2701712 · FV2701713 | CGI art. 262 ter I (exemption of intra-EU supplies) |
| A13 | VAT deducted on staff accommodation | T08 | T08 2027-02: €840 | FA2701157 | CGI ann. II art. 206 IV-2 (exclusions from the right to deduct) |
| A14 | VAT deducted on client gifts (per-recipient threshold to be checked) | T08 | T08 2026-12: €1,250 | FA2601158 | CGI ann. II art. 206 IV-2 (exclusions from the right to deduct) |
| A15 | Deductible VAT on services deducted at invoice date instead of at payment | T02 | T02 2026-10: €9,350; T02 2026-12: -€90,800 | flow €185,496 / CA3 €194,846 / FEC €194,846 · flow €285,011 / CA3 €194,211 / FEC €194,211 | CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted) |

**Not published** ("chargeability not verifiable", no payment data): 0 finding(s).

**Mouse false positives** on this set: 0.

## 7. What the prototype does not prove

- Performance on real data (real formats, real FEC quality, group volumes).
- Legal qualification: it stays human, and is not evaluated here.
- Labels: measured on label sets (§5 bis), not on real labels. Law → test chain: see §5 ter.
- FEC compliance: checked with the official sources of the checker (v1_00_06), not with the current Windows executable (1.00.10b).

## 8. Reproduce

```
python prototype/run.py all       # data, robustness, blind sets, report
python prototype/run.py evaluate  # reference set only, about 1 s
```
