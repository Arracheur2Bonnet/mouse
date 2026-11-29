"""Jeu de données fictif « Acme Industrie SAS », exercice du 01/09/2026 au 31/08/2027,
premier exercice sous facturation électronique. Les anomalies sont injectées volontairement.

Fichiers produits dans out/data/ :
  FEC                         530000001FEC20270831.txt  (format art. A.47 A-1 LPF : 18 colonnes, tabulation)
  flux e-invoicing            einvoicing.csv            (factures domestiques B2B émises et reçues)
  e-reporting paiements       ereporting_paiements.csv  (encaissements des prestations de services émises)
  e-reporting international   ereporting_international.csv (livraisons et acquisitions intracommunautaires)
  CA3                         ca3.csv (une ligne par mois) et ca3_regul.csv (régularisations d'une période antérieure)
  annuaire                    annuaire.csv (fournisseurs qui émettent déjà des factures électroniques)
  VIES (simulé)               vies.csv
  vérité terrain              anomalies.json            (jamais lue par le moteur, seulement par l'évaluation)

Tous les montants sont en centimes. Toutes les données sont fictives.
"""
import csv
import datetime as dt
import json
import os
import random
from pathlib import Path

SEED = int(os.environ.get("MOUSE_SEED", "20260901"))
PROFILE = os.environ.get("MOUSE_PROFILE", "industrie")   # « industrie » ou « services »
R = random.Random(SEED)
OUT = Path(os.environ.get("MOUSE_OUT", Path(__file__).resolve().parent / "out" / "data"))
N_GOODS, N_SERVICES = (1200, 400) if PROFILE == "industrie" else (700, 900)
SIREN = "530000001"
PERIODS = [(2026, m) for m in range(9, 13)] + [(2027, m) for m in range(1, 9)]
PK = [f"{y}-{m:02d}" for y, m in PERIODS]
FY_END = dt.date(2027, 8, 31)


def pk(d):
    return f"{d.year}-{d.month:02d}"


def deposit(p):
    """Date de dépôt de la CA3 de la période p (fictive : le 20 du mois suivant)."""
    y, m = map(int, p.split("-"))
    y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return dt.date(y, m, 20)


def day_in(p):
    y, m = map(int, p.split("-"))
    return dt.date(y, m, R.randint(1, 28))


def vat(ht, rate_bp):
    return (ht * rate_bp + 5000) // 10000


def eur(c):
    return f"{c // 100},{c % 100:02d}" if c >= 0 else "-" + eur(-c)


# ───────────────────────── tiers ─────────────────────────
def siren():
    return str(R.randint(300000000, 999999999))


CUSTOMERS = [(siren(), f"CLIENT {i:03d} SAS") for i in range(120)]
EU_CUSTOMERS = [("DE", "DE" + str(R.randint(100000000, 999999999)), "KUNDE GMBH"),
                ("IT", "IT" + str(R.randint(10**10, 10**11 - 1)), "CLIENTE SRL"),
                ("ES", "ESB" + str(R.randint(10**7, 10**8 - 1)), "CLIENTE SL"),
                ("BE", "BE0" + str(R.randint(10**8, 10**9 - 1)), "KLANT BV")]
INVALID_EU = ("PL", "PL0000000000", "KLIENT SP ZOO")          # numéro invalide au VIES (A12)
SUP_COVERED = [(siren(), f"FOURNISSEUR GE-ETI {i:02d}") for i in range(80)]   # émettent dès 09/2026
SUP_PAPER = [(siren(), f"FOURNISSEUR PME {i:02d}") for i in range(40)]        # hors flux jusqu'en 09/2027
EU_SUPPLIERS = [("DE", "DE" + str(R.randint(100000000, 999999999)), "LIEFERANT AG")]

invoices = []      # toutes les factures (vérité complète)
anomalies = {}     # vérité terrain


def add_anomaly(code, label, keys, **extra):
    anomalies[code] = {"label": label, "keys": [list(k) for k in keys], **extra}


seq = {"E": 0, "R": 0}


def new_inv(direction, kind, nature, date, party, ht, rate_bp, *, debits=False, channel="einvoice",
            libelle="", account=None, eu=None):
    seq[direction] += 1
    prefix = "FV" if direction == "E" else "FA"
    inv = dict(id=f"{prefix}{date.year % 100:02d}{seq[direction]:05d}", direction=direction, kind=kind,
               nature=nature, date=date, party=party, ht=ht, rate=rate_bp, tva=vat(ht, rate_bp),
               debits=debits, channel=channel, libelle=libelle, account=account, eu=eu,
               pay_date=None, pay_ereport=True, in_fec=True, in_ca3=True, late_valid=None, autoliq=True,
               tva_booked_at_invoice=None)
    if kind == "AVOIR":
        inv["ht"], inv["tva"] = -inv["ht"], -inv["tva"]
    invoices.append(inv)
    return inv


def pay(inv, lo, hi):
    d = inv["date"] + dt.timedelta(days=R.randint(lo, hi))
    inv["pay_date"] = d if d <= FY_END else None


# ───────────────────────── ventes ─────────────────────────
for _ in range(N_GOODS):                                        # biens, domestiques
    p = R.choice(PK)
    inv = new_inv("E", "FACTURE", "B", day_in(p), R.choice(CUSTOMERS), R.randint(200000, 4000000),
                  2000 if R.random() < .9 else 550, libelle="Vente produits finis", account="701000")
    pay(inv, 20, 70)
for _ in range(N_SERVICES):                                     # prestations de services
    p = R.choice(PK)
    inv = new_inv("E", "FACTURE", "S", day_in(p), R.choice(CUSTOMERS), R.randint(150000, 2500000), 2000,
                  debits=R.random() < .15, libelle="Prestation maintenance sur site", account="706000")
    pay(inv, 15, 80)
for _ in range(30):                                             # avoirs émis sur biens
    p = R.choice(PK)
    new_inv("E", "AVOIR", "B", day_in(p), R.choice(CUSTOMERS), R.randint(50000, 600000), 2000,
            libelle="Avoir remise commerciale", account="709000")
for _ in range(80):                                             # livraisons intracommunautaires exonérées
    p = R.choice(PK)
    c = R.choice(EU_CUSTOMERS)
    inv = new_inv("E", "FACTURE", "B", day_in(p), (c[1], c[2]), R.randint(500000, 6000000), 0,
                  channel="intl", libelle="Livraison intracommunautaire exonérée", account="701100", eu=c[0])
    pay(inv, 30, 60)

# encaissements de services sans trace d'e-reporting : 30 avec lettrage FEC (repli), 6 sans aucune trace
services_paid = [i for i in invoices if i["nature"] == "S" and not i["debits"] and i["pay_date"]]
for inv in R.sample(services_paid, 30):
    inv["pay_ereport"] = False
no_trace_pool = [i for i in services_paid if i["pay_ereport"] and pk(i["pay_date"]) in ("2027-03", "2027-05")]
for inv in R.sample(no_trace_pool, 6):
    inv["pay_ereport"] = False
    inv["no_lettrage"] = True

# ───────────────────────── achats ─────────────────────────
GOODS_LIBS = [("601000", "Achats matières premières acier"), ("601000", "Achats composants électroniques"),
              ("602200", "Fournitures industrielles"), ("606300", "Petit outillage")]
SERV_LIBS = [("604000", "Sous-traitance usinage"), ("615500", "Maintenance machines"),
             ("622600", "Honoraires conseil"), ("624100", "Transport sur achats")]
for _ in range(700):
    p = R.choice(PK)
    acc, lib = R.choice(GOODS_LIBS)
    inv = new_inv("R", "FACTURE", "B", day_in(p), R.choice(SUP_COVERED), R.randint(100000, 2500000), 2000,
                  libelle=lib, account=acc)
    pay(inv, 30, 60)
for _ in range(250):
    p = R.choice(PK)
    acc, lib = R.choice(SERV_LIBS)
    inv = new_inv("R", "FACTURE", "S", day_in(p), R.choice(SUP_COVERED), R.randint(80000, 1500000), 2000,
                  debits=R.random() < .2, libelle=lib, account=acc)
    pay(inv, 30, 60)
for _ in range(20):
    p = R.choice(PK)
    new_inv("R", "AVOIR", "B", day_in(p), R.choice(SUP_COVERED), R.randint(30000, 300000), 2000,
            libelle="Avoir fournisseur ristourne", account="609000")
for _ in range(140):                                            # factures papier de PME, hors flux
    p = R.choice(PK)
    acc, lib = R.choice(GOODS_LIBS)
    inv = new_inv("R", "FACTURE", "B", day_in(p), R.choice(SUP_PAPER), R.randint(30000, 800000), 2000,
                  channel="paper", libelle=lib, account=acc)
    pay(inv, 30, 60)
for _ in range(35):                                             # acquisitions intracommunautaires
    p = R.choice(PK)
    s = EU_SUPPLIERS[0]
    inv = new_inv("R", "FACTURE", "B", day_in(p), (s[1], s[2]), R.randint(300000, 3000000), 2000,
                  channel="intl", libelle="Acquisition intracommunautaire pièces", account="607000", eu=s[0])
    pay(inv, 30, 60)
# pièges pour le test des libellés : dépenses légitimes, sans TVA déduite
for lib, acc in [("Hôtel – séminaire clients (TVA non déduite)", "625100"),
                 ("Cadeaux clients – stylos logo (TVA non déduite)", "623400")]:
    inv = new_inv("R", "FACTURE", "B", day_in(R.choice(PK)), R.choice(SUP_COVERED), 120000, 1000 if "Hôtel" in lib else 2000,
                  libelle=lib, account=acc)
    inv["no_deduction"] = True
    pay(inv, 20, 40)

# ───────────────────────── anomalies injectées ─────────────────────────
def pick(direction, nature, p, kind="FACTURE", channel="einvoice"):
    pool = [i for i in invoices if i["direction"] == direction and i["nature"] == nature and pk(i["date"]) == p
            and i["kind"] == kind and i["channel"] == channel and not i.get("tag")]
    if not pool:   # rare selon la graine : on crée la pièce manquante dans la période voulue
        party = R.choice(CUSTOMERS if direction == "E" else SUP_COVERED)
        acc, lib = ("709000", "Avoir remise commerciale") if kind == "AVOIR" else (
            ("701000", "Vente produits finis") if direction == "E" else R.choice(GOODS_LIBS))
        inv = new_inv(direction, kind, nature, day_in(p), party, R.randint(200000, 900000), 2000, libelle=lib, account=acc)
        if kind == "FACTURE":
            pay(inv, 20, 60)
    else:
        inv = R.choice(pool)
    inv["tag"] = True
    return inv


a = pick("E", "B", "2026-11")
a["in_ca3"] = False
add_anomaly("A01", "Facture de vente (biens) absente de la CA3", [("collectee", "2026-11")], piece=a["id"], tva=a["tva"])

a = pick("E", "B", "2026-12", kind="AVOIR")
a["in_ca3"] = False
add_anomaly("A02", "Avoir émis non imputé sur la CA3 (TVA collectée surdéclarée)", [("collectee", "2026-12")],
            piece=a["id"], tva=a["tva"])

a = new_inv("E", "FACTURE", "B", day_in("2027-01"), R.choice(CUSTOMERS), 2150000, 2000,
            libelle="Vente produits finis", account="701000")
a.update(in_fec=False, in_ca3=False, tag=True)
add_anomaly("A03", "Facture émise dans le flux, absente du FEC et de la CA3", [("collectee", "2027-01"), ("invoice", a["id"])],
            piece=a["id"], tva=a["tva"])

add_anomaly("A04", "TVA déductible de février 2027 : CA3 supérieure de 182 000 € au FEC (déduction sans pièce)",
            [("deductible", "2027-02")], extra_deduction=18200000)

a = new_inv("R", "AVOIR", "B", day_in("2027-03"), R.choice(SUP_COVERED), 940000, 2000,
            libelle="Avoir fournisseur – retour marchandises", account="609000")
a.update(in_fec=False, in_ca3=False, tag=True)
add_anomaly("A05", "Avoir reçu dans le flux, non comptabilisé ni régularisé", [("deductible", "2027-03"), ("invoice", a["id"])],
            piece=a["id"], tva=a["tva"])

for code, p in (("A06", "2027-04"), ("A07", "2027-05")):
    acc, lib = R.choice(GOODS_LIBS)
    a = new_inv("R", "FACTURE", "B", day_in(p), R.choice(SUP_COVERED), R.randint(600000, 1800000), 2000,
                libelle=lib, account=acc)
    a.update(in_fec=False, in_ca3=False, tag=True)
    pay(a, 30, 50)
    add_anomaly(code, "Facture reçue dans le flux sans écriture d'achat (déduction oubliée)",
                [("deductible", p), ("invoice", a["id"])], piece=a["id"], tva=a["tva"])

a = new_inv("R", "FACTURE", "B", day_in("2026-10"), R.choice(SUP_COVERED), 1275000, 2000,
            libelle="Achats composants électroniques", account="601000")
a.update(channel="none", tag=True)      # comptabilisée et déduite, mais aucune facture électronique
pay(a, 30, 50)
add_anomaly("A08", "Écriture d'achat avec TVA déduite, fournisseur couvert, sans facture électronique",
            [("deductible", "2026-10"), ("fec_piece", a["id"])], piece=a["id"], tva=a["tva"])

a09 = []
for p in ("2026-09", "2026-12", "2027-03", "2027-06", "2027-08"):
    s = EU_SUPPLIERS[0]
    a = new_inv("R", "FACTURE", "B", day_in(p), (s[1], s[2]), 42000000, 2000, channel="intl",
                libelle="Acquisition intracommunautaire machines", account="607000", eu="DE")
    a.update(autoliq=False, tag=True)
    pay(a, 30, 45)
    a09.append(a)
add_anomaly("A09", "Acquisitions intracommunautaires (2,1 M€ HT) non autoliquidées",
            [("aic", i["id"]) for i in a09] + [("deductible", pk(i["date"])) for i in a09],
            pieces=[i["id"] for i in a09], base=sum(i["ht"] for i in a09), tva=sum(i["tva"] for i in a09))

late10 = [pick("E", "B", "2027-06") for _ in range(40)]
for inv in late10:
    inv["late_valid"] = dt.date(2027, 8, 4)
    inv["in_ca3"] = False
add_anomaly("A10", "40 écritures de TVA collectée de juin 2027 validées après le dépôt de la CA3, non régularisées",
            [("collectee", "2027-06")] + [("late", i["id"]) for i in late10], pieces=[i["id"] for i in late10],
            tva=sum(i["tva"] for i in late10))

a = pick("R", "B", "2027-07")
a.update(late_valid=dt.date(2027, 8, 26), in_ca3=False)
add_anomaly("A11", "Écriture d'achat de juillet 2027 validée après le dépôt de la CA3, TVA jamais déduite",
            [("deductible", "2027-07"), ("late", a["id"])], piece=a["id"], tva=a["tva"])

a12 = []
for _ in range(3):
    a = new_inv("E", "FACTURE", "B", day_in(R.choice(PK)), (INVALID_EU[1], INVALID_EU[2]), R.randint(800000, 2000000), 0,
                channel="intl", libelle="Livraison intracommunautaire exonérée", account="701100", eu="PL")
    a["tag"] = True
    pay(a, 30, 60)
    a12.append(a)
add_anomaly("A12", "Livraisons intracommunautaires exonérées vers un numéro de TVA invalide au VIES",
            [("lic", i["id"]) for i in a12], pieces=[i["id"] for i in a12], base=sum(i["ht"] for i in a12))

a = new_inv("R", "FACTURE", "B", day_in("2027-02"), R.choice(SUP_COVERED), 840000, 1000,
            libelle="Hébergement du personnel – chantier Lyon (nuitées hôtel)", account="625100")
a["tag"] = True
pay(a, 20, 40)
add_anomaly("A13", "TVA déduite sur l'hébergement du personnel", [("libelle", a["id"])], piece=a["id"], tva=a["tva"])

a = new_inv("R", "FACTURE", "B", day_in("2026-12"), R.choice(SUP_COVERED), 625000, 2000,
            libelle="Cadeaux clients fin d'année – coffrets gastronomiques", account="623400")
a["tag"] = True
pay(a, 20, 40)
add_anomaly("A14", "TVA déduite sur des cadeaux clients (seuil par bénéficiaire à vérifier)", [("libelle", a["id"])],
            piece=a["id"], tva=a["tva"])

a = new_inv("R", "FACTURE", "S", dt.date(2026, 10, 12), R.choice(SUP_COVERED), 3400000, 2000,
            libelle="Sous-traitance usinage", account="604000")
a.update(tag=True, pay_date=dt.date(2026, 12, 15), tva_booked_at_invoice=True)
add_anomaly("A15", "TVA déductible sur prestation de services déduite à la facture au lieu du paiement",
            [("deductible", "2026-10"), ("deductible", "2026-12")], piece=a["id"], tva=a["tva"])

# pièges « régularisations » : écritures validées après le dépôt, mais reprises dans la CA3 suivante
late_ok = [pick("E", "B", "2027-02") for _ in range(12)] + [pick("E", "B", "2027-04") for _ in range(8)]
for inv in late_ok:
    p = pk(inv["date"])
    inv["late_valid"] = deposit(p) + dt.timedelta(days=5)
    inv["regul"] = True


# ───────────────────────── FEC ─────────────────────────
entries, num = [], {"VT": 0, "AC": 0, "BQ": 0, "OD": 0}
JL = {"VT": "Ventes", "AC": "Achats", "BQ": "Banque", "OD": "Opérations diverses"}
LIB = {"411000": "Clients", "401000": "Fournisseurs", "512000": "Banque", "445710": "TVA collectée",
       "445740": "TVA collectée en attente d'encaissement", "445660": "TVA déductible sur ABS",
       "445668": "TVA déductible en attente de paiement", "445200": "TVA due intracommunautaire",
       "701000": "Ventes de produits finis", "701100": "Ventes UE exonérées", "706000": "Prestations de services",
       "709000": "RRR accordés", "609000": "RRR obtenus", "601000": "Achats matières premières",
       "602200": "Fournitures industrielles", "606300": "Petit outillage", "604000": "Sous-traitance",
       "615500": "Entretien et réparations", "622600": "Honoraires", "624100": "Transports sur achats",
       "607000": "Achats de marchandises", "625100": "Voyages et déplacements", "623400": "Cadeaux"}
letters = {}


def letter(aux):
    n = letters.get(aux, 0)
    letters[aux] = n + 1
    return chr(65 + n // 26 % 26) + chr(65 + n % 26)


def entry(j, date, piece, lib, lines, valid=None):
    num[j] += 1
    entries.append(dict(j=j, num=f"{j}{num[j]:06d}", date=date, piece=piece, lib=lib, lines=lines,
                        valid=valid or date + dt.timedelta(days=R.randint(1, 8))))


def L(acc, debit=0, credit=0, aux="", auxlib="", let="", datelet=None):
    if debit < 0 or credit < 0:      # avoirs : on inverse le sens
        debit, credit = -credit, -debit
    return dict(acc=acc, debit=debit, credit=credit, aux=aux, auxlib=auxlib, let=let, datelet=datelet)


for inv in invoices:
    if not inv["in_fec"]:
        continue
    party, name = inv["party"]
    ttc, ht, tv = inv["ht"] + inv["tva"], inv["ht"], inv["tva"]
    valid = inv["late_valid"]
    let = ""
    if inv["direction"] == "E":
        tva_acc = "445710" if (inv["nature"] == "B" or inv["debits"]) else "445740"
        lines = [L("411000", debit=ttc, aux="C" + party, auxlib=name), L(inv["account"], credit=ht)]
        if tv:
            lines.append(L(tva_acc, credit=tv))
        if inv["pay_date"] and not inv.get("no_lettrage"):
            let = letter("C" + party)
            lines[0].update(let=let, datelet=inv["pay_date"])
        entry("VT", inv["date"], inv["id"], f"{inv['libelle']} {name}", lines, valid)
        if inv["pay_date"]:
            entry("BQ", inv["pay_date"], "REG" + inv["id"], f"Règlement {name}",
                  [L("512000", debit=ttc), L("411000", credit=ttc, aux="C" + party, auxlib=name, let=let,
                                              datelet=inv["pay_date"] if let else None)])
            if tva_acc == "445740":
                entry("OD", inv["pay_date"], "EXI" + inv["id"], "TVA exigible à l'encaissement",
                      [L("445740", debit=tv), L("445710", credit=tv)])
    else:
        deductible = not inv.get("no_deduction")
        pending = inv["nature"] == "S" and not inv["debits"] and not inv["tva_booked_at_invoice"]
        if inv["channel"] == "intl":
            lines = [L(inv["account"], debit=ht), L("401000", credit=ht, aux="F" + party, auxlib=name)]
        elif deductible:
            lines = [L(inv["account"], debit=ht), L("445668" if pending else "445660", debit=tv),
                     L("401000", credit=ttc, aux="F" + party, auxlib=name)]
        else:
            lines = [L(inv["account"], debit=ttc), L("401000", credit=ttc, aux="F" + party, auxlib=name)]
        supplier_line = lines[-1]
        if inv["pay_date"]:
            let = letter("F" + party)
            supplier_line.update(let=let, datelet=inv["pay_date"])
        entry("AC", inv["date"], inv["id"], f"{inv['libelle']} {name}", lines, valid)
        if inv["channel"] == "intl" and inv["autoliq"]:
            entry("OD", inv["date"], "AL" + inv["id"], "Autoliquidation TVA acquisition intracommunautaire",
                  [L("445660", debit=tv), L("445200", credit=tv)])
        amount = supplier_line["credit"] - supplier_line["debit"]
        if inv["pay_date"]:
            entry("BQ", inv["pay_date"], "REG" + inv["id"], f"Règlement {name}",
                  [L("401000", debit=amount, aux="F" + party, auxlib=name, let=let, datelet=inv["pay_date"]),
                   L("512000", credit=amount)])
            if pending:
                entry("OD", inv["pay_date"], "DED" + inv["id"], "TVA déductible au paiement",
                      [L("445660", debit=tv), L("445668", credit=tv)])

entries.sort(key=lambda e: (e["date"], e["j"], e["num"]))

# ───────────────────────── CA3 (ce que l'entreprise a déclaré) ─────────────────────────
ca3 = {p: dict(collectee=0, aic_base=0, aic_tva=0, lic_base=0, deductible=0) for p in PK}
regul = []
for inv in invoices:
    if not inv["in_ca3"]:
        continue
    if inv["direction"] == "E":
        if inv["channel"] == "intl":
            ca3[pk(inv["date"])]["lic_base"] += inv["ht"]
            continue
        if inv["nature"] == "B" or inv["debits"]:
            p = pk(inv["date"])
        elif inv["pay_date"]:
            p = pk(inv["pay_date"])
        else:
            continue
        if inv.get("regul"):
            regul.append(dict(declared_in=pk(deposit(p)), ref=p, field="collectee", amount=inv["tva"]))
        else:
            ca3[p]["collectee"] += inv["tva"]
    else:
        if inv.get("no_deduction"):
            continue
        if inv["channel"] == "intl":
            if inv["autoliq"]:
                p = pk(inv["date"])
                ca3[p]["aic_base"] += inv["ht"]
                ca3[p]["aic_tva"] += inv["tva"]
                ca3[p]["deductible"] += inv["tva"]
            continue
        if inv["nature"] == "B" or inv["debits"] or inv["tva_booked_at_invoice"]:
            p = pk(inv["date"])
        elif inv["pay_date"]:
            p = pk(inv["pay_date"])
        else:
            continue
        ca3[p]["deductible"] += inv["tva"]
ca3["2027-02"]["deductible"] += anomalies["A04"]["extra_deduction"]


# ───────────────────────── écriture des fichiers ─────────────────────────
def write():
    OUT.mkdir(parents=True, exist_ok=True)
    cols = ["JournalCode", "JournalLib", "EcritureNum", "EcritureDate", "CompteNum", "CompteLib", "CompAuxNum",
            "CompAuxLib", "PieceRef", "PieceDate", "EcritureLib", "Debit", "Credit", "EcritureLet", "DateLet",
            "ValidDate", "Montantdevise", "Idevise"]
    f8 = lambda d: d.strftime("%Y%m%d") if d else ""
    n_lines = 0
    with open(OUT / f"{SIREN}FEC20270831.txt", "w", encoding="utf-8", newline="") as f:
        f.write("\t".join(cols) + "\r\n")
        for e in entries:
            for l in e["lines"]:
                f.write("\t".join([e["j"], JL[e["j"]], e["num"], f8(e["date"]), l["acc"], LIB.get(l["acc"], l["acc"]),
                                   l["aux"], l["auxlib"], e["piece"], f8(e["date"]), e["lib"], eur(l["debit"]),
                                   eur(l["credit"]), l["let"], f8(l["datelet"]), f8(e["valid"]), "", ""]) + "\r\n")
                n_lines += 1
    with open(OUT / "einvoicing.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["invoice_id", "direction", "type", "date", "seller_id", "seller_name", "buyer_id", "buyer_name",
                    "nature", "ht", "rate_bp", "tva", "option_debits", "lifecycle_status"])
        for i in invoices:
            if i["channel"] != "einvoice":
                continue
            me, them = (SIREN, "ACME INDUSTRIE SAS"), i["party"]
            seller, buyer = (me, them) if i["direction"] == "E" else (them, me)
            status = "ENCAISSEE" if i["direction"] == "E" and i["pay_date"] and i["pay_ereport"] else "DEPOSEE"
            w.writerow([i["id"], "EMISE" if i["direction"] == "E" else "RECUE", i["kind"], i["date"].isoformat(),
                        *seller, *buyer, "BIENS" if i["nature"] == "B" else "SERVICES", i["ht"], i["rate"], i["tva"],
                        int(i["debits"]), status])
    with open(OUT / "ereporting_paiements.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["invoice_id", "date_paiement", "montant_ttc"])
        for i in invoices:
            if (i["direction"] == "E" and i["nature"] == "S" and not i["debits"] and i["pay_date"]
                    and i["pay_ereport"] and i["channel"] == "einvoice"):
                w.writerow([i["id"], i["pay_date"].isoformat(), i["ht"] + i["tva"]])
    with open(OUT / "ereporting_international.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["invoice_id", "flux", "date", "partner_vat", "country", "ht", "tva_autoliquidable"])
        for i in invoices:
            if i["channel"] == "intl":
                w.writerow([i["id"], "LIC" if i["direction"] == "E" else "AIC", i["date"].isoformat(), i["party"][0],
                            i["eu"], i["ht"], 0 if i["direction"] == "E" else i["tva"]])
    with open(OUT / "ca3.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["periode", "date_depot", "tva_collectee", "aic_base", "aic_tva", "lic_base", "tva_deductible"])
        for p in PK:
            c = ca3[p]
            w.writerow([p, deposit(p).isoformat(), c["collectee"], c["aic_base"], c["aic_tva"], c["lic_base"], c["deductible"]])
    with open(OUT / "ca3_regul.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["declaree_dans", "periode_concernee", "rubrique", "montant"])
        agg = {}
        for r in regul:
            k = (r["declared_in"], r["ref"], r["field"])
            agg[k] = agg.get(k, 0) + r["amount"]
        for (d_in, ref, fld), amt in sorted(agg.items()):
            w.writerow([d_in, ref, fld, amt])
    with open(OUT / "annuaire.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["siren", "raison_sociale", "emet_factures_electroniques"])
        for s, n in SUP_COVERED:
            w.writerow([s, n, 1])
        for s, n in SUP_PAPER:
            w.writerow([s, n, 0])
    with open(OUT / "vies.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["vat_number", "valid"])
        for c in EU_CUSTOMERS:
            w.writerow([c[1], 1])
        w.writerow([INVALID_EU[1], 0])
    (OUT / "anomalies.json").write_text(json.dumps(anomalies, ensure_ascii=False, indent=1), encoding="utf-8")
    return n_lines


if __name__ == "__main__":
    n = write()
    print(f"{len(invoices)} factures, {len(entries)} écritures, {n} lignes de FEC, {len(anomalies)} anomalies injectées")
