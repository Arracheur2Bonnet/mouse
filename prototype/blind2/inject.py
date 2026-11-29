# -*- coding: utf-8 -*-
"""Injection en aveugle de 12 anomalies TVA et 12 pieges legitimes dans le jeu
ACME INDUSTRIE SAS (exercice 01/09/2026 - 31/08/2027).

Entree : out/blind2/base/   Sortie : out/blind2/data/ + out/blind2/blind_truth.json
Bibliotheque standard uniquement, graine fixe.
"""
import csv
import datetime as dt
import json
import os
import random
import shutil
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "out", "blind2", "base")
OUTD = os.path.join(ROOT, "out", "blind2")
DATA = os.path.join(OUTD, "data")
FEC_NAME = "530000001FEC20270831.txt"
ACME_SIREN = "530000001"
ACME_NAME = "ACME INDUSTRIE SAS"
NL = "\r\n"

rng = random.Random(20270831)

# ----------------------------------------------------------------- utilitaires

def cents(s):
    s = s.strip()
    if not s:
        return 0
    neg = s.startswith("-")
    s = s.lstrip("-")
    e, _, d = s.partition(",")
    v = int(e) * 100 + int((d + "00")[:2])
    return -v if neg else v


def eur(c):
    assert c >= 0
    return "%d,%02d" % (c // 100, c % 100)


def tva_of(ht, rate_bp):
    # arrondi au centime, demi a l'exterieur
    num = abs(ht) * rate_bp
    q, r = divmod(num, 10000)
    if r * 2 >= 10000:
        q += 1
    return q if ht >= 0 else -q


def d8(iso):
    return iso.replace("-", "")


def plus(iso, days):
    return (dt.date.fromisoformat(iso) + dt.timedelta(days=days)).isoformat()


def read_csv(name, delim=";"):
    with open(os.path.join(DATA, name), encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, delimiter=delim))
    return rows[0], rows[1:]


def write_csv(name, header, rows, delim=";"):
    with open(os.path.join(DATA, name), "w", encoding="utf-8", newline="") as f:
        for r in [header] + rows:
            f.write(delim.join(str(x) for x in r) + NL)


# ----------------------------------------------------------------- copie
if os.path.isdir(DATA):
    shutil.rmtree(DATA)
shutil.copytree(BASE, DATA)

fec_header, fec = read_csv(FEC_NAME, "\t")
assert len(fec_header) == 18
base_fec = [list(r) for r in fec]
ei_header, ei = read_csv("einvoicing.csv")
N_EI0 = len(ei)
ep_header, ep = read_csv("ereporting_paiements.csv")
ein_header, ein = read_csv("ereporting_international.csv")
ca3_header, ca3 = read_csv("ca3.csv")
reg_header, reg = read_csv("ca3_regul.csv")
ann_header, ann = read_csv("annuaire.csv")
vies_header, vies = read_csv("vies.csv")

H = {k: i for i, k in enumerate(fec_header)}
ACC_LIB = {}
for r in fec:
    ACC_LIB.setdefault(r[H["CompteNum"]], r[H["CompteLib"]])
ACC_LIB.update({
    "613500": "Locations mobilières",
    "701200": "Ventes export exonérées",
    "701500": "Ventes de déchets et rebuts",
})
JLIB = {"VT": "Ventes", "AC": "Achats", "BQ": "Banque", "OD": "Opérations diverses"}
next_num = defaultdict(int)
for r in fec:
    j = r[H["JournalCode"]]
    next_num[j] = max(next_num[j], int(r[H["EcritureNum"]][2:]))

# ----------------------------------------------------------------- referentiels
ei_by_id = {r[0]: r for r in ei}
emet = {r[0]: r[2] for r in ann}
sup_name = {r[0]: r[1] for r in ann}

pieces = defaultdict(list)
for r in fec:
    pieces[r[H["PieceRef"]]].append(r)

# clients domestiques connus (presents dans le flux et le FEC)
clients = sorted({(r[6], r[7]) for r in ei if r[1] == "EMISE" and ("C" + r[6]) in
                  {x[H["CompAuxNum"]] for x in fec if x[H["CompteNum"]] == "411000"}})
fec_sup = {r[H["CompAuxNum"]][1:] for r in fec if r[H["CompteNum"]] == "401000"}
flow_sup = {r[4] for r in ei if r[1] == "RECUE"}
sup_emet1 = sorted(s for s in fec_sup if emet.get(s) == "1" and s in flow_sup)
sup_emet0 = sorted(s for s in fec_sup if emet.get(s) == "0")

used_clients, used_sups = set(), set()


def pick_client():
    c = rng.choice([x for x in clients if x[0] not in used_clients])
    used_clients.add(c[0])
    return c


def pick_sup(pool):
    s = rng.choice([x for x in pool if x not in used_sups])
    used_sups.add(s)
    return s, sup_name[s]


# numeros de facture : 25 numeros neufs, affectes aleatoirement aux cas
NUMS = list(range(1801, 1826))
rng.shuffle(NUMS)


def new_id(prefix, iso):
    return "%s%s%05d" % (prefix, iso[2:4], NUMS.pop())


LET = iter("%s%s" % (a, b) for a in "CDEFG" for b in "ABCDEFGHIJKLMNOPQRSTUVWXYZ")


def entry(j, iso, piece, piece_iso, lib, lines):
    """lines : (compte, aux, auxlib, debit, credit, let, datelet_iso)"""
    next_num[j] += 1
    num = "%s%06d" % (j, next_num[j])
    valid = d8(plus(iso, rng.randint(1, 6)))
    deb = sum(l[3] for l in lines)
    cre = sum(l[4] for l in lines)
    assert deb == cre, (piece, deb, cre)
    for (acc, aux, auxlib, d, c, let, dlet) in lines:
        fec.append([j, JLIB[j], num, d8(iso), acc, ACC_LIB[acc], aux, auxlib, piece,
                    d8(piece_iso), lib, eur(d), eur(c), let, d8(dlet) if dlet else "",
                    valid, "", ""])
    return num


def ei_row(inv, direction, typ, iso, seller, sname, buyer, bname, nature, ht, rate, opt, status):
    row = [inv, direction, typ, iso, seller, sname, buyer, bname, nature, str(ht), str(rate),
           str(tva_of(ht, rate)), str(opt), status]
    ei.append(row)
    return row


# ----------------------------------------------------------------- schemas d'ecritures

def sale(inv, iso, client, ht, rate, acc, tva_acc, lib, fec_iso=None, pay=None, partial=None):
    """Facture emise. pay = date de reglement (lettre) ; partial = (date, montant) non lettre."""
    cid, cname = client
    aux = cid if cid.startswith("C") else "C" + cid
    tva = tva_of(ht, rate)
    ttc = ht + tva
    let = next(LET) if pay else ""
    lines = [("411000", aux, cname, ttc, 0, let, pay), (acc, "", "", 0, ht, "", None)]
    if tva:
        lines.append((tva_acc, "", "", 0, tva, "", None))
    entry("VT", fec_iso or iso, inv, iso, "%s %s" % (lib, cname), lines)
    if pay:
        entry("BQ", pay, "REG" + inv, pay, "Règlement %s" % cname,
              [("512000", "", "", ttc, 0, "", None), ("411000", aux, cname, 0, ttc, let, pay)])
    if partial:
        pdate, amt = partial
        entry("BQ", pdate, "REG" + inv, pdate, "Règlement %s" % cname,
              [("512000", "", "", amt, 0, "", None), ("411000", aux, cname, 0, amt, "", None)])
    return tva, ttc


def exi(inv, iso, amount):
    entry("OD", iso, "EXI" + inv, iso, "TVA exigible à l'encaissement",
          [("445740", "", "", amount, 0, "", None), ("445710", "", "", 0, amount, "", None)])


def purchase(inv, iso, sup, ht, rate, acc, tva_acc, lib, fec_iso=None, pay=None, aux=None):
    sid, sname = sup
    aux = aux or ("F" + sid)
    tva = tva_of(ht, rate)
    ttc = ht + tva
    let = next(LET) if pay else ""
    lines = [(acc, "", "", ht, 0, "", None)]
    if tva:
        lines.append((tva_acc, "", "", tva, 0, "", None))
    lines.append(("401000", aux, sname, 0, ttc, let, pay))
    entry("AC", fec_iso or iso, inv, iso, "%s %s" % (lib, sname), lines)
    if pay:
        entry("BQ", pay, "REG" + inv, pay, "Règlement %s" % sname,
              [("401000", aux, sname, ttc, 0, let, pay), ("512000", "", "", 0, ttc, "", None)])
    return tva, ttc


def autoliq(inv, iso, tva):
    entry("OD", iso, "AL" + inv, iso, "Autoliquidation TVA acquisition intracommunautaire",
          [("445660", "", "", tva, 0, "", None), ("445200", "", "", 0, tva, "", None)])


def choose_clean_ac(month, lo=200000, hi=800000):
    """Facture d'achat de base 'standard' (3 lignes, 445660, flux concordant, reglee)."""
    cands = []
    for p, ls in pieces.items():
        if not p.startswith("FA") or len(ls) != 3 or ls[0][H["JournalCode"]] != "AC":
            continue
        if ls[0][H["EcritureDate"]][:6] != month or ls[0][H["PieceDate"]] != ls[0][H["EcritureDate"]]:
            continue
        acc = {l[H["CompteNum"]]: l for l in ls}
        if set(acc) != {"601000", "445660", "401000"} and set(acc) != {"602200", "445660", "401000"}:
            continue
        e = ei_by_id.get(p)
        if not e or e[1] != "RECUE" or e[2] != "FACTURE" or e[10] != "2000" or e[12] != "0":
            continue
        tva = cents(acc["445660"][H["Debit"]])
        ht = cents((acc.get("601000") or acc.get("602200"))[H["Debit"]])
        if int(e[11]) != tva or int(e[9]) != ht or not (lo <= tva <= hi):
            continue
        sid = acc["401000"][H["CompAuxNum"]][1:]
        if emet.get(sid) != "1" or e[4] != sid or not acc["401000"][H["EcritureLet"]]:
            continue
        if len(pieces.get("REG" + p, [])) != 2:
            continue
        cands.append((p, tva, e[3]))
    cands.sort()
    return rng.choice(cands)


truth = []
ca3_override = defaultdict(int)      # (periode, champ) -> ajustement declaratif
aic_base_delta = defaultdict(int)    # (periode) -> base AIC comptabilisee ajoutee


def T(cid, typ, desc, art, pcs, periods, amount):
    truth.append({"id": cid, "type": typ, "description": desc, "article": art,
                  "pieces": pcs, "periods": [list(p) for p in periods],
                  "tva_en_jeu_centimes": int(amount)})


# =================================================================== ANOMALIES

# C01 - AIC comptabilisee et autoliquidee mais omise des lignes AIC de la CA3 (deduction conservee)
s = ("715816305", "LIEFERANT AG")
inv = new_id("FA", "2027-05-12")
ht = 3850000
tva, _ = purchase(inv, "2027-05-12", s, ht, 0, "607000", None,
                  "Acquisition intracommunautaire pièces", pay="2027-06-25", aux="FDE715816305")
tva = tva_of(ht, 2000)
autoliq(inv, "2027-05-12", tva)
ein.append([inv, "AIC", "2027-05-12", "DE715816305", "DE", str(ht), str(tva)])
aic_base_delta["2027-05"] += ht
ca3_override[("2027-05", "aic_base")] -= ht
ca3_override[("2027-05", "aic_tva")] -= tva
T("C01", "anomalie",
  "Acquisition intracommunautaire de pièces (LIEFERANT AG, 38 500 € HT) comptabilisée et "
  "autoliquidée au FEC (OD AL, 445200/445660) et présente dans l'e-reporting international, mais "
  "omise des lignes AIC de la CA3 de mai 2027 (base et TVA due) alors que la TVA déductible "
  "correspondante est bien déclarée : TVA due sous-déclarée de 7 700 €.",
  "CGI art. 256 bis I-1°, 269-2-d et 287 ; amende CGI art. 1788 A-4",
  [inv, "AL" + inv], [("collectee", "2027-05")], tva)

# C02 - Prestation encaissee sans transfert 445740 -> 445710 (OD EXI manquante)
c = pick_client()
inv = new_id("FV", "2027-02-10")
tva, ttc = sale(inv, "2027-02-10", c, 2450000, 2000, "706000", "445740",
                "Prestation maintenance sur site", pay="2027-03-18")
ei_row(inv, "EMISE", "FACTURE", "2027-02-10", ACME_SIREN, ACME_NAME, c[0], c[1], "SERVICES",
       2450000, 2000, 0, "ENCAISSEE")
ep.append([inv, "2027-03-18", str(ttc)])
T("C02", "anomalie",
  "Prestation de services (sans option débits) encaissée le 18/03/2027 (règlement au FEC et "
  "e-reporting de paiement) mais l'OD EXI de transfert 445740 -> 445710 n'a pas été passée : la TVA "
  "reste en attente et n'est pas déclarée dans la CA3 de mars 2027.",
  "CGI art. 269-2-c (exigibilité à l'encaissement des prestations de services)",
  [inv], [("collectee", "2027-03")], tva)

# C03 - Double saisie d'une facture fournisseur (double deduction)
s = pick_sup(sup_emet1)
inv1 = new_id("FA", "2026-10-14")
inv2 = new_id("FA", "2026-10-14")
tva, _ = purchase(inv1, "2026-10-14", s, 1836450, 2000, "601000", "445660",
                  "Achats matières premières acier", pay="2026-11-30")
ei_row(inv1, "RECUE", "FACTURE", "2026-10-14", s[0], s[1], ACME_SIREN, ACME_NAME, "BIENS",
       1836450, 2000, 0, "DEPOSEE")
purchase(inv2, "2026-10-14", s, 1836450, 2000, "601000", "445660",
         "Achats matières premières acier", fec_iso="2026-10-21")
T("C03", "anomalie",
  "Même facture fournisseur saisie deux fois (même fournisseur, même date de pièce, même montant "
  "22 037,40 € TTC) sous deux numéros de pièce ; une seule facture existe dans le flux et un seul "
  "règlement : la TVA de 3 672,90 € est déduite deux fois en octobre 2026.",
  "CGI art. 271 I-1 et II-1-a (déduction subordonnée à la détention d'une facture, une seule fois)",
  [inv1, inv2], [("deductible", "2026-10")], tva)

# C04 - TVA deduite sur LLD de vehicules de tourisme (exclusion)
s = ("841276539", "FLOTAUTO LLD SAS")
ann.append([s[0], s[1], "1"])
inv = new_id("FA", "2027-01-05")
tva, _ = purchase(inv, "2027-01-05", s, 1620000, 2000, "613500", "445660",
                  "Loyers LLD 6 véhicules de tourisme (flotte commerciale) T1 2027",
                  pay="2027-01-29")
ei_row(inv, "RECUE", "FACTURE", "2027-01-05", s[0], s[1], ACME_SIREN, ACME_NAME, "SERVICES",
       1620000, 2000, 1, "DEPOSEE")
T("C04", "anomalie",
  "Loyers de location longue durée de 6 véhicules de tourisme (voitures particulières de la force "
  "commerciale) : TVA de 3 240 € portée en 445660 et déduite en janvier 2027 alors que la TVA sur "
  "les véhicules conçus pour le transport de personnes et les services de location afférents est "
  "exclue du droit à déduction.",
  "CGI ann. II art. 206 IV-2-6° (véhicules de transport de personnes et services afférents)",
  [inv], [("deductible", "2027-01")], tva)

# C05 - Maintenance industrielle facturee au taux de 10 % au lieu de 20 %
c = pick_client()
inv = new_id("FV", "2027-01-12")
tva, ttc = sale(inv, "2027-01-12", c, 3120000, 1000, "706000", "445710",
                "Prestation maintenance sur site", pay="2027-02-26")
ei_row(inv, "EMISE", "FACTURE", "2027-01-12", ACME_SIREN, ACME_NAME, c[0], c[1], "SERVICES",
       3120000, 1000, 1, "ENCAISSEE")
T("C05", "anomalie",
  "Prestation de maintenance de machines industrielles facturée à une SAS cliente au taux de 10 % "
  "(paramétrage « travaux ») au lieu de 20 % ; option débits, TVA exigible en janvier 2027 : "
  "TVA collectée insuffisante de 3 120 €.",
  "CGI art. 278 (taux normal) ; art. 279-0 bis inapplicable (locaux d'habitation uniquement)",
  [inv], [("collectee", "2027-01")], tva_of(3120000, 2000) - tva)

# C06 - LIC exoneree vers un numero de TVA invalide
vies.append(["ATU12345675", "0"])
c = ("CATU12345675", "KUNDE WIEN GMBH")
inv = new_id("FV", "2027-08-09")
sale(inv, "2027-08-09", c, 2280000, 0, "701100", None,
     "Livraison intracommunautaire exonérée", pay="2027-08-30")
ein.append([inv, "LIC", "2027-08-09", "ATU12345675", "AT", "2280000", "0"])
T("C06", "anomalie",
  "Livraison intracommunautaire de 22 800 € HT facturée en exonération à un client autrichien dont "
  "le numéro de TVA (ATU12345675) est invalide au VIES : la condition de fond de l'exonération "
  "n'est pas remplie, TVA française de 4 560 € due en août 2027.",
  "CGI art. 262 ter I-1° (numéro d'identification valide de l'acquéreur) ; art. 289 B",
  [inv], [("collectee", "2027-08")], tva_of(2280000, 2000))

# C07 - Avoir fournisseur recu sans regularisation de la TVA deduite
s = pick_sup(sup_emet1)
inv = new_id("FA", "2026-09-24")
ht, tvaa = -1425000, tva_of(-1425000, 2000)
ttc = -(ht + tvaa)
entry("AC", "2026-09-24", inv, "2026-09-24", "Avoir fournisseur ristourne annuelle %s" % s[1],
      [("609000", "", "", 0, ttc, "", None),
       ("401000", "F" + s[0], s[1], ttc, 0, "", None)])
ei_row(inv, "RECUE", "AVOIR", "2026-09-24", s[0], s[1], ACME_SIREN, ACME_NAME, "BIENS",
       ht, 2000, 0, "DEPOSEE")
T("C07", "anomalie",
  "Avoir de ristourne reçu (14 250 € HT, TVA 2 850 €) comptabilisé pour son montant TTC en 609000 "
  "sans extourne de la TVA déductible (pas de crédit 445660) : TVA déductible de septembre 2026 "
  "surévaluée de 2 850 €.",
  "CGI art. 271 I-1 et 289 I-1-c ; directive 2006/112/CE art. 185 (régularisation sur réduction de prix)",
  [inv], [("deductible", "2026-09")], -tvaa)

# C08 - Cut-off : livraison facturee le 29/09 comptabilisee en octobre
c = pick_client()
inv = new_id("FV", "2026-09-29")
tva, ttc = sale(inv, "2026-09-29", c, 4975000, 2000, "701000", "445710",
                "Vente produits finis", fec_iso="2026-10-01", pay="2026-11-27")
ei_row(inv, "EMISE", "FACTURE", "2026-09-29", ACME_SIREN, ACME_NAME, c[0], c[1], "BIENS",
       4975000, 2000, 0, "ENCAISSEE")
T("C08", "anomalie",
  "Livraison de biens facturée le 29/09/2026 (flux) mais comptabilisée le 01/10/2026 : TVA de "
  "9 950 € exigible en septembre déclarée sur la CA3 d'octobre (retard de déclaration).",
  "CGI art. 269-1-a et 269-2-a (exigibilité à la livraison) ; art. 287-1",
  [inv], [("collectee", "2026-09"), ("collectee", "2026-10")], tva)

# C09 - Deduction anticipee sur prestation recue sans option debits, non payee
s = pick_sup(sup_emet1)
inv = new_id("FA", "2027-08-12")
tva, _ = purchase(inv, "2027-08-12", s, 2760000, 2000, "604000", "445660",
                  "Sous-traitance usinage")
ei_row(inv, "RECUE", "FACTURE", "2027-08-12", s[0], s[1], ACME_SIREN, ACME_NAME, "SERVICES",
       2760000, 2000, 0, "DEPOSEE")
T("C09", "anomalie",
  "Sous-traitance (prestation de services, fournisseur sans option débits) non payée au 31/08/2027 : "
  "TVA de 5 520 € portée directement en 445660 et déduite en août 2027 au lieu de 445668 ; le droit "
  "à déduction ne naît qu'au paiement.",
  "CGI art. 271 I-2 et 269-2-c",
  [inv], [("deductible", "2027-08")], tva)

# C10 - Regularisation de deduction declaree sur une facture deja deduite
p, tva, _ = choose_clean_ac("202703")
reg.append(["2027-05", "2027-03", "deductible", str(tva)])
T("C10", "anomalie",
  "Régularisation « TVA déductible omise » déclarée sur la CA3 de mai 2027 pour mars 2027, pour le "
  "montant de la facture %s, alors que cette TVA a déjà été comptabilisée et déduite sur la CA3 de "
  "mars 2027 : double déduction." % p,
  "CGI art. 271 I ; CGI ann. II art. 208 et 224 (rectification d'une omission seulement)",
  [p], [("deductible", "2027-03")], tva)

# C11 - Facture recue etablie au nom d'une autre entite du groupe, deduite par Acme
s = pick_sup(sup_emet1)
inv = new_id("FA", "2027-05-18")
tva, _ = purchase(inv, "2027-05-18", s, 1950000, 2000, "622600", "445660",
                  "Honoraires conseil", pay="2027-06-17")
ei_row(inv, "RECUE", "FACTURE", "2027-05-18", s[0], s[1], "530000019", "ACME SERVICES SAS",
       "SERVICES", 1950000, 2000, 1, "DEPOSEE")
T("C11", "anomalie",
  "Facture d'honoraires dont l'acquéreur dans le flux est une autre société du groupe (ACME SERVICES "
  "SAS, SIREN 530000019) comptabilisée et déduite par ACME INDUSTRIE SAS (3 900 € en mai 2027) : "
  "la TVA n'est déductible que par le destinataire de la facture.",
  "CGI art. 271 II-1-a ; CGI ann. II art. 242 nonies A (identification du client)",
  [inv], [("deductible", "2027-05")], tva)

# C12 - Option debits portee sur la facture emise mais TVA traitee a l'encaissement
c = pick_client()
inv = new_id("FV", "2027-07-06")
tva, ttc = sale(inv, "2027-07-06", c, 2180000, 2000, "706000", "445740",
                "Prestation maintenance sur site", pay="2027-08-10")
exi(inv, "2027-08-10", tva)
ei_row(inv, "EMISE", "FACTURE", "2027-07-06", ACME_SIREN, ACME_NAME, c[0], c[1], "SERVICES",
       2180000, 2000, 1, "ENCAISSEE")
T("C12", "anomalie",
  "Prestation facturée le 06/07/2027 avec la mention « option pour le paiement de la TVA d'après "
  "les débits » mais comptabilisée en 445740 et rendue exigible à l'encaissement (OD EXI du "
  "10/08/2027) : TVA de 4 360 € déclarée en août au lieu de juillet 2027.",
  "CGI art. 269-2-c (option pour les débits) ; CGI ann. II art. 242 nonies A I-13°",
  [inv, "EXI" + inv], [("collectee", "2027-07"), ("collectee", "2027-08")], tva)

# =================================================================== PIEGES

# P01 - Prestation emise sans option, non encaissee a la cloture
c = pick_client()
inv = new_id("FV", "2027-08-18")
tva, _ = sale(inv, "2027-08-18", c, 3340000, 2000, "706000", "445740",
              "Prestation maintenance sur site")
ei_row(inv, "EMISE", "FACTURE", "2027-08-18", ACME_SIREN, ACME_NAME, c[0], c[1], "SERVICES",
       3340000, 2000, 0, "DEPOSEE")
T("P01", "piege",
  "Prestation de services émise le 18/08/2027 sans option débits, non encaissée au 31/08/2027 : TVA "
  "de 6 680 € restée en 445740 et non déclarée. Normal : exigibilité à l'encaissement.",
  "CGI art. 269-2-c",
  [inv], [("collectee", "2027-08")], tva)

# P02 - Prestation recue avec option debits, deduite a la facture, non payee
s = pick_sup(sup_emet1)
inv = new_id("FA", "2027-08-09")
tva, _ = purchase(inv, "2027-08-09", s, 1890000, 2000, "615500", "445660",
                  "Maintenance machines")
ei_row(inv, "RECUE", "FACTURE", "2027-08-09", s[0], s[1], ACME_SIREN, ACME_NAME, "SERVICES",
       1890000, 2000, 1, "DEPOSEE")
T("P02", "piege",
  "Prestation de maintenance reçue, non payée à la clôture, TVA de 3 780 € déduite dès la facture "
  "(445660). Normal : le fournisseur a opté pour les débits (mention sur la facture), la TVA est "
  "exigible chez lui à la facturation donc déductible immédiatement.",
  "CGI art. 269-2-c et 271 I-2",
  [inv], [("deductible", "2027-08")], tva)

# P03 - Vente de dechets metalliques en autoliquidation (taux 0 dans le flux)
c = ("812345670", "RECYCLAGE METAUX DU NORD SAS")
inv = new_id("FV", "2027-01-21")
sale(inv, "2027-01-21", c, 1264000, 0, "701500", None,
     "Vente chutes acier autoliquidation art. 283-2 sexies", pay="2027-02-22")
ei_row(inv, "EMISE", "FACTURE", "2027-01-21", ACME_SIREN, ACME_NAME, c[0], c[1], "BIENS",
       1264000, 0, 0, "ENCAISSEE")
T("P03", "piege",
  "Facture domestique B2B sans TVA (taux 0 dans le flux) : vente de chutes et déchets d'acier à un "
  "recycleur assujetti, en autoliquidation par l'acquéreur. Normal.",
  "CGI art. 283-2 sexies",
  [inv], [("collectee", "2027-01")], tva_of(1264000, 2000))

# P04 - Export hors UE exonere, hors flux et hors e-reporting LIC/AIC
c = ("CCHE116281710", "MASCHINENBAU ZUERICH AG")
inv = new_id("FV", "2027-03-15")
sale(inv, "2027-03-15", c, 3060000, 0, "701200", None,
     "Vente produits finis export Suisse exonérée", pay="2027-04-28")
T("P04", "piege",
  "Vente de produits finis sans TVA à un client suisse, absente du flux domestique et de "
  "l'e-reporting LIC/AIC : exportation hors UE exonérée. Normal.",
  "CGI art. 262 I-1°",
  [inv], [("collectee", "2027-03")], tva_of(3060000, 2000))

# P05 - Client UE au numero invalide : TVA francaise facturee
vies.append(["CZ27082440", "0"])
c = ("CCZ27082440", "ODBERATEL SRO")
inv = new_id("FV", "2027-05-20")
tva, _ = sale(inv, "2027-05-20", c, 1150000, 2000, "701000", "445710",
              "Vente produits finis", pay="2027-07-05")
T("P05", "piege",
  "Vente à un client tchèque avec TVA française à 20 % (2 300 €), hors flux et hors e-reporting LIC : "
  "le numéro de TVA du client est invalide au VIES, l'exonération de LIC ne peut s'appliquer et la "
  "vente est taxable en France. Normal.",
  "CGI art. 262 ter I-1° (condition non remplie) ; art. 256 I et 258 I-a",
  [inv], [("collectee", "2027-05")], tva)

# P06 - Encaissement partiel : EXI au prorata
c = pick_client()
inv = new_id("FV", "2027-03-04")
tva, ttc = sale(inv, "2027-03-04", c, 2500000, 2000, "706000", "445740",
                "Prestation maintenance sur site", partial=("2027-05-12", 1800000))
part = tva * 1800000 // ttc
exi(inv, "2027-05-12", part)
ei_row(inv, "EMISE", "FACTURE", "2027-03-04", ACME_SIREN, ACME_NAME, c[0], c[1], "SERVICES",
       2500000, 2000, 0, "ENCAISSEE")
ep.append([inv, "2027-05-12", "1800000"])
T("P06", "piege",
  "Prestation de 30 000 € TTC encaissée partiellement (18 000 € le 12/05/2027, e-reporting "
  "concordant) : OD EXI de 3 000 € seulement, solde de 2 000 € en 445740 à la clôture. Normal : "
  "exigibilité au fur et à mesure des encaissements.",
  "CGI art. 269-2-c",
  [inv, "EXI" + inv], [("collectee", "2027-05")], tva - part)

# P07 - AIC : livraison 20/12/2026, facture 05/01/2027, exigibilite janvier
s = ("715816305", "LIEFERANT AG")
inv = new_id("FA", "2027-01-05")
ht = 2640000
purchase(inv, "2027-01-05", s, ht, 0, "607000", None,
         "Acquisition intracommunautaire pièces", pay="2027-02-15", aux="FDE715816305")
tva = tva_of(ht, 2000)
autoliq(inv, "2027-01-05", tva)
ein.append([inv, "AIC", "2026-12-20", "DE715816305", "DE", str(ht), str(tva)])
aic_base_delta["2027-01"] += ht
T("P07", "piege",
  "Acquisition intracommunautaire livrée le 20/12/2026 (date de l'e-reporting) mais autoliquidée et "
  "déclarée en janvier 2027 : la facture du 05/01/2027 est antérieure au 15 du mois suivant le fait "
  "générateur, la TVA est exigible en janvier. Normal.",
  "CGI art. 269-2-d",
  [inv, "AL" + inv], [("collectee", "2026-12"), ("collectee", "2027-01")], tva)

# P08 - Deduction omise sur la CA3 d'octobre 2026, regularisee en janvier 2027
p, tva, _ = choose_clean_ac("202610")
ca3_override[("2026-10", "tva_deductible")] -= tva
reg.append(["2027-01", "2026-10", "deductible", str(tva)])
T("P08", "piege",
  "TVA de la facture %s comptabilisée en octobre 2026 mais omise de la CA3 d'octobre (déclarée "
  "inférieure au FEC), puis régularisée sur la CA3 de janvier 2027 (ca3_regul) : rectification "
  "régulière d'une omission, FEC + régularisation concordants." % p,
  "CGI ann. II art. 208 et 224 (rectification avant le 31/12 de la 2e année)",
  [p], [("deductible", "2026-10")], tva)

# P09 - Deux factures identiques d'un meme fournisseur, toutes deux reelles
s = pick_sup(sup_emet1)
inv1 = new_id("FA", "2027-03-22")
inv2 = new_id("FA", "2027-03-22")
tva, _ = purchase(inv1, "2027-03-22", s, 642000, 2000, "602200", "445660",
                  "Fournitures industrielles", pay="2027-04-30")
purchase(inv2, "2027-03-22", s, 642000, 2000, "602200", "445660",
         "Fournitures industrielles", pay="2027-05-03")
for i in (inv1, inv2):
    ei_row(i, "RECUE", "FACTURE", "2027-03-22", s[0], s[1], ACME_SIREN, ACME_NAME, "BIENS",
           642000, 2000, 0, "DEPOSEE")
T("P09", "piege",
  "Deux factures du même fournisseur, même date, même montant (7 704 € TTC), numéros distincts, "
  "toutes deux présentes dans le flux et réglées séparément (deux livraisons sur deux sites). "
  "Ce n'est pas un doublon.",
  "CGI art. 271 II-1-a",
  sorted([inv1, inv2]), [("deductible", "2027-03")], 2 * tva)

# P10 - Objets publicitaires de faible valeur, TVA deduite
s = pick_sup(sup_emet1)
inv = new_id("FA", "2027-05-06")
tva, _ = purchase(inv, "2027-05-06", s, 600000, 2000, "623400",  "445660",
                  "Objets publicitaires logo 400 clés USB à 15,00 € HT (18,00 € TTC l'unité)",
                  pay="2027-06-10")
ei_row(inv, "RECUE", "FACTURE", "2027-05-06", s[0], s[1], ACME_SIREN, ACME_NAME, "BIENS",
       600000, 2000, 0, "DEPOSEE")
T("P10", "piege",
  "Achat comptabilisé en 623400 Cadeaux avec TVA de 1 200 € déduite : objets publicitaires de 18 € "
  "TTC par bénéficiaire, sous le seuil de 73 € TTC des biens de très faible valeur. Normal.",
  "CGI ann. II art. 206 IV-2-3° ; CGI ann. IV art. 28-00 A",
  [inv], [("deductible", "2027-05")], tva)

# P11 - Fournisseur PME non encore emetteur : facture hors flux, TVA deduite
s = pick_sup(sup_emet0)
inv = new_id("FA", "2027-01-14")
tva, _ = purchase(inv, "2027-01-14", s, 2310000, 2000, "602200", "445660",
                  "Fournitures industrielles", pay="2027-03-01")
T("P11", "piege",
  "Facture d'achat de 27 720 € TTC avec TVA de 4 620 € déduite mais absente du flux de facturation "
  "électronique : le fournisseur est une PME non encore soumise à l'obligation d'émission "
  "(annuaire : emet_factures_electroniques = 0), facture papier/PDF valable. Normal.",
  "CGI art. 289 bis et calendrier de généralisation (émission PME au 01/09/2027) ; art. 271 II-1-a",
  [inv], [("deductible", "2027-01")], tva)

# P12 - Facture recue datee du 29/12/2026, recue et deduite en janvier 2027
s = pick_sup(sup_emet1)
inv = new_id("FA", "2026-12-29")
tva, _ = purchase(inv, "2026-12-29", s, 1478500, 2000, "601000", "445660",
                  "Achats matières premières acier", fec_iso="2027-01-04", pay="2027-02-12")
ei_row(inv, "RECUE", "FACTURE", "2026-12-29", s[0], s[1], ACME_SIREN, ACME_NAME, "BIENS",
       1478500, 2000, 0, "DEPOSEE")
T("P12", "piege",
  "Facture fournisseur datée du 29/12/2026 dans le flux, comptabilisée et déduite le 04/01/2027 "
  "(réception) : décalage de période sans conséquence, la déduction peut être opérée sur une "
  "déclaration ultérieure. Normal.",
  "CGI art. 271 I-2 ; CGI ann. II art. 208 et 224",
  [inv], [("deductible", "2026-12"), ("deductible", "2027-01")], tva)

assert sum(x["type"] == "anomalie" for x in truth) == 12
assert sum(x["type"] == "piege" for x in truth) == 12
assert len(truth) == 24

# =================================================================== CA3


def fec_agg(rows):
    agg = defaultdict(int)
    for r in rows:
        m = r[H["EcritureDate"]]
        m = m[:4] + "-" + m[4:6]
        a = r[H["CompteNum"]]
        d, c = cents(r[H["Debit"]]), cents(r[H["Credit"]])
        if a == "445710":
            agg[(m, "tva_collectee")] += c - d
        elif a == "445660":
            agg[(m, "tva_deductible")] += d - c
        elif a == "445200":
            agg[(m, "aic_tva")] += c - d
        elif a == "701100":
            agg[(m, "lic_base")] += c - d
    return agg


a0, a1 = fec_agg(base_fec), fec_agg(fec)
CH = {k: i for i, k in enumerate(ca3_header)}
for row in ca3:
    m = row[0]
    for f in ("tva_collectee", "tva_deductible", "aic_tva", "lic_base"):
        row[CH[f]] = str(int(row[CH[f]]) + a1[(m, f)] - a0[(m, f)])
    row[CH["aic_base"]] = str(int(row[CH["aic_base"]]) + aic_base_delta[m])
    for f in ca3_header[2:]:
        row[CH[f]] = str(int(row[CH[f]]) + ca3_override[(m, f)])

reg.sort(key=lambda r: (r[0], r[1]))

# =================================================================== ecriture

# FEC : tri stable (date, journal, numero) - identique a l'ordre de base
fec.sort(key=lambda r: (r[H["EcritureDate"]], r[H["JournalCode"]], r[H["EcritureNum"]]))
write_csv(FEC_NAME, fec_header, fec, "\t")


def insert_block(rows, new, block_pred):
    """Insere les nouvelles lignes a la fin du bloc principal (premier bloc trie)."""
    base = [r for r in rows]
    for n in sorted(new, key=lambda r: int(r[0][4:])):
        idx = [i for i, r in enumerate(base) if block_pred(r, n)]
        last = idx[0]
        for i in idx:  # fin de la premiere sequence contigue
            if i == last or i == last + 1:
                last = i
            else:
                break
        base.insert(last + 1, n)
    return base


n0 = N_EI0
new_ei = ei[n0:]
ei = insert_block(ei[:n0], new_ei, lambda r, n: r[0][:2] == n[0][:2])
write_csv("einvoicing.csv", ei_header, ei)

n_ein0 = sum(1 for _ in open(os.path.join(BASE, "ereporting_international.csv"), encoding="utf-8")) - 1
new_ein = ein[n_ein0:]
ein = insert_block(ein[:n_ein0], new_ein, lambda r, n: r[1] == n[1])
write_csv("ereporting_international.csv", ein_header, ein)

ep.sort(key=lambda r: int(r[0][4:]))
write_csv("ereporting_paiements.csv", ep_header, ep)
write_csv("ca3.csv", ca3_header, ca3)
write_csv("ca3_regul.csv", reg_header, reg)
write_csv("annuaire.csv", ann_header, ann)
write_csv("vies.csv", vies_header, vies)

with open(os.path.join(OUTD, "blind_truth.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(truth, f, ensure_ascii=False, indent=2)

print("OK : %d cas, %d lignes FEC (+%d)" % (len(truth), len(fec), len(fec) - len(base_fec)))
