"""Validation sémantique EN 16931 des factures UBL d'Acme (schematron officiel du CEN, compilé en XSLT 2.0).

Prérequis (à installer par l'équipe) :
    pip install saxonche
    Télécharger la dernière version « validation-artefacts » de https://github.com/ConnectingEurope/eInvoicing-EN16931/releases
    et placer le fichier XSLT UBL (nom du type EN16931-UBL-validation.xslt) dans prototype/ubl/en16931/

    python prototype/ubl/en16931_validate.py [nombre de documents, défaut 200]

Résultat : prototype/out/ubl/RESULTAT-EN16931.md (erreurs fatales et avertissements par règle).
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
        sys.exit("saxonche absent : pip install saxonche")
    xslts = sorted((HERE / "en16931").glob("*UBL*.xslt"))
    if not xslts:
        sys.exit("XSLT EN 16931 (UBL) absent de prototype/ubl/en16931/")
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
    lines = [f"- Schematron officiel EN 16931 (UBL), fichier `{xslts[0].name}` : **{docs_ok} documents sans erreur fatale "
             f"sur {len(docs)}**.",
             "- Erreurs fatales par règle : " + (", ".join(f"{r} ×{c}" for r, c in fatal.most_common()) or "aucune") + ".",
             "- Avertissements par règle : " + (", ".join(f"{r} ×{c}" for r, c in warn.most_common()) or "aucun") + ".",
             "- Historique : un premier passage donnait 0 document conforme sur 200 (règles BR-08 et BR-10 : adresses "
             "postales ; BR-S-02 : numéro de TVA du vendeur). Le générateur UBL a été complété (adresses, numéro de TVA "
             "calculé à partir du SIREN), puis la validation relancée sur tout le flux."]
    (HERE.parent / "out" / "ubl" / "RESULTAT-EN16931.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
