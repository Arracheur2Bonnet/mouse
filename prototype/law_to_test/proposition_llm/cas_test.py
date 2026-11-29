# -*- coding: utf-8 -*-
"""Cas unitaires de periode_exigibilite_aic et un cas de bout en bout de run().
Exécution : python cas_test.py
"""
import os
import sys
from datetime import date as D

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_aic_exigibilite import periode_exigibilite_aic, run  # noqa: E402

cas = [
    # (libellé, livraison, facture, attendu)
    ("facture avant le 15 du mois suivant",
     D(2026, 10, 20), D(2026, 11, 10), "2026-11"),
    ("facture après le 15 du mois suivant",
     D(2026, 10, 20), D(2026, 11, 25), "2026-11"),
    ("facture le même mois que la livraison",
     D(2026, 10, 5), D(2026, 10, 28), "2026-10"),
    ("livraison en décembre facturée en janvier (avant le 15)",
     D(2026, 12, 18), D(2027, 1, 8), "2027-01"),
    ("livraison en décembre facturée en décembre",
     D(2026, 12, 18), D(2026, 12, 30), "2026-12"),
    ("livraison en décembre facturée en février",
     D(2026, 12, 18), D(2027, 2, 3), "2027-01"),
    ("facture datée le 15 même du mois suivant",
     D(2026, 10, 31), D(2026, 11, 15), "2026-11"),
    ("facture le jour de la livraison",
     D(2027, 3, 31), D(2027, 3, 31), "2027-03"),
    ("facture absente",
     D(2027, 3, 31), None, "2027-04"),
    ("facture avant la livraison, lecture prudente (plancher)",
     D(2027, 4, 2), D(2027, 3, 28), "2027-04"),
]

for libelle, liv, fac, attendu in cas:
    obtenu = periode_exigibilite_aic(liv, fac)
    assert obtenu == attendu, "%s : attendu %s, obtenu %s" % (libelle, attendu, obtenu)
    print("OK  %-58s %s" % (libelle, obtenu))

# Lecture littérale du texte : la facture antérieure fixe l'exigibilité.
assert periode_exigibilite_aic(D(2027, 4, 2), D(2027, 3, 28), plancher_livraison=False) == "2027-03"
print("OK  %-58s %s" % ("facture avant la livraison, lecture littérale", "2027-03"))

# --- Bout en bout : cas positif (écart) et cas négatif (conforme) ----------
fec = [
    # Facture FA1 livrée le 20/10, facturée le 25/10 -> exigible 2026-10
    {"JournalCode": "AC", "EcritureNum": "1", "EcritureDate": "20261025",
     "CompteNum": "401000", "PieceRef": "FA1", "PieceDate": "20261025",
     "Debit": "0,00", "Credit": "10000,00"},
    # ... mais autoliquidée en novembre (erreur classique « 15 du mois suivant »)
    {"JournalCode": "OD", "EcritureNum": "2", "EcritureDate": "20261115",
     "CompteNum": "445660", "PieceRef": "ALFA1", "PieceDate": "20261115",
     "Debit": "2000,00", "Credit": "0,00"},
    {"JournalCode": "OD", "EcritureNum": "2", "EcritureDate": "20261115",
     "CompteNum": "445200", "PieceRef": "ALFA1", "PieceDate": "20261115",
     "Debit": "0,00", "Credit": "2000,00"},
    # Facture FA2 livrée le 10/10, facturée le 05/11 -> exigible 2026-11
    {"JournalCode": "AC", "EcritureNum": "3", "EcritureDate": "20261105",
     "CompteNum": "401000", "PieceRef": "FA2", "PieceDate": "20261105",
     "Debit": "0,00", "Credit": "5000,00"},
    {"JournalCode": "OD", "EcritureNum": "4", "EcritureDate": "20261105",
     "CompteNum": "445200", "PieceRef": "ALFA2", "PieceDate": "20261105",
     "Debit": "0,00", "Credit": "1000,00"},
]
intl = [
    {"invoice_id": "FA1", "flux": "AIC", "date": "2026-10-20", "partner_vat": "DE1",
     "country": "DE", "ht": "1000000", "tva_autoliquidable": "200000"},
    {"invoice_id": "FA2", "flux": "AIC", "date": "2026-10-10", "partner_vat": "IT1",
     "country": "IT", "ht": "500000", "tva_autoliquidable": "100000"},
    {"invoice_id": "FV9", "flux": "LIC", "date": "2026-10-12", "partner_vat": "ES1",
     "country": "ES", "ht": "300000", "tva_autoliquidable": "0"},
]
ca3 = [
    {"periode": "2026-10", "aic_tva": "0"},        # cas positif : 2 000 EUR manquants
    {"periode": "2026-11", "aic_tva": "300000"},   # cas positif : 2 000 EUR en trop
    {"periode": "2026-12", "aic_tva": "0"},        # cas négatif : rien d'exigible
]
constats = run({"intl": intl, "fec": fec, "ca3": ca3}, tous=True)
par = {c["periode"]: c for c in constats}
assert par["2026-10"]["statut"] == "ECART" and par["2026-10"]["ecart"] == -200000
assert par["2026-10"]["pieces"] == ["FA1"] and par["2026-10"]["pieces_a_examiner"] == ["FA1"]
assert par["2026-11"]["statut"] == "ECART" and par["2026-11"]["ecart"] == 200000
assert par["2026-11"]["pieces"] == ["FA2"] and par["2026-11"]["pieces_a_examiner"] == []
assert par["2026-12"]["statut"] == "OK" and par["2026-12"]["ecart"] == 0
assert len(run({"intl": intl, "fec": fec, "ca3": ca3})) == 2  # sans tous=True : seuls les écarts
print("OK  run() : cas positif (2026-10, 2026-11) et cas négatif (2026-12)")

print("\nTous les cas passent.")
