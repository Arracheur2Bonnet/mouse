# -*- coding: utf-8 -*-
"""
Test : exigibilité de la TVA sur acquisitions intracommunautaires (AIC).

Base légale : CGI art. 269-2 d (version 1/1/2023 - 31/12/2026) ;
CIBS art. L. 214-3 à compter du 1/1/2027 (même contenu).

    « La taxe est exigible [...] d) Pour les acquisitions intracommunautaires
    de biens [...], le 15 du mois suivant celui au cours duquel s'est produit
    le fait générateur. Toutefois, la taxe devient exigible lors de la
    délivrance de la facture si elle intervient avant cette date. »

Règle implémentée :
    date d'exigibilité = min(15 du mois M+1 de la livraison, date de facture)
    période d'exigibilité = mois de cette date (AAAA-MM).

Conséquence pratique : la période est le mois M de livraison si la facture
est datée du mois M (à partir de la livraison), sinon le mois M+1. Une facture
du 1er au 14 de M+1 donne aussi M+1 : elle avance la date, pas la période.

Bibliothèque standard uniquement. Montants internes en centimes (int).
"""

import datetime
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

SEUIL_CENTIMES_DEFAUT = 100  # 1 EUR : tolère l'arrondi à l'euro de la CA3 réelle


# ---------------------------------------------------------------------------
# Règle de droit
# ---------------------------------------------------------------------------

def quinze_du_mois_suivant(d):
    """15 du mois suivant celui de la date d."""
    if d.month == 12:
        return datetime.date(d.year + 1, 1, 15)
    return datetime.date(d.year, d.month + 1, 15)


def date_exigibilite_aic(date_livraison, date_facture, plancher_livraison=True):
    """Date d'exigibilité de la TVA d'une AIC.

    - date_facture None (facture non trouvée) : 15 du mois suivant la livraison.
    - Facture antérieure au 15 de M+1 : date de la facture.
    - plancher_livraison=True (défaut) : une facture datée AVANT la livraison
      ne rend pas la taxe exigible avant le fait générateur ; l'exigibilité est
      alors fixée à la date de livraison. Lecture prudente, voir fiche
      (incertitude n° 1). plancher_livraison=False applique le texte à la lettre.
    """
    limite = quinze_du_mois_suivant(date_livraison)
    if date_facture is None or date_facture >= limite:
        # « avant cette date » : une facture datée du 15 même ne change rien.
        return limite
    if plancher_livraison and date_facture < date_livraison:
        return date_livraison
    return date_facture


def periode_exigibilite_aic(date_livraison, date_facture, plancher_livraison=True):
    """Période « AAAA-MM » d'exigibilité de la TVA d'une AIC."""
    d = date_exigibilite_aic(date_livraison, date_facture, plancher_livraison)
    return "%04d-%02d" % (d.year, d.month)


# ---------------------------------------------------------------------------
# Lecture des champs
# ---------------------------------------------------------------------------

def _date_iso(s):
    return datetime.date.fromisoformat(str(s).strip()[:10])


def _date_fec(s):
    s = str(s).strip()
    return datetime.date(int(s[0:4]), int(s[4:6]), int(s[6:8]))


def _centimes_fec(s):
    """Montant FEC « 1 234,56 » -> 123456 centimes."""
    s = str(s or "").strip().replace(" ", "").replace(" ", "")
    if not s:
        return 0
    s = s.replace(",", ".")
    return int((Decimal(s) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _centimes_csv(s):
    s = str(s if s is not None else "").strip()
    return int(s) if s else 0


def _periode(d):
    return "%04d-%02d" % (d.year, d.month)


# ---------------------------------------------------------------------------
# Test
# ---------------------------------------------------------------------------

def run(d, seuil_centimes=SEUIL_CENTIMES_DEFAUT, plancher_livraison=True, tous=False):
    """Compare, par période, la TVA d'AIC exigible selon CGI 269-2 d à
    `aic_tva` déclarée en CA3.

    d["intl"] : lignes de ereporting_international.csv (dict)
    d["fec"]  : lignes du FEC (dict, clés du contrat de données)
    d["ca3"]  : lignes de ca3.csv (dict)

    Retourne une liste de constats (dict). Montants en centimes.
    Par défaut, seules les périodes dont |écart| > seuil_centimes, ou
    présentant une anomalie de couverture, sont retournées ; tous=True
    retourne toutes les périodes.
    """
    # 1. Index FEC ---------------------------------------------------------
    # Facture fournisseur : écriture du journal AC dont PieceRef = invoice_id.
    # Si aucune écriture AC, on se rabat sur toute écriture non OD/BQ portant
    # ce PieceRef (journal d'achat éventuellement nommé autrement).
    dates_facture_ac = defaultdict(set)
    dates_facture_autre = defaultdict(set)
    # Autoliquidation : OD, PieceRef = "AL" + invoice_id, crédit 445200.
    al_par_facture = defaultdict(lambda: defaultdict(int))  # inv -> periode -> cts
    for l in d.get("fec", []):
        ref = str(l.get("PieceRef", "")).strip()
        journal = str(l.get("JournalCode", "")).strip()
        compte = str(l.get("CompteNum", "")).strip()
        if ref.startswith("AL") and compte.startswith("445200"):
            inv = ref[2:]
            montant = _centimes_fec(l.get("Credit")) - _centimes_fec(l.get("Debit"))
            al_par_facture[inv][_periode(_date_fec(l["EcritureDate"]))] += montant
            continue
        piece_date = str(l.get("PieceDate", "")).strip()
        if not piece_date:
            continue
        if journal == "AC":
            dates_facture_ac[ref].add(_date_fec(piece_date))
        elif journal not in ("OD", "BQ"):
            dates_facture_autre[ref].add(_date_fec(piece_date))

    # 2. Recalcul par période ----------------------------------------------
    recalcule = defaultdict(int)
    pieces = defaultdict(list)
    anomalies_pieces = defaultdict(list)

    for l in d.get("intl", []):
        if str(l.get("flux", "")).strip().upper() != "AIC":
            continue
        inv = str(l.get("invoice_id", "")).strip()
        livraison = _date_iso(l["date"])
        tva = _centimes_csv(l.get("tva_autoliquidable"))

        dates = dates_facture_ac.get(inv) or dates_facture_autre.get(inv) or set()
        date_facture = min(dates) if dates else None
        per = periode_exigibilite_aic(livraison, date_facture, plancher_livraison)

        recalcule[per] += tva
        info = {
            "invoice_id": inv,
            "date_livraison": livraison.isoformat(),
            "date_facture": date_facture.isoformat() if date_facture else None,
            "periode_exigibilite": per,
            "tva_autoliquidable": tva,
            "periodes_al_fec": dict(al_par_facture.get(inv, {})),
            "remarques": [],
        }
        if date_facture is None:
            info["remarques"].append(
                "facture absente du FEC : exigibilité fixée au 15 du mois suivant")
        if len(dates) > 1:
            info["remarques"].append(
                "plusieurs PieceDate pour cette facture : la plus ancienne est retenue")
        if date_facture is not None and date_facture < livraison:
            info["remarques"].append("facture datée avant la livraison")
        al = al_par_facture.get(inv)
        if not al:
            info["remarques"].append("aucune OD d'autoliquidation (AL) au FEC")
        else:
            if set(al) != {per}:
                info["remarques"].append(
                    "OD d'autoliquidation passée sur une autre période que "
                    "la période d'exigibilité")
            if sum(al.values()) != tva:
                info["remarques"].append(
                    "montant de l'OD d'autoliquidation différent de la TVA "
                    "e-reportée")
        pieces[per].append(info)
        if info["remarques"]:
            anomalies_pieces[per].append(inv)

    # 3. CA3 ---------------------------------------------------------------
    declare = {}
    for l in d.get("ca3", []):
        declare[str(l["periode"]).strip()] = _centimes_csv(l.get("aic_tva"))

    # 4. Constats ----------------------------------------------------------
    constats = []
    for per in sorted(set(declare) | set(recalcule)):
        dec = declare.get(per)
        rec = recalcule.get(per, 0)
        constat = {
            "periode": per,
            "montant_declare": dec,
            "montant_recalcule": rec,
            "ecart": None if dec is None else dec - rec,
            "pieces": [p["invoice_id"] for p in pieces.get(per, [])],
            "pieces_a_examiner": anomalies_pieces.get(per, []),
            "detail_pieces": pieces.get(per, []),
            "statut": "",
        }
        if dec is None:
            constat["statut"] = "PERIODE_SANS_CA3"
        elif abs(dec - rec) > seuil_centimes:
            constat["statut"] = "ECART"
        else:
            constat["statut"] = "OK"
        if tous or constat["statut"] != "OK":
            constats.append(constat)
    return constats


if __name__ == "__main__":
    import csv
    import json
    import sys

    if len(sys.argv) != 4:
        print("usage : python test_aic_exigibilite.py <ereporting_international.csv> "
              "<FEC.txt> <ca3.csv>")
        sys.exit(2)

    def lire(chemin, sep):
        with open(chemin, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f, delimiter=sep))

    donnees = {
        "intl": lire(sys.argv[1], ";"),
        "fec": lire(sys.argv[2], "\t"),
        "ca3": lire(sys.argv[3], ";"),
    }
    print(json.dumps(run(donnees), ensure_ascii=False, indent=2))
