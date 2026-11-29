"""Single launcher for the Mouse prototype (fixes the Windows console encoding).

    python prototype/run.py evaluate      # reference set: Mouse, classic review, naive, ablations (about 1 s)
    python prototype/run.py blind         # blind sets: V0 on no. 1, V0.1 on no. 1 (post hoc) and no. 2
    python prototype/run.py report        # regenerates out/REPORT.md
    python prototype/run.py all           # reference data, robustness (25 sets), blind sets, report
"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")


def py(*args):
    subprocess.run([sys.executable, *args], cwd=HERE, env=ENV, check=True)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "evaluate"
    if cmd in ("evaluate", "all"):
        if cmd == "all" or not (HERE / "out" / "data" / "anomalies.json").exists():
            py("generate.py")
        py("evaluate.py")
    if cmd == "all":
        py("robustness.py")
    if cmd in ("blind", "all"):
        for engine_name, folder in (("engine_v0", "blind"), ("engine", "blind"), ("engine", "blind2")):
            print(f"\n=== {engine_name} on {folder}")
            py("blind_eval.py", engine_name, folder)
    if cmd in ("report", "all"):
        py("report.py")


if __name__ == "__main__":
    main()
