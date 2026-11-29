"""Évaluation : rapproche les constats du moteur de la vérité terrain (anomalies.json).

Un constat publié est un vrai positif s'il porte au moins une clé d'une anomalie injectée, sinon un faux positif.
Une anomalie est détectée si au moins un constat publié porte l'une de ses clés.
"""
import json
from collections import defaultdict
from pathlib import Path

import engine

MODES = {
    "Mouse": dict(),
    "Naïf (sans exigibilité, sans couverture, sans régularisations, sans choix de déduction)":
        dict(exigibility=False, coverage=False, regul=False, deduct_check=False),
    "Revue classique (FEC ↔ CA3, sans flux)": dict(use_flows=False),
    "Ablation : sans exigibilité": dict(exigibility=False),
    "Ablation : sans filtre de couverture": dict(coverage=False),
    "Ablation : sans régularisations": dict(regul=False),
    "Ablation : sans choix de déduction": dict(deduct_check=False),
}


def score(findings, truth):
    key_to_anom = defaultdict(set)
    for code, a in truth.items():
        for k in a["keys"]:
            key_to_anom[tuple(k)].add(code)
    published = [f for f in findings if f["statut"] == "publié"]
    per_test = defaultdict(lambda: {"vp": 0, "fp": 0})
    detected = defaultdict(set)
    fps = []
    for f in published:
        hits = set().union(*(key_to_anom.get(tuple(k), set()) for k in f["keys"]))
        if hits:
            per_test[f["test"]]["vp"] += 1
            for h in hits:
                detected[h].add(f["test"])
        else:
            per_test[f["test"]]["fp"] += 1
            fps.append(f)
    vp = sum(t["vp"] for t in per_test.values())
    fp = sum(t["fp"] for t in per_test.values())
    recall = len(detected) / len(truth)
    precision = vp / (vp + fp) if vp + fp else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return dict(recall=recall, precision=precision, f1=f1, published=len(published), vp=vp, fp=fp,
                detected={k: sorted(v) for k, v in detected.items()}, missed=sorted(set(truth) - set(detected)),
                per_test=dict(per_test), false_positives=fps,
                non_verifiable=[f for f in findings if f["statut"] != "publié"])


def evaluate(data_dir):
    d = engine.load(data_dir)
    truth = json.loads((Path(data_dir) / "anomalies.json").read_text(encoding="utf-8"))
    out = {}
    for name, opts in MODES.items():
        findings, meta = engine.run(d, **opts)
        out[name] = dict(score=score(findings, truth), findings=findings, meta=meta)
    return out, truth, d


if __name__ == "__main__":
    import sys
    res, truth, _ = evaluate(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "out" / "data")
    for name, r in res.items():
        s = r["score"]
        print(f"{name[:40]:40s} rappel {s['recall']:.0%}  précision {s['precision']:.0%}  "
              f"publiés {s['published']:4d}  VP {s['vp']:3d}  FP {s['fp']:4d}  manquées {s['missed']}")
