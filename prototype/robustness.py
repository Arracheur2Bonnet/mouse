"""Robustness: 20 sets generated with different seeds (manufacturing profile, "industrie") + 5 sets of a
service-provider profile ("services"). Results as mean ± standard deviation, per mode."""
import json
import os
import statistics as st
import subprocess
import sys
from pathlib import Path

import evaluate

HERE = Path(__file__).resolve().parent
RUNS = [("industrie", s) for s in range(1, 21)] + [("services", s) for s in range(101, 106)]


def main():
    rows = []
    for profile, seed in RUNS:
        out = HERE / "out" / "robustness" / f"{profile}-{seed}"
        env = dict(os.environ, MOUSE_SEED=str(seed), MOUSE_OUT=str(out), MOUSE_PROFILE=profile, PYTHONIOENCODING="utf-8")
        subprocess.run([sys.executable, str(HERE / "generate.py")], env=env, check=True, capture_output=True)
        res, _, _ = evaluate.evaluate(out)
        for mode, r in res.items():
            s = r["score"]
            rows.append(dict(profile=profile, seed=seed, mode=mode, recall=s["recall"], precision=s["precision"],
                             f1=s["f1"], fp=s["fp"], missed=s["missed"]))
    summary = {}
    for profile in ("industrie", "services"):
        for mode in evaluate.MODES:
            rs = [r for r in rows if r["profile"] == profile and r["mode"] == mode]
            agg = lambda k: (st.mean(r[k] for r in rs), st.pstdev(r[k] for r in rs))
            missed = {}
            for r in rs:
                for m in r["missed"]:
                    missed[m] = missed.get(m, 0) + 1
            summary[f"{profile} | {mode}"] = dict(n=len(rs), recall=agg("recall"), precision=agg("precision"),
                                                  f1=agg("f1"), fp=agg("fp"), missed_counts=missed)
    (HERE / "out" / "robustness.json").write_text(json.dumps(dict(rows=rows, summary=summary), ensure_ascii=False, indent=1),
                                                 encoding="utf-8")
    for k, v in summary.items():
        print(f"{k[:70]:70s} n={v['n']:2d} recall {v['recall'][0]:.1%}±{v['recall'][1]:.1%} "
              f"precision {v['precision'][0]:.1%}±{v['precision'][1]:.1%} FP {v['fp'][0]:.1f} missed {v['missed_counts']}")


if __name__ == "__main__":
    main()
