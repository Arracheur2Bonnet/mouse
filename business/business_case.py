"""Mouse business case: client ROI computed on Acme (from the prototype gaps) and 3-year profit and loss.

Each number is either computed from the prototype data or a named ASSUMPTION below.
    python business/business_case.py   ->  business/BUSINESS-CASE.md
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRUTH = json.loads((ROOT / "prototype" / "out" / "data" / "anomalies.json").read_text(encoding="utf-8"))
sys.path.insert(0, str(ROOT / "prototype"))
from report import ANOMALY_EN  # noqa: E402  (English labels of the reference anomalies; the source data stays French)

# ───────────────────────── ASSUMPTIONS (to be validated with the Indirect Tax team) ─────────────────────────
H = dict(
    taux_interet_mensuel=0.002,          # CGI art. 1727: 0.20% per month (fact)
    mois_sans_mouse=24,                  # assumption: gap found ~2 years after the period (audit, or future pre-filled CA3)
    mois_avec_mouse=3,                   # assumption: gap dealt with ~3 months after the period (quarterly review)
    taux_tva_lic=0.20,                   # assumption: rate that applies if the exemption of intra-EU supplies is challenged
    jours_revue_manuelle=12,             # assumption: annual VAT / FEC review done by hand by the finance team
    cout_jour_finance=650,               # assumption: full cost of one finance-team day (EUR)
    jours_dossier_sans=10, jours_dossier_avec=2,   # assumption: building the audit file
    prix_check=12_500, prix_readiness_1num=15_000,  # offer: entry tier lowered to EUR 15k after this calculation (see §1)
    # KPMG internal costs
    cout_heure_avocat=(180, 250),        # assumption: full internal cost of one lawyer hour, range (EUR)
    cout_heure_data=110,                 # assumption: full internal cost of one data-analyst hour (EUR)
    llm_infra_par_declaration=2.0,       # assumption: ceiling (LLM + infrastructure) per return analysed (EUR)
    constats_par_entite_trimestre=5, minutes_par_constat=10,
    numeros_tva_par_abonne=3, panier_moyen=40_000,  # tiers: 1 number EUR 15k · 2–5 numbers EUR 40k · 6–10 numbers EUR 70k
    support_par_abonne_an=1_500,         # assumption: onboarding, support, connector (EUR)
    heures_consultation_trimestre=3,     # assumption: drafting the quarterly consultation (range 2–4 h per client)
    heures_par_check=10,                 # assumption: delivery of one Check, review and consultation (range 8–12 h)
    frais_commerciaux=0.10,              # assumption: partners' sales time and marketing, as a % of revenue
    plateforme_an=150_000,               # assumption: hosting, security, re-invoiced share of Digital Gateway (EUR/year)
)
BUILD = [  # (item, FTE, months, full monthly cost per FTE in EUR) — assumptions
    ("POC: data engineers", 2, 3, 14_000), ("POC: VAT lawyers (half-time)", 1, 3, 30_000),
    ("Beta: data engineers", 2, 6, 14_000), ("Beta: VAT lawyers (half-time)", 1, 6, 30_000),
    ("Digital Gateway industrialisation (integration, security, DPIA)", 3, 3, 15_000),
]
MAINTENANCE_AN = [("VAT lead lawyer (0.3 FTE)", 0.3 * 12 * 30_000),
                  ("Data analyst, double sign-off and non-regression (0.5 FTE)", 0.5 * 12 * 14_000),
                  ("Review of finance laws / BOFiP (40 lawyer hours × 2 per year)", 80 * 215)]
SCENARIOS = {"bas": [8, 30, 70], "central": [15, 60, 150], "haut": [25, 100, 250]}   # Readiness subscribers at year end
CHECKS = {"bas": [15, 25, 40], "central": [28, 50, 80], "haut": [40, 80, 120]}        # Mouse Checks sold per year (central Y1 = 28, consistent with the bottom-up calculation, §3)
SCENARIO_EN = {"bas": "low", "central": "central", "haut": "high"}


def eur(x):
    return ("-" if x < 0 else "") + f"€{abs(x):,.0f}"


def roi_acme():
    t = TRUTH
    rows = []
    def droits(code, montant, nature):
        rows.append((code, ANOMALY_EN.get(t[code]["label"], t[code]["label"]), nature, montant))
    for c in ("A01", "A03", "A08", "A10", "A13", "A14"):
        droits(c, abs(t[c]["tva"]) / 100, "tax due")
    droits("A04", t["A04"]["extra_deduction"] / 100, "tax due")
    droits("A05", abs(t["A05"]["tva"]) / 100, "tax due")
    droits("A12", t["A12"]["base"] / 100 * H["taux_tva_lic"], "tax due (if the exemption is challenged)")
    recup = sum(abs(t[c]["tva"]) for c in ("A02", "A06", "A07", "A11")) / 100
    amende_aic = 0.05 * t["A09"]["tva"] / 100
    decalage_a15 = t["A15"]["tva"] / 100
    total_droits = sum(r[3] for r in rows)
    i_sans = total_droits * H["taux_interet_mensuel"] * H["mois_sans_mouse"]
    i_avec = total_droits * H["taux_interet_mensuel"] * H["mois_avec_mouse"]
    temps = (H["jours_revue_manuelle"] * 0.7 + (H["jours_dossier_sans"] - H["jours_dossier_avec"])) * H["cout_jour_finance"]
    valeur_prudente = recup + (i_sans - i_avec) + temps
    valeur_haute = valeur_prudente + amende_aic
    prix = H["prix_check"] + H["prix_readiness_1num"]
    return dict(rows=rows, recup=recup, amende_aic=amende_aic, decalage=decalage_a15, droits=total_droits,
                i_sans=i_sans, i_avec=i_avec, temps=temps, valeur_prudente=valeur_prudente, valeur_haute=valeur_haute,
                prix=prix)


def pnl(scenario, minutes):
    subs, checks = SCENARIOS[scenario], CHECKS[scenario]
    build = sum(e * m * c for _, e, m, c in BUILD)
    maint = sum(v for _, v in MAINTENANCE_AN)
    years = []
    cum = -build
    for y in range(3):
        avg_subs = (subs[y] + (subs[y - 1] if y else 0)) / 2
        rev = avg_subs * H["panier_moyen"] + checks[y] * H["prix_check"]
        decl = avg_subs * H["numeros_tva_par_abonne"] * 12 + checks[y] * 12
        h_avocat = ((avg_subs * H["numeros_tva_par_abonne"] * 4 + checks[y]) * H["constats_par_entite_trimestre"] * minutes / 60
                    + avg_subs * 4 * H["heures_consultation_trimestre"] + checks[y] * H["heures_par_check"])
        cost_av = h_avocat * sum(H["cout_heure_avocat"]) / 2
        run = cost_av + decl * H["llm_infra_par_declaration"] + avg_subs * H["support_par_abonne_an"]
        gm = rev - run
        ebit = gm - maint - rev * H["frais_commerciaux"] - H["plateforme_an"]
        cum += ebit
        years.append(dict(rev=rev, run=run, gm=gm, gm_pct=gm / rev if rev else 0, maint=maint, ebit=ebit, cum=cum,
                          h_avocat=h_avocat, decl=decl))
    return build, years


def main():
    r = roi_acme()
    L = []
    w = L.append
    w("# Mouse — business case (computed)\n")
    w("> All values are computed by `business/business_case.py` from the prototype gaps (fictitious Acme data) and from "
      "**named assumptions** at the top of the script. The assumptions must be validated with the Indirect Tax team; "
      "none is presented as a fact. CA3 is the French VAT return; FEC is the statutory accounting entries file.\n")
    w("## 1. Value for the client: Acme (financial year 01/09/2026–31/08/2027)\n")
    w("The **tax due** is not a saving: it is owed in any case. The value comes from the VAT recovered, the interest "
      "avoided thanks to a quick correction, the time saved and, where relevant, the fines avoided.\n")
    w("| Anomaly | Nature | Amount |\n|---|---|---|")
    for code, label, nat, m in r["rows"]:
        w(f"| {code} {label} | {nat} | {eur(m)} |")
    w(f"| A02, A06, A07, A11 | **Recoverable VAT** (over-declaration, missed deductions) | **{eur(r['recup'])}** |")
    w(f"| A09 | 5% fine on intra-EU acquisitions not self-assessed (CGI art. 1788 A-4 🔎), VAT neutral | {eur(r['amende_aic'])} |")
    w(f"| A15 | deduction timing shift (interest only) | base {eur(r['decalage'])} |")
    w(f"\nTax due at stake: {eur(r['droits'])}. Late-payment interest (0.20%/month): {eur(r['i_sans'])} if the gap is found "
      f"in an audit after ~{H['mois_sans_mouse']} months (assumption), {eur(r['i_avec'])} if it is dealt with after "
      f"~{H['mois_avec_mouse']} months with Mouse.\n")
    w("| Value component | Amount |\n|---|---|")
    w(f"| VAT recovered | {eur(r['recup'])} |")
    w(f"| Late-payment interest avoided | {eur(r['i_sans'] - r['i_avec'])} |")
    w(f"| Finance team time saved (review and audit file, assumption) | {eur(r['temps'])} |")
    w(f"| **Prudent value (without fine)** | **{eur(r['valeur_prudente'])}** |")
    w(f"| High value (with the AIC fine avoided) | {eur(r['valeur_haute'])} |")
    w(f"| Price, year 1 (Check {eur(H['prix_check'])} + Readiness 1 VAT number {eur(H['prix_readiness_1num'])}) | {eur(r['prix'])} |")
    ratio_p, ratio_h = r["valeur_prudente"] / r["prix"], r["valeur_haute"] / r["prix"]
    w(f"| **Value / price ratio, year 1 (Check + Readiness)** | **{ratio_p:.1f}** (prudent) · {ratio_h:.1f} (high) |")
    w(f"| **Ratio for the Check alone** ({eur(H['prix_check'])}, which finds the gaps of the past financial year) | "
      f"**{r['valeur_prudente'] / H['prix_check']:.1f}** (prudent) · {r['valeur_haute'] / H['prix_check']:.1f} (high) |")
    w(f"| Readiness ratio in the following years, **if** a comparable volume of gaps recurs (assumption) | "
      f"{r['valeur_prudente'] / H['prix_readiness_1num']:.1f} (prudent) |")
    w(f"\n**Effect on the price.** With an entry tier at €25k, the first year came to "
      f"{eur(H['prix_check'] + 25_000)} for a prudent value of {eur(r['valeur_prudente'])} (ratio "
      f"{r['valeur_prudente'] / (H['prix_check'] + 25_000):.1f}). The entry tier (1 VAT number) is therefore lowered to "
      f"**{eur(H['prix_readiness_1num'])}**. Tiers kept: 1 number €15k · 2 to 5 numbers €40k · 6 to 10 numbers €70k · "
      f"decreasing above that.")
    w("\nHonest reading: on Acme, the prudent value depends mostly on the interest avoided, so on the amount of tax due "
      "at stake and on how long it takes to find the gap. The ratio is not guaranteed: it rises with the size of the "
      "gaps and falls for a company whose books are already well kept. The Check is there precisely to measure it "
      "before the subscription.\n")

    w("## 2. KPMG profit and loss over 3 years\n")
    w("Assumptions: average basket €40k per subscriber (3 VAT numbers); lawyer time = review of findings + drafting of "
      "the quarterly consultation (3 h per client) + delivery of the Checks (10 h each); sales costs 10% of revenue; "
      "platform €150k/year; Check at €12.5k; lawyer review of 5 findings per entity per quarter; full cost of a lawyer "
      "hour from €180 to €250 (middle of the range); LLM and infrastructure ≤ €2 per return; support €1.5k per "
      "subscriber per year. All these values are assumptions.\n")
    build = sum(e * m * c for _, e, m, c in BUILD)
    w("**Build cost**\n\n| Item | FTE | Months | Cost |\n|---|---|---|---|")
    for n, e, m, c in BUILD:
        w(f"| {n} | {e} | {m} | {eur(e * m * c)} |")
    w(f"| **Total** | | | **{eur(build)}** |\n")
    w("**Annual maintenance of the Library**\n\n| Item | Annual cost |\n|---|---|")
    for n, v in MAINTENANCE_AN:
        w(f"| {n} | {eur(v)} |")
    w(f"| **Total** | **{eur(sum(v for _, v in MAINTENANCE_AN))}** |\n")
    for minutes in (10, 20):
        w(f"**Scenarios, review at {minutes} min per finding**\n")
        w("| Scenario | Year | Subscribers (end) | Revenue | Operating costs (lawyer, LLM, support) | Gross margin | Gross margin % | Result (after maintenance, sales, platform) | Cumulative after build |\n|---|---|---|---|---|---|---|---|---|")
        for sc in SCENARIOS:
            b, ys = pnl(sc, minutes)
            for i, y in enumerate(ys):
                w(f"| {SCENARIO_EN[sc]} | Y{i + 1} | {SCENARIOS[sc][i]} | {eur(y['rev'])} | {eur(y['run'])} | {eur(y['gm'])} | "
                  f"{y['gm_pct']:.0%} | {eur(y['ebit'])} | {eur(y['cum'])} |")
        w("")
    w("**Proposed stop criteria**:")
    w("- in the beta, less than 70% of findings judged relevant by the lawyer;")
    w("- a review time above 20 min per qualified finding;")
    w("- fewer than 2 pilot clients ready to pay.\n")
    w("## 3. Market, built in both directions\n")
    w("**Top-down** (named assumptions): 7,442 mid-sized companies (ETI) in France in 2023 (INSEE Focus no. 372), all "
      "required to issue electronic invoices since 01/09/2026 → about 85% not audited by the KPMG network (assumption) "
      "≈ 6,300 → about 30% reachable by the Indirect Tax team and its partners (assumption) ≈ 1,900 addressable "
      "companies. Target for year 3: 150 subscribers, i.e. about 8% of the addressable companies.\n")
    w("**Bottom-up** (named assumptions): more than 100 clients supported on e-invoicing by the team → about 70% after "
      "the independence filter (assumption) ≈ 70 → 40% buy a Check (assumption) ≈ 28 Checks in year 1 → 50% move on "
      "to Readiness (assumption) ≈ 14 subscribers at the end of year 1, consistent with the 15 of the central scenario.\n")
    w("**Value for KPMG beyond subscriptions** (assumption): about 40 engagements per year of FEC review or audit "
      "assistance × 20 h saved × €250 rate = **about €200k of capacity freed per year**, which can be reassigned to "
      "other engagements. Not included in the profit and loss above.\n")
    (ROOT / "business" / "BUSINESS-CASE.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"prudent value {r['valeur_prudente']:.0f} €, price {r['prix']} €, ratio {ratio_p:.2f} (high {ratio_h:.2f})")
    for sc in SCENARIOS:
        for minutes in (10, 20):
            b, ys = pnl(sc, minutes)
            print(SCENARIO_EN[sc], minutes, "min", [f"{y['gm_pct']:.0%}" for y in ys], "cumulative Y3", round(ys[-1]["cum"]))


if __name__ == "__main__":
    main()
