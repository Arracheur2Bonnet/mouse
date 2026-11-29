"""Writes out/REPORT.md: results readable by a lawyer, traceability, comparisons and limits.

    python generate.py && python robustness.py && python report.py

The report is in English. Some labels come from files that must stay as they are (evaluate.py, engine.py,
out/data/anomalies.json, FREEZE-REGISTER.txt, the label-test results): they are translated here, at render time, with
the mappings below. A label missing from a mapping is printed as it is, in French.
"""
import json
import re
import time
from pathlib import Path

import engine
import evaluate

HERE = Path(__file__).resolve().parent
DATA = HERE / "out" / "data"
BASES = {  # legal basis of each test (Library sheets, folder ../vat-test-library)
    "T01": "CGI art. 269 (chargeability) and 287 (return)",
    "T02": "CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted)",
    "T03": "CGI art. 289 (invoicing) and 271 (deduction)",
    "T04": "CGI art. 271 II (deduction requires holding an invoice)",
    "T05": "CGI art. 256 bis (intra-EU acquisitions); fine CGI art. 1788 A-4",
    "T06": "CGI art. 287; C. com. art. L.123-12 et seq. (evidential value of the accounts)",
    "T07": "CGI art. 262 ter I (exemption of intra-EU supplies)",
    "T08": "CGI ann. II art. 206 IV-2 (exclusions from the right to deduct)",
    "T09": "CGI art. 271 (one deduction per invoice)",
    "T10": "CGI art. 271; Directive 2006/112/EC art. 185 (adjustment of the deduction when a credit note is received)",
    "T11": "CGI art. 259 and 283-2 (B2B services from a non-established supplier); fine CGI art. 1788 A-4",
}
CIBS_NOTE = ("Legal bases are cited in their CGI numbering. For periods from 01/01/2027, VAT is recodified in the CIBS "
             "(ordonnance no. 2025-1247): the consultation cites the corresponding CIBS article, read in the official "
             "concordance table.")

# Approach names, as defined in evaluate.MODES (frozen file).
MODE_EN = {
    "Mouse": "Mouse",
    "Naïf (sans exigibilité, sans couverture, sans régularisations, sans choix de déduction)":
        "Naive (no chargeability, no coverage, no adjustments, no deduction choice)",
    "Revue classique (FEC ↔ CA3, sans flux)": "Classic review (FEC ↔ CA3, no flows)",
    "Ablation : sans exigibilité": "Ablation: no chargeability",
    "Ablation : sans filtre de couverture": "Ablation: no coverage filter",
    "Ablation : sans régularisations": "Ablation: no adjustments",
    "Ablation : sans choix de déduction": "Ablation: no deduction choice",
}
PROFILE_EN = {"industrie": "manufacturing", "services": "services"}  # robustness profiles (robustness.py)
# Labels of the reference anomalies, as written by generate.py in out/data/anomalies.json.
ANOMALY_EN = {
    "Facture de vente (biens) absente de la CA3": "Sales invoice (goods) missing from the CA3",
    "Avoir émis non imputé sur la CA3 (TVA collectée surdéclarée)":
        "Credit note issued but not taken into account on the CA3 (output VAT over-declared)",
    "Facture émise dans le flux, absente du FEC et de la CA3": "Invoice issued in the flow, missing from the FEC and the CA3",
    "TVA déductible de février 2027 : CA3 supérieure de 182 000 € au FEC (déduction sans pièce)":
        "Deductible VAT for February 2027: CA3 higher than the FEC by €182,000 (deduction without a supporting document)",
    "Avoir reçu dans le flux, non comptabilisé ni régularisé": "Credit note received in the flow, neither booked nor adjusted",
    "Facture reçue dans le flux sans écriture d'achat (déduction oubliée)":
        "Invoice received in the flow with no purchase entry (deduction missed)",
    "Écriture d'achat avec TVA déduite, fournisseur couvert, sans facture électronique":
        "Purchase entry with VAT deducted, supplier covered by e-invoicing, no electronic invoice",
    "Acquisitions intracommunautaires (2,1 M€ HT) non autoliquidées":
        "Intra-EU acquisitions (€2.1M excl. VAT) not self-assessed",
    "40 écritures de TVA collectée de juin 2027 validées après le dépôt de la CA3, non régularisées":
        "40 output VAT entries for June 2027 posted after the CA3 was filed, not adjusted",
    "Écriture d'achat de juillet 2027 validée après le dépôt de la CA3, TVA jamais déduite":
        "Purchase entry for July 2027 posted after the CA3 was filed, VAT never deducted",
    "Livraisons intracommunautaires exonérées vers un numéro de TVA invalide au VIES":
        "Exempt intra-EU supplies to a VAT number that is invalid in VIES",
    "TVA déduite sur l'hébergement du personnel": "VAT deducted on staff accommodation",
    "TVA déduite sur des cadeaux clients (seuil par bénéficiaire à vérifier)":
        "VAT deducted on client gifts (per-recipient threshold to be checked)",
    "TVA déductible sur prestation de services déduite à la facture au lieu du paiement":
        "Deductible VAT on services deducted at invoice date instead of at payment",
}
# Label-test results (labels*/RESULTS-LABELS.json, written by labels/score_labels.py).
LIBELLE_EN = [
    ("| Classifieur | Précision | Rappel | F1 | Catégorie exacte | Faux positifs | Faux négatifs |",
     "| Classifier | Precision | Recall | F1 | Exact category | False positives | False negatives |"),
    ("Mots-clés (moteur V0)", "Keywords (engine V0)"),
    ("LLM (Claude, zero-shot, sans étiquettes)", "LLM (Claude, zero-shot, no ground truth shown)"),
    ("Exemples d'erreurs — ", "Error examples — "),
]
CATEGORY_EN = {"logement": "accommodation", "cadeaux": "gifts", "vehicule_tourisme": "passenger vehicle", "aucune": "none"}
GEL_EN = [("gel du moteur V0.1 :", "V0.1 engine freeze:"), ("gel du moteur :", "engine freeze:")]


def tr(text, pairs):
    for fr, en in pairs:
        text = text.replace(fr, en)
    return text


def tr_libelles(md):
    md = tr(md, LIBELLE_EN)
    md = re.sub(r"« (.*?) » \(vérité : (\w+)\)", lambda m: f"“{m[1]}” (truth: {CATEGORY_EN.get(m[2], m[2])})", md)
    md = re.sub(r"(Error examples — .*?) : ", r"\1: ", md)
    return re.sub(r"(Error examples — [^\n]*?): ?$", r"\1: none.", md, flags=re.M)


def e(c):
    return ("-" if c < 0 else "") + f"€{abs(c) / 100:,.0f}"


def main():
    t0 = time.perf_counter()
    d = engine.load(DATA)
    t_load = time.perf_counter() - t0
    t0 = time.perf_counter()
    findings, meta = engine.run(d)
    t_run = time.perf_counter() - t0
    res, truth, _ = evaluate.evaluate(DATA)
    mouse = res["Mouse"]["score"]
    rob = json.loads((HERE / "out" / "robustness.json").read_text(encoding="utf-8"))["summary"]
    gel = (HERE / "out" / "FREEZE-REGISTER.txt").read_text(encoding="utf-8").strip().splitlines()

    L = []
    w = L.append
    w("# Mouse V0 — prototype evaluation report\n")
    w("> **Warning.** **Fictitious** data (Acme Industrie SAS). A recall measured on synthetic data **is not** a real-world "
      "performance: real performance is measured in the beta as the share of findings that the lawyer judges relevant "
      "(target ≥ 70%). The engine makes no legal qualification: it publishes **data gaps**.\n")
    w("> Terms kept in French: CA3 (monthly French VAT return), FEC (*fichier des écritures comptables*, the statutory "
      "accounting entries file), AIC / LIC (intra-EU acquisition / supply), OD (journal entry), CGI (French tax code), "
      "CIBS (new code of taxes on goods and services).\n")
    w(f"Rules version evaluated: `{engine.RULES_VERSION}`. Freeze register (`out/FREEZE-REGISTER.txt`): V0 `{gel[1].split()[0][:16]}…` "
      f"({tr(gel[0], GEL_EN)}, archived in `engine_v0.py`); V0.1 `{gel[4].split()[0][:16]}…` ({tr(gel[3], GEL_EN)}, `engine.py`).\n")

    w("## 1. What is real, what is simulated\n")
    w("| Component | Status |\n|---|---|")
    for b, s in [("Reconciliation engine (mirror CA3) and 11 tests", "**Real**: code executed, results below"),
                 ("FEC (format of art. A.47 A-1 LPF)", "Real in form, fictitious content; Test Compta Demat (official DGFiP checker, code unchanged, v1_00_06): structure \"appears compliant\" (« apparaît conforme »), 0 errors, 0 warnings (prototype/out/test-compta-demat/)"),
                 ("E-invoicing and e-reporting flows", "Fictitious content; flow available as CSV and as **validated UBL 2.1 (OASIS schema and EN 16931 schematron)** (§2 bis); **approved-platform connector simulated**"),
                 ("VIES", "Simulated (results file)"),
                 ("Classification of entry labels", "Keyword rules in the engine; LLM **evaluated outside the engine** (§5 bis), not integrated"),
                 ("Dated legal RAG, lawyer screen, consultation, Mouse Dossier", "Not built: scripted in the demo"),
                 ("Law → test chain", "Run on real texts (§5 ter), reviewed by the team and not by a lawyer; integration into the engine in V0.2")]:
        w(f"| {b} | {s} |")

    w("\n## 2. Volumes and run times\n")
    n_flux = len(d["flows"])
    sp = lambda n: f"{n:,}"
    w(f"- FEC: **{sp(len(d['fec']))} lines** · e-invoicing flow: **{sp(n_flux)} invoices** · e-reporting: "
      f"{len(d['pay'])} payments, {len(d['intl'])} international transactions · 12 CA3 returns.")
    w(f"- Loading: {t_load:.2f} s · run of the 11 tests: **{t_run:.2f} s** (standard workstation, Python, no optimisation).")
    w("- LLM cost: **€0** in V0 (no call to a language model).\n")

    ubl_path = HERE / "out" / "ubl" / "RESULT-UBL.md"
    if ubl_path.exists():
        w("## 2 bis. Data chain in the real format: flow in UBL 2.1\n")
        w(ubl_path.read_text(encoding="utf-8"))
        en_path = HERE / "out" / "ubl" / "RESULT-EN16931.md"
        if en_path.exists():
            w(en_path.read_text(encoding="utf-8"))
    w("## 3. Results on the reference set (15 injected anomalies)\n")
    w("| Approach | Recall | Precision | Published findings | False positives | Missed anomalies |\n|---|---|---|---|---|---|")
    for name, r in res.items():
        s = r["score"]
        w(f"| {MODE_EN.get(name, name)} | {s['recall']:.0%} | {s['precision']:.0%} | {s['published']} | {s['fp']} | {', '.join(s['missed']) or '—'} |")
    w("\nReading:")
    w("- The **classic review** (FEC ↔ CA3, what can be done today without the flows) misses the anomalies that only show "
      "when the flows are compared: invoices missing from the accounts, credit notes not adjusted, purchases without an "
      "electronic invoice, intra-EU acquisitions not self-assessed, early deduction on services.")
    w("- The **ablations** show which false positives each rule avoids: coverage filter (paper invoices from SMEs outside "
      "the flow), chargeability (services taxed on payment), adjustments on the next CA3, deduction choice (expenses "
      "booked including VAT).\n")

    w("## 4. Robustness (sets generated with other seeds)\n")
    w("| Profile · approach | n | Recall | Precision | False positives (mean) |\n|---|---|---|---|---|")
    for k, v in rob.items():
        profile, mode = k.split(" | ", 1)
        label = f"{PROFILE_EN.get(profile, profile)} · {MODE_EN.get(mode, mode)}"
        w(f"| {label} | {v['n']} | {v['recall'][0]:.1%} ± {v['recall'][1]:.1%} | {v['precision'][0]:.1%} ± {v['precision'][1]:.1%} | {v['fp'][0]:.1f} |")
    w("\nLimit: the anomalies in these sets belong to the same families as those of the reference set. "
      "The **blind set** (§5) is what measures what the engine misses.\n")

    w("## 5. Blind sets\n")
    w("Procedure: engine frozen (SHA-256 hash in `out/FREEZE-REGISTER.txt`), then an independent AI agent (a language model run "
      "in a separate context), which saw neither the code nor the project document, designs anomalies and traps and "
      "injects them into a base set. Strict scoring (`blind_eval.py`): only findings that are new compared with the base "
      "set count, and a monthly detection is credited only if the added gap equals the anomaly amount.\n")
    w("Descriptions are quoted from the blind-set authors, in French.\n")
    sections = [("### 5.1 Blind set no. 1, frozen V0 engine", HERE / "out" / "blind" / "RESULTS-engine_v0.json"),
                ("### 5.2 Same set, V0.1 engine (post hoc: corrected **after** seeing the failures of 5.1; this is no "
                 "longer a blind measurement)", HERE / "out" / "blind" / "RESULTS-engine.json"),
                ("### 5.3 Blind set no. 2, frozen V0.1 engine (another independent AI agent, new seed)",
                 HERE / "out" / "blind2" / "RESULTS-engine.json")]
    for title, path in sections:
        w(title + "\n")
        w(json.loads(path.read_text(encoding="utf-8"))["markdown"] if path.exists() else "_In progress._")
        w("")
    w("**Analysis of set no. 2 (done after scoring; the engine was not changed for this set)**\n")
    for x in ["False alert ±€8,237 (deductible VAT, December 2026 / January 2027): intra-EU acquisition delivered in "
              "December, invoiced on 5 January, self-assessed in January, which is correct (CGI art. 269-2 d: invoice "
              "issued before the 15th of the following month). The engine uses the e-reporting date: a simplification "
              "already flagged in the T02 sheet, to be fixed in V0.2.",
              "False alert +€300 (output VAT, May 2027): sum of two traps, a sale to an EU customer with French VAT outside "
              "the flow (+€2,300) and a partial payment (−€2,000). To fix in V0.2: include in the mirror the sales outside "
              "the flow that are booked with VAT, and match the partial payment with the chargeability entry.",
              "Anomaly C01 (intra-EU acquisition self-assessed in the FEC but left out of the AIC lines of the CA3): "
              "flagged with a wrong amount. To fix in V0.2: also match the AIC lines of the CA3 with the e-reporting.",
              "Not detected: C05 (wrong rate, out of scope: it requires an item master file) and C11 (invoice addressed "
              "to another group company: new V0.2 test on the buyer identifier in the flow)."]:
        w(f"- {x}")
    w("")
    w("### 5.4 Engine fixes between V0 and V0.1 (from 5.1)\n")
    for x in ["Labels: the plural « véhicules » (vehicles) was not recognised (B09).",
              "Partial payments: only one payment date was kept per invoice (trap P09, false alert).",
              "Chargeability: the \"not verifiable\" heuristic counted unpaid invoices and masked gaps (B02); "
              "replaced by reading the chargeability entries of the FEC.",
              "Received credit note booked including VAT: wrongly treated as a voluntary non-deduction (B07); new test T10.",
              "VAT outside the flow deducted at payment through a journal entry (OD): not read (trap P02, false alert).",
              "New tests: T09 duplicate purchases (B06), T11 EU services not self-assessed (B04).",
              "Out of scope, accepted: wrong VAT rate (B05), which requires an item master file that the data contract "
              "does not include."]:
        w(f"- {x}")
    w("")

    lib_path = HERE / "labels" / "RESULTS-LABELS.json"
    w("\n## 5 bis. Entry labels: keywords versus LLM\n")
    if lib_path.exists():
        w("300 heterogeneous purchase-entry labels, with ground truth, to spot expenses that may be excluded from the "
          "right to deduct (accommodation, gifts, passenger vehicles; CGI ann. II art. 206 IV-2). The LLM (Claude, "
          "zero-shot) saw only the labels, not the ground-truth categories. Labels are quoted as written, in French.\n")
        w(tr_libelles(json.loads(lib_path.read_text(encoding="utf-8"))["markdown"]))
        w("\n**Limit of this first set.** It is generated from about 70 sentence templates, and both the generator and "
          "the LLM prompt were written by the same team (the prompt mentions some false friends). Hence the independent "
          "set below.\n")
    ind_path = HERE / "labels_independent" / "RESULTS-LABELS.json"
    if ind_path.exists():
        w("**Independent set**: 100 realistic labels (FEC style, abbreviations, false friends) written by an independent "
          "AI agent that saw neither the prompt, nor the first set, nor the code. The LLM uses the **same prompt**, "
          "unchanged.\n")
        w(tr_libelles(json.loads(ind_path.read_text(encoding="utf-8"))["markdown"]))
        w("\nLimit: synthetic set, even if independent. POC exit criterion: 300 **real** anonymised labels, tagged by "
          "two lawyers.\n")
    dt_path = HERE / "law_to_test" / "RESULT.md"
    if dt_path.exists():
        w("\n## 5 ter. Law → test chain on a real text\n")
        w(dt_path.read_text(encoding="utf-8").split("\n", 1)[1])
    ev_path = HERE / "law_to_test" / "RESULT-EVAL10.md"
    if ev_path.exists():
        w("")
        w(ev_path.read_text(encoding="utf-8"))
    w("\n## 6. Traceability of the 15 anomalies of the reference set\n")
    w("Each row: what the client sees (data gap, without qualification), the test and its legal basis, the source "
      "records. Qualification and exposure belong to the lawyer's consultation. Sign of the gaps: for T01/T02, "
      "**declared CA3 − amount recomputed from the flows** (negative = less declared than the flows allow to recompute); "
      "for the other tests, the VAT amount concerned (the base excluding VAT for T07). One monthly gap can group several "
      "anomalies of the same month. " + CIBS_NOTE + "\n")
    w("| # | Injected anomaly | Detected by | Published gap | Sources | Legal basis (sheet) |\n|---|---|---|---|---|---|")
    pub = [f for f in findings if f["statut"] == "publié"]
    for code, a in truth.items():
        keys = {tuple(k) for k in a["keys"]}
        hits = [f for f in pub if any(tuple(k) in keys for k in f["keys"])]
        tests = sorted({f["test"] for f in hits})
        ecart = "; ".join(f"{f['test']} {f['period']}: {e(f['ecart'])}" for f in hits[:3]) + (" …" if len(hits) > 3 else "")
        srcs = []
        for f in hits[:2]:
            s = f["sources"]
            if isinstance(s, dict):
                srcs.append(f"flow {e(s['flux'])} / CA3 {e(s['CA3'])} / FEC {e(s['FEC'])}")
            else:
                srcs.append(", ".join(str(x.get("piece") or x.get("invoice_id")) for x in s[:3]))
        w(f"| {code} | {ANOMALY_EN.get(a['label'], a['label'])} | {', '.join(tests) or '**not detected**'} | {ecart or '—'} | "
          f"{' · '.join(srcs)} | {'; '.join(BASES[t] for t in tests)} |")

    nv = [f for f in findings if f["statut"] != "publié"]
    w(f"\n**Not published** (\"chargeability not verifiable\", no payment data): {len(nv)} finding(s)"
      + (": " + ", ".join(f"{f['test']} {f['period']} ({e(f['ecart'])})" for f in nv) if nv else "") + ".")
    w(f"\n**Mouse false positives** on this set: {mouse['fp']}.")

    w("\n## 7. What the prototype does not prove\n")
    for x in ["Performance on real data (real formats, real FEC quality, group volumes).",
              "Legal qualification: it stays human, and is not evaluated here.",
              "Labels: measured on label sets (§5 bis), not on real labels. Law → test chain: see §5 ter.",
              "FEC compliance: checked with the official sources of the checker (v1_00_06), not with the current Windows "
              "executable (1.00.10b)."]:
        w(f"- {x}")
    w("\n## 8. Reproduce\n")
    w("```\npython prototype/run.py all       # data, robustness, blind sets, report\n"
      "python prototype/run.py evaluate  # reference set only, about 1 s\n```")
    (HERE / "out" / "REPORT.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("out/REPORT.md written", f"(run {t_run:.2f} s)")


if __name__ == "__main__":
    main()
