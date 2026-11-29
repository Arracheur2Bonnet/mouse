# Dix règles fiscales réelles à traduire en fonctions Python

Textes résumés à partir des sources primaires vérifiées (Légifrance, version en vigueur en 2026). Montants en **centimes d'euro** (entiers) sauf mention contraire. Dates : `datetime.date`. Périodes : chaîne `"AAAA-MM"`.

Écris toutes les fonctions dans un seul fichier `regles.py`, bibliothèque standard uniquement, avec exactement ces noms et signatures.

1. **`amende_facture_hors_plateforme(nb_factures, premiere_infraction, regularisee)`** → int (centimes).
   CGI art. 1737 III : le défaut d'émission d'une facture sous forme électronique (via une plateforme agréée) est sanctionné par une amende de **50 € par facture**, dans la limite de **15 000 € par année civile**. CGI art. 1737 V : l'amende n'est pas applicable en cas de **première infraction** au cours de l'année civile et des trois années précédentes, lorsque l'infraction a été **réparée spontanément ou dans les trente jours** suivant une première demande de l'administration. `premiere_infraction` et `regularisee` sont des booléens.
2. **`amende_ereporting(nb_transmissions, premiere_infraction, regularisee)`** → int (centimes).
   CGI art. 1788 D : le défaut de transmission des données d'e-reporting est sanctionné par une amende de **500 € par transmission**, dans la limite de **15 000 € par année civile**. Même exonération que ci-dessus pour une première infraction régularisée.
3. **`periode_exigibilite_service(date_facture, date_encaissement, option_debits)`** → str ou None.
   CGI art. 269-2 c : pour les prestations de services, la taxe est exigible **lors de l'encaissement** des acomptes, du prix ou de la rémunération ; sur **option** du redevable, **d'après les débits** (c'est-à-dire à la date de la facture). Retourne la période d'exigibilité ; `None` si la taxe n'est pas encore exigible (pas d'encaissement et pas d'option).
4. **`date_limite_imputation(annee_omission)`** → `datetime.date`.
   CGI ann. II art. 208 : une déduction omise peut figurer sur les déclarations ultérieures déposées **avant le 31 décembre de la deuxième année qui suit celle de l'omission**. Retourne la date limite (le 31 décembre concerné).
5. **`cadeau_deductible(valeur_ttc_par_beneficiaire_par_an)`** → bool.
   CGI ann. II art. 206 IV-2 3° et ann. IV art. 28-00 A : la TVA sur les biens cédés sans rémunération n'est pas déductible, sauf pour les biens de **très faible valeur**, c'est-à-dire d'une valeur unitaire **n'excédant pas 73 € TTC** par an et par bénéficiaire. Argument en centimes.
6. **`interet_retard(droits, nb_mois, rectification_spontanee)`** → int (centimes, arrondi au centime le plus proche).
   CGI art. 1727 : l'intérêt de retard est de **0,20 % par mois**. Art. 1727 V : son montant est **réduit de 50 %** en cas de dépôt spontané d'une déclaration rectificative accompagnée du paiement des droits (on suppose les conditions remplies quand `rectification_spontanee` est vrai).
7. **`interet_retard_regularisation_controle(droits, nb_mois)`** → int (centimes, arrondi au centime le plus proche).
   LPF art. L.62 : en cas de régularisation en cours de contrôle (conditions supposées remplies), le montant de l'intérêt de retard est **réduit de 30 %**.
8. **`amende_autoliquidation(tva_autoliquidable, coefficient_deduction)`** → int (centimes, arrondi au centime le plus proche).
   CGI art. 1788 A-4 : lorsque la taxe exigible n'a pas été mentionnée sur la déclaration alors que le redevable avait droit à déduction, une amende égale à **5 % de la somme déductible** est appliquée. `coefficient_deduction` est un nombre entre 0 et 1 (part de la TVA déductible).
9. **`lic_exoneree(numero_tva_valide, etat_recapitulatif_complet)`** → bool.
   CGI art. 262 ter I : la livraison intracommunautaire est exonérée si l'acquéreur est identifié à la TVA dans un autre État membre et a communiqué un **numéro valide**. L'exonération est **perdue** si l'état récapitulatif n'a pas été déposé ou est **incomplet** (sauf justification, ignorée ici).
10. **`amende_fec_non_conforme(droits_rappeles)`** → int (centimes).
    CGI art. 1729 D : le défaut de présentation de la comptabilité sous forme dématérialisée conforme entraîne une amende de **5 000 €** ou, en cas de rectification et si le montant est plus élevé, une **majoration de 10 %** des droits mis à la charge. Retourne le plus élevé des deux.
