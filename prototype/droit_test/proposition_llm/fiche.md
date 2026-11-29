# Fiche de test — Exigibilité de la TVA sur acquisitions intracommunautaires (AIC)

*Proposition générée par l'IA, à relire par l'avocat et le data analyst.*
Début du travail : 2026-11-29 13:49:58 — Fin : 2026-11-29 13:52:10

## Objet
Vérifier que la TVA autoliquidée sur les AIC est déclarée sur la CA3 de la bonne période (`aic_tva`). La période se détermine comme suit :
- la taxe est exigible le **15 du mois suivant la livraison** (fait générateur) ;
- elle l'est **à la date de la facture** si la facture est délivrée avant ce 15.

Dans les faits, la période d'exigibilité est donc :
- le **mois M de livraison** si la facture est datée du mois M ;
- **M+1** dans tous les autres cas : facture du 1er au 14 de M+1, facture du 15 de M+1 ou plus tard, ou facture absente.

Ce découpage montre que l'erreur visée est surtout la suivante : une AIC facturée dans le mois de la livraison est reportée par habitude sur M+1.

## Données et champs utilisés
| Fichier | Champs | Usage |
|---|---|---|
| `ereporting_international.csv` | `invoice_id`, `flux` (= `AIC`), `date` (date de livraison), `tva_autoliquidable` (centimes) | Fait générateur et montant |
| FEC | `JournalCode` = `AC`, `PieceRef` = `invoice_id`, `PieceDate` | Date de la facture fournisseur |
| FEC | `JournalCode` = `OD`, `PieceRef` = `AL` + `invoice_id`, `CompteNum` = `445200`, `EcritureDate`, `Debit`/`Credit` (virgule décimale) | Contrôle secondaire : période et montant de l'autoliquidation comptabilisée |
| `ca3.csv` | `periode`, `aic_tva` (centimes) | Montant déclaré |

## Algorithme
1. Pour chaque ligne `AIC` de l'e-reporting international :
   - livraison = `date` ;
   - facture = plus petite `PieceDate` des écritures `AC` dont `PieceRef` = `invoice_id` ; à défaut, d'un autre journal hors `OD`/`BQ` ; à défaut, aucune.
2. Calcul de la date d'exigibilité :
   - limite = 15 du mois suivant la livraison ;
   - si la facture est absente ou datée au plus tôt de la limite, l'exigibilité est à la limite ;
   - sinon, elle est à la date de la facture ;
   - toutefois, si la facture est antérieure à la livraison, l'exigibilité est fixée à la date de livraison (« plancher », option `plancher_livraison`, voir incertitude 1).
3. Période = AAAA-MM de cette date. On cumule `tva_autoliquidable` par période.
4. Pour chaque période (union des périodes de la CA3 et des périodes recalculées), on calcule écart = `aic_tva` déclarée − montant recalculé.
5. Contrôles par pièce, qui servent à expliquer l'écart et ne sont pas cumulés :
   - facture absente du FEC ;
   - plusieurs dates de facture ;
   - facture antérieure à la livraison ;
   - OD `AL` absente ;
   - OD `AL` passée sur une période autre que la période d'exigibilité ;
   - montant de l'OD `AL` différent de `tva_autoliquidable`.
6. Constat si |écart| > seuil, ou si une période recalculée n'a pas de CA3.

## Seuil
**100 centimes (1 €) par période**, paramétrable (`seuil_centimes`). Justification : la CA3 réelle est déclarée en euros entiers. Les données du prototype étant en centimes des deux côtés, un seuil à 0 serait défendable.

## Ce que voit le client (écart de données, sans qualification)
> Période 2026-10 : TVA sur acquisitions intracommunautaires déclarée 0,00 € ; montant calculé à partir des dates de livraison (e-reporting) et des dates de facture (FEC) 2 000,00 € ; écart −2 000,00 €. Pièce concernée : FA1 (livraison 20/10/2026, facture 25/10/2026, autoliquidation comptabilisée le 15/11/2026).

Le message ne parle ni de « retard », ni d'« erreur », ni de « rappel » : il expose des données.

## Qualifications possibles pour l'avocat
- **Décalage de période sans incidence financière.** La TVA autoliquidée est en principe déductible sur la même CA3, ce qui produit un effet neutre en trésorerie si le droit à déduction est entier. C'est le cas le plus fréquent.
- **Insuffisance de déclaration sur la période M**, avec régularisation sur M+1. Exposition à l'intérêt de retard (LPF / CGI 1727) et éventuellement à une majoration. Pour les AIC, l'**amende de 5 % de l'art. 1788 A-4 CGI** vise le défaut d'autoliquidation lorsque la taxe est déductible ; je n'ai pas vérifié si elle s'applique à un simple décalage de période (à vérifier).
- **Défaut d'autoliquidation** : AIC e-reportée, mais rien en CA3 ni d'OD `AL`.
- **Sur-déclaration** sur une période, qui sera généralement la contrepartie d'un sous-déclaré sur une autre.
- **Problème de qualification de l'opération**, qui n'en est peut-être pas une AIC : flux mal codé dans l'e-reporting, bien non expédié depuis un autre État membre, fournisseur sans numéro valide (croiser avec `vies.csv`).
- **Date de facture contestable** : la `PieceDate` du FEC peut correspondre à la réception ou à la saisie, et non à la délivrance.

## Base légale
- CGI art. 269-2 d (version du 1/1/2023 au 31/12/2026) ; CIBS art. L. 214-3 à compter du 1/1/2027, même contenu.
- Fait générateur de l'AIC : CGI art. 269-1 b, qui renvoie au fait générateur de la livraison (référence à confirmer, je cite de mémoire).
- Source communautaire : directive 2006/112/CE, art. 68 et 69.
- Obligations de déclaration : CGI art. 287.

## Voie de régularisation
- **Période non prescrite et CA3 suivantes encore à déposer** : régularisation sur une CA3 ultérieure, en ligne « régularisations » / complément de TVA, avec intérêt de retard le cas échéant. La déduction correspondante est régularisée en parallèle. Le `ca3_regul.csv` du contrat ne prévoit que les rubriques `collectee` / `deductible` : la façon de tracer une régularisation `aic_tva` est à préciser.
- **Comptabilité** : extourner l'OD `AL` passée sur la mauvaise période et la repasser sur la période d'exigibilité, si l'exercice n'est pas clos.
- **Déclaration d'échanges de biens / état récapitulatif** : à vérifier par l'avocat si un décalage y est également à corriger. Ce point est hors du périmètre des données.

## Cas à construire
- **Cas positif (doit lever un constat)** : AIC livrée le 20/10/2026, facture fournisseur datée du 25/10/2026, `tva_autoliquidable` = 200 000. L'OD `AL` est passée le 15/11/2026 et la CA3 porte `aic_tva` = 0 sur 2026-10 et 200 000 de trop sur 2026-11.
  - Résultat attendu : deux constats d'écart, −2 000 € sur 2026-10 et +2 000 € sur 2026-11, pièce FA1.
  - Ce cas est implémenté dans `cas_test.py`.
- **Cas négatif (ne doit rien lever)** : AIC livrée le 10/10/2026, facture du 05/11/2026, OD `AL` et CA3 sur 2026-11. Une période sans AIC, déclarée à 0, ne doit rien lever non plus.
- **Cas limites à ajouter** :
  - facture datée exactement du 15 de M+1 (→ M+1) ;
  - livraison le 31/12 facturée le 31/12 (→ décembre) ;
  - facture antérieure à la livraison ;
  - avoir sur AIC (montant négatif) ;
  - AIC livrée en août 2026, exercice précédent, exigible en septembre 2026.

## Faux positifs connus et limites
- **Bords d'exercice.**
  - Les AIC livrées en août 2026 (exercice précédent) peuvent être exigibles et déclarées en septembre 2026. Si l'e-reporting fourni ne couvre que l'exercice, la CA3 de 2026-09 apparaîtra en sur-déclaration.
  - Inversement, les AIC livrées en août 2027 et exigibles en septembre 2027 produisent un constat `PERIODE_SANS_CA3`.
  - Il faut restreindre l'analyse aux périodes entièrement couvertes ou charger les données N−1 / N+1.
- **Date de facture.** `PieceDate` est la date que porte la pièce selon Acme. Elle peut différer de la date d'émission par le fournisseur, et la loi vise la « délivrance ». Les fournisseurs UE ne passent pas par le flux de facturation électronique domestique : aucune autre source de date n'existe dans les données.
- **Facture absente du FEC.** On applique le 15 de M+1. Si la facture existe hors FEC ou sous un autre `PieceRef`, la période peut être fausse.
- **Régularisations.** `ca3_regul.csv` n'est pas exploité : aucune rubrique AIC n'y figure. Une régularisation déclarée ailleurs créera un faux positif.
- **Ventilation de l'écart.** L'écart est calculé au niveau de la période. Les pièces « à examiner » sont des indices, pas une ventilation exacte de l'écart.
- **Avoirs.** Les avoirs (montants négatifs) sont cumulés tels quels. L'exigibilité d'un avoir sur AIC n'est pas traitée spécifiquement : je lui applique la même règle avec sa propre date.
- **Acomptes.** Les acomptes versés avant livraison ne rendent pas la TVA d'AIC exigible (pas d'équivalent de l'art. 269-2 a pour les AIC, à confirmer). Le test les ignore.
- **Séparateurs CSV.** `ereporting_international.csv` et `ca3.csv` sont lus avec `;` dans le `__main__` : le contrat ne précise le séparateur que pour `einvoicing.csv`. La fonction `run()` reçoit des données déjà chargées et n'est pas concernée.
- **Opérations assimilées.** Les transferts de biens propres et les autres opérations assimilées à des AIC ne sont pas identifiables séparément dans les données.

## Incertitudes
1. **Facture antérieure à la livraison.** Le texte dit « lors de la délivrance de la facture si elle intervient avant cette date », sans plancher. J'ai considéré, par défaut, que la taxe ne peut devenir exigible avant le fait générateur. Je n'en suis pas sûr. Pour les livraisons de biens, une facture d'acompte ne rend pas la TVA d'AIC exigible, mais une facture définitive émise avant l'expédition pourrait, à la lettre, le faire. Le choix est paramétrable (`plancher_livraison=False` = lecture littérale). **À trancher par l'avocat.**
2. **« Avant cette date ».** J'ai lu « avant » comme strictement antérieur au 15. C'est sans incidence sur la période, car le 15 de M+1 et une facture du 15 tombent dans le même mois.
3. **« Délivrance » de la facture.** J'assimile la délivrance à `PieceDate` du FEC, comme le prévoit l'énoncé. Juridiquement, la délivrance relève plutôt de l'émission ou de l'envoi par le fournisseur que de la date de saisie chez Acme. Je ne sais pas si `PieceDate` est la date de la facture fournisseur ou la date de réception.
4. **Fait générateur = colonne `date`.** Je prends la date de l'e-reporting comme date de livraison, selon l'énoncé. En pratique, la livraison intracommunautaire se situe à la date d'expédition ou de mise à disposition, que le CSV peut ne pas refléter exactement.
5. **Seuil de 1 €.** Ce choix est arbitraire. Je ne sais pas si les CA3 du jeu de données sont arrondies.
6. **Références annexes citées de mémoire, non vérifiées** : CGI 269-1 b, 1788 A-4, 1727 ; directive art. 68/69 ; CIBS L. 214-3 (repris de l'énoncé).
7. **Choix de la date de facture.** Si une facture a plusieurs écritures `AC` avec des `PieceDate` différentes, je retiens la plus ancienne. C'est un choix conservateur, qui avance l'exigibilité, et il est discutable.
8. **Comparaison avec la CA3 seule.** Je compare `aic_tva`, sans contrôler `aic_base` ni la cohérence avec la déduction (`tva_deductible`). Ces points pourraient faire l'objet de tests séparés.

## Fichiers
- `test_aic_exigibilite.py` :
  - `periode_exigibilite_aic(date_livraison, date_facture, plancher_livraison=True)` ;
  - `run(d, seuil_centimes=100, plancher_livraison=True, tous=False)`.
  - Exécutable en ligne de commande : `python test_aic_exigibilite.py intl.csv FEC.txt ca3.csv`.
- `cas_test.py` : 11 cas unitaires de la règle et 1 cas de bout en bout de `run()` (positif et négatif). Exécution : `python cas_test.py`.
