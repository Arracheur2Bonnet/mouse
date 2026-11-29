"""Moteur Mouse V0 : CA3 miroir (rapprochement flux ↔ CA3 ↔ FEC) et 8 tests TVA.

Le moteur ne lit que les fichiers d'entrée de l'entreprise (FEC, flux, e-reporting, CA3, annuaire, VIES).
Il ne lit jamais anomalies.json. Il ne qualifie rien juridiquement : il publie des écarts de données,
la qualification revient à l'avocat (cf. MOUSE-projet.md §4 et §7).

Options (pour la comparaison avec une approche naïve et les ablations) :
  exigibility  règles d'exigibilité (services à l'encaissement, option débits, paiements e-reporting / lettrage FEC)
  coverage     filtre de couverture (fournisseurs qui n'émettent pas encore de factures électroniques)
  regul        prise en compte des régularisations déclarées sur une CA3 ultérieure
  deduct_check prise en compte du choix de déduction visible dans le FEC (dépense comptabilisée TTC)
  use_flows    False = revue classique d'aujourd'hui : FEC ↔ CA3 seulement, sans flux ni e-reporting
"""
import csv
import datetime as dt
import re
from collections import defaultdict
from pathlib import Path

RULES_VERSION = "2027.01-v0"
TOL = 100  # centimes : écart minimal publié (1 €)

TESTS = {
    "T01": "CA3 miroir – TVA collectée (flux ↔ CA3 ↔ FEC)",
    "T02": "CA3 miroir – TVA déductible (flux ↔ CA3 ↔ FEC)",
    "T03": "Facture du flux sans écriture comptable",
    "T04": "Écriture d'achat avec TVA déduite, sans facture électronique (fournisseur couvert)",
    "T05": "Acquisition intracommunautaire sans autoliquidation",
    "T06": "Écritures de TVA validées après le dépôt de la CA3, non régularisées",
    "T07": "Livraison intracommunautaire exonérée vers un numéro de TVA invalide",
    "T08": "TVA déduite sur une dépense exclue du droit à déduction (libellés)",
}
LIBELLE_RULES = [  # V0 par règles ; dans la cible, classification par LLM (cf. §7)
    (re.compile(r"h[ée]bergement|h[ôo]tel|nuit[ée]e", re.I), "logement"),
    (re.compile(r"cadeau", re.I), "cadeaux"),
    (re.compile(r"v[ée]hicule de tourisme|\bVP\b", re.I), "véhicule de tourisme"),
]


def cents(s):
    s = s.strip()
    if not s:
        return 0
    neg = s.startswith("-")
    e, _, c = s.lstrip("-").partition(",")
    v = int(e) * 100 + int((c + "00")[:2])
    return -v if neg else v


def ymd(s):
    return dt.date(int(s[:4]), int(s[4:6]), int(s[6:8])) if s else None


def pk(d):
    return f"{d.year}-{d.month:02d}"


def read_csv(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def load(data_dir):
    data_dir = Path(data_dir)
    fec_path = next(data_dir.glob("*FEC*.txt"))
    fec = []
    with open(fec_path, encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            row["debit"], row["credit"] = cents(row["Debit"]), cents(row["Credit"])
            row["date"], row["valid"], row["datelet"] = ymd(row["EcritureDate"]), ymd(row["ValidDate"]), ymd(row["DateLet"])
            fec.append(row)
    return dict(
        fec=fec,
        flows=read_csv(data_dir / "einvoicing.csv"),
        pay=read_csv(data_dir / "ereporting_paiements.csv"),
        intl=read_csv(data_dir / "ereporting_international.csv"),
        ca3=read_csv(data_dir / "ca3.csv"),
        regul=read_csv(data_dir / "ca3_regul.csv"),
        annuaire=read_csv(data_dir / "annuaire.csv"),
        vies=read_csv(data_dir / "vies.csv"),
    )


def run(d, exigibility=True, coverage=True, regul=True, deduct_check=True, use_flows=True):
    findings = []

    def find(test, period, ecart, keys, sources, statut="publié", **extra):
        findings.append(dict(test=test, test_name=TESTS[test], period=period, ecart=ecart, keys=keys,
                             sources=sources, statut=statut, rules=RULES_VERSION, **extra))

    # ── index du FEC
    entries = defaultdict(list)
    for l in d["fec"]:
        entries[(l["JournalCode"], l["EcritureNum"])].append(l)
    by_piece = defaultdict(list)
    for key, lines in entries.items():
        by_piece[lines[0]["PieceRef"]].append(lines)
    ca3 = {r["periode"]: r for r in d["ca3"]}
    periods = list(ca3)
    deposit = {p: dt.date.fromisoformat(ca3[p]["date_depot"]) for p in periods}
    covered = {r["siren"]: r["emet_factures_electroniques"] == "1" for r in d["annuaire"]}
    regul_by = defaultdict(int)
    if regul:
        for r in d["regul"]:
            regul_by[(r["periode_concernee"], r["rubrique"])] += int(r["montant"])

    def fec_sum(acc, sign):
        s = defaultdict(int)
        for l in d["fec"]:
            if l["CompteNum"] == acc:
                s[pk(l["date"])] += (l["credit"] - l["debit"]) * sign
        return s

    fec_c, fec_d = fec_sum("445710", 1), fec_sum("445660", -1)

    def entry_of(piece, journal):
        for lines in by_piece.get(piece, []):
            if lines[0]["JournalCode"] == journal:
                return lines
        return None

    def lettrage_date(piece, journal, acc):
        e = entry_of(piece, journal)
        if e:
            for l in e:
                if l["CompteNum"] == acc and l["datelet"]:
                    return l["datelet"]
        return None

    # ── CA3 miroir : TVA collectée
    pay_er = {r["invoice_id"]: dt.date.fromisoformat(r["date_paiement"]) for r in d["pay"]}
    mirror_c, unverif_c, flow_only = defaultdict(int), 0, defaultdict(list)
    for f in d["flows"]:
        if f["direction"] != "EMISE":
            continue
        tva, date = int(f["tva"]), dt.date.fromisoformat(f["date"])
        if not entry_of(f["invoice_id"], "VT"):
            flow_only[("collectee", pk(date))].append(f["invoice_id"])
        if f["nature"] == "BIENS" or f["option_debits"] == "1" or not exigibility:
            mirror_c[pk(date)] += tva
            continue
        p_date = pay_er.get(f["invoice_id"]) or lettrage_date(f["invoice_id"], "VT", "411000")
        if p_date:
            mirror_c[pk(p_date)] += tva
        elif f["lifecycle_status"] != "ENCAISSEE":
            unverif_c += tva          # encaissement inconnu : exigibilité non vérifiable

    # ── CA3 miroir : TVA déductible
    mirror_d, hors_flux = defaultdict(int), defaultdict(int)
    flow_pieces = set()
    for f in d["flows"]:
        if f["direction"] != "RECUE":
            continue
        flow_pieces.add(f["invoice_id"])
        tva, date = int(f["tva"]), dt.date.fromisoformat(f["date"])
        e = entry_of(f["invoice_id"], "AC")
        if not e:
            flow_only[("deductible", pk(date))].append(f["invoice_id"])
        elif deduct_check and not any(l["CompteNum"] in ("445660", "445668") for l in e):
            continue                  # comptabilisée TTC : TVA volontairement non déduite
        if f["nature"] == "BIENS" or f["option_debits"] == "1" or not exigibility or not e:
            mirror_d[pk(date)] += tva
            continue
        p_date = lettrage_date(f["invoice_id"], "AC", "401000")
        if p_date:
            mirror_d[pk(p_date)] += tva
    for key, lines in entries.items():   # achats hors flux (fournisseurs pas encore couverts) : on reprend le FEC
        if lines[0]["JournalCode"] != "AC" or lines[0]["PieceRef"] in flow_pieces:
            continue
        aux = next((l["CompAuxNum"] for l in lines if l["CompteNum"] == "401000"), "")
        siren = aux[1:]
        if not siren.isdigit():
            continue                  # fournisseurs étrangers : traités par l'e-reporting international
        if coverage and covered.get(siren) is False:
            for l in lines:
                if l["CompteNum"] == "445660":
                    hors_flux[pk(l["date"])] += l["debit"] - l["credit"]
    for r in d["intl"]:
        if r["flux"] == "AIC":
            mirror_d[pk(dt.date.fromisoformat(r["date"]))] += int(r["tva_autoliquidable"])
    for p in periods:
        mirror_d[p] += hors_flux[p]

    if not use_flows:                 # revue classique : le « miroir » est le FEC lui-même
        mirror_c, mirror_d, flow_only = fec_c, fec_d, {}

    # ── T06 : écritures de TVA validées après le dépôt de la CA3 de leur période
    late = defaultdict(lambda: [0, []])
    for key, lines in entries.items():
        for l in lines:
            if l["CompteNum"] not in ("445710", "445660"):
                continue
            p = pk(l["date"])
            if p in deposit and l["valid"] and l["valid"] > deposit[p]:
                field = "collectee" if l["CompteNum"] == "445710" else "deductible"
                amt = (l["credit"] - l["debit"]) if field == "collectee" else (l["debit"] - l["credit"])
                late[(p, field)][0] += amt
                late[(p, field)][1].append((l["PieceRef"], l["EcritureNum"], l["ValidDate"]))
    late_unreg = {}
    for (p, field), (amt, pieces) in late.items():
        reste = amt - regul_by[(p, field)]
        if abs(reste) > TOL:
            late_unreg[(p, field)] = pieces
            find("T06", p, reste, [["late", pc] for pc, _, _ in pieces],
                 [{"piece": pc, "EcritureNum": n, "ValidDate": v, "depot_CA3": deposit[p].isoformat()} for pc, n, v in pieces],
                 field=field)

    # ── T01 / T02 : rapprochement à trois termes
    for field, mirror, fec_s, ca3_col, test in (("collectee", mirror_c, fec_c, "tva_collectee", "T01"),
                                                 ("deductible", mirror_d, fec_d, "tva_deductible", "T02")):
        for p in periods:
            declared = int(ca3[p][ca3_col]) + regul_by[(p, field)]
            m, f_ = mirror[p], fec_s[p]
            if abs(m - declared) <= TOL and abs(f_ - declared) <= TOL:
                continue
            src = {"flux": m, "CA3": declared, "FEC": f_,
                   "factures_du_flux_absentes_du_FEC": flow_only.get((field, p), []),
                   "ecritures_validees_apres_depot": [x[0] for x in late_unreg.get((p, field), [])]}
            if (field == "collectee" and abs(f_ - declared) <= TOL and 0 < declared - m <= unverif_c):
                find(test, p, declared - m, [[field, p]], src, statut="exigibilité non vérifiable", field=field)
                continue
            find(test, p, declared - m, [[field, p]], src, field=field)

    # ── T03 : factures du flux sans écriture comptable
    for f in (d["flows"] if use_flows else []):
        j = "VT" if f["direction"] == "EMISE" else "AC"
        if not entry_of(f["invoice_id"], j):
            find("T03", pk(dt.date.fromisoformat(f["date"])), int(f["tva"]), [["invoice", f["invoice_id"]]],
                 [{"invoice_id": f["invoice_id"], "direction": f["direction"], "type": f["type"], "statut": f["lifecycle_status"]}])

    # ── T04 : écriture d'achat avec TVA déduite, fournisseur couvert, sans facture électronique
    for key, lines in (entries.items() if use_flows else []):
        if lines[0]["JournalCode"] != "AC" or lines[0]["PieceRef"] in flow_pieces:
            continue
        aux = next((l["CompAuxNum"] for l in lines if l["CompteNum"] == "401000"), "")
        siren = aux[1:]
        if not siren.isdigit():
            continue
        if coverage and not covered.get(siren, False):
            continue
        tva = sum(l["debit"] - l["credit"] for l in lines if l["CompteNum"] in ("445660", "445668"))
        if tva:
            find("T04", pk(lines[0]["date"]), tva, [["fec_piece", lines[0]["PieceRef"]]],
                 [{"piece": lines[0]["PieceRef"], "EcritureNum": lines[0]["EcritureNum"], "fournisseur": siren}])

    # ── T05 : acquisitions intracommunautaires sans autoliquidation
    for r in (d["intl"] if use_flows else []):
        if r["flux"] != "AIC":
            continue
        pieces = [r["invoice_id"], "AL" + r["invoice_id"]]
        ok = any(l["CompteNum"] == "445200" for pc in pieces for lines in by_piece.get(pc, []) for l in lines)
        if not ok:
            find("T05", pk(dt.date.fromisoformat(r["date"])), int(r["tva_autoliquidable"]), [["aic", r["invoice_id"]]],
                 [{"invoice_id": r["invoice_id"], "base_ht": int(r["ht"]), "fournisseur_tva": r["partner_vat"]}])

    # ── T07 : LIC vers un numéro de TVA invalide
    vies = {r["vat_number"]: r["valid"] == "1" for r in d["vies"]}
    for r in d["intl"]:
        if r["flux"] == "LIC" and not vies.get(r["partner_vat"], False):
            find("T07", pk(dt.date.fromisoformat(r["date"])), int(r["ht"]), [["lic", r["invoice_id"]]],
                 [{"invoice_id": r["invoice_id"], "numero_tva": r["partner_vat"], "base_ht_exoneree": int(r["ht"])}])

    # ── T08 : TVA déduite sur des dépenses exclues (libellés)
    for key, lines in entries.items():
        if lines[0]["JournalCode"] != "AC":
            continue
        lib = lines[0]["EcritureLib"]
        cat = next((c for rx, c in LIBELLE_RULES if rx.search(lib)), None)
        if not cat:
            continue
        tva = sum(l["debit"] - l["credit"] for l in lines if l["CompteNum"] in ("445660", "445668"))
        if tva or not deduct_check:
            find("T08", pk(lines[0]["date"]), tva, [["libelle", lines[0]["PieceRef"]]],
                 [{"piece": lines[0]["PieceRef"], "libelle": lib, "categorie": cat}])

    coverage_stats = {p: {"tva_deductible_hors_flux": hors_flux[p]} for p in periods}
    return findings, dict(unverifiable_collectee=unverif_c, coverage=coverage_stats)
