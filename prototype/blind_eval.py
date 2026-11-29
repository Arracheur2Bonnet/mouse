"""Evaluation of the FROZEN engine on a blind set (anomalies and traps designed by an independent AI agent
that saw neither the engine nor the tests).

Matching is based only on the designer agent's ground truth (document identifiers and periods):
- a published finding "hits" an anomaly if it cites one of its documents (keys or sources) or concerns one of its
  periods (T01/T02: key [box, period]); it "triggers" a trap only if it cites one of the trap's documents;
- only findings that are NEW compared with the base set count (changed monthly gap, or finding absent from the base);
- detected anomaly = hit by at least one new finding; triggered trap = same, through its documents;
- false positive = finding that hits neither a blind anomaly nor an anomaly already present in the base set.
"""
import hashlib
import importlib
import json
import sys
from pathlib import Path

ENGINE_NAME = sys.argv[1] if len(sys.argv) > 1 else "engine"
engine = importlib.import_module(ENGINE_NAME)

HERE = Path(__file__).resolve().parent
BLIND = HERE / "out" / (sys.argv[2] if len(sys.argv) > 2 else "blind")
TYPE_EN = {"anomalie": "anomaly", "piege": "trap", "piège": "trap"}  # item types as written by the blind-set authors


def wilson(k, n, z=1.96):
    if not n:
        return "—"
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** .5) / d
    return f"{max(0, c - h):.0%}–{min(1, c + h):.0%}"


def touches(f, item, use_periods=True):
    blob = json.dumps([f["keys"], f["sources"]], ensure_ascii=False)
    if any(p and p in blob for p in item.get("pieces", [])):
        return True
    if not use_periods:
        return False
    periods = {tuple(p) for p in item.get("periods", [])}
    return any(tuple(k) in periods for k in f["keys"] if len(k) == 2 and k[0] in ("collectee", "deductible"))


def known_hit(f, known):
    keys = {tuple(k) for a in known.values() for k in a["keys"]}
    return any(tuple(k) in keys for k in f["keys"])


def main():
    truth = json.loads((BLIND / "blind_truth.json").read_text(encoding="utf-8"))
    if isinstance(truth, dict):
        truth = truth.get("items") or truth.get("elements") or list(truth.values())
    known = json.loads((BLIND / "known_anomalies.json").read_text(encoding="utf-8"))
    findings, _ = engine.run(engine.load(BLIND / "data"))
    base, _ = engine.run(engine.load(BLIND / "base"))
    pub = [f for f in findings if f["statut"] == "publié"]
    # Count only what the injection CHANGED compared with the base set: a monthly gap already present
    # (known anomalies of the same month) cannot be credited to a blind anomaly.
    base_month = {(f["test"], f["period"]): f["ecart"] for f in base if f["statut"] == "publié" and f["test"] in ("T01", "T02")}
    base_keys = {json.dumps(f["keys"]) for f in base if f["statut"] == "publié" and f["test"] not in ("T01", "T02")}
    new = []
    for f in pub:
        if f["test"] in ("T01", "T02"):
            delta = f["ecart"] - base_month.get((f["test"], f["period"]), 0)
            if abs(delta) > engine.TOL:
                new.append(dict(f, delta=delta))
        elif json.dumps(f["keys"]) not in base_keys:
            new.append(f)
    anomalies = [t for t in truth if t["type"].startswith("anom")]
    pieges = [t for t in truth if t["type"].startswith("pi")]

    def credit(f, t):
        """Strict credit: document cited, or new monthly gap equal (within EUR 1) to the anomaly amount."""
        if touches(f, t, use_periods=False):
            return "exact"
        if "delta" in f and touches(f, t):
            return "exact" if abs(abs(f["delta"]) - t["tva_en_jeu_centimes"]) <= engine.TOL else "partiel"
        return None

    rows, detected, partial = [], 0, 0
    explained = set()
    for t in anomalies:
        c = {f["test"]: credit(f, t) for f in new if credit(f, t)}
        for i, f in enumerate(new):
            if credit(f, t) == "exact":
                explained.add(i)
        if "exact" in c.values():
            detected += 1
            mark = ", ".join(k for k, v in c.items() if v == "exact")
        elif c:
            partial += 1
            mark = "gap changed, amount masked or different (" + ", ".join(c) + ")"
        else:
            mark = "**not detected**"
        rows.append((t, mark))
    unexplained = [f for i, f in enumerate(new) if i not in explained]
    triggered = 0
    for t in pieges:
        hit = [f for f in unexplained if touches(f, t, use_periods=False)
               or (touches(f, t) and abs(abs(f.get("delta", f["ecart"])) - t["tva_en_jeu_centimes"]) <= engine.TOL)]
        triggered += bool(hit)
        rows.append((t, f"**wrongly triggered** ({', '.join(f['test'] + ' ' + f['period'] for f in hit)})" if hit else "not triggered ✓"))
    precision = 1 - len(unexplained) / len(new) if new else 1.0
    sha = hashlib.sha256((HERE / f"{ENGINE_NAME}.py").read_bytes()).hexdigest()

    md = []
    w = md.append
    w(f"Engine evaluated: `{ENGINE_NAME}.py`, rules `{engine.RULES_VERSION}`, hash `{sha[:16]}…` (listed in the freeze register: "
      f"{'yes' if sha in (HERE / 'out' / 'FREEZE-REGISTER.txt').read_text(encoding='utf-8') else '**NO**'}). "
      "Set designed by an independent AI agent, with no access to the engine, the tests or the project document. "
      "Strict scoring: only findings that are new compared with the base set count; a monthly detection "
      "is credited only if the added gap equals the anomaly amount (within €1).\n")
    w(f"- **Anomalies detected at the exact amount: {detected} / {len(anomalies)}** (recall {detected / len(anomalies):.0%}, "
      f"Wilson 95% CI {wilson(detected, len(anomalies))}); {partial} other(s) flagged with a wrong amount.")
    w(f"- **False alerts: {len(unexplained)} new finding(s) not explained by an anomaly**, out of {len(new)} "
      f"(precision {precision:.0%}, 95% CI {wilson(len(new) - len(unexplained), len(new))}). Traps clearly implicated "
      f"(document cited or identical amount): {triggered} / {len(pieges)}; the attribution of the other false alerts "
      "is analysed below the table.\n")
    w("| # | Type | Description (designer agent, in French) | Article | Result |\n|---|---|---|---|---|")
    for t, mark in rows:
        w(f"| {t['id']} | {TYPE_EN.get(t['type'], t['type'])} | {t['description']} | {t.get('article', '')} | {mark} |")
    if unexplained:
        w("\nUnexplained findings: " + "; ".join(f"{f['test']} {f['period']} ({f.get('delta', f['ecart']) / 100:+.2f} €)"
                                                 for f in unexplained))
    out = dict(detected=detected, partial=partial, n_anomalies=len(anomalies), triggered=triggered, n_pieges=len(pieges),
               precision=precision, unexplained=len(unexplained), markdown="\n".join(md))
    (BLIND / f"RESULTS-{ENGINE_NAME}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
