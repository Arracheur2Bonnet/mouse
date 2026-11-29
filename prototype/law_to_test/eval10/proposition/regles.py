# -*- coding: utf-8 -*-
"""
Traduction « droit -> test exécutable » des dix règles de ENONCES.md.

Début : 2026-11-29 14:02:09
Fin   : 2026-11-29 14:03:08  (durée ~1 min)

Conventions :
- montants en centimes d'euro (int) ;
- dates : datetime.date ; périodes : "AAAA-MM" ;
- arrondi « au centime le plus proche » : demi-centime arrondi vers le haut
  (ROUND_HALF_UP), calcul exact en Decimal, arrondi unique en fin de calcul ;
- entrées incohérentes (quantités / montants négatifs, coefficient hors
  [0, 1]) -> ValueError.

INCERTITUDES D'INTERPRÉTATION (par fonction)
--------------------------------------------
1. amende_facture_hors_plateforme :
   - le plafond de 15 000 EUR est « par année civile » : on suppose que toutes
     les factures passées en argument relèvent de la même année civile (pas de
     ventilation multi-années) ;
   - l'exonération 1737 V exige CUMULATIVEMENT première infraction ET
     régularisation (spontanée ou sous 30 jours) ; une seule des deux -> amende
     due en totalité ;
   - nb_factures = 0 -> 0.
2. amende_ereporting :
   - mêmes hypothèses que 1 (plafond annuel, conditions cumulatives) ;
   - « par transmission » = par transmission manquante (nb_transmissions est le
     nombre de transmissions en défaut).
3. periode_exigibilite_service :
   - sous option débits, on retient la date de facture comme le dit l'énoncé,
     même si un acompte a été encaissé AVANT la facture (en droit réel,
     l'encaissement antérieur d'un acompte rend sans doute la taxe exigible
     plus tôt — non retenu, non mentionné par le texte) ;
   - option débits sans date de facture : repli sur l'encaissement s'il existe,
     sinon None (cas non prévu par le texte) ;
   - sans option, un encaissement partiel suffit (« acomptes ») : la période
     retournée est celle de date_encaissement ; la date de facture est ignorée.
4. date_limite_imputation :
   - « avant le 31 décembre » : on retourne le 31 décembre de N+2 comme le
     demande l'énoncé (et non le 30 décembre, qu'une lecture stricte de
     « avant » pourrait suggérer).
5. cadeau_deductible :
   - « n'excédant pas 73 EUR » -> 7 300 centimes inclus est déductible ;
   - l'argument est supposé déjà cumulé par bénéficiaire et par an.
6. interet_retard :
   - nb_mois accepté non entier (Decimal) mais supposé déjà calculé selon les
     règles de décompte de l'art. 1727 (non modélisées) ;
   - réduction de 50 % appliquée au montant brut avant arrondi (un seul arrondi).
7. interet_retard_regularisation_controle :
   - réduction de 30 % -> 70 % de 0,20 %/mois, arrondi unique ;
   - non cumulable avec la réduction de 50 % de la fonction 6 (non modélisé).
8. amende_autoliquidation :
   - « somme déductible » = tva_autoliquidable x coefficient_deduction ;
     amende = 5 % de ce produit ; la fraction non déductible n'est pas traitée
     ici (relève d'autres sanctions) ;
   - le coefficient float est converti via str() pour éviter les artefacts
     binaires avant arrondi.
9. lic_exoneree :
   - les autres conditions (expédition hors de France, preuve du transport,
     qualité d'assujetti de l'acquéreur) sont supposées remplies ;
   - « justification » de l'état récapitulatif incomplet ignorée, comme indiqué.
10. amende_fec_non_conforme :
   - « en cas de rectification » : si droits_rappeles = 0 (pas de rectification)
     -> 5 000 EUR ; sinon max(5 000 EUR, 10 % des droits) ;
   - 10 % des droits arrondi au centime le plus proche (demi vers le haut).
"""

from datetime import date
from decimal import Decimal, ROUND_HALF_UP

# --- constantes (centimes) -------------------------------------------------
AMENDE_PAR_FACTURE = 5_000            # 50 EUR - CGI 1737 III
AMENDE_PAR_TRANSMISSION = 50_000      # 500 EUR - CGI 1788 D
PLAFOND_ANNUEL = 1_500_000            # 15 000 EUR
SEUIL_CADEAU_TTC = 7_300              # 73 EUR TTC - CGI ann. IV art. 28-00 A
TAUX_INTERET_MENSUEL = Decimal("0.002")   # 0,20 %/mois - CGI 1727
REDUCTION_RECTIF_SPONTANEE = Decimal("0.5")    # CGI 1727 V
REDUCTION_REGUL_CONTROLE = Decimal("0.3")      # LPF L.62
TAUX_AMENDE_AUTOLIQUIDATION = Decimal("0.05")  # CGI 1788 A-4
AMENDE_FEC_FORFAIT = 500_000          # 5 000 EUR - CGI 1729 D
TAUX_MAJORATION_FEC = Decimal("0.10")


def _arrondi_centime(x):
    """Arrondi au centime (entier) le plus proche, demi vers le haut."""
    return int(Decimal(x).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _positif(valeur, nom):
    if valeur < 0:
        raise ValueError(f"{nom} doit être positif ou nul (reçu {valeur!r})")


def _periode(d):
    return f"{d.year:04d}-{d.month:02d}"


def _amende_plafonnee(nb, unitaire, premiere_infraction, regularisee):
    _positif(nb, "le nombre d'infractions")
    if premiere_infraction and regularisee:
        return 0
    return min(nb * unitaire, PLAFOND_ANNUEL)


# 1. CGI art. 1737 III et V
def amende_facture_hors_plateforme(nb_factures, premiere_infraction, regularisee):
    return _amende_plafonnee(nb_factures, AMENDE_PAR_FACTURE,
                             premiere_infraction, regularisee)


# 2. CGI art. 1788 D
def amende_ereporting(nb_transmissions, premiere_infraction, regularisee):
    return _amende_plafonnee(nb_transmissions, AMENDE_PAR_TRANSMISSION,
                             premiere_infraction, regularisee)


# 3. CGI art. 269-2 c
def periode_exigibilite_service(date_facture, date_encaissement, option_debits):
    if option_debits:
        if date_facture is not None:
            return _periode(date_facture)
        if date_encaissement is not None:
            return _periode(date_encaissement)
        return None
    if date_encaissement is not None:
        return _periode(date_encaissement)
    return None


# 4. CGI ann. II art. 208
def date_limite_imputation(annee_omission):
    return date(annee_omission + 2, 12, 31)


# 5. CGI ann. II art. 206 IV-2 3° / ann. IV art. 28-00 A
def cadeau_deductible(valeur_ttc_par_beneficiaire_par_an):
    _positif(valeur_ttc_par_beneficiaire_par_an, "la valeur")
    return valeur_ttc_par_beneficiaire_par_an <= SEUIL_CADEAU_TTC


def _interet_brut(droits, nb_mois):
    _positif(droits, "droits")
    _positif(nb_mois, "nb_mois")
    return Decimal(droits) * TAUX_INTERET_MENSUEL * Decimal(str(nb_mois))


# 6. CGI art. 1727 (et 1727 V)
def interet_retard(droits, nb_mois, rectification_spontanee):
    montant = _interet_brut(droits, nb_mois)
    if rectification_spontanee:
        montant *= (1 - REDUCTION_RECTIF_SPONTANEE)
    return _arrondi_centime(montant)


# 7. LPF art. L.62
def interet_retard_regularisation_controle(droits, nb_mois):
    montant = _interet_brut(droits, nb_mois) * (1 - REDUCTION_REGUL_CONTROLE)
    return _arrondi_centime(montant)


# 8. CGI art. 1788 A-4
def amende_autoliquidation(tva_autoliquidable, coefficient_deduction):
    _positif(tva_autoliquidable, "tva_autoliquidable")
    coef = Decimal(str(coefficient_deduction))
    if coef < 0 or coef > 1:
        raise ValueError("coefficient_deduction doit être compris entre 0 et 1")
    return _arrondi_centime(Decimal(tva_autoliquidable) * coef
                            * TAUX_AMENDE_AUTOLIQUIDATION)


# 9. CGI art. 262 ter I
def lic_exoneree(numero_tva_valide, etat_recapitulatif_complet):
    return bool(numero_tva_valide) and bool(etat_recapitulatif_complet)


# 10. CGI art. 1729 D
def amende_fec_non_conforme(droits_rappeles):
    _positif(droits_rappeles, "droits_rappeles")
    majoration = _arrondi_centime(Decimal(droits_rappeles) * TAUX_MAJORATION_FEC)
    return max(AMENDE_FEC_FORFAIT, majoration)
