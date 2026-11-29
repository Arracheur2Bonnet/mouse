"""Flux e-invoicing d'Acme en UBL 2.1 : génération, validation XSD officielle OASIS, relecture, moteur inchangé.

1. Chaque ligne de einvoicing.csv devient un document UBL 2.1 (Invoice, code 380 ; CreditNote, code 381).
2. Chaque document est validé contre le schéma officiel (ubl/schema/xsd/maindoc/UBL-*-2.1.xsd).
3. Les documents sont relus pour reconstituer einvoicing.csv, puis comparés champ par champ à l'original.
4. Le moteur est exécuté sur le jeu reconstitué : ses constats doivent être identiques.

Limites : validation **syntaxique** UBL 2.1 seulement ; les règles sémantiques EN 16931 et le profil français
(schematron, mentions de la réforme) ne sont pas vérifiés. La nature (biens / services) et l'option pour les débits
sont portées dans cbc:Note, faute de champ structuré dans le CSV source.
"""
import csv
import shutil
import sys
import time
from decimal import Decimal
from pathlib import Path

from lxml import etree

HERE = Path(__file__).resolve().parent
PROTO = HERE.parent
sys.path.insert(0, str(PROTO))
import engine  # noqa: E402

SRC = PROTO / "out" / "data"
OUT = PROTO / "out" / "ubl"
NS = {"inv": "urn:oasis:names:specification:ubl:schema:xsd:Invoice-2",
      "cn": "urn:oasis:names:specification:ubl:schema:xsd:CreditNote-2",
      "cac": "urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2",
      "cbc": "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2"}
CAC, CBC = "{%s}" % NS["cac"], "{%s}" % NS["cbc"]


def amt(c):
    return f"{Decimal(abs(int(c))) / 100:.2f}"


def sub(parent, tag, text=None, **attrs):
    el = etree.SubElement(parent, tag, **attrs)
    if text is not None:
        el.text = str(text)
    return el


def tva_fr(siren):
    """Numéro de TVA intracommunautaire français : FR + clé + SIREN, clé = (12 + 3 × (SIREN mod 97)) mod 97."""
    return f"FR{(12 + 3 * (int(siren) % 97)) % 97:02d}{siren}"


def party(parent, tag, pid, name):
    p = sub(sub(parent, CAC + tag), CAC + "Party")
    addr = sub(p, CAC + "PostalAddress")              # adresse fictive (BR-08 / BR-10)
    sub(addr, CBC + "CityName", "Paris")
    sub(addr, CBC + "PostalZone", "75001")
    sub(sub(addr, CAC + "Country"), CBC + "IdentificationCode", "FR")
    if pid.isdigit():                                # numéro de TVA (BR-S-02)
        pts = sub(p, CAC + "PartyTaxScheme")
        sub(pts, CBC + "CompanyID", tva_fr(pid))
        sub(sub(pts, CAC + "TaxScheme"), CBC + "ID", "VAT")
    le = sub(p, CAC + "PartyLegalEntity")
    sub(le, CBC + "RegistrationName", name)
    sub(le, CBC + "CompanyID", pid, schemeID="0002")      # 0002 : SIREN


def to_ubl(r):
    credit = r["type"] == "AVOIR"
    root_ns = NS["cn"] if credit else NS["inv"]
    root = etree.Element("{%s}%s" % (root_ns, "CreditNote" if credit else "Invoice"),
                         nsmap={None: root_ns, "cac": NS["cac"], "cbc": NS["cbc"]})
    sub(root, CBC + "CustomizationID", "urn:cen.eu:en16931:2017")
    sub(root, CBC + "ID", r["invoice_id"])
    sub(root, CBC + "IssueDate", r["date"])
    sub(root, CBC + ("CreditNoteTypeCode" if credit else "InvoiceTypeCode"), "381" if credit else "380")
    sub(root, CBC + "Note", f"NATURE:{r['nature']}")
    if r["option_debits"] == "1":
        sub(root, CBC + "Note", "Option pour le paiement de la taxe d'après les débits")
    sub(root, CBC + "Note", f"STATUT:{r['lifecycle_status']}")
    sub(root, CBC + "DocumentCurrencyCode", "EUR")
    party(root, "AccountingSupplierParty", r["seller_id"], r["seller_name"])
    party(root, "AccountingCustomerParty", r["buyer_id"], r["buyer_name"])
    rate = Decimal(int(r["rate_bp"])) / 100
    tt = sub(root, CAC + "TaxTotal")
    sub(tt, CBC + "TaxAmount", amt(r["tva"]), currencyID="EUR")
    st = sub(tt, CAC + "TaxSubtotal")
    sub(st, CBC + "TaxableAmount", amt(r["ht"]), currencyID="EUR")
    sub(st, CBC + "TaxAmount", amt(r["tva"]), currencyID="EUR")
    cat = sub(st, CAC + "TaxCategory")
    sub(cat, CBC + "ID", "S")
    sub(cat, CBC + "Percent", f"{rate:.2f}")
    sub(sub(cat, CAC + "TaxScheme"), CBC + "ID", "VAT")
    lmt = sub(root, CAC + "LegalMonetaryTotal")
    ttc = abs(int(r["ht"])) + abs(int(r["tva"]))
    sub(lmt, CBC + "LineExtensionAmount", amt(r["ht"]), currencyID="EUR")
    sub(lmt, CBC + "TaxExclusiveAmount", amt(r["ht"]), currencyID="EUR")
    sub(lmt, CBC + "TaxInclusiveAmount", amt(ttc), currencyID="EUR")
    sub(lmt, CBC + "PayableAmount", amt(ttc), currencyID="EUR")
    line = sub(root, CAC + ("CreditNoteLine" if credit else "InvoiceLine"))
    sub(line, CBC + "ID", "1")
    sub(line, CBC + ("CreditedQuantity" if credit else "InvoicedQuantity"), "1", unitCode="C62")
    sub(line, CBC + "LineExtensionAmount", amt(r["ht"]), currencyID="EUR")
    item = sub(line, CAC + "Item")
    sub(item, CBC + "Name", "Prestation" if r["nature"] == "SERVICES" else "Marchandise")
    ctc = sub(item, CAC + "ClassifiedTaxCategory")
    sub(ctc, CBC + "ID", "S")
    sub(ctc, CBC + "Percent", f"{rate:.2f}")
    sub(sub(ctc, CAC + "TaxScheme"), CBC + "ID", "VAT")
    sub(sub(line, CAC + "Price"), CBC + "PriceAmount", amt(r["ht"]), currencyID="EUR")
    return root


def from_ubl(path, direction):
    doc = etree.parse(str(path)).getroot()
    credit = doc.tag.endswith("CreditNote")
    x = lambda p: doc.findtext(p, namespaces=NS)
    notes = [n.text for n in doc.findall("cbc:Note", NS)]
    sign = -1 if credit else 1
    cents = lambda s: sign * int((Decimal(s) * 100).to_integral_value())
    sup = doc.find("cac:AccountingSupplierParty/cac:Party/cac:PartyLegalEntity", NS)
    cus = doc.find("cac:AccountingCustomerParty/cac:Party/cac:PartyLegalEntity", NS)
    return {"invoice_id": x("cbc:ID"), "direction": direction, "type": "AVOIR" if credit else "FACTURE",
            "date": x("cbc:IssueDate"), "seller_id": sup.findtext("cbc:CompanyID", namespaces=NS),
            "seller_name": sup.findtext("cbc:RegistrationName", namespaces=NS),
            "buyer_id": cus.findtext("cbc:CompanyID", namespaces=NS),
            "buyer_name": cus.findtext("cbc:RegistrationName", namespaces=NS),
            "nature": next(n.split(":", 1)[1] for n in notes if n.startswith("NATURE:")),
            "ht": str(cents(x("cac:TaxTotal/cac:TaxSubtotal/cbc:TaxableAmount"))),
            "rate_bp": str(int(Decimal(x("cac:TaxTotal/cac:TaxSubtotal/cac:TaxCategory/cbc:Percent")) * 100)),
            "tva": str(cents(x("cac:TaxTotal/cbc:TaxAmount"))),
            "option_debits": "1" if any(n.startswith("Option pour le paiement") for n in notes) else "0",
            "lifecycle_status": next(n.split(":", 1)[1] for n in notes if n.startswith("STATUT:"))}


def main():
    t0 = time.perf_counter()
    schemas = {k: etree.XMLSchema(etree.parse(str(HERE / "schema" / "xsd" / "maindoc" / f"UBL-{k}-2.1.xsd")))
               for k in ("Invoice", "CreditNote")}
    with open(SRC / "einvoicing.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "xml").mkdir(parents=True)
    invalid = []
    for r in rows:
        doc = to_ubl(r)
        kind = "CreditNote" if r["type"] == "AVOIR" else "Invoice"
        if not schemas[kind].validate(doc):
            invalid.append((r["invoice_id"], str(schemas[kind].error_log.last_error)))
        (OUT / "xml" / f"{r['direction']}_{r['invoice_id']}.xml").write_bytes(
            etree.tostring(doc, xml_declaration=True, encoding="UTF-8", pretty_print=True))
    back = [from_ubl(p, p.name.split("_", 1)[0]) for p in sorted((OUT / "xml").glob("*.xml"))]
    orig = {r["invoice_id"]: r for r in rows}
    diffs = [(b["invoice_id"], k) for b in back for k in orig[b["invoice_id"]] if str(orig[b["invoice_id"]][k]) != str(b[k])]
    data2 = OUT / "data"
    shutil.copytree(SRC, data2)
    with open(data2 / "einvoicing.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";")
        w.writeheader()
        for b in sorted(back, key=lambda b: [r["invoice_id"] for r in rows].index(b["invoice_id"])):
            w.writerow(b)
    canon = lambda fs: sorted((x["test"], x["period"], x["ecart"], x["statut"]) for x in fs)
    same = canon(engine.run(engine.load(SRC))[0]) == canon(engine.run(engine.load(data2))[0])
    dt = time.perf_counter() - t0
    md = (f"- **{len(rows)} documents UBL 2.1** générés à partir du flux d'Acme "
          f"({sum(r['type'] == 'AVOIR' for r in rows)} avoirs en CreditNote, les autres en Invoice).\n"
          f"- **Validation contre le schéma officiel OASIS UBL 2.1** : {len(rows) - len(invalid)} valides sur {len(rows)}"
          + (f" (premier échec : {invalid[0]})" if invalid else "") + ".\n"
          f"- **Relecture des XML** : {len(back) - len({d[0] for d in diffs})} documents sur {len(back)} identiques, champ "
          f"par champ, au flux d'origine.\n"
          f"- **Moteur sur le flux relu depuis l'UBL** : constats {'**identiques**' if same else '**différents**'} à ceux "
          f"du flux CSV.\n- Durée totale : {dt:.1f} s.\n"
          "- Validation sémantique EN 16931 : voir ci-dessous (`en16931_validate.py`). Limites : profil français de la "
          "réforme non vérifié ; nature et option pour les débits portées en note faute de champ structuré dans la source ; "
          "adresses fictives.")
    (OUT / "RESULTAT-UBL.md").write_text(md + "\n", encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
