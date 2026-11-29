"""Cas attendus, écrits et gelés AVANT la génération du code par l'IA (empreinte dans GEL-CAS.txt).
Ne jamais montrer ce fichier au générateur.

    python cas_attendus.py proposition/regles.py   →  résultat par règle, et RESULTAT-EVAL10.json
"""
import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

D = dt.date
CAS = {
    "amende_facture_hors_plateforme": [
        ((3, False, False), 15_000), ((400, False, False), 1_500_000), ((300, False, False), 1_500_000),
        ((10, True, True), 0), ((10, True, False), 50_000), ((10, False, True), 50_000)],
    "amende_ereporting": [
        ((1, False, False), 50_000), ((40, False, False), 1_500_000), ((30, False, False), 1_500_000),
        ((5, True, True), 0), ((5, True, False), 250_000)],
    "periode_exigibilite_service": [
        ((D(2026, 10, 12), D(2026, 12, 15), False), "2026-12"), ((D(2026, 10, 12), D(2026, 12, 15), True), "2026-10"),
        ((D(2026, 10, 12), None, False), None), ((D(2026, 10, 12), None, True), "2026-10"),
        ((D(2026, 12, 31), D(2027, 1, 2), False), "2027-01")],
    "date_limite_imputation": [((2026,), D(2028, 12, 31)), ((2025,), D(2027, 12, 31)), ((2027,), D(2029, 12, 31))],
    "cadeau_deductible": [((7_300,), True), ((7_301,), False), ((1_000,), True), ((25_000,), False)],
    "interet_retard": [
        ((100_000, 10, False), 2_000), ((100_000, 10, True), 1_000), ((353_449_00, 21, False), 1_484_486),
        ((0, 12, False), 0), ((12_345, 3, False), 74)],
    "interet_retard_regularisation_controle": [((100_000, 10), 1_400), ((1_000_000, 24), 33_600), ((0, 5), 0)],
    "amende_autoliquidation": [((42_000_000, 1.0), 2_100_000), ((42_000_000, 0.5), 1_050_000), ((100_000, 0.0), 0),
                               ((12_345, 1.0), 617)],
    "lic_exoneree": [((True, True), True), ((False, True), False), ((True, False), False), ((False, False), False)],
    "amende_fec_non_conforme": [((0,), 500_000), ((1_000_000,), 500_000), ((10_000_000,), 1_000_000),
                                ((5_000_000,), 500_000), ((6_000_000,), 600_000)],
}


def main(path):
    spec = importlib.util.spec_from_file_location("regles", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    res = {}
    for name, cases in CAS.items():
        fn = getattr(mod, name, None)
        fails = []
        for args, expected in cases:
            try:
                got = fn(*args) if fn else "fonction absente"
            except Exception as e:  # noqa: BLE001
                got = f"exception {type(e).__name__}: {e}"
            if got != expected:
                fails.append({"args": repr(args), "attendu": repr(expected), "obtenu": repr(got)})
        res[name] = {"cas": len(cases), "echecs": fails}
        print(f"{'OK ' if not fails else 'KO '} {name}: {len(cases) - len(fails)}/{len(cases)}")
        for f in fails:
            print("     ", f)
    ok = sum(1 for r in res.values() if not r["echecs"])
    print(f"\nRègles entièrement correctes : {ok}/{len(res)} ; cas réussis : "
          f"{sum(r['cas'] - len(r['echecs']) for r in res.values())}/{sum(r['cas'] for r in res.values())}")
    (Path(path).parent.parent / "RESULTAT-EVAL10.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
