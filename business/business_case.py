"""Business case Mouse : ROI client calculé sur Acme (à partir des écarts du prototype) et compte de résultat 3 ans.

Chaque nombre est soit calculé à partir des données du prototype, soit une HYPOTHÈSE nommée ci-dessous.
    python business/business_case.py   →  business/BUSINESS-CASE.md
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRUTH = json.loads((ROOT / "prototype" / "out" / "data" / "anomalies.json").read_text(encoding="utf-8"))

# ───────────────────────── HYPOTHÈSES (à valider avec l'équipe Indirect Tax) ─────────────────────────
H = dict(
    taux_interet_mensuel=0.002,          # CGI art. 1727 : 0,20 % par mois (fait)
    mois_sans_mouse=24,                  # hyp. : écart découvert ~2 ans après la période (contrôle, ou future CA3 pré-remplie)
    mois_avec_mouse=3,                   # hyp. : écart traité ~3 mois après la période (revue trimestrielle)
    taux_tva_lic=0.20,                   # hyp. : taux applicable si l'exonération des LIC est remise en cause
    jours_revue_manuelle=12,             # hyp. : revue TVA / FEC annuelle faite à la main par l'équipe finance
    cout_jour_finance=650,               # hyp. : coût complet d'une journée de l'équipe finance (€)
    jours_dossier_sans=10, jours_dossier_avec=2,   # hyp. : constitution du dossier de contrôle
    prix_check=12_500, prix_readiness_1num=15_000,  # offre : palier d'entrée ajusté à 15 k€ après ce calcul (voir §1)
    # coûts internes KPMG
    cout_heure_avocat=(180, 250),        # hyp. : coût complet interne d'une heure d'avocat, fourchette (€)
    cout_heure_data=110,                 # hyp. : coût complet interne d'une heure data analyst (€)
    llm_infra_par_declaration=2.0,       # hyp. : plafond (LLM + infrastructure) par déclaration analysée (€)
    constats_par_entite_trimestre=5, minutes_par_constat=10,
    numeros_tva_par_abonne=3, panier_moyen=40_000,  # paliers : 1 numéro 15 k€ · 2–5 numéros 40 k€ · 6–10 numéros 70 k€
    support_par_abonne_an=1_500,         # hyp. : onboarding, support, connecteur (€)
    heures_consultation_trimestre=3,     # hyp. : rédaction de la consultation trimestrielle (fourchette 2–4 h par client)
    heures_par_check=10,                 # hyp. : livraison d'un Check, revue et consultation (fourchette 8–12 h)
    frais_commerciaux=0.10,              # hyp. : temps commercial des associés et marketing, en % du CA
    plateforme_an=150_000,               # hyp. : hébergement, sécurité, part de Digital Gateway refacturée (€/an)
)
BUILD = [  # (poste, ETP, mois, coût mensuel complet par ETP en €) — hypothèses
    ("POC : data engineers", 2, 3, 14_000), ("POC : avocats TVA (mi-temps)", 1, 3, 30_000),
    ("Bêta : data engineers", 2, 6, 14_000), ("Bêta : avocats TVA (mi-temps)", 1, 6, 30_000),
    ("Industrialisation Digital Gateway (intégration, sécurité, DPIA)", 3, 3, 15_000),
]
MAINTENANCE_AN = [("Avocat responsable TVA (0,3 ETP)", 0.3 * 12 * 30_000),
                  ("Data analyst, double signature et non-régression (0,5 ETP)", 0.5 * 12 * 14_000),
                  ("Revue lois de finances / BOFiP (40 h d'avocat × 2 par an)", 80 * 215)]
SCENARIOS = {"bas": [8, 30, 70], "central": [15, 60, 150], "haut": [25, 100, 250]}   # abonnés Readiness en fin d'année
CHECKS = {"bas": [15, 25, 40], "central": [28, 50, 80], "haut": [40, 80, 120]}        # Mouse Check vendus par an (central A1 = 28, cohérent avec le calcul du bas vers le haut, §3)


def eur(x):
    return f"{x:,.0f} €".replace(",", " ")


def roi_acme():
    t = TRUTH
    rows = []
    def droits(code, montant, nature):
        rows.append((code, t[code]["label"], nature, montant))
    for c in ("A01", "A03", "A08", "A10", "A13", "A14"):
        droits(c, abs(t[c]["tva"]) / 100, "droits")
    droits("A04", t["A04"]["extra_deduction"] / 100, "droits")
    droits("A05", abs(t["A05"]["tva"]) / 100, "droits")
    droits("A12", t["A12"]["base"] / 100 * H["taux_tva_lic"], "droits (si exonération remise en cause)")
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
    w("# Mouse — business case (calculé)\n")
    w("> Toutes les valeurs sont calculées par `business/business_case.py` à partir des écarts du prototype (données fictives "
      "d'Acme) et d'**hypothèses nommées** en tête du script. Les hypothèses sont à valider avec l'équipe Indirect Tax ; "
      "aucune n'est présentée comme un fait.\n")
    w("## 1. Valeur pour le client : Acme (exercice 01/09/2026–31/08/2027)\n")
    w("Les **droits** ne sont pas une économie : ils sont dus de toute façon. La valeur vient de la TVA récupérée, des intérêts "
      "évités grâce à une régularisation rapide, du temps gagné et, le cas échéant, des amendes évitées.\n")
    w("| Anomalie | Nature | Montant |\n|---|---|---|")
    for code, label, nat, m in r["rows"]:
        w(f"| {code} {label} | {nat} | {eur(m)} |")
    w(f"| A02, A06, A07, A11 | **TVA récupérable** (surdéclaration, déductions oubliées) | **{eur(r['recup'])}** |")
    w(f"| A09 | amende de 5 % sur AIC non autoliquidées (CGI art. 1788 A-4 🔎), TVA neutre | {eur(r['amende_aic'])} |")
    w(f"| A15 | décalage de déduction (intérêts seulement) | base {eur(r['decalage'])} |")
    w(f"\nDroits en jeu : {eur(r['droits'])}. Intérêts de retard (0,20 %/mois) : {eur(r['i_sans'])} si l'écart est découvert "
      f"en contrôle à ~{H['mois_sans_mouse']} mois (hyp.), {eur(r['i_avec'])} s'il est traité à ~{H['mois_avec_mouse']} mois avec Mouse.\n")
    w("| Composante de valeur | Montant |\n|---|---|")
    w(f"| TVA récupérée | {eur(r['recup'])} |")
    w(f"| Intérêts de retard évités | {eur(r['i_sans'] - r['i_avec'])} |")
    w(f"| Temps de l'équipe finance gagné (revue et dossier, hyp.) | {eur(r['temps'])} |")
    w(f"| **Valeur prudente (sans amende)** | **{eur(r['valeur_prudente'])}** |")
    w(f"| Valeur haute (avec amende AIC évitée) | {eur(r['valeur_haute'])} |")
    w(f"| Prix année 1 (Check {eur(H['prix_check'])} + Readiness 1 numéro {eur(H['prix_readiness_1num'])}) | {eur(r['prix'])} |")
    ratio_p, ratio_h = r["valeur_prudente"] / r["prix"], r["valeur_haute"] / r["prix"]
    w(f"| **Ratio valeur / prix, année 1 (Check + Readiness)** | **{ratio_p:.1f}** (prudent) · {ratio_h:.1f} (haut) |")
    w(f"| **Ratio du Check seul** ({eur(H['prix_check'])}, qui trouve les écarts de l'exercice écoulé) | "
      f"**{r['valeur_prudente'] / H['prix_check']:.1f}** (prudent) · {r['valeur_haute'] / H['prix_check']:.1f} (haut) |")
    w(f"| Ratio de Readiness les années suivantes, **si** un volume d'écarts comparable se reproduit (hyp.) | "
      f"{r['valeur_prudente'] / H['prix_readiness_1num']:.1f} (prudent) |")
    w(f"\n**Conséquence sur le prix.** Avec un palier d'entrée à 25 k€, la première année revenait à "
      f"{eur(H['prix_check'] + 25_000)} pour une valeur prudente de {eur(r['valeur_prudente'])} (ratio "
      f"{r['valeur_prudente'] / (H['prix_check'] + 25_000):.1f}). Le palier d'entrée (1 numéro de TVA) est donc ramené à "
      f"**{eur(H['prix_readiness_1num'])}**. Paliers retenus : 1 numéro 15 k€ · 2 à 5 numéros 40 k€ · 6 à 10 numéros 70 k€ · "
      f"dégressif au-delà.")
    w("\nLecture honnête : sur Acme, la valeur prudente dépend surtout des intérêts évités, donc du montant des droits en jeu "
      "et du délai de découverte. Le ratio n'est pas garanti : il augmente avec la taille des écarts et diminue pour une "
      "entreprise déjà bien tenue. Le Check sert précisément à le mesurer avant l'abonnement.\n")

    w("## 2. Compte de résultat KPMG sur 3 ans\n")
    w("Hypothèses : panier moyen 40 k€ par abonné (3 numéros de TVA) ; temps d’avocat = revue des constats + rédaction de la consultation trimestrielle (3 h par client) + livraison des Checks (10 h chacun) ; frais commerciaux 10 % du CA ; plateforme 150 k€/an ; Check à 12,5 k€ ; revue avocat 5 constats par entité "
      "et par trimestre ; coût complet d'une heure d'avocat de 180 à 250 € (milieu de fourchette) ; LLM et infrastructure "
      "≤ 2 € par déclaration ; support 1,5 k€ par abonné et par an. Toutes ces valeurs sont des hypothèses.\n")
    build = sum(e * m * c for _, e, m, c in BUILD)
    w("**Coût de construction**\n\n| Poste | ETP | Mois | Coût |\n|---|---|---|---|")
    for n, e, m, c in BUILD:
        w(f"| {n} | {e} | {m} | {eur(e * m * c)} |")
    w(f"| **Total** | | | **{eur(build)}** |\n")
    w("**Maintenance annuelle de la Bibliothèque**\n\n| Poste | Coût annuel |\n|---|---|")
    for n, v in MAINTENANCE_AN:
        w(f"| {n} | {eur(v)} |")
    w(f"| **Total** | **{eur(sum(v for _, v in MAINTENANCE_AN))}** |\n")
    for minutes in (10, 20):
        w(f"**Scénarios, revue à {minutes} min par constat**\n")
        w("| Scénario | Année | Abonnés (fin) | Chiffre d'affaires | Coûts d'exploitation (avocat, LLM, support) | Marge brute | Marge brute % | Résultat (après maintenance, commercial, plateforme) | Cumul après build |\n|---|---|---|---|---|---|---|---|---|")
        for sc in SCENARIOS:
            b, ys = pnl(sc, minutes)
            for i, y in enumerate(ys):
                w(f"| {sc} | A{i + 1} | {SCENARIOS[sc][i]} | {eur(y['rev'])} | {eur(y['run'])} | {eur(y['gm'])} | "
                  f"{y['gm_pct']:.0%} | {eur(y['ebit'])} | {eur(y['cum'])} |")
        w("")
    w("**Critères d'arrêt proposés** :")
    w("- en bêta, moins de 70 % de constats jugés pertinents par l'avocat ;")
    w("- un temps de revue supérieur à 20 min par constat qualifié ;")
    w("- moins de 2 clients pilotes prêts à payer.\n")
    w("## 3. Marché, construit dans les deux sens\n")
    w("**Du haut vers le bas** (hypothèses nommées) : 7 442 ETI en France en 2023 (INSEE Focus n° 372), toutes soumises à "
      "l'émission électronique depuis le 01/09/2026 → environ 85 % non auditées par le réseau KPMG (hyp.) ≈ 6 300 → environ "
      "30 % joignables par l'équipe Indirect Tax et ses partenaires (hyp.) ≈ 1 900 ETI adressables. Objectif an 3 : 150 "
      "abonnés, soit environ 8 % des adressables.\n")
    w("**Du bas vers le haut** (hypothèses nommées) : plus de 100 clients accompagnés sur l'e-invoicing par l'équipe → "
      "environ 70 % après filtre d'indépendance (hyp.) ≈ 70 → 40 % achètent un Check (hyp.) ≈ 28 Checks en année 1 → 50 % "
      "passent en Readiness (hyp.) ≈ 14 abonnés en fin d'année 1, cohérent avec les 15 du scénario central.\n")
    w("**Valeur pour KPMG au-delà des abonnements** (hypothèse) : environ 40 missions par an de revue FEC ou d'assistance au "
      "contrôle × 20 h gagnées × 250 € de taux = **environ 200 k€ de capacité libérée par an**, réaffectable à d'autres "
      "missions. Non inclus dans le compte de résultat ci-dessus.\n")
    (ROOT / "business" / "BUSINESS-CASE.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"valeur prudente {r['valeur_prudente']:.0f} €, prix {r['prix']} €, ratio {ratio_p:.2f} (haut {ratio_h:.2f})")
    for sc in SCENARIOS:
        for minutes in (10, 20):
            b, ys = pnl(sc, minutes)
            print(sc, minutes, "min", [f"{y['gm_pct']:.0%}" for y in ys], "cumul A3", round(ys[-1]["cum"]))


if __name__ == "__main__":
    main()
