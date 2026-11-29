"""Évaluation du moteur GELÉ sur le jeu en aveugle (anomalies et pièges conçus par un agent IA indépendant
qui n'a vu ni le moteur ni les tests).

Correspondance, fondée uniquement sur la vérité terrain de l'agent concepteur (identifiants de pièces et périodes) :
- un constat publié « touche » une anomalie s'il cite l'une de ses pièces (clés ou sources) ou porte sur l'une de
  ses périodes (T01/T02 : clé [rubrique, période]) ; il ne « déclenche » un piège que s'il cite l'une de ses pièces ;
- seuls comptent les constats NOUVEAUX par rapport au jeu de base (écart mensuel modifié, ou constat absent du base) ;
- anomalie détectée = touchée par au moins un constat nouveau ; piège déclenché = idem, par ses pièces ;
- faux positif = constat qui ne touche ni une anomalie en aveugle, ni une anomalie déjà présente dans le jeu de base.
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
    # Ne compte que ce que l'injection a CHANGÉ par rapport au jeu de base : un écart mensuel déjà présent
    # (anomalies connues du même mois) ne peut pas être crédité à une anomalie en aveugle.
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
        """Crédit strict : pièce citée, ou écart mensuel nouveau égal (à 1 € près) au montant de l'anomalie."""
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
            mark = "écart modifié, montant masqué ou différent (" + ", ".join(c) + ")"
        else:
            mark = "**non détectée**"
        rows.append((t, mark))
    unexplained = [f for i, f in enumerate(new) if i not in explained]
    triggered = 0
    for t in pieges:
        hit = [f for f in unexplained if touches(f, t, use_periods=False)
               or (touches(f, t) and abs(abs(f.get("delta", f["ecart"])) - t["tva_en_jeu_centimes"]) <= engine.TOL)]
        triggered += bool(hit)
        rows.append((t, f"**déclenché à tort** ({', '.join(f['test'] + ' ' + f['period'] for f in hit)})" if hit else "non déclenché ✓"))
    precision = 1 - len(unexplained) / len(new) if new else 1.0
    sha = hashlib.sha256((HERE / f"{ENGINE_NAME}.py").read_bytes()).hexdigest()

    md = []
    w = md.append
    w(f"Moteur évalué : `{ENGINE_NAME}.py`, règles `{engine.RULES_VERSION}`, empreinte `{sha[:16]}…` (présente dans le registre de gel : "
      f"{'oui' if sha in (HERE / 'out' / 'GEL-MOTEUR.txt').read_text(encoding='utf-8') else '**NON**'}). "
      "Jeu conçu par un agent IA indépendant, sans accès au moteur, aux tests ni au document projet. "
      "Notation stricte : seuls comptent les constats nouveaux par rapport au jeu de base ; une détection mensuelle "
      "n'est créditée que si l'écart ajouté égale le montant de l'anomalie (à 1 € près).\n")
    w(f"- **Anomalies détectées au montant exact : {detected} / {len(anomalies)}** (rappel {detected / len(anomalies):.0%}, IC 95 % de Wilson {wilson(detected, len(anomalies))}) ; "
      f"{partial} autre(s) signalée(s) avec un montant faussé.")
    w(f"- **Fausses alertes : {len(unexplained)} constat(s) nouveau(x) non expliqué(s) par une anomalie**, sur {len(new)} "
      f"(précision {precision:.0%}, IC 95 % {wilson(len(new) - len(unexplained), len(new))}). Pièges mis en cause sans ambiguïté (pièce citée ou montant identique) : "
      f"{triggered} / {len(pieges)} ; l'attribution des autres fausses alertes est analysée sous le tableau.\n")
    w("| # | Type | Description (agent concepteur) | Article | Résultat |\n|---|---|---|---|---|")
    for t, mark in rows:
        w(f"| {t['id']} | {t['type']} | {t['description']} | {t.get('article', '')} | {mark} |")
    if unexplained:
        w("\nConstats non expliqués : " + "; ".join(f"{f['test']} {f['period']} ({f.get('delta', f['ecart']) / 100:+.2f} €)" for f in unexplained))
    out = dict(detected=detected, partial=partial, n_anomalies=len(anomalies), triggered=triggered, n_pieges=len(pieges),
               precision=precision, unexplained=len(unexplained), markdown="\n".join(md))
    (BLIND / f"RESULTATS-{ENGINE_NAME}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
