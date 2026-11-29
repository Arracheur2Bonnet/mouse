# Mouse — business case (calculé)

> Toutes les valeurs sont calculées par `business/business_case.py` à partir des écarts du prototype (données fictives d'Acme) et d'**hypothèses nommées** en tête du script. Les hypothèses sont à valider avec l'équipe Indirect Tax ; aucune n'est présentée comme un fait.

## 1. Valeur pour le client : Acme (exercice 01/09/2026–31/08/2027)

Les **droits** ne sont pas une économie : ils sont dus de toute façon. La valeur vient de la TVA récupérée, des intérêts évités grâce à une régularisation rapide, du temps gagné et, le cas échéant, des amendes évitées.

| Anomalie | Nature | Montant |
|---|---|---|
| A01 Facture de vente (biens) absente de la CA3 | droits | 1 830 € |
| A03 Facture émise dans le flux, absente du FEC et de la CA3 | droits | 4 300 € |
| A08 Écriture d'achat avec TVA déduite, fournisseur couvert, sans facture électronique | droits | 2 550 € |
| A10 40 écritures de TVA collectée de juin 2027 validées après le dépôt de la CA3, non régularisées | droits | 150 026 € |
| A13 TVA déduite sur l'hébergement du personnel | droits | 840 € |
| A14 TVA déduite sur des cadeaux clients (seuil par bénéficiaire à vérifier) | droits | 1 250 € |
| A04 TVA déductible de février 2027 : CA3 supérieure de 182 000 € au FEC (déduction sans pièce) | droits | 182 000 € |
| A05 Avoir reçu dans le flux, non comptabilisé ni régularisé | droits | 1 880 € |
| A12 Livraisons intracommunautaires exonérées vers un numéro de TVA invalide au VIES | droits (si exonération remise en cause) | 8 773 € |
| A02, A06, A07, A11 | **TVA récupérable** (surdéclaration, déductions oubliées) | **9 090 €** |
| A09 | amende de 5 % sur AIC non autoliquidées (CGI art. 1788 A-4 🔎), TVA neutre | 21 000 € |
| A15 | décalage de déduction (intérêts seulement) | base 6 800 € |

Droits en jeu : 353 449 €. Intérêts de retard (0,20 %/mois) : 16 966 € si l'écart est découvert en contrôle à ~24 mois (hyp.), 2 121 € s'il est traité à ~3 mois avec Mouse.

| Composante de valeur | Montant |
|---|---|
| TVA récupérée | 9 090 € |
| Intérêts de retard évités | 14 845 € |
| Temps de l'équipe finance gagné (revue et dossier, hyp.) | 10 660 € |
| **Valeur prudente (sans amende)** | **34 594 €** |
| Valeur haute (avec amende AIC évitée) | 55 594 € |
| Prix année 1 (Check 12 500 € + Readiness 1 numéro 15 000 €) | 27 500 € |
| **Ratio valeur / prix, année 1 (Check + Readiness)** | **1.3** (prudent) · 2.0 (haut) |
| **Ratio du Check seul** (12 500 €, qui trouve les écarts de l'exercice écoulé) | **2.8** (prudent) · 4.4 (haut) |
| Ratio de Readiness les années suivantes, **si** un volume d'écarts comparable se reproduit (hyp.) | 2.3 (prudent) |

**Conséquence sur le prix.** Avec un palier d'entrée à 25 k€, la première année revenait à 37 500 € pour une valeur prudente de 34 594 € (ratio 0.9). Le palier d'entrée (1 numéro de TVA) est donc ramené à **15 000 €**. Paliers retenus : 1 numéro 15 k€ · 2 à 5 numéros 40 k€ · 6 à 10 numéros 70 k€ · dégressif au-delà.

Lecture honnête : sur Acme, la valeur prudente dépend surtout des intérêts évités, donc du montant des droits en jeu et du délai de découverte. Le ratio n'est pas garanti : il augmente avec la taille des écarts et diminue pour une entreprise déjà bien tenue. Le Check sert précisément à le mesurer avant l'abonnement.

## 2. Compte de résultat KPMG sur 3 ans

Hypothèses : panier moyen 40 k€ par abonné (3 numéros de TVA) ; temps d’avocat = revue des constats + rédaction de la consultation trimestrielle (3 h par client) + livraison des Checks (10 h chacun) ; frais commerciaux 10 % du CA ; plateforme 150 k€/an ; Check à 12,5 k€ ; revue avocat 5 constats par entité et par trimestre ; coût complet d'une heure d'avocat de 180 à 250 € (milieu de fourchette) ; LLM et infrastructure ≤ 2 € par déclaration ; support 1,5 k€ par abonné et par an. Toutes ces valeurs sont des hypothèses.

**Coût de construction**

| Poste | ETP | Mois | Coût |
|---|---|---|---|
| POC : data engineers | 2 | 3 | 84 000 € |
| POC : avocats TVA (mi-temps) | 1 | 3 | 90 000 € |
| Bêta : data engineers | 2 | 6 | 168 000 € |
| Bêta : avocats TVA (mi-temps) | 1 | 6 | 180 000 € |
| Industrialisation Digital Gateway (intégration, sécurité, DPIA) | 3 | 3 | 135 000 € |
| **Total** | | | **657 000 €** |

**Maintenance annuelle de la Bibliothèque**

| Poste | Coût annuel |
|---|---|
| Avocat responsable TVA (0,3 ETP) | 108 000 € |
| Data analyst, double signature et non-régression (0,5 ETP) | 84 000 € |
| Revue lois de finances / BOFiP (40 h d'avocat × 2 par an) | 17 200 € |
| **Total** | **209 200 €** |

**Scénarios, revue à 10 min par constat**

| Scénario | Année | Abonnés (fin) | Chiffre d'affaires | Coûts d'exploitation (avocat, LLM, support) | Marge brute | Marge brute % | Résultat (après maintenance, commercial, plateforme) | Cumul après build |
|---|---|---|---|---|---|---|---|---|
| bas | A1 | 8 | 347 500 € | 60 506 € | 286 994 € | 83% | -106 956 € | -763 956 € |
| bas | A2 | 30 | 1 072 500 € | 178 567 € | 893 933 € | 83% | 427 483 € | -336 473 € |
| bas | A3 | 70 | 2 500 000 € | 409 227 € | 2 090 773 € | 84% | 1 481 573 € | 1 145 101 € |
| central | A1 | 15 | 650 000 € | 113 154 € | 536 846 € | 83% | 112 646 € | -544 354 € |
| central | A2 | 60 | 2 125 000 € | 353 983 € | 1 771 017 € | 83% | 1 199 317 € | 654 963 € |
| central | A3 | 150 | 5 200 000 € | 849 963 € | 4 350 037 € | 84% | 3 470 837 € | 4 125 800 € |
| haut | A1 | 25 | 1 000 000 € | 172 902 € | 827 098 € | 83% | 367 898 € | -289 102 € |
| haut | A2 | 100 | 3 500 000 € | 582 128 € | 2 917 872 € | 83% | 2 208 672 € | 1 919 570 € |
| haut | A3 | 250 | 8 500 000 € | 1 385 230 € | 7 114 770 € | 84% | 5 905 570 € | 7 825 140 € |

**Scénarios, revue à 20 min par constat**

| Scénario | Année | Abonnés (fin) | Chiffre d'affaires | Coûts d'exploitation (avocat, LLM, support) | Marge brute | Marge brute % | Résultat (après maintenance, commercial, plateforme) | Cumul après build |
|---|---|---|---|---|---|---|---|---|
| bas | A1 | 8 | 347 500 € | 71 793 € | 275 707 € | 79% | -118 243 € | -775 243 € |
| bas | A2 | 30 | 1 072 500 € | 223 896 € | 848 604 € | 79% | 382 154 € | -393 089 € |
| bas | A3 | 70 | 2 500 000 € | 523 893 € | 1 976 107 € | 79% | 1 366 907 € | 973 817 € |
| central | A1 | 15 | 650 000 € | 134 295 € | 515 705 € | 79% | 91 505 € | -565 495 € |
| central | A2 | 60 | 2 125 000 € | 443 567 € | 1 681 433 € | 79% | 1 109 733 € | 544 238 € |
| central | A3 | 150 | 5 200 000 € | 1 090 047 € | 4 109 953 € | 79% | 3 230 753 € | 3 774 991 € |
| haut | A1 | 25 | 1 000 000 € | 206 943 € | 793 057 € | 79% | 333 857 € | -323 143 € |
| haut | A2 | 100 | 3 500 000 € | 730 837 € | 2 769 163 € | 79% | 2 059 963 € | 1 736 820 € |
| haut | A3 | 250 | 8 500 000 € | 1 782 980 € | 6 717 020 € | 79% | 5 507 820 € | 7 244 640 € |

**Critères d'arrêt proposés** :
- en bêta, moins de 70 % de constats jugés pertinents par l'avocat ;
- un temps de revue supérieur à 20 min par constat qualifié ;
- moins de 2 clients pilotes prêts à payer.

## 3. Marché, construit dans les deux sens

**Du haut vers le bas** (hypothèses nommées) : 7 442 ETI en France en 2023 (INSEE Focus n° 372), toutes soumises à l'émission électronique depuis le 01/09/2026 → environ 85 % non auditées par le réseau KPMG (hyp.) ≈ 6 300 → environ 30 % joignables par l'équipe Indirect Tax et ses partenaires (hyp.) ≈ 1 900 ETI adressables. Objectif an 3 : 150 abonnés, soit environ 8 % des adressables.

**Du bas vers le haut** (hypothèses nommées) : plus de 100 clients accompagnés sur l'e-invoicing par l'équipe → environ 70 % après filtre d'indépendance (hyp.) ≈ 70 → 40 % achètent un Check (hyp.) ≈ 28 Checks en année 1 → 50 % passent en Readiness (hyp.) ≈ 14 abonnés en fin d'année 1, cohérent avec les 15 du scénario central.

**Valeur pour KPMG au-delà des abonnements** (hypothèse) : environ 40 missions par an de revue FEC ou d'assistance au contrôle × 20 h gagnées × 250 € de taux = **environ 200 k€ de capacité libérée par an**, réaffectable à d'autres missions. Non inclus dans le compte de résultat ci-dessus.

