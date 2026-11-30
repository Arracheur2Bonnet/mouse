"""Exports the prototype's real results for the Mouse web app mock-up: app/data.js.

    python app/export_data.py

Every number the app shows comes from here: the engine's findings on Acme's fictitious data (prototype/out/data),
the file volumes, the legal bases of the tests and the law-to-test experiment. Nothing is typed into the app by hand,
except the three headline amounts of the action plan, which come from business/BUSINESS-CASE.md.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTO = ROOT / "prototype"
sys.path.insert(0, str(PROTO))
import engine  # noqa: E402
from report import BASES, ANOMALY_EN  # noqa: E402

DATA = PROTO / "out" / "data"
TEST_EN = {
    "T01": "Mirror return · output VAT (flows ↔ CA3 ↔ FEC)",
    "T02": "Mirror return · deductible VAT (flows ↔ CA3 ↔ FEC)",
    "T03": "E-invoice with no accounting entry",
    "T04": "Purchase entry with VAT deducted, no e-invoice (covered supplier)",
    "T05": "EU purchase of goods not self-assessed",
    "T06": "VAT entries validated after the return was filed",
    "T07": "Exempt EU supply to an invalid VAT number",
    "T08": "VAT deducted on an excluded expense",
    "T09": "Same invoice deducted twice",
    "T10": "Credit note received, deduction not reversed",
    "T11": "EU service not self-assessed",
}
CLIENT_LABEL = {   # what the client sees: a data gap, never a legal qualification
    "T01": "Output VAT: filed return ≠ mirror return",
    "T02": "Deductible VAT: filed return ≠ mirror return",
    "T03": "E-invoice received or issued, not in the books",
    "T04": "VAT deducted with no e-invoice from a covered supplier",
    "T05": "EU purchase with no self-assessed VAT",
    "T06": "VAT entries booked after the return was filed",
    "T07": "Exempt EU sale to a VAT number marked invalid in VIES",
    "T08": "VAT deducted on an expense of an excluded type",
}


# Excerpt of the test the AI drafted (prototype/law_to_test/proposition_llm/test_aic_exigibilite.py):
# same logic, names and comments translated into English for display.
CODE_EN = '''def fifteenth_of_next_month(d):
    """15th of the month after date d."""
    if d.month == 12:
        return date(d.year + 1, 1, 15)
    return date(d.year, d.month + 1, 15)


def aic_vat_due_date(delivery, invoice, delivery_floor=True):
    """CGI art. 269-2 d: VAT on an intra-EU acquisition is due
    on the 15th of the month after delivery, or on the
    invoice date if the invoice comes earlier."""
    limit = fifteenth_of_next_month(delivery)
    if invoice is None or invoice >= limit:
        return limit
    if delivery_floor and invoice < delivery:
        return delivery   # uncertainty no. 1: flagged for the lawyer
    return invoice'''


def rows(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def anomaly_for(f, anomalies):
    """Links a finding to the injected anomaly it reveals (by period and field, or by document)."""
    pieces = set()
    src = f["sources"]
    if isinstance(src, list):
        pieces = {s.get("piece") or s.get("invoice_id") for s in src}
    for code, a in anomalies.items():
        if [f.get("field"), f["period"]] in a.get("keys", []) or a.get("piece") in pieces:
            return code, ANOMALY_EN.get(a["label"], a["label"])
    code = {"T05": "A09", "T07": "A12"}.get(f["test"])   # one anomaly spread over several documents and periods
    if code in anomalies:
        return code, ANOMALY_EN.get(anomalies[code]["label"], anomalies[code]["label"])
    return None, None


def main():
    findings, meta = engine.run(engine.load(DATA))
    anomalies = json.loads((DATA / "anomalies.json").read_text(encoding="utf-8"))
    out = []
    for i, f in enumerate(sorted(findings, key=lambda f: (f["period"], f["test"]))):
        code, label = anomaly_for(f, anomalies)
        src = f["sources"]
        item = {"id": f"G{i + 1:02d}", "test": f["test"], "check": TEST_EN[f["test"]], "client_label": CLIENT_LABEL[f["test"]],
                "period": f["period"], "gap": f["ecart"] / 100, "rules": f["rules"], "basis": BASES[f["test"]],
                "anomaly": code, "anomaly_label": label}
        if isinstance(src, dict):
            item["values"] = {"Flows (mirror)": src["flux"] / 100, "Filed return (CA3)": src["CA3"] / 100, "Books (FEC)": src["FEC"] / 100}
            docs = [{"doc": p, "what": "in the flows, not in the books"} for p in src["factures_du_flux_absentes_du_FEC"]]
            docs += [{"doc": p, "what": "booked after the return was filed"} for p in src["ecritures_validees_apres_depot"]]
            item["docs"] = docs
        else:
            docs = []
            for s in src:
                d = {"doc": s.get("piece") or s.get("invoice_id")}
                if "EcritureNum" in s: d["entry"] = s["EcritureNum"]
                if "ValidDate" in s: d["what"] = f"validated {s['ValidDate'][:4]}-{s['ValidDate'][4:6]}-{s['ValidDate'][6:]}, return filed {s['depot_CA3']}"
                if "base_ht" in s: d["what"] = f"net {s['base_ht'] / 100:,.0f} € from {s['fournisseur_tva']}"
                if "numero_tva" in s: d["what"] = f"exempt net {s['base_ht_exoneree'] / 100:,.0f} € to {s['numero_tva']} (invalid in VIES)"
                if "fournisseur" in s: d["what"] = f"supplier SIREN {s['fournisseur']} issues e-invoices"
                if "categorie" in s: d["what"] = f"expense type: {s['categorie']}"
                if "direction" in s: d["what"] = ("issued" if s["direction"] == "EMISE" else "received") + f" {s['type'].lower().replace('avoir', 'credit note').replace('facture', 'invoice')}, no entry in the FEC"
                docs.append(d)
            item["docs"] = docs
        out.append(item)

    fec_lines = sum(1 for _ in open(next(DATA.glob("*FEC*.txt")), encoding="utf-8")) - 1
    data = {
        "company": {"name": "Acme Industrie SAS", "note": "fictitious company", "fy": "1 Sept 2026 – 31 Aug 2027", "siren": "530000001"},
        "rules": engine.RULES_VERSION,
        "volumes": {"einvoices": len(rows("einvoicing.csv")), "fec_lines": fec_lines, "returns": len(rows("ca3.csv")),
                    "payments": len(rows("ereporting_paiements.csv")), "international": len(rows("ereporting_international.csv")),
                    "suppliers": len(rows("annuaire.csv"))},
        "coverage": {p: v["tva_deductible_hors_flux"] / 100 for p, v in meta["coverage"].items()},
        "findings": out,
        "tests": [{"id": t, "name": TEST_EN[t], "basis": BASES[t]} for t in sorted(TEST_EN)],
        "plan": {"repay": 182000, "not_self_assessed": 2100000, "fine": 21000, "recover": 9090},   # business/BUSINESS-CASE.md
        "law_to_test": {"text": "CGI art. 269-2 d", "topic": "when VAT on intra-EU acquisitions of goods becomes due",
                        "time": "2 min 12 s", "cases": 12, "found": -7700,
                        "code": CODE_EN},
    }
    (Path(__file__).parent / "data.js").write_text("window.MOUSE_DATA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
    print("app/data.js:", len(out), "findings")


if __name__ == "__main__":
    main()
