# Bibliothèque de tests TVA — fiches V0 (règles `2027.01-v0`)

> Ces fiches correspondent une à une aux tests du prototype (`prototype/engine.py`). Elles ont été rédigées par l'équipe projet à partir des textes ; **elles doivent être revues et signées par un avocat TVA** (double signature, cf. MOUSE-projet.md §5) avant tout usage client. 🔎 = référence à confirmer, notamment la correspondance avec le CIBS.
>
> Bases légales : CGI pour les faits générateurs jusqu'au 31/12/2026 ; CIBS à partir du 01/01/2027 (ordonnance n° 2025-1247). Les numéros CIBS restent à lire dans la table de concordance officielle. Unité : une déclaration CA3 mensuelle (un numéro de TVA × une période).
>
> **Principe commun.** Le test publie un **écart de données** (montant, pièces, période), **sans qualification juridique**. Les rubriques « qualifications possibles » et « voie de régularisation » guident la consultation de l'avocat ; elles ne sont jamais montrées telles quelles au client.

---

## T01 — CA3 miroir : TVA collectée (flux ↔ CA3 ↔ FEC)

- **Objet.** Recalculer, à partir des factures électroniques émises, la TVA collectée exigible de chaque mois, puis la rapprocher de la CA3 déposée et du FEC.
- **Données.**
  - `einvoicing.csv` (factures `EMISE`) : `date`, `nature`, `tva`, `option_debits`, `lifecycle_status` ;
  - `ereporting_paiements.csv` : `date_paiement` ;
  - FEC : comptes `445710`, lettrage `411000` (`DateLet`) ;
  - `ca3.csv` : `tva_collectee` ; `ca3_regul.csv`.
- **Algorithme.**
  1. Pour chaque facture émise, le mois d'exigibilité est :
     - pour les biens, ou les services avec option débits : le mois de la facture ;
     - pour les autres services : le mois d'encaissement (e-reporting, à défaut date de lettrage du FEC) ;
     - sans aucune donnée d'encaissement : « non vérifiable ».
  2. Miroir(m) = Σ TVA exigible en m.
  3. Déclaré(m) = CA3(m) + régularisations déclarées plus tard pour m.
  4. FEC(m) = solde créditeur de `445710` sur les écritures datées de m.
  5. Constat si |miroir − déclaré| > 1 € ou |FEC − déclaré| > 1 €.
  6. Si l'écart est inférieur à la TVA dont l'encaissement est inconnu et que le FEC concorde avec la CA3, le constat est « exigibilité non vérifiable » et n'est **pas publié**.
- **Seuil de publication.** 1 €. Seuil d'escalade vers l'avocat : à fixer par l'équipe (proposition : 50 k€).
- **Ce que voit le client.** « TVA collectée de [mois] : CA3 déclarée [x] €, recalculée depuis vos flux [y] €, FEC [z] €. Pièces candidates : [factures du flux absentes du FEC] ; [écritures validées après dépôt]. »
- **Qualifications possibles (avocat).**
  - Omission de déclaration : droits + intérêt de retard.
  - Décalage d'exigibilité : intérêts seulement.
  - Surdéclaration : TVA récupérable.
  - Avoir émis non imputé.
- **Base légale.**
  - Exigibilité : CGI art. 269-2 a) pour les livraisons, c) pour les prestations de services (encaissement, sauf option pour les débits).
  - Déclaration : CGI art. 287.
  - Intérêt de retard : CGI art. 1727.
  - 🔎 correspondance CIBS.
- **Base légale, périodes à partir de 2027 (CIBS).** CIBS art. L. 214-2 (ex-269-2 a), L. 214-6 et L. 214-9 (ex-269-2 c, option débits) ; déclaration (ex-art. 287) : numéro non relevé 🔎 ; art. 1727 : reste au CGI.
- **Voie de régularisation.**
  - Déclaration rectificative ou régularisation sur une CA3 ultérieure (droit à l'erreur, loi ESSOC) : réduction de 50 % de l'intérêt de retard en cas de rectification spontanée accompagnée du paiement (CGI art. 1727 V, sous conditions) ; en cours de contrôle, l'intérêt est ramené à 70 % (LPF art. L.62).
- **Cas positif** (jeu de référence) : A01 (facture omise, −1 830 €), A02 (avoir non imputé, +916 €), A03 (facture absente du FEC), A10 (40 écritures validées après dépôt, −150 026 €).
- **Cas négatif (piège)** : 12 + 8 écritures validées après le dépôt mais **reprises dans la CA3 suivante** (régularisations) → aucun constat. Services payés plus tard, déclarés au bon mois → aucun constat.
- **Faux positifs connus et limites.**
  - Sans les données de paiement des services, l'exigibilité est non vérifiable.
  - Les ventes B2C et les exportations (hors flux) ne sont pas encore traitées.
  - Taux réduits : la vérification de taux n'est pas faite ici.

## T02 — CA3 miroir : TVA déductible (flux ↔ CA3 ↔ FEC)

- **Objet.** Recalculer la TVA déductible de chaque mois à partir des factures électroniques reçues, de l'e-reporting international (autoliquidation) et, pour les fournisseurs pas encore couverts, du FEC. La rapprocher de la CA3 et du FEC.
- **Données.**
  - `einvoicing.csv` (factures `RECUE`) ; `ereporting_international.csv` (`AIC`) ;
  - FEC : comptes `445660`, `445668`, lettrage `401000` ;
  - `annuaire.csv` ; `ca3.csv` : `tva_deductible`.
- **Algorithme.**
  1. Une facture reçue comptabilisée **sans** ligne de TVA déductible est exclue : la dépense est passée TTC, la TVA n'est volontairement pas déduite.
  2. Mois de déduction :
     - pour les biens, les services avec option débits, ou une facture non comptabilisée : le mois de la facture ;
     - pour les autres services : le mois de paiement (lettrage `401`).
  3. On ajoute la TVA autoliquidable des AIC de l'e-reporting.
  4. On ajoute la TVA déduite au FEC pour les fournisseurs non couverts (annuaire = 0).
  5. Constat si |miroir − déclaré| > 1 € ou |FEC − déclaré| > 1 €.
- **Ce que voit le client.** Même présentation que T01, avec la part des achats couverte par les flux.
- **Qualifications possibles.**
  - Déduction sans pièce : droits.
  - Déduction anticipée sur services : intérêts.
  - Avoir reçu non régularisé : droits.
  - Déduction omise : TVA récupérable.
  - AIC non autoliquidée : voir T05.
- **Base légale.**
  - Droit à déduction : CGI art. 271 I (il naît lorsque la taxe devient exigible chez le redevable, art. 271 I-2) et 271 II-1-a (détention d'une facture).
  - Imputation d'une déduction omise : CGI ann. II art. 208 (jusqu'au 31 décembre de la 2ᵉ année suivant l'omission, **avec inscription distincte**).
  - Réclamation : LPF art. L.190 et R*196-1.
- **Base légale, périodes à partir de 2027 (CIBS).** CIBS art. L. 222-2 et L. 222-3 (ex-271 I-2), L. 221-2 (ex-271 II-1), L. 214-6 (ex-269-2 c), L. 226-11 (ex-ann. II art. 208, déclarations ultérieures) et L. 226-12 (délai), d'après la table de concordance officielle. Ces articles réglementaires deviennent des articles en L. : texte à relire sur Légifrance avant toute citation orale.
- **Voie de régularisation.**
  - Reversement par régularisation sur CA3 (droits + intérêts).
  - Imputation de la TVA omise sur une CA3 ultérieure.
  - Hors délai : réclamation.
- **Cas positif** : A04 (CA3 > FEC de 182 000 € en février 2027), A05 (avoir reçu non régularisé), A06 et A07 (factures reçues non comptabilisées : TVA récupérable), A08, A11, A15 (déduction à la facture d'une prestation payée deux mois plus tard).
- **Cas négatif** :
  - 140 factures papier de PME non couvertes, reprises du FEC, ne déclenchent rien (filtre de couverture) ;
  - deux dépenses comptabilisées TTC (hôtel, cadeaux) ne déclenchent rien (choix de déduction).
- **Faux positifs connus et limites.**
  - Annuaire de couverture incomplet : risque de faux « achat sans facture électronique ».
  - Les redevables partiels (coefficient de déduction) ne sont pas traités en V0.
  - Limite sur les AIC : l'exigibilité des AIC suit l'art. 269-2 d (le 15 du mois suivant le fait générateur, ou la date de la facture si elle est antérieure) ; le V0 retient le mois de la facture.

## T03 — Facture du flux sans écriture comptable

- **Objet.** Toute facture électronique émise ou reçue doit avoir une écriture (`VT` / `AC`) avec la même `PieceRef`.
- **Algorithme.** Facture du flux absente des pièces du FEC dans le journal attendu → constat, avec la TVA de la facture.
- **Ce que voit le client.** « Facture [n°] du [date], [émise/reçue], TVA [x] €, sans écriture comptable. »
- **Qualifications possibles.**
  - Émise : vente non enregistrée ni déclarée (droits, caractère probant de la comptabilité).
  - Reçue : déduction oubliée (TVA récupérable) ou facture contestée.
  - Avoir reçu non comptabilisé : déduction à reverser.
- **Base légale.**
  - Obligation de facturation : CGI art. 289 ; facturation électronique : CGI art. 289 bis 🔎.
  - Déduction : CGI art. 271 ; comptabilité : C. com. art. L.123-12 et suivants.
- **Base légale, périodes à partir de 2027 (CIBS).** CIBS art. L. 216-36 et L. 216-37 (ex-289 bis), L. 221-2 (ex-271).
- **Voie de régularisation.** Comptabilisation, puis régularisation de la CA3 (voir T01/T02).
- **Cas positif** : A03, A05, A06, A07.
- **Cas négatif** : les factures du flux bien comptabilisées (plus de 2 500) ne déclenchent rien.
- **Limites.** Un rapprochement par numéro de facture suppose une `PieceRef` fiable. Une V1 ajoutera un rapprochement approché (montant, date, tiers).

## T04 — Écriture d'achat avec TVA déduite, sans facture électronique (fournisseur couvert)

- **Objet.** Une écriture d'achat avec TVA déduite, chez un fournisseur qui émet déjà des factures électroniques, doit correspondre à une facture du flux.
- **Algorithme.** Écriture `AC` avec ligne `445660` ou `445668`, fournisseur présent dans l'annuaire avec `emet = 1`, `PieceRef` absente des factures reçues → constat.
- **Qualifications possibles.**
  - Facture papier d'un fournisseur soumis à l'obligation (valeur de la pièce à apprécier).
  - Facture d'un autre fournisseur.
  - Écriture sans pièce : déduction à reverser.
- **Base légale.**
  - CGI art. 271 II-1-a (la déduction suppose une facture conforme).
  - CGI art. 289 bis (obligation de facturation électronique) ; l'émetteur encourt l'amende de l'art. 1737 III (50 € par facture, plafond 15 000 € par an) ; l'effet sur le droit à déduction du destinataire relève de la consultation de l'avocat.
- **Base légale, périodes à partir de 2027 (CIBS).** CIBS art. L. 221-2 (ex-271 II-1), L. 216-36 (ex-289 bis) ; art. 1737 : reste au CGI.
- **Voie de régularisation.** Obtenir la facture électronique, ou reverser la TVA déduite.
- **Cas positif** : A08.
- **Cas négatif** : les 140 factures papier de PME **non couvertes avant le 01/09/2027** ne déclenchent rien. Sans le filtre de couverture : 142 faux positifs (rapport, ablation).
- **Limites.** Il dépend de la qualité de l'annuaire. Les fournisseurs étrangers sont exclus (voir T05).

## T05 — Acquisition intracommunautaire sans autoliquidation

- **Objet.** Chaque AIC déclarée en e-reporting doit être autoliquidée au FEC (compte `445200`) et donc à la CA3.
- **Algorithme.** AIC de `ereporting_international.csv` sans ligne `445200` sur la pièce ou sur `AL` + pièce → constat, avec la base HT et la TVA autoliquidable.
- **Qualifications possibles.** Si la TVA était intégralement déductible, l'opération est neutre en droits, mais une **amende de 5 % de la TVA non autoliquidée** est encourue. Sinon : droits + intérêts.
- **Base légale.**
  - AIC : CGI art. 256 bis.
  - Amende : CGI art. 1788 A-4 (5 % de la TVA déductible non autoliquidée).
  - Exigibilité propre aux AIC : le 15 du mois suivant le fait générateur, ou la date de la facture si elle est antérieure (CGI art. 269-2 d).
- **Base légale, périodes à partir de 2027 (CIBS).** CIBS art. L. 211-5 (ex-256 bis I 1°), L. 214-3 (ex-269-2 d), L. 218-2 (ex-art. 1695, sans entrée propre pour le II) ; art. 1788 A : reste au CGI.
- **Voie de régularisation.** Autoliquidation sur la CA3 de régularisation (collectée et déductible) ; demande de modération de l'amende selon le contexte.
- **Cas positif** : A09 (5 acquisitions, 2,1 M€ HT, 420 000 € de TVA ; amende théorique 21 000 €).
- **Cas négatif** : 35 AIC correctement autoliquidées ne déclenchent rien.
- **Limites.** L'autoliquidation à l'importation (CGI art. 1695 II jusqu'au 31/12/2026, puis CIBS ; rapprochement avec les données douanières) n'est pas encore couverte : fiche à ajouter.

## T06 — Écritures de TVA validées après le dépôt de la CA3, non régularisées

- **Objet.** Repérer les écritures de TVA d'une période validées après le dépôt de la CA3 de cette période et **non reprises** en régularisation.
- **Algorithme.**
  1. Lignes `445710` et `445660` dont la `ValidDate` est postérieure à la date de dépôt de la CA3 du mois d'`EcritureDate`.
  2. Somme par période et rubrique, moins les régularisations déclarées pour cette période (`ca3_regul.csv`).
  3. Reste > 1 € → constat, avec la liste des écritures (`EcritureNum`, `ValidDate`).
- **Qualifications possibles.**
  - Omission de déclaration.
  - Déduction oubliée.
  - Simple écriture de correction déjà traitée autrement (à documenter).
- **Base légale.** CGI art. 287 ; caractère probant de la comptabilité (C. com. art. L.123-12 et suivants).
- **Base légale, périodes à partir de 2027 (CIBS).** Déclaration (ex-art. 287) : numéro non relevé 🔎 ; Code de commerce inchangé.
- **Voie de régularisation.** Régularisation sur la CA3 suivante, ou déclaration rectificative.
- **Cas positif** : A10 (40 écritures, 150 026 € de TVA collectée), A11.
- **Cas négatif** : 20 écritures tardives **régularisées** sur la CA3 suivante ne déclenchent rien. Sans prise en compte des régularisations : 4 faux positifs (ablation).
- **Limites.** La date de dépôt est celle de `ca3.csv`. Les régularisations sont agrégées par période et rubrique, pas par écriture.

## T07 — Livraison intracommunautaire exonérée vers un numéro de TVA invalide

- **Objet.** L'exonération d'une LIC suppose que l'acquéreur soit identifié à la TVA dans un autre État membre et ait communiqué son numéro.
- **Algorithme.** LIC de l'e-reporting dont `partner_vat` est invalide ou inconnu au VIES → constat, avec la base HT exonérée.
- **Qualifications possibles.** Exonération remise en cause : TVA française exigible sur la base. Ou numéro erroné à corriger (preuve de la qualité d'assujetti).
- **Base légale.** CGI art. 262 ter I (conditions de fond, et à condition que l'état récapitulatif soit déposé et complet) ; état récapitulatif : CGI art. 289 B.
- **Base légale, périodes à partir de 2027 (CIBS).** CIBS art. L. 213-13 et L. 213-12 (ex-262 ter I), L. 216-46 (ex-289 B).
- **Voie de régularisation.** Obtention d'un numéro valide et preuve ; à défaut, taxation et régularisation de la CA3.
- **Cas positif** : A12 (3 livraisons vers un numéro invalide).
- **Cas négatif** : 80 LIC vers des numéros valides ne déclenchent rien.
- **Limites.** VIES simulé dans le prototype ; en production, interrogation datée du service VIES et conservation de la preuve.

## T08 — TVA déduite sur une dépense exclue du droit à déduction (libellés)

- **Objet.** Repérer la TVA déduite sur des dépenses exclues : logement ou hébergement, cadeaux au-delà du seuil, véhicules de tourisme.
- **Algorithme.**
  - V0 : règles sur `EcritureLib` (hébergement, hôtel, nuitée ; cadeau ; véhicule de tourisme), **seulement si** l'écriture comporte une TVA déduite.
  - Cible : classification des libellés par LLM, avec protocole d'évaluation (300 libellés étiquetés ; précision et rappel comparés aux mots-clés).
- **Qualifications possibles.**
  - Exclusion confirmée : reversement.
  - Dépense déductible : hébergement refacturé, cadeau de faible valeur sous le seuil par bénéficiaire, véhicule utilitaire.
- **Base légale.** CGI ann. II art. 206 IV-2 (exclusions) 🔎 numérotation des alinéas ; seuil des cadeaux de très faible valeur : 73 € TTC par objet, par an et par bénéficiaire (CGI ann. IV art. 28-00 A).
- **Base légale, périodes à partir de 2027 (CIBS).** CIBS art. L. 221-32 (ex-206 IV-2 1°, logement), L. 221-24 et L. 221-27 (ex-206 IV-2 3°, cadeaux et faible valeur), L. 221-36 (ex-206 IV-2 6°, véhicules conçus pour transporter des personnes ou à usages mixtes), L. 221-37 (ex-206 IV-2 7°, services afférents aux biens exclus : location, entretien, réparation).
- **Voie de régularisation.** Reversement de la TVA indûment déduite sur une CA3 de régularisation.
- **Cas positif** : A13 (hébergement du personnel), A14 (cadeaux clients).
- **Cas négatif** : un hôtel et des cadeaux comptabilisés TTC (non déduits) ne déclenchent rien.
- **Limites.** Mots-clés fragiles face aux libellés hétérogènes ; c'est précisément le cas d'usage du LLM.

---

## Fiches à ajouter (V1)

- Autoliquidation à l'importation (CGI art. 1695 II ; données douanières ↔ CA3).
- État récapitulatif (CGI art. 289 B) ↔ CA3 ; EMEBI pour contrôle.
- Coefficient de déduction et régularisations annuelles des redevables partiels.
- Sous-traitance BTP (CGI art. 283-2 nonies).
- Services de prestataires non établis (CGI art. 283-2).
- Mentions obligatoires des factures électroniques (nouvelles mentions de la réforme 🔎).
- Sanctions propres à la facturation électronique et à l'e-reporting : 50 € par facture, plafond 15 000 € par an (CGI art. 1737 III) ; 500 € par transmission, plafond 15 000 € par an (CGI art. 1788 D) ; première infraction régularisée dans les 30 jours exonérée.
- TVA et ajustements de prix de transfert (CJUE, 4 sept. 2025, Arcomet Towercranes, C-726/23 ; lecture des conventions par Contract AI).
- Volet Legal : délais de paiement (C. com. art. L.441-10, L.441-16) ; mentions des factures (art. L.441-9).
