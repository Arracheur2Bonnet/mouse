# Contrat de données — prototype Mouse V0

Ce document décrit les fichiers d'entrée lus par le moteur, leurs champs, les clés de rapprochement et les règles de qualité. Il ne décrit pas les tests.

**Réel / simulé.** Les fichiers ont la forme des données réelles, mais tout leur contenu est **fictif**. Le FEC suit le format de l'art. A.47 A-1 du LPF. Les flux de facturation électronique sont simplifiés en CSV : dans la réalité, ils arrivent de la plateforme agréée en Factur-X, UBL ou CII (norme EN 16931), et le **connecteur vers la plateforme est simulé**.

Entreprise fictive : **ACME INDUSTRIE SAS**, SIREN 530000001. Exercice du 01/09/2026 au 31/08/2027, CA3 mensuelle. Tous les montants des CSV sont en **centimes d'euro** (entiers). Les montants du FEC sont en euros, avec une virgule décimale.

## 1. FEC — `530000001FEC20270831.txt`
- Format : 18 colonnes, séparateur tabulation, UTF-8, en-tête sur la première ligne.
- Colonnes : `JournalCode, JournalLib, EcritureNum, EcritureDate, CompteNum, CompteLib, CompAuxNum, CompAuxLib, PieceRef, PieceDate, EcritureLib, Debit, Credit, EcritureLet, DateLet, ValidDate, Montantdevise, Idevise`.
- Dates : `AAAAMMJJ`. Une écriture (`JournalCode` + `EcritureNum`) est équilibrée.
- Journaux :
  - `VT` ventes, `AC` achats, `BQ` banque, `OD` opérations diverses.
- Comptes utilisés :
  - `411000` clients ; auxiliaire `C` + SIREN, ou `C` + numéro de TVA pour un client UE ;
  - `401000` fournisseurs ; auxiliaire `F` + SIREN, ou `F` + numéro de TVA pour un fournisseur UE ;
  - `512000` banque ;
  - `445710` TVA collectée ;
  - `445740` TVA collectée en attente d'encaissement ; elle passe en `445710` par une écriture OD (`PieceRef` = `EXI` + n° de facture) à l'encaissement ;
  - `445660` TVA déductible sur ABS ;
  - `445668` TVA déductible en attente de paiement ; elle passe en `445660` par une OD (`DED` + n° de facture) au paiement ;
  - `445200` TVA due intracommunautaire ; l'autoliquidation est passée en OD (`AL` + n° de facture) : débit `445660`, crédit `445200` ;
  - produits `70xxxx`, charges `60xxxx` à `62xxxx`.
- Lettrage : le règlement (`BQ`, `PieceRef` = `REG` + n° de facture) est lettré avec la ligne `411`/`401` de la facture (`EcritureLet` + `DateLet` = date de paiement).
- `PieceRef` de la facture = numéro de facture (`FVxxxxxxx` émise, `FAxxxxxxx` reçue).

## 2. Flux de facturation électronique — `einvoicing.csv` (séparateur `;`)
- Champs :
  - `invoice_id` ;
  - `direction` (`EMISE` / `RECUE`) ;
  - `type` (`FACTURE` / `AVOIR`, montants d'un avoir négatifs) ;
  - `date` (ISO) ;
  - `seller_id`, `seller_name`, `buyer_id`, `buyer_name` ;
  - `nature` (`BIENS` / `SERVICES`) ;
  - `ht`, `rate_bp` (taux en points de base : 2000 = 20 %), `tva` ;
  - `option_debits` (1 si l'option pour le paiement d'après les débits est portée sur la facture) ;
  - `lifecycle_status` (`DEPOSEE`, `ENCAISSEE`).
- Périmètre : factures **domestiques B2B**. Les fournisseurs qui n'émettent pas encore de factures électroniques (PME avant septembre 2027) n'y figurent pas.

## 3. E-reporting de paiement — `ereporting_paiements.csv`
- Champs : `invoice_id`, `date_paiement`, `montant_ttc`.
- Encaissements des prestations de services émises par Acme. Ils peuvent manquer pour certaines factures (transmission incomplète).

## 4. E-reporting international — `ereporting_international.csv`
- Champs :
  - `invoice_id` ;
  - `flux` (`LIC` livraison intracommunautaire, `AIC` acquisition intracommunautaire) ;
  - `date`, `partner_vat`, `country`, `ht` ;
  - `tva_autoliquidable` (TVA à autoliquider pour une AIC, 0 pour une LIC).

## 5. CA3 — `ca3.csv` et `ca3_regul.csv`
- `ca3.csv` (une ligne par mois) :
  - `periode` (AAAA-MM), `date_depot` ;
  - `tva_collectee` : TVA collectée de la période, hors autoliquidation ;
  - `aic_base`, `aic_tva` ;
  - `lic_base` ;
  - `tva_deductible` : TVA déductible totale, autoliquidation comprise.
- `ca3_regul.csv` : régularisations déclarées sur une CA3 ultérieure. Champs : `declaree_dans`, `periode_concernee`, `rubrique` (`collectee` / `deductible`), `montant`.

## 6. Référentiels
- `annuaire.csv` : `siren`, `raison_sociale`, `emet_factures_electroniques` (1/0). Il indique si un fournisseur émet déjà des factures électroniques (couverture des flux).
- `vies.csv` : `vat_number`, `valid` (1/0). Résultat, simulé, de la vérification des numéros de TVA intracommunautaires.

## 7. Clés de rapprochement
| De | Vers | Clé |
|---|---|---|
| Flux (facture) | FEC (écriture `VT` / `AC`) | `invoice_id` = `PieceRef` |
| E-reporting paiement | Flux | `invoice_id` |
| E-reporting international | FEC | `invoice_id` = `PieceRef` (facture) ou `AL` + `invoice_id` (autoliquidation) |
| FEC (ligne de TVA) | CA3 | mois d'`EcritureDate` = `periode` ; régularisations via `periode_concernee` |
| FEC (fournisseur) | Annuaire | `CompAuxNum` sans le préfixe `F` = `siren` |

## 8. Règles de qualité appliquées à l'ingestion
- Le FEC a 18 colonnes ; les dates sont valides ; chaque écriture est équilibrée.
- Les montants du flux sont cohérents : `tva` = `ht` × taux, arrondi au centime.
- Une facture du flux sans écriture, ou une écriture sans facture, est un constat, pas un rejet.
- Une période sans CA3 entraîne le rejet de cette période, signalé.
- Les fichiers bruts sont lus dans la partition du client ; aucun contenu n'est transmis à un modèle de langage en V0.
