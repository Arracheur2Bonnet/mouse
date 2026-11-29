"""Compare la règle par mots-clés du moteur V0 (engine.LIBELLE_RULES) et la classification LLM (predictions_llm.csv)
à la vérité terrain. Métrique principale : précision et rappel de la détection « dépense potentiellement exclue »
(toute catégorie ≠ aucune), puis exactitude de la catégorie."""
import csv
import json
import sys
from pathlib import Path

HERE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine  # noqa: E402

MAP = {"logement": "logement", "cadeaux": "cadeaux", "véhicule de tourisme": "vehicule_tourisme"}


def read(name, col):
    with open(HERE / name, encoding="utf-8") as f:
        return {r["id"]: r[col].strip() for r in csv.DictReader(f, delimiter=";")}


def metrics(pred, truth):
    tp = sum(1 for i in truth if truth[i] != "aucune" and pred.get(i, "aucune") != "aucune")
    fp = sum(1 for i in truth if truth[i] == "aucune" and pred.get(i, "aucune") != "aucune")
    fn = sum(1 for i in truth if truth[i] != "aucune" and pred.get(i, "aucune") == "aucune")
    exact = sum(1 for i in truth if pred.get(i, "aucune") == truth[i]) / len(truth)
    p = tp / (tp + fp) if tp + fp else 1.0
    r = tp / (tp + fn) if tp + fn else 1.0
    errors = [i for i in truth if pred.get(i, "aucune") != truth[i]]
    return dict(precision=p, recall=r, f1=2 * p * r / (p + r) if p + r else 0, exact=exact, tp=tp, fp=fp, fn=fn,
                errors=errors)


def main():
    libs, truth = read("libelles.csv", "libelle"), read("verite.csv", "categorie")
    kw = {}
    for i, lib in libs.items():
        cat = next((c for rx, c in engine.LIBELLE_RULES if rx.search(lib)), None)
        kw[i] = MAP[cat] if cat else "aucune"
    res = {"Mots-clés (moteur V0)": metrics(kw, truth)}
    llm_path = HERE / "predictions_llm.csv"
    if llm_path.exists():
        res["LLM (Claude, zero-shot, sans étiquettes)"] = metrics(read("predictions_llm.csv", "categorie"), truth)
    lines = ["| Classifieur | Précision | Rappel | F1 | Catégorie exacte | Faux positifs | Faux négatifs |",
             "|---|---|---|---|---|---|---|"]
    for k, m in res.items():
        lines.append(f"| {k} | {m['precision']:.0%} | {m['recall']:.0%} | {m['f1']:.0%} | {m['exact']:.0%} | {m['fp']} | {m['fn']} |")
    for k, m in res.items():
        ex = [f"« {libs[i]} » (vérité : {truth[i]})" for i in m["errors"][:8]]
        lines.append(f"\nExemples d'erreurs — {k} : " + "; ".join(ex))
    md = "\n".join(lines)
    (HERE / "RESULTATS-LIBELLES.json").write_text(json.dumps(dict(markdown=md, **{k: {kk: vv for kk, vv in m.items()
                                                    if kk != 'errors'} for k, m in res.items()}), ensure_ascii=False, indent=1),
                                                encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
