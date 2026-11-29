# Bibliothèque de tests TVA — fiches ajoutées en V0.1 (règles `2027.01-v0.1`)

> Ces trois tests ont été ajoutés après le jeu en aveugle n°1 (voir `prototype/out/RAPPORT.md` §5.4). Ils sont à **revoir et signer par un avocat TVA** avant tout usage client. Bases légales : CGI pour les faits générateurs jusqu'au 31/12/2026, CIBS ensuite (numéros à lire dans la table de concordance officielle).

## T09 — Doublon probable d'écriture d'achat
- **Objet.** Repérer une facture d'achat comptabilisée deux fois, avec deux déductions de TVA.
- **Données.** FEC, écritures `AC` : `CompAuxNum` du compte `401000`, `PieceDate`, montant TTC, lignes `445660`/`445668` ; flux des factures reçues.
- **Algorithme.**
  1. Regrouper les écritures d'achat par fournisseur, date de pièce et montant TTC.
  2. Constat si un groupe compte au moins deux écritures **et** qu'au moins une pièce est absente du flux.
  3. L'écart publié est la TVA déduite sur les écritures en surnombre.
- **Pourquoi « au moins une pièce hors flux ».** Deux factures électroniques distinctes du même fournisseur, du même jour et du même montant ont chacune un identifiant de plateforme : ce n'est pas un doublon (piège P08 du jeu en aveugle n°1).
- **Qualifications possibles (avocat).** Double déduction : reversement de la TVA de la seconde écriture. Ou deux opérations réelles : à documenter (bons de commande, livraisons).
- **Base légale.** CGI art. 271 (une facture ouvre droit à une seule déduction).
- **Base légale, périodes à partir de 2027 (CIBS).** CIBS art. L. 221-2 (ex-271).
- **Voie de régularisation.** Extourne de l'écriture en double et régularisation de la CA3.
- **Cas positif.** B06 du jeu en aveugle n°1 (facture papier d'une PME saisie deux fois).
- **Cas négatif.** P08 (deux factures électroniques distinctes, même jour, même montant).
- **Limites.** Un doublon saisi avec une date ou un montant légèrement différents échappe au test. Une V1 ajoutera un rapprochement approché.

## T10 — Avoir reçu dans le flux, comptabilisé sans extourne de TVA
- **Objet.** Un avoir reçu réduit la TVA déductible. Comptabilisé TTC en produit, il laisse la déduction d'origine intacte.
- **Données.** Flux : factures `RECUE` de type `AVOIR` ; FEC : écriture `AC` de même `PieceRef`.
- **Algorithme.** Avoir reçu dont l'écriture ne comporte aucune ligne `445660`/`445668` → constat. L'écart publié est la TVA de l'avoir à reverser.
- **Différence avec une dépense passée TTC.** Une **facture** passée TTC peut traduire une non-déduction volontaire (dépense exclue). Un **avoir** passé TTC ne le peut pas : la déduction initiale doit être réduite.
- **Qualifications possibles.** Reversement de la TVA de l'avoir, ou facture d'origine elle-même non déduite (à vérifier).
- **Base légale.** CGI art. 271 ; directive 2006/112/CE art. 185 (régularisation de la déduction en cas de réduction de prix ; l'art. 272-1 vise le vendeur, pas le preneur) 🔎 BOFiP.
- **Base légale, périodes à partir de 2027 (CIBS).** CIBS art. L. 221-2 (ex-271) ; directive 2006/112/CE art. 185.
- **Voie de régularisation.** Extourne de la TVA sur la CA3 de la période de l'avoir.
- **Cas positif.** B07 du jeu en aveugle n°1.
- **Cas négatif.** Billets de train (factures, pas avoirs) passés TTC sans déduction : piège P05.

## T11 — Prestation reçue d'un fournisseur de l'UE sans autoliquidation
- **Objet.** Une prestation B2B rendue par un prestataire établi dans un autre État membre est en principe imposable en France, chez le preneur, par autoliquidation.
- **Données.** FEC, écritures `AC` d'un fournisseur dont l'auxiliaire porte un numéro de TVA étranger ; absence d'une ligne `445200` (sur la pièce ou sur l'OD `AL` + pièce) ; exclusion des AIC de biens déclarées en e-reporting (traitées par T05).
- **Algorithme.** Écriture d'achat d'un fournisseur UE, hors AIC déclarées, sans autoliquidation → constat, avec la base HT.
- **Qualifications possibles.**
  - TVA autoliquidable omise : neutre en droits si la TVA est déductible, mais amende de 5 % (CGI art. 1788 A-4).
  - Ou prestation hors champ, ou dont le lieu est à l'étranger : à qualifier.
- **Base légale.** CGI art. 259 (lieu des prestations B2B) et 283-2 (redevabilité du preneur) ; amende CGI art. 1788 A-4.
- **Base légale, périodes à partir de 2027 (CIBS).** Ex-art. 259 : numéro non relevé 🔎 ; ex-283-2 : article éclaté par alinéas dans la table, numéro à confirmer 🔎 ; art. 1788 A : reste au CGI.
- **Voie de régularisation.** Autoliquidation sur une CA3 de régularisation (collectée et déductible).
- **Cas positif.** B04 du jeu en aveugle n°1.
- **Cas négatif.** Les AIC de biens correctement autoliquidées ne déclenchent rien.
- **Limites.** Les prestations de prestataires hors UE ne sont pas couvertes. Le test suppose que l'auxiliaire fournisseur porte le numéro de TVA étranger.
