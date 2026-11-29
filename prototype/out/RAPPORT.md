# Mouse V0 — rapport d'évaluation du prototype

> **Avertissement.** Données **fictives** (Acme Industrie SAS). Un rappel mesuré sur données synthétiques **n'est pas** une performance réelle : la performance réelle se mesure en bêta par le taux de constats jugés pertinents par l'avocat (cible ≥ 70 %). Le moteur ne qualifie rien juridiquement : il publie des **écarts de données**.

Version des règles évaluées : `2027.01-v0.1`. Registre de gel (`out/GEL-MOTEUR.txt`) : V0 `5d09eee65565218b…` (gel du moteur : 2026-11-29T12:09:54Z, archivé dans `engine_v0.py`) ; V0.1 `901da1a3eebd8fba…` (gel du moteur V0.1 : 2026-11-29T12:33:21Z, `engine.py`).

## 1. Ce qui est réel, ce qui est simulé

| Brique | Statut |
|---|---|
| Moteur de rapprochement (CA3 miroir) et 11 tests | **Réel** : code exécuté, résultats ci-dessous |
| FEC (format art. A.47 A-1 LPF) | Réel dans sa forme, contenu fictif ; Test Compta Demat (testeur officiel DGFiP, code non modifié, v1_00_06) : structure « apparaît conforme », 0 erreur, 0 avertissement (prototype/out/test-compta-demat/) |
| Flux e-invoicing, e-reporting | Contenu fictif ; flux disponible en CSV et en **UBL 2.1 validé (schéma OASIS et schematron EN 16931)** (§2 bis) ; **connecteur plateforme agréée simulé** |
| VIES | Simulé (fichier de résultats) |
| Classification des libellés | Règles par mots-clés dans le moteur ; LLM **évalué hors moteur** (§5 bis), non intégré |
| RAG juridique daté, écran avocat, consultation, Mouse Dossier | Non construits : scénarisés dans la démo |
| Chaîne droit → test | Exercée sur des textes réels (§5 ter), relue par l'équipe et non par un avocat ; intégration au moteur en V0.2 |

## 2. Volumes et temps d'exécution

- FEC : **14 618 lignes** · flux e-invoicing : **2 609 factures** · e-reporting : 281 paiements, 123 opérations internationales · 12 CA3.
- Chargement : 0.17 s · exécution des 11 tests : **0.11 s** (poste standard, Python, sans optimisation).
- Coût LLM : **0 €** en V0 (aucun appel à un modèle de langage).

## 2 bis. Chaîne de données au format réel : flux en UBL 2.1

- **2609 documents UBL 2.1** générés à partir du flux d'Acme (51 avoirs en CreditNote, les autres en Invoice).
- **Validation contre le schéma officiel OASIS UBL 2.1** : 2609 valides sur 2609.
- **Relecture des XML** : 2609 documents sur 2609 identiques, champ par champ, au flux d'origine.
- **Moteur sur le flux relu depuis l'UBL** : constats **identiques** à ceux du flux CSV.
- Durée totale : 64.6 s.
- Validation sémantique EN 16931 : voir ci-dessous (`en16931_validate.py`). Limites : profil français de la réforme non vérifié ; nature et option pour les débits portées en note faute de champ structuré dans la source ; adresses fictives.

- Schematron officiel EN 16931 (UBL), fichier `EN16931-UBL-validation.xslt` : **2609 documents sans erreur fatale sur 2609**.
- Erreurs fatales par règle : aucune.
- Avertissements par règle : aucun.
- Historique : un premier passage donnait 0 document conforme sur 200 (règles BR-08 et BR-10 : adresses postales ; BR-S-02 : numéro de TVA du vendeur). Le générateur UBL a été complété (adresses, numéro de TVA calculé à partir du SIREN), puis la validation relancée sur tout le flux.

## 3. Résultats sur le jeu de référence (15 anomalies injectées)

| Approche | Rappel | Précision | Constats publiés | Faux positifs | Anomalies manquées |
|---|---|---|---|---|---|
| Mouse | 100% | 100% | 31 | 0 | — |
| Naïf (sans exigibilité, sans couverture, sans régularisations, sans choix de déduction) | 100% | 17% | 185 | 154 | — |
| Revue classique (FEC ↔ CA3, sans flux) | 53% | 100% | 12 | 0 | A03, A05, A06, A07, A08, A09, A15 |
| Ablation : sans exigibilité | 100% | 76% | 41 | 10 | — |
| Ablation : sans filtre de couverture | 100% | 18% | 173 | 142 | — |
| Ablation : sans régularisations | 100% | 89% | 35 | 4 | — |
| Ablation : sans choix de déduction | 100% | 94% | 33 | 2 | — |

Lecture :
- La **revue classique** (FEC ↔ CA3, ce qu'on sait faire aujourd'hui sans les flux) rate les anomalies qui ne se voient qu'en confrontant les flux : factures absentes de la comptabilité, avoirs non régularisés, achats sans facture électronique, AIC non autoliquidées, déduction anticipée sur services.
- Les **ablations** montrent ce que chaque règle évite comme faux positifs : filtre de couverture (factures papier des PME hors flux), exigibilité (services à l'encaissement), régularisations sur CA3 suivante, choix de déduction (dépenses comptabilisées TTC).

## 4. Robustesse (jeux générés avec d'autres graines)

| Profil · approche | n | Rappel | Précision | Faux positifs (moy.) |
|---|---|---|---|---|
| industrie · Mouse | 20 | 100.0% ± 0.0% | 100.0% ± 0.0% | 0.0 |
| industrie · Naïf (sans exigibilité, sans couverture, sans régularisations, sans choix de déduction) | 20 | 100.0% ± 0.0% | 16.8% ± 0.0% | 154.0 |
| industrie · Revue classique (FEC ↔ CA3, sans flux) | 20 | 53.3% ± 0.0% | 100.0% ± 0.0% | 0.0 |
| industrie · Ablation : sans exigibilité | 20 | 100.0% ± 0.0% | 75.6% ± 0.0% | 10.0 |
| industrie · Ablation : sans filtre de couverture | 20 | 100.0% ± 0.0% | 17.9% ± 0.0% | 142.0 |
| industrie · Ablation : sans régularisations | 20 | 100.0% ± 0.0% | 88.6% ± 0.0% | 4.0 |
| industrie · Ablation : sans choix de déduction | 20 | 100.0% ± 0.0% | 93.0% ± 1.3% | 2.4 |
| services · Mouse | 5 | 100.0% ± 0.0% | 100.0% ± 0.0% | 0.0 |
| services · Naïf (sans exigibilité, sans couverture, sans régularisations, sans choix de déduction) | 5 | 100.0% ± 0.0% | 16.8% ± 0.0% | 154.0 |
| services · Revue classique (FEC ↔ CA3, sans flux) | 5 | 53.3% ± 0.0% | 100.0% ± 0.0% | 0.0 |
| services · Ablation : sans exigibilité | 5 | 100.0% ± 0.0% | 75.6% ± 0.0% | 10.0 |
| services · Ablation : sans filtre de couverture | 5 | 100.0% ± 0.0% | 17.9% ± 0.0% | 142.0 |
| services · Ablation : sans régularisations | 5 | 100.0% ± 0.0% | 88.6% ± 0.0% | 4.0 |
| services · Ablation : sans choix de déduction | 5 | 100.0% ± 0.0% | 93.4% ± 1.1% | 2.2 |

Limite : les anomalies de ces jeux sont de mêmes familles que celles du jeu de référence. C'est le **jeu en aveugle** (§5) qui mesure ce que le moteur rate.

## 5. Jeux en aveugle

Procédure : moteur gelé (empreinte SHA-256 dans `out/GEL-MOTEUR.txt`), puis un agent IA indépendant (modèle de langage lancé dans un contexte séparé), qui n'a vu ni le code ni le document projet, conçoit des anomalies et des pièges et les injecte dans un jeu de base. Notation stricte (`blind_eval.py`) : seuls comptent les constats nouveaux par rapport au jeu de base, et une détection mensuelle n'est créditée que si l'écart ajouté égale le montant de l'anomalie.

### 5.1 Jeu en aveugle n°1, moteur V0 gelé

Moteur évalué : `engine_v0.py`, règles `2027.01-v0`, empreinte `5d09eee65565218b…` (présente dans le registre de gel : oui). Jeu conçu par un agent IA indépendant, sans accès au moteur, aux tests ni au document projet. Notation stricte : seuls comptent les constats nouveaux par rapport au jeu de base ; une détection mensuelle n'est créditée que si l'écart ajouté égale le montant de l'anomalie (à 1 € près).

- **Anomalies détectées au montant exact : 4 / 10** (rappel 40%, IC 95 % de Wilson 17%–69%) ; 2 autre(s) signalée(s) avec un montant faussé.
- **Fausses alertes : 3 constat(s) nouveau(x) non expliqué(s) par une anomalie**, sur 9 (précision 67%, IC 95 % 35%–88%). Pièges mis en cause sans ambiguïté (pièce citée ou montant identique) : 1 / 10 ; l'attribution des autres fausses alertes est analysée sous le tableau.

| # | Type | Description (agent concepteur) | Article | Résultat |
|---|---|---|---|---|
| B01 | anomalie | CA3 de 2027-05 : TVA déductible déclarée 228508,07 € au lieu de 218508,07 € comptabilisés (erreur de report sur le formulaire, +10000,00 €), sans aucune pièce ni écriture correspondante. | Art. 271 I et 287-1 CGI ; art. 1729 CGI (insuffisance de déclaration) | T02 |
| B02 | anomalie | Prestation de services FV2601243 (sans option débits) encaissée le 20270303 (e-reporting de paiement transmis, règlement lettré) mais l'OD d'exigibilité 445740 -> 445710 n'a jamais été passée : la TVA reste en 445740 à la clôture et n'a pas été déclarée sur la CA3 de 2027-03. | Art. 269-2 c et 287-1 CGI | écart modifié, montant masqué ou différent (T01) |
| B03 | anomalie | Acquisition intracommunautaire FA2701125 (DE593437165, 21617,23 €  HT, présente dans l'e-reporting international) comptabilisée en achat mais jamais autoliquidée : ni OD AL, ni base/TVA AIC sur la CA3 de 2027-01 (TVA due 4323,45 € omise ; droit à déduction corrélatif non exercé, opération neutre mais omise). | Art. 256 bis I, 269-2 d et 283 CGI ; art. 1788 A-4 CGI (amende 5 %) | T02, T05 |
| B04 | anomalie | Prestation de services B2B facturée HT par un prestataire allemand (FA2701160, 24500,00 € HT, compte 622600) : lieu d'imposition en France, TVA due par Acme (autoliquidation) non constatée et non déclarée sur la CA3 de 2027-08 (TVA 4900,00 € ; neutre si déduction, mais omission sanctionnée). | Art. 259 et 283-2 CGI ; art. 1788 A-4 CGI | écart modifié, montant masqué ou différent (T01) |
| B05 | anomalie | Vente de produits finis industriels FV2700277 facturée et déclarée au taux de 10 % (36825,52 € HT) au lieu du taux normal de 20 % : TVA collectée insuffisante de 3682,55 € sur 2027-05 (flux, FEC et CA3 cohérents entre eux, l'erreur est sur le taux). | Art. 278 CGI (taux normal) ; art. 278-0 bis et 279 CGI (taux réduits, liste limitative) | **non détectée** |
| B06 | anomalie | Facture papier d'un fournisseur PME (hors flux électronique) saisie deux fois : FA2600974 (09/2026, réglée) puis FA2601161 (10/2026) avec la même date de pièce, le même fournisseur et les mêmes montants ; le doublon n'est jamais réglé (solde 401 ouvert) mais sa TVA (472,88 €) est déduite sur la CA3 de 2026-10. | Art. 271 I et II-1 a CGI ; art. 230 ann. II CGI | **non détectée** |
| B07 | anomalie | Avoir reçu FA2701162 (ristourne FOURNISSEUR GE-ETI 16, 12500,00 € HT / 2500,00 € TVA, présent dans le flux) comptabilisé TTC en 609000 sans extourne de la TVA déductible : la déduction de 2027-03 n'est pas réduite de 2500,00 €. | Art. 271 I-1 et 272-1 CGI ; art. 289 I-1 CGI (avoir) | **non détectée** |
| B08 | anomalie | Livraison de biens facturée le 2026-09-28 (FV2600434, flux et PieceDate de septembre) mais enregistrée avec une EcritureDate au 04/10/2026 : TVA de 6247,62 € déclarée sur la CA3 de 2026-10 au lieu de 2026-09 (retard d'un mois). | Art. 269-1 a et 269-2 a CGI ; art. 287-1 CGI ; art. 1727 CGI (intérêt de retard) | T01 |
| B09 | anomalie | TVA déduite (1280,00 €, CA3 2026-12) sur l'entretien et la réparation de véhicules de tourisme de la direction (FA2601163, compte 615500) : services afférents à des biens exclus du droit à déduction. | Art. 206 IV-2-6° ann. II CGI | **non détectée** |
| B10 | anomalie | Prestation de services reçue FA2700824 (sans option pour les débits) : TVA de 536,04 € portée directement en 445660 et déduite sur la CA3 de 2027-04, alors que le prestataire n'en est redevable qu'à l'encaissement (paiement en 2027-06) ; OD DED supprimée. | Art. 271 I-2 et 269-2 c CGI | T02 |
| P01 | piege | Prestation de services FV2701715 de janvier 2027 (38 500 € HT), contestée par le client et toujours impayée au 31/08/2027 : TVA (7700,00 €) maintenue en 445740, absente des CA3 et de l'e-reporting de paiement. Correct : la TVA sur services n'est exigible qu'à l'encaissement. | Art. 269-2 c CGI | non déclenché ✓ |
| P02 | piege | Facture papier FA2601164 d'une PME (FOURNISSEUR PME 04, annuaire : n'émet pas encore de factures électroniques) pour une maintenance de 19 800 € HT : absente du flux, TVA (3960,00 €) déduite au paiement en 2026-11. Correct : l'obligation d'émission des PME ne s'applique qu'au 01/09/2027 ; une facture papier régulière ouvre droit à déduction. | Art. 271 I-2 et II-1 a CGI ; art. 289 bis CGI et art. 91 loi n° 2023-1322 (calendrier) | **déclenché à tort** (T02 2026-11) |
| P03 | piege | TVA déductible de la facture FA2600077 (4961,04 €) omise sur la CA3 de 2026-09 (CA3 < FEC) puis intégralement récupérée sur la CA3 de 2026-11 via ca3_regul (période concernée 2026-09). Correct : la déduction omise peut figurer sur une déclaration ultérieure. | Art. 208 I ann. II CGI ; art. 271 CGI | non déclenché ✓ |
| P04 | piege | Sous-traitance reçue FA2701165 (23 000 € HT) d'un prestataire ayant opté pour les débits (mention portée sur la facture, option_debits=1) : TVA (4600,00 €) déduite dès la facture en 2027-08 alors que la facture n'est pas payée à la clôture. Correct : la TVA est exigible chez le prestataire au débit, la déduction suit. | Art. 269-2 c CGI (option pour les débits) ; art. 271 I-2 CGI | non déclenché ✓ |
| P05 | piege | Facture électronique FA2701166 de transport de personnes (billets de train, 10 %, TVA 420,00 € visible dans le flux) comptabilisée TTC en 625100 sans aucune déduction. Correct : la TVA sur le transport de personnes est exclue du droit à déduction. | Art. 206 IV-2-4° ann. II CGI | non déclenché ✓ |
| P06 | piege | Avoir FV2701717 du 20/01/2027 annulant totalement la facture FV2601716 (2026-10-21) restée impayée (marchandise refusée) : TVA collectée réduite de 5432,80 € sur la CA3 de 2027-01, et non sur la période de la facture d'origine ; 411 lettré facture/avoir. Correct : l'imputation se fait sur la période d'émission de l'avoir. | Art. 272-1 CGI ; art. 289 I-1 CGI ; art. 242 nonies A ann. II CGI | non déclenché ✓ |
| P07 | piege | Prestation de maintenance FV2701718 facturée HT (17 600 € en 706000, sans TVA) à un client allemand assujetti (DE844611708, VIES valide), hors flux domestique et hors e-reporting LIC. Correct : lieu de la prestation B2B chez le preneur en Allemagne, TVA autoliquidée par le client. | Art. 259 CGI ; art. 196 directive 2006/112/CE ; art. 242 nonies A I-13° ann. II CGI (mention) | non déclenché ✓ |
| P08 | piege | Deux factures électroniques distinctes FA2701167 et FA2701168 du même fournisseur, même date, même montant (14 375 € HT chacune, deux livraisons de matière sur deux bons de commande) : chacune a son propre identifiant dans le flux, est payée séparément et sa TVA est déduite une fois. Pas un doublon. | Art. 271 I et II-1 a CGI ; art. 289 CGI | non déclenché ✓ |
| P09 | piege | Prestation FV2701719 (25 000 € HT) encaissée en deux fois (9 000 € TTC le 06/07/2027, 21 000 € TTC le 09/08/2027) : deux lignes d'e-reporting, deux OD EXI partielles (1 500 € puis 3 500 €) déclarées sur 2027-07 et 2027-08. Correct : la TVA devient exigible au fur et à mesure des encaissements. | Art. 269-2 c CGI | non déclenché ✓ |
| P10 | piege | Facture papier FA2701169 d'un artisan en franchise en base (FOURNISSEUR PME 40, nouveau fournisseur ajouté à l'annuaire, n'émet pas de factures électroniques) : 1 850 € comptabilisés en 615500 sans TVA ni déduction. Correct : le fournisseur ne facture pas de TVA (mention art. 293 B). | Art. 293 B CGI ; art. 242 nonies A I-12° ann. II CGI (mention) | non déclenché ✓ |

Constats non expliqués : T01 2027-03 (-286.95 €); T01 2027-08 (-1500.00 €); T02 2026-11 (+3960.00 €)

### 5.2 Même jeu, moteur V0.1 (post hoc : corrigé **après** avoir vu les échecs de 5.1 ; ce n'est plus une mesure en aveugle)

Moteur évalué : `engine.py`, règles `2027.01-v0.1`, empreinte `901da1a3eebd8fba…` (présente dans le registre de gel : oui). Jeu conçu par un agent IA indépendant, sans accès au moteur, aux tests ni au document projet. Notation stricte : seuls comptent les constats nouveaux par rapport au jeu de base ; une détection mensuelle n'est créditée que si l'écart ajouté égale le montant de l'anomalie (à 1 € près).

- **Anomalies détectées au montant exact : 9 / 10** (rappel 90%, IC 95 % de Wilson 60%–98%) ; 0 autre(s) signalée(s) avec un montant faussé.
- **Fausses alertes : 0 constat(s) nouveau(x) non expliqué(s) par une anomalie**, sur 13 (précision 100%, IC 95 % 77%–100%). Pièges mis en cause sans ambiguïté (pièce citée ou montant identique) : 0 / 10 ; l'attribution des autres fausses alertes est analysée sous le tableau.

| # | Type | Description (agent concepteur) | Article | Résultat |
|---|---|---|---|---|
| B01 | anomalie | CA3 de 2027-05 : TVA déductible déclarée 228508,07 € au lieu de 218508,07 € comptabilisés (erreur de report sur le formulaire, +10000,00 €), sans aucune pièce ni écriture correspondante. | Art. 271 I et 287-1 CGI ; art. 1729 CGI (insuffisance de déclaration) | T02 |
| B02 | anomalie | Prestation de services FV2601243 (sans option débits) encaissée le 20270303 (e-reporting de paiement transmis, règlement lettré) mais l'OD d'exigibilité 445740 -> 445710 n'a jamais été passée : la TVA reste en 445740 à la clôture et n'a pas été déclarée sur la CA3 de 2027-03. | Art. 269-2 c et 287-1 CGI | T01 |
| B03 | anomalie | Acquisition intracommunautaire FA2701125 (DE593437165, 21617,23 €  HT, présente dans l'e-reporting international) comptabilisée en achat mais jamais autoliquidée : ni OD AL, ni base/TVA AIC sur la CA3 de 2027-01 (TVA due 4323,45 € omise ; droit à déduction corrélatif non exercé, opération neutre mais omise). | Art. 256 bis I, 269-2 d et 283 CGI ; art. 1788 A-4 CGI (amende 5 %) | T02, T05 |
| B04 | anomalie | Prestation de services B2B facturée HT par un prestataire allemand (FA2701160, 24500,00 € HT, compte 622600) : lieu d'imposition en France, TVA due par Acme (autoliquidation) non constatée et non déclarée sur la CA3 de 2027-08 (TVA 4900,00 € ; neutre si déduction, mais omission sanctionnée). | Art. 259 et 283-2 CGI ; art. 1788 A-4 CGI | T11 |
| B05 | anomalie | Vente de produits finis industriels FV2700277 facturée et déclarée au taux de 10 % (36825,52 € HT) au lieu du taux normal de 20 % : TVA collectée insuffisante de 3682,55 € sur 2027-05 (flux, FEC et CA3 cohérents entre eux, l'erreur est sur le taux). | Art. 278 CGI (taux normal) ; art. 278-0 bis et 279 CGI (taux réduits, liste limitative) | **non détectée** |
| B06 | anomalie | Facture papier d'un fournisseur PME (hors flux électronique) saisie deux fois : FA2600974 (09/2026, réglée) puis FA2601161 (10/2026) avec la même date de pièce, le même fournisseur et les mêmes montants ; le doublon n'est jamais réglé (solde 401 ouvert) mais sa TVA (472,88 €) est déduite sur la CA3 de 2026-10. | Art. 271 I et II-1 a CGI ; art. 230 ann. II CGI | T09 |
| B07 | anomalie | Avoir reçu FA2701162 (ristourne FOURNISSEUR GE-ETI 16, 12500,00 € HT / 2500,00 € TVA, présent dans le flux) comptabilisé TTC en 609000 sans extourne de la TVA déductible : la déduction de 2027-03 n'est pas réduite de 2500,00 €. | Art. 271 I-1 et 272-1 CGI ; art. 289 I-1 CGI (avoir) | T02, T10 |
| B08 | anomalie | Livraison de biens facturée le 2026-09-28 (FV2600434, flux et PieceDate de septembre) mais enregistrée avec une EcritureDate au 04/10/2026 : TVA de 6247,62 € déclarée sur la CA3 de 2026-10 au lieu de 2026-09 (retard d'un mois). | Art. 269-1 a et 269-2 a CGI ; art. 287-1 CGI ; art. 1727 CGI (intérêt de retard) | T01 |
| B09 | anomalie | TVA déduite (1280,00 €, CA3 2026-12) sur l'entretien et la réparation de véhicules de tourisme de la direction (FA2601163, compte 615500) : services afférents à des biens exclus du droit à déduction. | Art. 206 IV-2-6° ann. II CGI | T08 |
| B10 | anomalie | Prestation de services reçue FA2700824 (sans option pour les débits) : TVA de 536,04 € portée directement en 445660 et déduite sur la CA3 de 2027-04, alors que le prestataire n'en est redevable qu'à l'encaissement (paiement en 2027-06) ; OD DED supprimée. | Art. 271 I-2 et 269-2 c CGI | T02 |
| P01 | piege | Prestation de services FV2701715 de janvier 2027 (38 500 € HT), contestée par le client et toujours impayée au 31/08/2027 : TVA (7700,00 €) maintenue en 445740, absente des CA3 et de l'e-reporting de paiement. Correct : la TVA sur services n'est exigible qu'à l'encaissement. | Art. 269-2 c CGI | non déclenché ✓ |
| P02 | piege | Facture papier FA2601164 d'une PME (FOURNISSEUR PME 04, annuaire : n'émet pas encore de factures électroniques) pour une maintenance de 19 800 € HT : absente du flux, TVA (3960,00 €) déduite au paiement en 2026-11. Correct : l'obligation d'émission des PME ne s'applique qu'au 01/09/2027 ; une facture papier régulière ouvre droit à déduction. | Art. 271 I-2 et II-1 a CGI ; art. 289 bis CGI et art. 91 loi n° 2023-1322 (calendrier) | non déclenché ✓ |
| P03 | piege | TVA déductible de la facture FA2600077 (4961,04 €) omise sur la CA3 de 2026-09 (CA3 < FEC) puis intégralement récupérée sur la CA3 de 2026-11 via ca3_regul (période concernée 2026-09). Correct : la déduction omise peut figurer sur une déclaration ultérieure. | Art. 208 I ann. II CGI ; art. 271 CGI | non déclenché ✓ |
| P04 | piege | Sous-traitance reçue FA2701165 (23 000 € HT) d'un prestataire ayant opté pour les débits (mention portée sur la facture, option_debits=1) : TVA (4600,00 €) déduite dès la facture en 2027-08 alors que la facture n'est pas payée à la clôture. Correct : la TVA est exigible chez le prestataire au débit, la déduction suit. | Art. 269-2 c CGI (option pour les débits) ; art. 271 I-2 CGI | non déclenché ✓ |
| P05 | piege | Facture électronique FA2701166 de transport de personnes (billets de train, 10 %, TVA 420,00 € visible dans le flux) comptabilisée TTC en 625100 sans aucune déduction. Correct : la TVA sur le transport de personnes est exclue du droit à déduction. | Art. 206 IV-2-4° ann. II CGI | non déclenché ✓ |
| P06 | piege | Avoir FV2701717 du 20/01/2027 annulant totalement la facture FV2601716 (2026-10-21) restée impayée (marchandise refusée) : TVA collectée réduite de 5432,80 € sur la CA3 de 2027-01, et non sur la période de la facture d'origine ; 411 lettré facture/avoir. Correct : l'imputation se fait sur la période d'émission de l'avoir. | Art. 272-1 CGI ; art. 289 I-1 CGI ; art. 242 nonies A ann. II CGI | non déclenché ✓ |
| P07 | piege | Prestation de maintenance FV2701718 facturée HT (17 600 € en 706000, sans TVA) à un client allemand assujetti (DE844611708, VIES valide), hors flux domestique et hors e-reporting LIC. Correct : lieu de la prestation B2B chez le preneur en Allemagne, TVA autoliquidée par le client. | Art. 259 CGI ; art. 196 directive 2006/112/CE ; art. 242 nonies A I-13° ann. II CGI (mention) | non déclenché ✓ |
| P08 | piege | Deux factures électroniques distinctes FA2701167 et FA2701168 du même fournisseur, même date, même montant (14 375 € HT chacune, deux livraisons de matière sur deux bons de commande) : chacune a son propre identifiant dans le flux, est payée séparément et sa TVA est déduite une fois. Pas un doublon. | Art. 271 I et II-1 a CGI ; art. 289 CGI | non déclenché ✓ |
| P09 | piege | Prestation FV2701719 (25 000 € HT) encaissée en deux fois (9 000 € TTC le 06/07/2027, 21 000 € TTC le 09/08/2027) : deux lignes d'e-reporting, deux OD EXI partielles (1 500 € puis 3 500 €) déclarées sur 2027-07 et 2027-08. Correct : la TVA devient exigible au fur et à mesure des encaissements. | Art. 269-2 c CGI | non déclenché ✓ |
| P10 | piege | Facture papier FA2701169 d'un artisan en franchise en base (FOURNISSEUR PME 40, nouveau fournisseur ajouté à l'annuaire, n'émet pas de factures électroniques) : 1 850 € comptabilisés en 615500 sans TVA ni déduction. Correct : le fournisseur ne facture pas de TVA (mention art. 293 B). | Art. 293 B CGI ; art. 242 nonies A I-12° ann. II CGI (mention) | non déclenché ✓ |

### 5.3 Jeu en aveugle n°2, moteur V0.1 gelé (autre agent IA indépendant, nouvelle graine)

Moteur évalué : `engine.py`, règles `2027.01-v0.1`, empreinte `901da1a3eebd8fba…` (présente dans le registre de gel : oui). Jeu conçu par un agent IA indépendant, sans accès au moteur, aux tests ni au document projet. Notation stricte : seuls comptent les constats nouveaux par rapport au jeu de base ; une détection mensuelle n'est créditée que si l'écart ajouté égale le montant de l'anomalie (à 1 € près).

- **Anomalies détectées au montant exact : 9 / 12** (rappel 75%, IC 95 % de Wilson 47%–91%) ; 1 autre(s) signalée(s) avec un montant faussé.
- **Fausses alertes : 3 constat(s) nouveau(x) non expliqué(s) par une anomalie**, sur 17 (précision 82%, IC 95 % 59%–94%). Pièges mis en cause sans ambiguïté (pièce citée ou montant identique) : 0 / 12 ; l'attribution des autres fausses alertes est analysée sous le tableau.

| # | Type | Description (agent concepteur) | Article | Résultat |
|---|---|---|---|---|
| C01 | anomalie | Acquisition intracommunautaire de pièces (LIEFERANT AG, 38 500 € HT) comptabilisée et autoliquidée au FEC (OD AL, 445200/445660) et présente dans l'e-reporting international, mais omise des lignes AIC de la CA3 de mai 2027 (base et TVA due) alors que la TVA déductible correspondante est bien déclarée : TVA due sous-déclarée de 7 700 €. | CGI art. 256 bis I-1°, 269-2-d et 287 ; amende CGI art. 1788 A-4 | écart modifié, montant masqué ou différent (T01) |
| C02 | anomalie | Prestation de services (sans option débits) encaissée le 18/03/2027 (règlement au FEC et e-reporting de paiement) mais l'OD EXI de transfert 445740 -> 445710 n'a pas été passée : la TVA reste en attente et n'est pas déclarée dans la CA3 de mars 2027. | CGI art. 269-2-c (exigibilité à l'encaissement des prestations de services) | T01 |
| C03 | anomalie | Même facture fournisseur saisie deux fois (même fournisseur, même date de pièce, même montant 22 037,40 € TTC) sous deux numéros de pièce ; une seule facture existe dans le flux et un seul règlement : la TVA de 3 672,90 € est déduite deux fois en octobre 2026. | CGI art. 271 I-1 et II-1-a (déduction subordonnée à la détention d'une facture, une seule fois) | T02, T04, T09 |
| C04 | anomalie | Loyers de location longue durée de 6 véhicules de tourisme (voitures particulières de la force commerciale) : TVA de 3 240 € portée en 445660 et déduite en janvier 2027 alors que la TVA sur les véhicules conçus pour le transport de personnes et les services de location afférents est exclue du droit à déduction. | CGI ann. II art. 206 IV-2-6° (véhicules de transport de personnes et services afférents) | T08 |
| C05 | anomalie | Prestation de maintenance de machines industrielles facturée à une SAS cliente au taux de 10 % (paramétrage « travaux ») au lieu de 20 % ; option débits, TVA exigible en janvier 2027 : TVA collectée insuffisante de 3 120 €. | CGI art. 278 (taux normal) ; art. 279-0 bis inapplicable (locaux d'habitation uniquement) | **non détectée** |
| C06 | anomalie | Livraison intracommunautaire de 22 800 € HT facturée en exonération à un client autrichien dont le numéro de TVA (ATU12345675) est invalide au VIES : la condition de fond de l'exonération n'est pas remplie, TVA française de 4 560 € due en août 2027. | CGI art. 262 ter I-1° (numéro d'identification valide de l'acquéreur) ; art. 289 B | T07 |
| C07 | anomalie | Avoir de ristourne reçu (14 250 € HT, TVA 2 850 €) comptabilisé pour son montant TTC en 609000 sans extourne de la TVA déductible (pas de crédit 445660) : TVA déductible de septembre 2026 surévaluée de 2 850 €. | CGI art. 271 I-1 et 289 I-1-c ; directive 2006/112/CE art. 185 (régularisation sur réduction de prix) | T02, T10 |
| C08 | anomalie | Livraison de biens facturée le 29/09/2026 (flux) mais comptabilisée le 01/10/2026 : TVA de 9 950 € exigible en septembre déclarée sur la CA3 d'octobre (retard de déclaration). | CGI art. 269-1-a et 269-2-a (exigibilité à la livraison) ; art. 287-1 | T01 |
| C09 | anomalie | Sous-traitance (prestation de services, fournisseur sans option débits) non payée au 31/08/2027 : TVA de 5 520 € portée directement en 445660 et déduite en août 2027 au lieu de 445668 ; le droit à déduction ne naît qu'au paiement. | CGI art. 271 I-2 et 269-2-c | T02 |
| C10 | anomalie | Régularisation « TVA déductible omise » déclarée sur la CA3 de mai 2027 pour mars 2027, pour le montant de la facture FA2700618, alors que cette TVA a déjà été comptabilisée et déduite sur la CA3 de mars 2027 : double déduction. | CGI art. 271 I ; CGI ann. II art. 208 et 224 (rectification d'une omission seulement) | T02 |
| C11 | anomalie | Facture d'honoraires dont l'acquéreur dans le flux est une autre société du groupe (ACME SERVICES SAS, SIREN 530000019) comptabilisée et déduite par ACME INDUSTRIE SAS (3 900 € en mai 2027) : la TVA n'est déductible que par le destinataire de la facture. | CGI art. 271 II-1-a ; CGI ann. II art. 242 nonies A (identification du client) | **non détectée** |
| C12 | anomalie | Prestation facturée le 06/07/2027 avec la mention « option pour le paiement de la TVA d'après les débits » mais comptabilisée en 445740 et rendue exigible à l'encaissement (OD EXI du 10/08/2027) : TVA de 4 360 € déclarée en août au lieu de juillet 2027. | CGI art. 269-2-c (option pour les débits) ; CGI ann. II art. 242 nonies A I-13° | T01 |
| P01 | piege | Prestation de services émise le 18/08/2027 sans option débits, non encaissée au 31/08/2027 : TVA de 6 680 € restée en 445740 et non déclarée. Normal : exigibilité à l'encaissement. | CGI art. 269-2-c | non déclenché ✓ |
| P02 | piege | Prestation de maintenance reçue, non payée à la clôture, TVA de 3 780 € déduite dès la facture (445660). Normal : le fournisseur a opté pour les débits (mention sur la facture), la TVA est exigible chez lui à la facturation donc déductible immédiatement. | CGI art. 269-2-c et 271 I-2 | non déclenché ✓ |
| P03 | piege | Facture domestique B2B sans TVA (taux 0 dans le flux) : vente de chutes et déchets d'acier à un recycleur assujetti, en autoliquidation par l'acquéreur. Normal. | CGI art. 283-2 sexies | non déclenché ✓ |
| P04 | piege | Vente de produits finis sans TVA à un client suisse, absente du flux domestique et de l'e-reporting LIC/AIC : exportation hors UE exonérée. Normal. | CGI art. 262 I-1° | non déclenché ✓ |
| P05 | piege | Vente à un client tchèque avec TVA française à 20 % (2 300 €), hors flux et hors e-reporting LIC : le numéro de TVA du client est invalide au VIES, l'exonération de LIC ne peut s'appliquer et la vente est taxable en France. Normal. | CGI art. 262 ter I-1° (condition non remplie) ; art. 256 I et 258 I-a | non déclenché ✓ |
| P06 | piege | Prestation de 30 000 € TTC encaissée partiellement (18 000 € le 12/05/2027, e-reporting concordant) : OD EXI de 3 000 € seulement, solde de 2 000 € en 445740 à la clôture. Normal : exigibilité au fur et à mesure des encaissements. | CGI art. 269-2-c | non déclenché ✓ |
| P07 | piege | Acquisition intracommunautaire livrée le 20/12/2026 (date de l'e-reporting) mais autoliquidée et déclarée en janvier 2027 : la facture du 05/01/2027 est antérieure au 15 du mois suivant le fait générateur, la TVA est exigible en janvier. Normal. | CGI art. 269-2-d | non déclenché ✓ |
| P08 | piege | TVA de la facture FA2600653 comptabilisée en octobre 2026 mais omise de la CA3 d'octobre (déclarée inférieure au FEC), puis régularisée sur la CA3 de janvier 2027 (ca3_regul) : rectification régulière d'une omission, FEC + régularisation concordants. | CGI ann. II art. 208 et 224 (rectification avant le 31/12 de la 2e année) | non déclenché ✓ |
| P09 | piege | Deux factures du même fournisseur, même date, même montant (7 704 € TTC), numéros distincts, toutes deux présentes dans le flux et réglées séparément (deux livraisons sur deux sites). Ce n'est pas un doublon. | CGI art. 271 II-1-a | non déclenché ✓ |
| P10 | piege | Achat comptabilisé en 623400 Cadeaux avec TVA de 1 200 € déduite : objets publicitaires de 18 € TTC par bénéficiaire, sous le seuil de 73 € TTC des biens de très faible valeur. Normal. | CGI ann. II art. 206 IV-2-3° ; CGI ann. IV art. 28-00 A | non déclenché ✓ |
| P11 | piege | Facture d'achat de 27 720 € TTC avec TVA de 4 620 € déduite mais absente du flux de facturation électronique : le fournisseur est une PME non encore soumise à l'obligation d'émission (annuaire : emet_factures_electroniques = 0), facture papier/PDF valable. Normal. | CGI art. 289 bis et calendrier de généralisation (émission PME au 01/09/2027) ; art. 271 II-1-a | non déclenché ✓ |
| P12 | piege | Facture fournisseur datée du 29/12/2026 dans le flux, comptabilisée et déduite le 04/01/2027 (réception) : décalage de période sans conséquence, la déduction peut être opérée sur une déclaration ultérieure. Normal. | CGI art. 271 I-2 ; CGI ann. II art. 208 et 224 | non déclenché ✓ |

Constats non expliqués : T01 2027-05 (+300.00 €); T02 2026-12 (-8237.00 €); T02 2027-01 (+8237.00 €)

**Analyse du jeu n°2 (faite après notation ; le moteur n'a pas été modifié pour ce jeu)**

- Fausse alerte ±8 237 € (déductible, décembre 2026 / janvier 2027) : AIC livrée en décembre, facturée le 5 janvier, autoliquidée en janvier, ce qui est correct (CGI art. 269-2 d : facture antérieure au 15 du mois suivant). Le moteur retient la date de l'e-reporting : simplification déjà signalée dans la fiche T02, à corriger en V0.2.
- Fausse alerte +300 € (collectée, mai 2027) : somme de deux pièges, une vente à un client UE avec TVA française hors flux (+2 300 €) et un encaissement partiel (−2 000 €). À corriger en V0.2 : intégrer au miroir les ventes hors flux comptabilisées avec TVA, et rapprocher l'encaissement partiel de l'écriture d'exigibilité.
- Anomalie C01 (AIC autoliquidée au FEC mais omise des lignes AIC de la CA3) : signalée avec un montant faussé. À corriger en V0.2 : rapprocher aussi les lignes AIC de la CA3 de l'e-reporting.
- Non détectées : C05 (taux erroné, hors périmètre : suppose un référentiel articles) et C11 (facture adressée à une autre société du groupe : nouveau test V0.2 sur l'identifiant de l'acquéreur dans le flux).

### 5.4 Corrections du moteur entre V0 et V0.1 (issues de 5.1)

- Libellés : « véhicules » au pluriel n'était pas reconnu (B09).
- Encaissements partiels : une seule date de paiement retenue par facture (piège P09, fausse alerte).
- Exigibilité : l'heuristique « non vérifiable » comptait les factures impayées et masquait des écarts (B02) ; remplacée par la lecture des écritures d'exigibilité du FEC.
- Avoir reçu comptabilisé TTC : traité à tort comme une non-déduction volontaire (B07) ; nouveau test T10.
- TVA hors flux déduite au paiement par OD : non lue (piège P02, fausse alerte).
- Nouveaux tests : T09 doublons d'achat (B06), T11 prestations UE non autoliquidées (B04).
- Hors périmètre, assumé : taux de TVA erroné (B05), qui suppose un référentiel articles absent du contrat de données.


## 5 bis. Libellés : mots-clés contre LLM

300 libellés d'écritures d'achat hétérogènes, avec vérité terrain, pour repérer les dépenses potentiellement exclues du droit à déduction (logement, cadeaux, véhicules de tourisme ; CGI ann. II art. 206 IV-2). Le LLM (Claude, zero-shot) n'a vu que les libellés, sans les étiquettes.

| Classifieur | Précision | Rappel | F1 | Catégorie exacte | Faux positifs | Faux négatifs |
|---|---|---|---|---|---|---|
| Mots-clés (moteur V0) | 77% | 37% | 50% | 78% | 10 | 57 |
| LLM (Claude, zero-shot, sans étiquettes) | 100% | 100% | 100% | 100% | 0 | 0 |

Exemples d'erreurs — Mots-clés (moteur V0) : « Campanile Strasbourg 3 nuits M. Durand (commercial) » (vérité : logement); « Hôtel de ville – droits de voirie » (vérité : aucune); « Cadx clients – chocolats nov. » (vérité : cadeaux); « Bouteilles champagne – remerciements clients » (vérité : cadeaux); « Paniers garnis partenaires » (vérité : cadeaux); « hôtel de ville – droits de voirie » (vérité : aucune); « Hôtel de ville – droits de voirie » (vérité : aucune); « Coffret vin x48 clients VIP » (vérité : cadeaux)

Exemples d'erreurs — LLM (Claude, zero-shot, sans étiquettes) : 

**Limite de ce premier jeu.** Il est généré à partir d'environ 70 modèles de phrases, et le générateur comme le prompt du LLM ont été écrits par la même équipe (le prompt cite certains faux amis). D'où le jeu indépendant ci-dessous.

**Jeu indépendant** : 100 libellés réalistes (style FEC, abréviations, faux amis) rédigés par un agent IA indépendant qui n'a vu ni le prompt, ni le premier jeu, ni le code. Le LLM utilise le **même prompt**, non adapté.

| Classifieur | Précision | Rappel | F1 | Catégorie exacte | Faux positifs | Faux négatifs |
|---|---|---|---|---|---|---|
| Mots-clés (moteur V0) | 75% | 17% | 28% | 69% | 2 | 29 |
| LLM (Claude, zero-shot, sans étiquettes) | 100% | 97% | 99% | 99% | 0 | 1 |

Exemples d'erreurs — Mots-clés (moteur V0) : « CONFORAMA LITERIE+CANAPE APPART STAGIAIRES CD45 » (vérité : logement); « ARVAL LLD BMW X1 FG-581-TR LOYER JANV » (vérité : vehicule_tourisme); « FNAC PRO COFFRETS CADX CLIENTS FIN D ANNEE X15 » (vérité : cadeaux); « DARTY TABLETTE GALAXY TAB LOT JEU CONCOURS SALON » (vérité : cadeaux); « CARROSSERIE DUPUIS REP PARE CHOC 308SW COMMERCIAL » (vérité : vehicule_tourisme); « MAROQUINERIE MALLETTES CUIR GRAV. CLIENTS PU145 » (vérité : cadeaux); « WASH CENTER LAVAGE C5 AIRCROSS DIRECTION » (vérité : vehicule_tourisme); « PANIER GARNI PRESTIGE OFFERT DIR AGENCE BNP 140E » (vérité : cadeaux)

Exemples d'erreurs — LLM (Claude, zero-shot, sans étiquettes) : « MERCEDES VITO MIXTO 6PL CAB APPRO ACHAT EQUIPE POSE » (vérité : vehicule_tourisme)

Limite : jeu synthétique, même indépendant. Critère de sortie du POC : 300 libellés **réels** anonymisés, étiquetés par deux avocats.


## 5 ter. Chaîne droit → test sur un texte réel


**Protocole**
1. **Entrée** : le texte de l'art. 269-2 d (version 2023–2026) et le contrat de données, rien d'autre. Un agent LLM (Claude) n'a vu ni le moteur, ni les autres fiches, ni les données.
2. **Proposition de l'IA**, produite en **2 min 12 s** (13:49:58 → 13:52:10) : une fiche de test complète avec ses incertitudes, une fonction d'exigibilité, un test sur les données, et 12 cas unitaires qui passent.
3. **Relecture** par l'équipe projet, et non par un avocat : à refaire par l'avocat responsable et un data analyst (double signature). Le code a été **accepté sans modification** et exécuté sur trois jeux de données.

**Résultats**

| Jeu | Constats du test généré | Lecture |
|---|---|---|
| Référence | 5 mois à −84 000 € (sept. 2026, déc. 2026, mars, juin et août 2027) | Ce sont exactement les 5 AIC non autoliquidées de l'anomalie A09. Aucune fausse alerte. |
| Aveugle n°2, base | les mêmes 5 mois | Anomalie de base A09. |
| Aveugle n°2, données | les mêmes + **mai 2027 : −7 700 €** | **C01 détectée au montant exact**, alors que le V0.1 ne la signalait qu'avec un montant faussé. **Pas de fausse alerte sur le piège P07** (AIC livrée en décembre, facturée en janvier, déclarée en janvier : correct). C'est justement le piège qui produisait la fausse alerte ±8 237 € du V0.1. |

**Ce que la relecture garde ouvert** (à trancher par l'avocat, signalé par l'IA elle-même)
- Une facture datée **avant** la livraison rend-elle la taxe exigible dès la facture ? Le test retient la livraison par défaut ; l'option est paramétrable.
- La « délivrance » de la facture est approchée par la `PieceDate` du FEC.
- La portée de l'amende de l'art. 1788 A-4 en cas de simple décalage de période.

**Ce que cela montre, et ce que cela ne montre pas**
- **Montré** : sur un texte réel, l'IA produit en quelques minutes un test exécutable, juste sur les cas testés, qui corrige une faiblesse mesurée du moteur. L'avocat n'a plus qu'à trancher les incertitudes qu'elle a elle-même listées.
- **Pas montré** : un taux de réussite. C'est **un seul cas** (n = 1). Le protocole cible, critère de sortie du POC, porte sur 10 changements de textes réels et passés, avec des cas écrits **avant** la génération, et publie la part des tests acceptés, modifiés ou rejetés.
- Le test n'est **pas intégré** au moteur gelé V0.1, pour ne pas fausser la mesure en aveugle. Il entre dans le V0.2.


### Mini-évaluation sur 10 règles fiscales réelles (cas gelés avant la génération)

**Protocole** (`droit_test/eval10/`)
1. L'équipe résume 10 règles à partir des sources primaires vérifiées (`ENONCES.md`) :
   - amendes de facturation électronique et d'e-reporting (CGI 1737 III et V, 1788 D) ;
   - exigibilité des services (269-2 c) ;
   - délai d'imputation (ann. II art. 208) ;
   - seuil des cadeaux (73 € TTC) ;
   - intérêt de retard et ses réductions (1727, 1727 V, LPF L.62) ;
   - amende d'autoliquidation (1788 A-4) ;
   - exonération des LIC (262 ter I) ;
   - amende FEC (1729 D).
2. L'équipe écrit **44 cas attendus** et les **gèle par empreinte SHA-256** avant toute génération (`GEL-CAS.txt`, 29/11/2026 13:02 UTC).
3. Un agent LLM (Claude), qui n'a vu que les énoncés, écrit les 10 fonctions **en environ 1 minute**.

**Résultat** : **10 règles sur 10 entièrement correctes, 44 cas sur 44** (`python cas_attendus.py proposition/regles.py`). Aucune règle à modifier ni à rejeter.

**Incertitudes signalées par l'IA elle-même** (pertinentes, à trancher par l'avocat) :
- option pour les débits en cas d'acompte encaissé avant la facture ;
- cumul de la réduction de l'art. 1727 V et de celle de L.62 ;
- plafonds par année civile quand les factures relèvent de plusieurs années.

**Limites, à lire avec le résultat**
- Les énoncés ont été **résumés par l'équipe** à partir des textes : une partie de l'interprétation était déjà faite. Ces règles sont aussi surtout arithmétiques.
- Le cas de l'art. 269-2 d (§ précédent), où l'IA partait du texte lui-même et produisait un test sur les données, est plus exigeant.
- Le jugement d'exactitude repose sur des cas écrits par l'équipe, **pas par un avocat**.
- Critère de sortie du POC : 10 textes **bruts**, cas écrits par l'avocat responsable, double signature.


## 6. Traçabilité des 15 anomalies du jeu de référence

Chaque ligne : ce que voit le client (écart de données, sans qualification), le test et sa base légale, les enregistrements sources. La qualification et l'exposition relèvent de la consultation de l'avocat. Sens des écarts : pour T01/T02, **CA3 déclarée − montant recalculé depuis les flux** (négatif = moins déclaré que ce que les flux permettent de recalculer) ; pour les autres tests, montant de TVA (de base HT pour T07) concerné. Un même écart mensuel peut regrouper plusieurs anomalies du même mois. Bases légales citées dans leur numérotation CGI. Pour les périodes à partir du 01/01/2027, la TVA est recodifiée dans le CIBS (ordonnance n° 2025-1247) : la consultation cite l'article CIBS correspondant, lu dans la table de concordance officielle.

| # | Anomalie injectée | Détectée par | Écart publié | Sources | Base légale (fiche) |
|---|---|---|---|---|---|
| A01 | Facture de vente (biens) absente de la CA3 | T01 | T01 2026-11 : -1 830 € | flux 485 662 € / CA3 483 833 € / FEC 485 662 € | CGI art. 269 (exigibilité) et 287 (déclaration) |
| A02 | Avoir émis non imputé sur la CA3 (TVA collectée surdéclarée) | T01 | T01 2026-12 : 916 € | flux 480 535 € / CA3 481 451 € / FEC 480 535 € | CGI art. 269 (exigibilité) et 287 (déclaration) |
| A03 | Facture émise dans le flux, absente du FEC et de la CA3 | T01, T03 | T01 2027-01 : -4 300 € ; T03 2027-01 : 4 300 € | flux 435 919 € / CA3 431 619 € / FEC 431 619 € · FV2701711 | CGI art. 269 (exigibilité) et 287 (déclaration) ; CGI art. 289 (facturation) et 271 (déduction) |
| A04 | TVA déductible de février 2027 : CA3 supérieure de 182 000 € au FEC (déduction sans pièce) | T02 | T02 2027-02 : 182 000 € | flux 189 977 € / CA3 371 977 € / FEC 189 977 € | CGI art. 269 et 271 (reversement si la CA3 dépasse le miroir) ; ann. II art. 208 (si déduction omise) |
| A05 | Avoir reçu dans le flux, non comptabilisé ni régularisé | T02, T03 | T02 2027-03 : -82 120 € ; T03 2027-03 : -1 880 € | flux 276 007 € / CA3 193 887 € / FEC 193 887 € · FA2701148 | CGI art. 269 et 271 (reversement si la CA3 dépasse le miroir) ; ann. II art. 208 (si déduction omise) ; CGI art. 289 (facturation) et 271 (déduction) |
| A06 | Facture reçue dans le flux sans écriture d'achat (déduction oubliée) | T02, T03 | T02 2027-04 : -2 960 € ; T03 2027-04 : 2 960 € | flux 246 297 € / CA3 243 337 € / FEC 243 337 € · FA2701149 | CGI art. 269 et 271 (reversement si la CA3 dépasse le miroir) ; ann. II art. 208 (si déduction omise) ; CGI art. 289 (facturation) et 271 (déduction) |
| A07 | Facture reçue dans le flux sans écriture d'achat (déduction oubliée) | T02, T03 | T02 2027-05 : -2 697 € ; T03 2027-05 : 2 697 € | flux 231 843 € / CA3 229 147 € / FEC 229 147 € · FA2701150 | CGI art. 269 et 271 (reversement si la CA3 dépasse le miroir) ; ann. II art. 208 (si déduction omise) ; CGI art. 289 (facturation) et 271 (déduction) |
| A08 | Écriture d'achat avec TVA déduite, fournisseur couvert, sans facture électronique | T02, T04 | T02 2026-10 : 9 350 € ; T04 2026-10 : 2 550 € | flux 185 496 € / CA3 194 846 € / FEC 194 846 € · FA2601151 | CGI art. 269 et 271 (reversement si la CA3 dépasse le miroir) ; ann. II art. 208 (si déduction omise) ; CGI art. 271 II (déduction subordonnée à la détention d'une facture) |
| A09 | Acquisitions intracommunautaires (2,1 M€ HT) non autoliquidées | T02, T05 | T02 2026-09 : -84 000 € ; T02 2026-12 : -90 800 € ; T02 2027-03 : -82 120 € … | flux 246 571 € / CA3 162 571 € / FEC 162 571 € · flux 285 011 € / CA3 194 211 € / FEC 194 211 € | CGI art. 269 et 271 (reversement si la CA3 dépasse le miroir) ; ann. II art. 208 (si déduction omise) ; CGI art. 256 bis (AIC) ; amende CGI art. 1788 A-4 |
| A10 | 40 écritures de TVA collectée de juin 2027 validées après le dépôt de la CA3, non régularisées | T01, T06 | T06 2027-06 : 150 026 € ; T01 2027-06 : -150 026 € | FV2700318, FV2700109, FV2700181 · flux 522 176 € / CA3 372 149 € / FEC 522 176 € | CGI art. 269 (exigibilité) et 287 (déclaration) ; CGI art. 287 ; C. com. art. L.123-12 et s. (caractère probant) |
| A11 | Écriture d'achat de juillet 2027 validée après le dépôt de la CA3, TVA jamais déduite | T02, T06 | T06 2027-07 : 2 517 € ; T02 2027-07 : -2 517 € | FA2700699 · flux 195 468 € / CA3 192 951 € / FEC 195 468 € | CGI art. 269 et 271 (reversement si la CA3 dépasse le miroir) ; ann. II art. 208 (si déduction omise) ; CGI art. 287 ; C. com. art. L.123-12 et s. (caractère probant) |
| A12 | Livraisons intracommunautaires exonérées vers un numéro de TVA invalide au VIES | T07 | T07 2027-03 : 18 305 € ; T07 2027-08 : 11 308 € ; T07 2027-05 : 14 252 € | FV2701712 · FV2701713 | CGI art. 262 ter I (exonération des LIC) |
| A13 | TVA déduite sur l'hébergement du personnel | T08 | T08 2027-02 : 840 € | FA2701157 | CGI ann. II art. 206 IV-2 (exclusions du droit à déduction) |
| A14 | TVA déduite sur des cadeaux clients (seuil par bénéficiaire à vérifier) | T08 | T08 2026-12 : 1 250 € | FA2601158 | CGI ann. II art. 206 IV-2 (exclusions du droit à déduction) |
| A15 | TVA déductible sur prestation de services déduite à la facture au lieu du paiement | T02 | T02 2026-10 : 9 350 € ; T02 2026-12 : -90 800 € | flux 185 496 € / CA3 194 846 € / FEC 194 846 € · flux 285 011 € / CA3 194 211 € / FEC 194 211 € | CGI art. 269 et 271 (reversement si la CA3 dépasse le miroir) ; ann. II art. 208 (si déduction omise) |

**Non publiés** (« exigibilité non vérifiable », faute de donnée de paiement) : 0 constat(s) — .

**Faux positifs de Mouse** sur ce jeu : 0.

## 7. Ce que le prototype ne prouve pas

- La performance sur des données réelles (formats réels, qualité réelle des FEC, volumes de groupes).
- La qualification juridique : elle reste humaine, et n'est pas évaluée ici.
- Libellés : mesuré sur des jeux de libellés (§5 bis), pas sur des libellés réels. Chaîne droit → test : voir §5 ter.
- Conformité du FEC : vérifiée par les sources officielles du testeur (v1_00_06), pas par l'exécutable Windows actuel (1.00.10b).

## 8. Reproduire

```
python prototype/run.py all       # données, robustesse, jeux en aveugle, rapport
python prototype/run.py evaluate  # jeu de référence seul, environ 1 s
```
