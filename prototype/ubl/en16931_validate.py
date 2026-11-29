"""EN 16931 semantic validation of Acme's UBL invoices (official CEN schematron, compiled to XSLT 2.0).

Prerequisites (to be installed by the team):
    pip install saxonche
    Download the latest "validation-artefacts" release from https://github.com/ConnectingEurope/eInvoicing-EN16931/releases
    and put the UBL XSLT file (named like EN16931-UBL-validation.xslt) in prototype/ubl/en16931/

    python prototype/ubl/en16931_validate.py [number of documents, default 200]

Output: prototype/out/ubl/RESULT-EN16931.md (fatal errors and warnings per rule).
"""
import collections
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
XML = HERE.parent / "out" / "ubl" / "xml"
SVRL = "{http://purl.oclc.org/dsdl/svrl}"


def main():
    try:
        from saxonche import PySaxonProcessor
    except ImportError:
        sys.exit("saxonche missing: pip install saxonche")
    xslts = sorted((HERE / "en16931").glob("*UBL*.xslt"))
    if not xslts:
        sys.exit("EN 16931 XSLT (UBL) missing from prototype/ubl/en16931/")
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    docs = sorted(XML.glob("*.xml"))[:n]
    from lxml import etree
    fatal, warn = collections.Counter(), collections.Counter()
    docs_ok = 0
    with PySaxonProcessor(license=False) as proc:
        xsltproc = proc.new_xslt30_processor()
        exe = xsltproc.compile_stylesheet(stylesheet_file=str(xslts[0]))
        for d in docs:
            out = exe.transform_to_string(source_file=str(d))
            root = etree.fromstring(out.encode("utf-8"))
            f_here = 0
            for fa in root.iter(SVRL + "failed-assert"):
                rule = fa.get("id") or fa.get("test", "")[:40]
                if fa.get("flag") == "warning":
                    warn[rule] += 1
                else:
                    fatal[rule] += 1
                    f_here += 1
            docs_ok += f_here == 0
    lines = [f"- Official EN 16931 schematron (UBL), file `{xslts[0].name}`: **{docs_ok} documents without a fatal error "
             f"out of {len(docs)}**.",
             "- Fatal errors per rule: " + (", ".join(f"{r} ×{c}" for r, c in fatal.most_common()) or "none") + ".",
             "- Warnings per rule: " + (", ".join(f"{r} ×{c}" for r, c in warn.most_common()) or "none") + ".",
             "- History: a first run gave 0 compliant documents out of 200 (rules BR-08 and BR-10: postal addresses; "
             "BR-S-02: seller VAT number). The UBL generator was completed (addresses, VAT number computed from the "
             "SIREN), then the validation was run again on the whole flow."]
    (HERE.parent / "out" / "ubl" / "RESULT-EN16931.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
