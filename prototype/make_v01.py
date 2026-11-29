"""Construit engine.py V0.1 à partir du V0 gelé (engine_v0.py), après l'analyse des échecs du jeu en aveugle n°1.
Chaque correction est nommée ; le V0 reste intact dans engine_v0.py."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE / "engine_v0.py").read_text(encoding="utf-8")


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:90]
    s = s.replace(a, b)


rep('RULES_VERSION = "2027.01-v0"', 'RULES_VERSION = "2027.01-v0.1"')
rep('    "T08": "TVA déduite sur une dépense exclue du droit à déduction (libellés)",\n}',
    '    "T08": "TVA déduite sur une dépense exclue du droit à déduction (libellés)",\n'
    '    "T09": "Doublon probable d\'écriture d\'achat (même fournisseur, même date de pièce, même montant)",\n'
    '    "T10": "Avoir reçu dans le flux comptabilisé sans extourne de la TVA déduite",\n'
    '    "T11": "Prestation reçue d\'un fournisseur de l\'UE sans autoliquidation",\n}')
# Correction 1 : « véhicules » au pluriel (échec B09)
rep('re.compile(r"v[ée]hicule de tourisme|\\bVP\\b", re.I)', 're.compile(r"v[ée]hicules? de tourisme|\\bVP\\b", re.I)')

# Corrections 2 et 3 : paiements multiples (piège P09) ; exigibilité établie par le FEC, et non plus heuristique
# « non vérifiable » qui comptait les factures impayées (échec B02)
rep('''    pay_er = {r["invoice_id"]: dt.date.fromisoformat(r["date_paiement"]) for r in d["pay"]}
    mirror_c, unverif_c, flow_only = defaultdict(int), 0, defaultdict(list)''',
    '''    pay_er = defaultdict(list)
    for r in d["pay"]:
        pay_er[r["invoice_id"]].append((dt.date.fromisoformat(r["date_paiement"]), int(r["montant_ttc"])))

    def fec_moves(prefix, piece, acc, sign):
        """Mouvements de TVA constatés au FEC sur une OD liée à la pièce (EXI…, DED…)."""
        return [(l["date"], (l["credit"] - l["debit"]) * sign) for lines in by_piece.get(prefix + piece, [])
                for l in lines if l["CompteNum"] == acc]

    mirror_c, unverif_c, flow_only = defaultdict(int), 0, defaultdict(list)''')
rep('''        p_date = pay_er.get(f["invoice_id"]) or lettrage_date(f["invoice_id"], "VT", "411000")
        if p_date:
            mirror_c[pk(p_date)] += tva
        elif f["lifecycle_status"] != "ENCAISSEE":
            unverif_c += tva          # encaissement inconnu : exigibilité non vérifiable''',
    '''        pays = pay_er.get(f["invoice_id"])
        if pays:                      # encaissements de l'e-reporting, éventuellement partiels
            ttc, done = int(f["ht"]) + tva, 0
            for i, (p_date, amt) in enumerate(sorted(pays)):
                part = tva - done if i == len(pays) - 1 else round(tva * amt / ttc)
                mirror_c[pk(p_date)] += part
                done += part
            continue
        p_date = lettrage_date(f["invoice_id"], "VT", "411000")
        if p_date:
            mirror_c[pk(p_date)] += tva
            continue
        moves = fec_moves("EXI", f["invoice_id"], "445710", 1)
        if moves:                     # exigibilité établie par le FEC seulement (sans donnée de paiement)
            for p_date, amt in moves:
                mirror_c[pk(p_date)] += amt
        elif f["lifecycle_status"] == "ENCAISSEE":
            unverif_c += tva          # encaissée selon la plateforme, sans date ni écriture : non vérifiable
        # sinon : non encaissée, TVA non exigible''')

# Correction 4 : un avoir reçu comptabilisé TTC n'est pas une « non-déduction volontaire » (échec B07)
rep('''        elif deduct_check and not any(l["CompteNum"] in ("445660", "445668") for l in e):''',
    '''        elif deduct_check and f["type"] != "AVOIR" and not any(l["CompteNum"] in ("445660", "445668") for l in e):''')
# Correction 5 : déduction au paiement établie par l'OD du FEC si le lettrage manque
rep('''        p_date = lettrage_date(f["invoice_id"], "AC", "401000")
        if p_date:
            mirror_d[pk(p_date)] += tva''',
    '''        p_date = lettrage_date(f["invoice_id"], "AC", "401000")
        if p_date:
            mirror_d[pk(p_date)] += tva
        else:
            for p_date, amt in fec_moves("DED", f["invoice_id"], "445660", -1):
                mirror_d[pk(p_date)] += amt''')
# Correction 6 : TVA hors flux déduite au paiement par OD (piège P02)
rep('''    for r in d["intl"]:
        if r["flux"] == "AIC":
            mirror_d[pk(dt.date.fromisoformat(r["date"]))] += int(r["tva_autoliquidable"])''',
    '''    if coverage:
        for key, lines in entries.items():
            piece = lines[0]["PieceRef"]
            if lines[0]["JournalCode"] != "OD" or not piece.startswith("DED") or piece[3:] in flow_pieces:
                continue
            ac = entry_of(piece[3:], "AC")
            aux = next((l["CompAuxNum"] for l in (ac or []) if l["CompteNum"] == "401000"), "")
            if aux[1:].isdigit() and covered.get(aux[1:]) is False:
                for l in lines:
                    if l["CompteNum"] == "445660":
                        hors_flux[pk(l["date"])] += l["debit"] - l["credit"]
    for r in d["intl"]:
        if r["flux"] == "AIC":
            mirror_d[pk(dt.date.fromisoformat(r["date"]))] += int(r["tva_autoliquidable"])''')

# Nouveaux tests T09, T10, T11 (échecs B06, B07, B04)
rep('''    coverage_stats = {p: {"tva_deductible_hors_flux": hors_flux[p]} for p in periods}''',
    '''    # ── T09 : doublon probable d'écriture d'achat (au moins une des pièces hors flux)
    groups = defaultdict(list)
    for key, lines in entries.items():
        if lines[0]["JournalCode"] != "AC":
            continue
        sup = next((l for l in lines if l["CompteNum"] == "401000"), None)
        if sup:
            groups[(sup["CompAuxNum"], lines[0]["PieceDate"], sup["credit"] - sup["debit"])].append(lines)
    for (aux, pdate, amt), dup in groups.items():
        pieces = [x[0]["PieceRef"] for x in dup]
        if len(dup) > 1 and any(p not in flow_pieces for p in pieces):
            tva = sum(l["debit"] - l["credit"] for x in dup[1:] for l in x if l["CompteNum"] in ("445660", "445668"))
            find("T09", pk(dup[-1][0]["date"]), tva, [["fec_piece", p] for p in pieces],
                 [{"piece": x[0]["PieceRef"], "EcritureNum": x[0]["EcritureNum"], "PieceDate": pdate} for x in dup])

    # ── T10 : avoir reçu dans le flux, comptabilisé sans extourne de TVA
    for f in d["flows"]:
        if f["direction"] == "RECUE" and f["type"] == "AVOIR":
            e = entry_of(f["invoice_id"], "AC")
            if e and not any(l["CompteNum"] in ("445660", "445668") for l in e):
                find("T10", pk(dt.date.fromisoformat(f["date"])), -int(f["tva"]), [["invoice", f["invoice_id"]]],
                     [{"invoice_id": f["invoice_id"], "tva_avoir": int(f["tva"]), "EcritureNum": e[0]["EcritureNum"]}])

    # ── T11 : prestation reçue d'un fournisseur de l'UE sans autoliquidation (hors AIC déclarées en e-reporting)
    intl_ids = {r["invoice_id"] for r in d["intl"]}
    for key, lines in entries.items():
        piece = lines[0]["PieceRef"]
        if lines[0]["JournalCode"] != "AC" or piece in intl_ids:
            continue
        aux = next((l["CompAuxNum"] for l in lines if l["CompteNum"] == "401000"), "")
        if not aux or aux[1:].isdigit():
            continue
        autoliq = any(l["CompteNum"] == "445200" for pc in (piece, "AL" + piece) for x in by_piece.get(pc, []) for l in x)
        if not autoliq:
            base = sum(l["debit"] - l["credit"] for l in lines if l["CompteNum"].startswith("6"))
            find("T11", pk(lines[0]["date"]), base, [["eu_service", piece]],
                 [{"piece": piece, "fournisseur": aux[1:], "base_ht": base, "compte": next(
                     (l["CompteNum"] for l in lines if l["CompteNum"].startswith("6")), "")}])

    coverage_stats = {p: {"tva_deductible_hors_flux": hors_flux[p]} for p in periods}''')

(HERE / "engine.py").write_text(s, encoding="utf-8")
print("engine.py V0.1 écrit")
