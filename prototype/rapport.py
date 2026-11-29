"""Produit out/RAPPORT.md : résultats lisibles par un juriste, traçabilité, comparaisons et limites.

    python generate.py && python robustness.py && python rapport.py
"""
import json
import time
from pathlib import Path

import engine
import evaluate

HERE = Path(__file__).resolve().parent
DATA = HERE / "out" / "data"
BASES = {  # base légale de chaque test (fiches de la Bibliothèque, dossier ../bibliotheque)
    "T01": "CGI art. 269 (exigibilité) et 287 (déclaration)",
    "T02": "CGI art. 269 et 271 (reversement si la CA3 dépasse le miroir) ; ann. II art. 208 (si déduction omise)",
    "T03": "CGI art. 289 (facturation) et 271 (déduction)",
    "T04": "CGI art. 271 II (déduction subordonnée à la détention d'une facture)",
    "T05": "CGI art. 256 bis (AIC) ; amende CGI art. 1788 A-4",
    "T06": "CGI art. 287 ; C. com. art. L.123-12 et s. (caractère probant)",
    "T07": "CGI art. 262 ter I (exonération des LIC)",
    "T08": "CGI ann. II art. 206 IV-2 (exclusions du droit à déduction)",
    "T09": "CGI art. 271 (une seule déduction par facture)",
    "T10": "CGI art. 271 ; directive 2006/112/CE art. 185 (régularisation de la déduction en cas d'avoir reçu)",
    "T11": "CGI art. 259 et 283-2 (prestations B2B d'un prestataire non établi) ; amende CGI art. 1788 A-4",
}
CIBS_NOTE = ("Bases légales citées dans leur numérotation CGI. Pour les périodes à partir du 01/01/2027, la TVA est "
             "recodifiée dans le CIBS (ordonnance n° 2025-1247) : la consultation cite l'article CIBS correspondant, "
             "lu dans la table de concordance officielle.")


def e(c):
    s = f"{abs(c) / 100:,.0f}".replace(",", " ")
    return ("-" if c < 0 else "") + s + " €"


def main():
    t0 = time.perf_counter()
    d = engine.load(DATA)
    t_load = time.perf_counter() - t0
    t0 = time.perf_counter()
    findings, meta = engine.run(d)
    t_run = time.perf_counter() - t0
    res, truth, _ = evaluate.evaluate(DATA)
    mouse = res["Mouse"]["score"]
    rob = json.loads((HERE / "out" / "robustesse.json").read_text(encoding="utf-8"))["summary"]
    gel = (HERE / "out" / "GEL-MOTEUR.txt").read_text(encoding="utf-8").strip().splitlines()

    L = []
    w = L.append
    w("# Mouse V0 — rapport d'évaluation du prototype\n")
    w("> **Avertissement.** Données **fictives** (Acme Industrie SAS). Un rappel mesuré sur données synthétiques **n'est pas** "
      "une performance réelle : la performance réelle se mesure en bêta par le taux de constats jugés pertinents par l'avocat "
      "(cible ≥ 70 %). Le moteur ne qualifie rien juridiquement : il publie des **écarts de données**.\n")
    w(f"Version des règles évaluées : `{engine.RULES_VERSION}`. Registre de gel (`out/GEL-MOTEUR.txt`) : V0 `{gel[1].split()[0][:16]}…` "
      f"({gel[0]}, archivé dans `engine_v0.py`) ; V0.1 `{gel[4].split()[0][:16]}…` ({gel[3]}, `engine.py`).\n")

    w("## 1. Ce qui est réel, ce qui est simulé\n")
    w("| Brique | Statut |\n|---|---|")
    for b, s in [("Moteur de rapprochement (CA3 miroir) et 11 tests", "**Réel** : code exécuté, résultats ci-dessous"),
                 ("FEC (format art. A.47 A-1 LPF)", "Réel dans sa forme, contenu fictif ; Test Compta Demat (testeur officiel DGFiP, code non modifié, v1_00_06) : structure « apparaît conforme », 0 erreur, 0 avertissement (prototype/out/test-compta-demat/)"),
                 ("Flux e-invoicing, e-reporting", "Contenu fictif ; flux disponible en CSV et en **UBL 2.1 validé (schéma OASIS et schematron EN 16931)** (§2 bis) ; **connecteur plateforme agréée simulé**"),
                 ("VIES", "Simulé (fichier de résultats)"),
                 ("Classification des libellés", "Règles par mots-clés dans le moteur ; LLM **évalué hors moteur** (§5 bis), non intégré"),
                 ("RAG juridique daté, écran avocat, consultation, Mouse Dossier", "Non construits : scénarisés dans la démo"),
                 ("Chaîne droit → test", "Exercée sur des textes réels (§5 ter), relue par l'équipe et non par un avocat ; intégration au moteur en V0.2")]:
        w(f"| {b} | {s} |")

    w("\n## 2. Volumes et temps d'exécution\n")
    n_flux = len(d["flows"])
    sp = lambda n: f"{n:,}".replace(",", " ")
    w(f"- FEC : **{sp(len(d['fec']))} lignes** · flux e-invoicing : **{sp(n_flux)} factures** · e-reporting : "
      f"{len(d['pay'])} paiements, {len(d['intl'])} opérations internationales · 12 CA3.")
    w(f"- Chargement : {t_load:.2f} s · exécution des 11 tests : **{t_run:.2f} s** (poste standard, Python, sans optimisation).")
    w("- Coût LLM : **0 €** en V0 (aucun appel à un modèle de langage).\n")

    ubl_path = HERE / "out" / "ubl" / "RESULTAT-UBL.md"
    if ubl_path.exists():
        w("## 2 bis. Chaîne de données au format réel : flux en UBL 2.1\n")
        w(ubl_path.read_text(encoding="utf-8"))
        en_path = HERE / "out" / "ubl" / "RESULTAT-EN16931.md"
        if en_path.exists():
            w(en_path.read_text(encoding="utf-8"))
    w("## 3. Résultats sur le jeu de référence (15 anomalies injectées)\n")
    w("| Approche | Rappel | Précision | Constats publiés | Faux positifs | Anomalies manquées |\n|---|---|---|---|---|---|")
    for name, r in res.items():
        s = r["score"]
        w(f"| {name} | {s['recall']:.0%} | {s['precision']:.0%} | {s['published']} | {s['fp']} | {', '.join(s['missed']) or '—'} |")
    w("\nLecture :")
    w("- La **revue classique** (FEC ↔ CA3, ce qu'on sait faire aujourd'hui sans les flux) rate les anomalies qui ne se voient "
      "qu'en confrontant les flux : factures absentes de la comptabilité, avoirs non régularisés, achats sans facture "
      "électronique, AIC non autoliquidées, déduction anticipée sur services.")
    w("- Les **ablations** montrent ce que chaque règle évite comme faux positifs : filtre de couverture (factures papier des "
      "PME hors flux), exigibilité (services à l'encaissement), régularisations sur CA3 suivante, choix de déduction (dépenses "
      "comptabilisées TTC).\n")

    w("## 4. Robustesse (jeux générés avec d'autres graines)\n")
    w("| Profil · approche | n | Rappel | Précision | Faux positifs (moy.) |\n|---|---|---|---|---|")
    for k, v in rob.items():
        w(f"| {k.replace(' | ', ' · ')} | {v['n']} | {v['recall'][0]:.1%} ± {v['recall'][1]:.1%} | {v['precision'][0]:.1%} ± {v['precision'][1]:.1%} | {v['fp'][0]:.1f} |")
    w("\nLimite : les anomalies de ces jeux sont de mêmes familles que celles du jeu de référence. "
      "C'est le **jeu en aveugle** (§5) qui mesure ce que le moteur rate.\n")

    w("## 5. Jeux en aveugle\n")
    w("Procédure : moteur gelé (empreinte SHA-256 dans `out/GEL-MOTEUR.txt`), puis un agent IA indépendant (modèle de langage lancé dans un contexte séparé), qui n'a vu "
      "ni le code ni le document projet, conçoit des anomalies et des pièges et les injecte dans un jeu de base. "
      "Notation stricte (`blind_eval.py`) : seuls comptent les constats nouveaux par rapport au jeu de base, et une "
      "détection mensuelle n'est créditée que si l'écart ajouté égale le montant de l'anomalie.\n")
    sections = [("### 5.1 Jeu en aveugle n°1, moteur V0 gelé", HERE / "out" / "blind" / "RESULTATS-engine_v0.json"),
                ("### 5.2 Même jeu, moteur V0.1 (post hoc : corrigé **après** avoir vu les échecs de 5.1 ; ce n'est plus une "
                 "mesure en aveugle)", HERE / "out" / "blind" / "RESULTATS-engine.json"),
                ("### 5.3 Jeu en aveugle n°2, moteur V0.1 gelé (autre agent IA indépendant, nouvelle graine)",
                 HERE / "out" / "blind2" / "RESULTATS-engine.json")]
    for title, path in sections:
        w(title + "\n")
        w(json.loads(path.read_text(encoding="utf-8"))["markdown"] if path.exists() else "_En cours._")
        w("")
    w("**Analyse du jeu n°2 (faite après notation ; le moteur n'a pas été modifié pour ce jeu)**\n")
    for x in ["Fausse alerte ±8 237 € (déductible, décembre 2026 / janvier 2027) : AIC livrée en décembre, facturée le 5 janvier, "
              "autoliquidée en janvier, ce qui est correct (CGI art. 269-2 d : facture antérieure au 15 du mois suivant). Le moteur "
              "retient la date de l'e-reporting : simplification déjà signalée dans la fiche T02, à corriger en V0.2.",
              "Fausse alerte +300 € (collectée, mai 2027) : somme de deux pièges, une vente à un client UE avec TVA française hors "
              "flux (+2 300 €) et un encaissement partiel (−2 000 €). À corriger en V0.2 : intégrer au miroir les ventes hors flux "
              "comptabilisées avec TVA, et rapprocher l'encaissement partiel de l'écriture d'exigibilité.",
              "Anomalie C01 (AIC autoliquidée au FEC mais omise des lignes AIC de la CA3) : signalée avec un montant faussé. "
              "À corriger en V0.2 : rapprocher aussi les lignes AIC de la CA3 de l'e-reporting.",
              "Non détectées : C05 (taux erroné, hors périmètre : suppose un référentiel articles) et C11 (facture adressée à une "
              "autre société du groupe : nouveau test V0.2 sur l'identifiant de l'acquéreur dans le flux)."]:
        w(f"- {x}")
    w("")
    w("### 5.4 Corrections du moteur entre V0 et V0.1 (issues de 5.1)\n")
    for x in ["Libellés : « véhicules » au pluriel n'était pas reconnu (B09).",
              "Encaissements partiels : une seule date de paiement retenue par facture (piège P09, fausse alerte).",
              "Exigibilité : l'heuristique « non vérifiable » comptait les factures impayées et masquait des écarts (B02) ; "
              "remplacée par la lecture des écritures d'exigibilité du FEC.",
              "Avoir reçu comptabilisé TTC : traité à tort comme une non-déduction volontaire (B07) ; nouveau test T10.",
              "TVA hors flux déduite au paiement par OD : non lue (piège P02, fausse alerte).",
              "Nouveaux tests : T09 doublons d'achat (B06), T11 prestations UE non autoliquidées (B04).",
              "Hors périmètre, assumé : taux de TVA erroné (B05), qui suppose un référentiel articles absent du contrat de données."]:
        w(f"- {x}")
    w("")

    lib_path = HERE / "libelles" / "RESULTATS-LIBELLES.json"
    w("\n## 5 bis. Libellés : mots-clés contre LLM\n")
    if lib_path.exists():
        w("300 libellés d'écritures d'achat hétérogènes, avec vérité terrain, pour repérer les dépenses potentiellement exclues "
          "du droit à déduction (logement, cadeaux, véhicules de tourisme ; CGI ann. II art. 206 IV-2). Le LLM (Claude, "
          "zero-shot) n'a vu que les libellés, sans les étiquettes.\n")
        w(json.loads(lib_path.read_text(encoding="utf-8"))["markdown"])
        w("\n**Limite de ce premier jeu.** Il est généré à partir d'environ 70 modèles de phrases, et le générateur comme le "
          "prompt du LLM ont été écrits par la même équipe (le prompt cite certains faux amis). D'où le jeu indépendant ci-dessous.\n")
    ind_path = HERE / "libelles_independants" / "RESULTATS-LIBELLES.json"
    if ind_path.exists():
        w("**Jeu indépendant** : 100 libellés réalistes (style FEC, abréviations, faux amis) rédigés par un agent IA indépendant qui "
          "n'a vu ni le prompt, ni le premier jeu, ni le code. Le LLM utilise le **même prompt**, non adapté.\n")
        w(json.loads(ind_path.read_text(encoding="utf-8"))["markdown"])
        w("\nLimite : jeu synthétique, même indépendant. Critère de sortie du POC : 300 libellés **réels** anonymisés, "
          "étiquetés par deux avocats.\n")
    dt_path = HERE / "droit_test" / "RESULTAT.md"
    if dt_path.exists():
        w("\n## 5 ter. Chaîne droit → test sur un texte réel\n")
        w(dt_path.read_text(encoding="utf-8").split("\n", 1)[1])
    ev_path = HERE / "droit_test" / "RESULTAT-EVAL10.md"
    if ev_path.exists():
        w("")
        w(ev_path.read_text(encoding="utf-8"))
    w("\n## 6. Traçabilité des 15 anomalies du jeu de référence\n")
    w("Chaque ligne : ce que voit le client (écart de données, sans qualification), le test et sa base légale, les "
      "enregistrements sources. La qualification et l'exposition relèvent de la consultation de l'avocat. "
      "Sens des écarts : pour T01/T02, **CA3 déclarée − montant recalculé depuis les flux** (négatif = moins déclaré "
      "que ce que les flux permettent de recalculer) ; pour les autres tests, montant de TVA (de base HT pour T07) concerné. "
      "Un même écart mensuel peut regrouper plusieurs anomalies du même mois. " + CIBS_NOTE + "\n")
    w("| # | Anomalie injectée | Détectée par | Écart publié | Sources | Base légale (fiche) |\n|---|---|---|---|---|---|")
    pub = [f for f in findings if f["statut"] == "publié"]
    for code, a in truth.items():
        keys = {tuple(k) for k in a["keys"]}
        hits = [f for f in pub if any(tuple(k) in keys for k in f["keys"])]
        tests = sorted({f["test"] for f in hits})
        ecart = " ; ".join(f"{f['test']} {f['period']} : {e(f['ecart'])}" for f in hits[:3]) + (" …" if len(hits) > 3 else "")
        srcs = []
        for f in hits[:2]:
            s = f["sources"]
            if isinstance(s, dict):
                srcs.append(f"flux {e(s['flux'])} / CA3 {e(s['CA3'])} / FEC {e(s['FEC'])}")
            else:
                srcs.append(", ".join(str(x.get("piece") or x.get("invoice_id")) for x in s[:3]))
        w(f"| {code} | {a['label']} | {', '.join(tests) or '**non détectée**'} | {ecart or '—'} | {' · '.join(srcs)} | "
          f"{' ; '.join(BASES[t] for t in tests)} |")

    nv = [f for f in findings if f["statut"] != "publié"]
    w(f"\n**Non publiés** (« exigibilité non vérifiable », faute de donnée de paiement) : {len(nv)} constat(s) — "
      + ", ".join(f"{f['test']} {f['period']} ({e(f['ecart'])})" for f in nv) + ".")
    w(f"\n**Faux positifs de Mouse** sur ce jeu : {mouse['fp']}.")

    w("\n## 7. Ce que le prototype ne prouve pas\n")
    for x in ["La performance sur des données réelles (formats réels, qualité réelle des FEC, volumes de groupes).",
              "La qualification juridique : elle reste humaine, et n'est pas évaluée ici.",
              "Libellés : mesuré sur des jeux de libellés (§5 bis), pas sur des libellés réels. Chaîne droit → test : voir §5 ter.",
              "Conformité du FEC : vérifiée par les sources officielles du testeur (v1_00_06), pas par l'exécutable Windows actuel (1.00.10b)."]:
        w(f"- {x}")
    w("\n## 8. Reproduire\n")
    w("```\npython prototype/run.py all       # données, robustesse, jeux en aveugle, rapport\n"
      "python prototype/run.py evaluate  # jeu de référence seul, environ 1 s\n```")
    (HERE / "out" / "RAPPORT.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("out/RAPPORT.md écrit", f"(exécution {t_run:.2f} s)")


if __name__ == "__main__":
    main()
