"""Lanceur unique du prototype Mouse (corrige l'encodage de la console Windows).

    python prototype/run.py evaluate      # jeu de référence : Mouse, revue classique, naïf, ablations (≈ 1 s)
    python prototype/run.py blind         # jeux en aveugle : V0 sur n°1, V0.1 sur n°1 (post hoc) et n°2
    python prototype/run.py report        # régénère out/RAPPORT.md
    python prototype/run.py all           # données de référence, robustesse (25 jeux), aveugles, rapport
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
            print(f"\n=== {engine_name} sur {folder}")
            py("blind_eval.py", engine_name, folder)
    if cmd in ("report", "all"):
        py("rapport.py")


if __name__ == "__main__":
    main()
