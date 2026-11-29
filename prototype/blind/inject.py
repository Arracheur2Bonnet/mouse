# -*- coding: utf-8 -*-
"""
Injection en aveugle de 10 anomalies TVA et 10 pieges legitimes dans le jeu
ACME INDUSTRIE SAS (exercice 01/09/2026 - 31/08/2027).

  entree : out/blind/base/      (jamais modifie)
  sortie : out/blind/data/      (copie modifiee)
           out/blind/blind_truth.json (verite terrain)

Bibliotheque standard uniquement, graine fixe. Toutes les valeurs CSV sont en
centimes ; le FEC est en euros avec virgule decimale.
"""
import csv
import json
import os
import random
import shutil
import sys
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

SEED = 20261129
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', 'out', 'blind'))
BASE = os.path.join(ROOT, 'base')
DATA = os.path.join(ROOT, 'data')
TRUTH = os.path.join(ROOT, 'blind_truth.json')
FEC_NAME = '530000001FEC20270831.txt'
ACME_SIREN = '530000001'
ACME_NAME = 'ACME INDUSTRIE SAS'

rng = random.Random(SEED)

# ----------------------------------------------------------------- utilitaires

def cents(s):
    return int((Decimal(s.replace(',', '.')) * 100).quantize(Decimal(1), ROUND_HALF_UP))


def eur(c):
    neg = c < 0
    c = abs(c)
    s = '%d,%02d' % (c // 100, c % 100)
    return '-' + s if neg else s


def vat(ht, rate_bp):
    return int((Decimal(ht) * Decimal(rate_bp) / Decimal(10000)).quantize(Decimal(1), ROUND_HALF_UP))


def d8(s):
    return date(int(s[:4]), int(s[4:6]), int(s[6:8]))


def s8(d):
    return d.strftime('%Y%m%d')


def iso(d):
    return d.strftime('%Y-%m-%d')


def month_of8(s):
    return s[:4] + '-' + s[4:6]


def read_csv(name, delim=';'):
    with open(os.path.join(DATA, name), encoding='utf-8', newline='') as f:
        r = csv.DictReader(f, delimiter=delim)
        return r.fieldnames, list(r)


def write_csv(name, fields, rows, delim=';'):
    with open(os.path.join(DATA, name), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter=delim, lineterminator='\r\n')
        w.writeheader()
        for r in rows:
            w.writerow(r)


# ------------------------------------------------------------------ chargement
if os.path.isdir(DATA):
    shutil.rmtree(DATA)
shutil.copytree(BASE, DATA)

FEC_FIELDS, fec = read_csv(FEC_NAME, '\t')
EI_FIELDS, ei = read_csv('einvoicing.csv')
EP_FIELDS, ep = read_csv('ereporting_paiements.csv')
II_FIELDS, ii = read_csv('ereporting_international.csv')
CA3_FIELDS, ca3_rows = read_csv('ca3.csv')
RG_FIELDS, regul = read_csv('ca3_regul.csv')
AN_FIELDS, annuaire = read_csv('annuaire.csv')
assert len(FEC_FIELDS) == 18

ca3 = {r['periode']: r for r in ca3_rows}
flux = {r['invoice_id']: r for r in ei}
pay = defaultdict(list)
for r in ep:
    pay[r['invoice_id']].append(r)
intl = {r['invoice_id']: r for r in ii}

COMPTE_LIB = {}
for r in fec:
    COMPTE_LIB.setdefault(r['CompteNum'], r['CompteLib'])
COMPTE_LIB.setdefault('445668', 'TVA déductible en attente de paiement')


def index_fec():
    bp = defaultdict(list)
    for r in fec:
        bp[r['PieceRef']].append(r)
    return bp


bypiece = index_fec()

# compteurs : numeros d'ecriture par journal, numeros de facture, lettrage
next_num = defaultdict(int)
for r in fec:
    next_num[r['JournalCode']] = max(next_num[r['JournalCode']], int(r['EcritureNum'][2:]))
seq = {'FV': 0, 'FA': 0}
for p in list(bypiece) + list(flux):
    for pre in ('FV', 'FA'):
        if p.startswith(pre) and p[2:].isdigit():
            seq[pre] = max(seq[pre], int(p[4:]))
letters = defaultdict(set)
for r in fec:
    if r['EcritureLet']:
        letters[r['CompAuxNum']].add(r['EcritureLet'])


def new_piece(prefix, d):
    seq[prefix] += 1
    return '%s%s%05d' % (prefix, d.strftime('%y'), seq[prefix])


def new_letter(aux):
    used = letters[aux]
    for a in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        for b in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
            code = a + b
            if code not in used and (not used or code > max(used)):
                used.add(code)
                return code
    raise RuntimeError('plus de code de lettrage')


JLIB = {'VT': 'Ventes', 'AC': 'Achats', 'BQ': 'Banque', 'OD': 'Opérations diverses'}


def add_entry(journal, d, lines, valid_delay=None):
    """lines : liste de dicts {compte, aux, auxlib, piece, piecedate, lib, d, c, let, datelet}"""
    next_num[journal] += 1
    num = '%s%06d' % (journal, next_num[journal])
    delay = valid_delay if valid_delay is not None else rng.randint(2, 7)
    tot_d = sum(l.get('d', 0) for l in lines)
    tot_c = sum(l.get('c', 0) for l in lines)
    assert tot_d == tot_c, (journal, lines)
    out = []
    for l in lines:
        row = {
            'JournalCode': journal, 'JournalLib': JLIB[journal], 'EcritureNum': num,
            'EcritureDate': s8(d), 'CompteNum': l['compte'], 'CompteLib': COMPTE_LIB[l['compte']],
            'CompAuxNum': l.get('aux', ''), 'CompAuxLib': l.get('auxlib', ''),
            'PieceRef': l['piece'], 'PieceDate': s8(l.get('piecedate', d)), 'EcritureLib': l['lib'],
            'Debit': eur(l.get('d', 0)), 'Credit': eur(l.get('c', 0)),
            'EcritureLet': l.get('let', ''), 'DateLet': s8(l['datelet']) if l.get('datelet') else '',
            'ValidDate': s8(d + timedelta(days=delay)), 'Montantdevise': '', 'Idevise': '',
        }
        fec.append(row)
        out.append(row)
    return out


def remove_piece(piece):
    global fec
    n = len(fec)
    fec = [r for r in fec if r['PieceRef'] != piece]
    assert len(fec) < n, piece


def insert_sorted(rows, new, key):
    """insere new dans rows a la place correspondant a key (sans trier le reste)."""
    k = key(new)
    for i, r in enumerate(rows):
        try:
            if key(r) > k:
                rows.insert(i, new)
                return
        except Exception:
            continue
    rows.append(new)


def ei_key(r):
    return (r['invoice_id'][:2] != 'FV', int(r['invoice_id'][4:]))


def add_flux(**kw):
    row = {f: '' for f in EI_FIELDS}
    row.update({k: str(v) for k, v in kw.items()})
    insert_sorted(ei, row, ei_key)
    flux[row['invoice_id']] = row
    return row


def add_payment_report(inv, d, ttc):
    row = {'invoice_id': inv, 'date_paiement': iso(d), 'montant_ttc': str(ttc)}
    insert_sorted(ep, row, lambda r: int(r['invoice_id'][4:]))
    pay[inv].append(row)


def ca3_add(periode, field, delta):
    r = ca3[periode]
    r[field] = str(int(r[field]) + delta)


# ------------------------------------------------- etat de reference (base)

def fec_month_totals():
    t = defaultdict(int)
    for r in fec:
        m = month_of8(r['EcritureDate'])
        dd, cc = cents(r['Debit']), cents(r['Credit'])
        a = r['CompteNum']
        if a == '445710':
            t[(m, 'tva_collectee')] += cc - dd
        elif a == '445660':
            t[(m, 'tva_deductible')] += dd - cc
        elif a == '445200':
            t[(m, 'aic_tva')] += cc - dd
        elif a == '701100':
            t[(m, 'lic_base')] += cc - dd
    return t


CA3_CHECK = ('tva_collectee', 'tva_deductible', 'aic_tva', 'lic_base')


def ca3_gaps():
    t = fec_month_totals()
    return {(m, f): int(ca3[m][f]) - t[(m, f)] for m in ca3 for f in CA3_CHECK}


BASE_GAPS = ca3_gaps()
EXPECTED_GAP_DELTA = defaultdict(int)   # ecarts CA3 - FEC que l'injection cree volontairement

# ------------------------------------------------- reperage de pieces "saines"
USED = set()


def reg_of(p):
    return bypiece.get('REG' + p, [])


def normal_invoice(p):
    """Facture du flux reliee a une ecriture standard, sans particularite visible."""
    f = flux.get(p)
    if not f or f['type'] != 'FACTURE' or p in USED:
        return False
    L = bypiece.get(p, [])
    if not L or len({(r['JournalCode'], r['EcritureNum']) for r in L}) != 1:
        return False
    if any(r['EcritureDate'] != f['date'].replace('-', '') or r['PieceDate'] != r['EcritureDate'] for r in L):
        return False
    ht, rate, tva = int(f['ht']), int(f['rate_bp']), int(f['tva'])
    if rate != 2000 or tva != vat(ht, rate):
        return False
    ttc = ht + tva
    srv0 = f['nature'] == 'SERVICES' and f['option_debits'] == '0'
    acc = defaultdict(int)
    for r in L:
        acc[r['CompteNum']] += cents(r['Debit']) - cents(r['Credit'])
    if f['direction'] == 'EMISE':
        prod = [a for a in acc if a.startswith('70')]
        tacc = '445740' if srv0 else '445710'
        if set(acc) != {'411000', tacc} | set(prod) or len(prod) != 1:
            return False
        if acc['411000'] != ttc or acc[tacc] != -tva or acc[prod[0]] != -ht:
            return False
    else:
        ch = [a for a in acc if a.startswith('6')]
        tacc = '445668' if srv0 else '445660'
        if set(acc) != {'401000', tacc} | set(ch) or len(ch) != 1:
            return False
        if acc['401000'] != -ttc or acc[tacc] != tva or acc[ch[0]] != ht:
            return False
    R = reg_of(p)
    if R:
        if len({r['EcritureNum'] for r in R}) != 1 or any(max(cents(r['Debit']), cents(r['Credit'])) != ttc for r in R):
            return False
        regd = R[0]['EcritureDate']
        if regd < L[0]['EcritureDate']:
            return False
    paid_status = f['lifecycle_status'] == 'ENCAISSEE'
    if f['direction'] == 'EMISE' and paid_status != bool(R):
        return False
    exi, ded = bypiece.get('EXI' + p, []), bypiece.get('DED' + p, [])
    if f['direction'] == 'EMISE' and srv0:
        if bool(R) != bool(exi) or bool(R) != bool(pay.get(p)):
            return False
        if R:
            if exi[0]['EcritureDate'] != regd or any(max(cents(r['Debit']), cents(r['Credit'])) != tva for r in exi):
                return False
            pr = pay[p]
            if len(pr) != 1 or int(pr[0]['montant_ttc']) != ttc or pr[0]['date_paiement'].replace('-', '') != regd:
                return False
    elif exi or pay.get(p):
        return False
    if f['direction'] == 'RECUE' and srv0:
        if bool(R) != bool(ded):
            return False
        if R and (ded[0]['EcritureDate'] != regd or any(max(cents(r['Debit']), cents(r['Credit'])) != tva for r in ded)):
            return False
    elif ded:
        return False
    if any(bypiece.get(pre + p) for pre in ('AL',)):
        return False
    return True


def pick(cands, what):
    cands = sorted(set(cands) - USED)
    if not cands:
        sys.exit('aucun candidat pour ' + what)
    p = rng.choice(cands)
    USED.add(p)
    return p


def inv_month(p):
    return flux[p]['date'][:7]


def reg_month(p):
    R = reg_of(p)
    return month_of8(R[0]['EcritureDate']) if R else None


ge_suppliers = [r for r in annuaire if r['emet_factures_electroniques'] == '1']
pme_suppliers = [r for r in annuaire if r['emet_factures_electroniques'] == '0']
fec_aux = {r['CompAuxNum'] for r in fec}
ge_suppliers = [r for r in ge_suppliers if 'F' + r['siren'] in fec_aux]
clients = sorted({(f['buyer_id'], f['buyer_name']) for f in ei if f['direction'] == 'EMISE'
                  and f['buyer_id'].isdigit()})

truth = []


def T(id_, typ, desc, art, pieces, periods, tva):
    truth.append({'id': id_, 'type': typ, 'description': desc, 'article': art,
                  'pieces': pieces, 'periods': [list(x) for x in periods],
                  'tva_en_jeu_centimes': int(tva)})


def sup_choice(pool):
    s = rng.choice(sorted(pool, key=lambda r: r['siren']))
    return s['siren'], s['raison_sociale']


# =================================================================== ANOMALIES

# B01 - Declaration : erreur de report sur la CA3 de mai 2027 (deductible majoree)
old = int(ca3['2027-05']['tva_deductible'])
s = str(old)
new = int(str(int(s[:2]) + 1) + s[2:])          # 1re et 2e chiffres : 21 -> 22
delta = new - old
ca3['2027-05']['tva_deductible'] = str(new)
EXPECTED_GAP_DELTA[('2027-05', 'tva_deductible')] += delta
T('B01', 'anomalie',
  "CA3 de 2027-05 : TVA déductible déclarée %s € au lieu de %s € comptabilisés (erreur de report "
  "sur le formulaire, +%s €), sans aucune pièce ni écriture correspondante." % (eur(new), eur(old), eur(delta)),
  'Art. 271 I et 287-1 CGI ; art. 1729 CGI (insuffisance de déclaration)',
  [], [('deductible', '2027-05')], delta)

# B02 - Exigibilite : prestation encaissee, OD d'exigibilite jamais passee
c = [p for p in flux if normal_invoice(p) and flux[p]['direction'] == 'EMISE'
     and flux[p]['nature'] == 'SERVICES' and flux[p]['option_debits'] == '0'
     and reg_month(p) == '2027-03' and inv_month(p) != '2027-03']
p = pick(c, 'B02')
tva = int(flux[p]['tva'])
remove_piece('EXI' + p)
ca3_add('2027-03', 'tva_collectee', -tva)
T('B02', 'anomalie',
  "Prestation de services %s (sans option débits) encaissée le %s (e-reporting de paiement transmis, "
  "règlement lettré) mais l'OD d'exigibilité 445740 -> 445710 n'a jamais été passée : la TVA reste en "
  "445740 à la clôture et n'a pas été déclarée sur la CA3 de 2027-03." % (p, reg_of(p)[0]['EcritureDate']),
  'Art. 269-2 c et 287-1 CGI', [p], [('collectee', '2027-03')], tva)

# B03 - Intracommunautaire : AIC sans autoliquidation ni declaration
c = []
for x in ii:
    q = x['invoice_id']
    if x['flux'] != 'AIC' or q in USED or not x['date'].startswith('2027-01'):
        continue
    L, A = bypiece.get(q, []), bypiece.get('AL' + q, [])
    if not L or not A or len({r['EcritureNum'] for r in L}) != 1:
        continue
    if int(x['tva_autoliquidable']) != vat(int(x['ht']), 2000):
        continue
    if A[0]['EcritureDate'] != L[0]['EcritureDate'] or L[0]['EcritureDate'] != x['date'].replace('-', ''):
        continue
    if sum(cents(r['Debit']) for r in A if r['CompteNum'] == '445660') != int(x['tva_autoliquidable']):
        continue
    c.append(q)
p = pick(c, 'B03')
x = intl[p]
aic_ht, aic_tva = int(x['ht']), int(x['tva_autoliquidable'])
remove_piece('AL' + p)
ca3_add('2027-01', 'aic_base', -aic_ht)
ca3_add('2027-01', 'aic_tva', -aic_tva)
ca3_add('2027-01', 'tva_deductible', -aic_tva)
T('B03', 'anomalie',
  "Acquisition intracommunautaire %s (%s, %s €  HT, présente dans l'e-reporting international) "
  "comptabilisée en achat mais jamais autoliquidée : ni OD AL, ni base/TVA AIC sur la CA3 de 2027-01 "
  "(TVA due %s € omise ; droit à déduction corrélatif non exercé, opération neutre mais omise)."
  % (p, x['partner_vat'], eur(aic_ht), eur(aic_tva)),
  'Art. 256 bis I, 269-2 d et 283 CGI ; art. 1788 A-4 CGI (amende 5 %)',
  [p], [('collectee', '2027-01'), ('deductible', '2027-01')], aic_tva)

# B04 - Autoliquidation : prestation de services d'un prestataire UE non autoliquidee
eu_sup = [(r['CompAuxNum'], r['CompAuxLib']) for r in fec if r['CompAuxNum'].startswith('FDE')][0]
d = date(2027, 8, 10)
ht = 2450000
p = new_piece('FA', d)
lib = "Mise en service et assistance technique sur site %s" % eu_sup[1]
code = new_letter(eu_sup[0])
dpay = date(2027, 8, 30)
add_entry('AC', d, [
    {'compte': '622600', 'piece': p, 'lib': lib, 'd': ht},
    {'compte': '401000', 'aux': eu_sup[0], 'auxlib': eu_sup[1], 'piece': p, 'lib': lib, 'c': ht,
     'let': code, 'datelet': dpay}])
add_entry('BQ', dpay, [
    {'compte': '401000', 'aux': eu_sup[0], 'auxlib': eu_sup[1], 'piece': 'REG' + p,
     'lib': 'Règlement %s' % eu_sup[1], 'd': ht, 'let': code, 'datelet': dpay},
    {'compte': '512000', 'piece': 'REG' + p, 'lib': 'Règlement %s' % eu_sup[1], 'c': ht}])
USED.add(p)
T('B04', 'anomalie',
  "Prestation de services B2B facturée HT par un prestataire allemand (%s, %s € HT, compte 622600) : "
  "lieu d'imposition en France, TVA due par Acme (autoliquidation) non constatée et non déclarée sur la "
  "CA3 de 2027-08 (TVA %s € ; neutre si déduction, mais omission sanctionnée)." % (p, eur(ht), eur(vat(ht, 2000))),
  'Art. 259 et 283-2 CGI ; art. 1788 A-4 CGI', [p], [('collectee', '2027-08'), ('deductible', '2027-08')],
  vat(ht, 2000))

# B05 - Taux : vente de produits finis facturee a 10 %
c = [p for p in flux if normal_invoice(p) and flux[p]['direction'] == 'EMISE'
     and flux[p]['nature'] == 'BIENS' and inv_month(p) == '2027-05'
     and bypiece[p][0]['EcritureLib'].startswith('Vente produits finis')]
p = pick(c, 'B05')
f = flux[p]
ht, old_tva = int(f['ht']), int(f['tva'])
new_tva = vat(ht, 1000)
f['rate_bp'], f['tva'] = '1000', str(new_tva)
for r in bypiece[p]:
    if r['CompteNum'] == '445710':
        r['Credit'] = eur(new_tva)
    if r['CompteNum'] == '411000':
        r['Debit'] = eur(ht + new_tva)
for r in reg_of(p):
    if cents(r['Debit']):
        r['Debit'] = eur(ht + new_tva)
    else:
        r['Credit'] = eur(ht + new_tva)
ca3_add('2027-05', 'tva_collectee', new_tva - old_tva)
T('B05', 'anomalie',
  "Vente de produits finis industriels %s facturée et déclarée au taux de 10 %% (%s € HT) au lieu du "
  "taux normal de 20 %% : TVA collectée insuffisante de %s € sur 2027-05 (flux, FEC et CA3 cohérents "
  "entre eux, l'erreur est sur le taux)." % (p, eur(ht), eur(old_tva - new_tva)),
  'Art. 278 CGI (taux normal) ; art. 278-0 bis et 279 CGI (taux réduits, liste limitative)',
  [p], [('collectee', '2027-05')], old_tva - new_tva)

# B06 - Doublon : facture papier d'une PME saisie deux fois sous deux numeros internes
pme_ids = {'F' + r['siren'] for r in pme_suppliers}
c = []
for q, L in bypiece.items():
    if not q.startswith('FA') or q in flux or q in USED or not L[0]['EcritureDate'].startswith('202609'):
        continue
    if L[0]['CompAuxNum'] not in pme_ids and not any(r['CompAuxNum'] in pme_ids for r in L):
        continue
    acc = defaultdict(int)
    for r in L:
        acc[r['CompteNum']] += cents(r['Debit']) - cents(r['Credit'])
    ch = [a for a in acc if a.startswith('6')]
    if len({r['EcritureNum'] for r in L}) != 1 or set(acc) != {'401000', '445660'} | set(ch) or len(ch) != 1:
        continue
    if acc['445660'] != vat(acc[ch[0]], 2000) or not reg_of(q):
        continue
    c.append(q)
orig = pick(c, 'B06')
L = bypiece[orig]
d0 = d8(L[0]['EcritureDate'])
d = date(2026, 10, min(28, d0.day + 5))
dup = new_piece('FA', d)
lines = []
for r in L:
    lines.append({'compte': r['CompteNum'], 'aux': r['CompAuxNum'], 'auxlib': r['CompAuxLib'],
                  'piece': dup, 'piecedate': d0, 'lib': r['EcritureLib'],
                  'd': cents(r['Debit']), 'c': cents(r['Credit'])})
add_entry('AC', d, lines)
tva = sum(cents(r['Debit']) for r in L if r['CompteNum'] == '445660')
ca3_add('2026-10', 'tva_deductible', tva)
USED.add(dup)
T('B06', 'anomalie',
  "Facture papier d'un fournisseur PME (hors flux électronique) saisie deux fois : %s (09/2026, réglée) "
  "puis %s (10/2026) avec la même date de pièce, le même fournisseur et les mêmes montants ; le doublon "
  "n'est jamais réglé (solde 401 ouvert) mais sa TVA (%s €) est déduite sur la CA3 de 2026-10."
  % (orig, dup, eur(tva)),
  'Art. 271 I et II-1 a CGI ; art. 230 ann. II CGI', [orig, dup], [('deductible', '2026-10')], tva)

# B07 - Avoir recu sans reduction de la TVA deduite
sid, sname = sup_choice(ge_suppliers)
d = date(2027, 3, 18)
ht, tva = 1250000, 250000
p = new_piece('FA', d)
add_flux(invoice_id=p, direction='RECUE', type='AVOIR', date=iso(d), seller_id=sid, seller_name=sname,
         buyer_id=ACME_SIREN, buyer_name=ACME_NAME, nature='BIENS', ht=-ht, rate_bp=2000, tva=-tva,
         option_debits=0, lifecycle_status='DEPOSEE')
lib = 'Avoir fournisseur ristourne %s' % sname
add_entry('AC', d, [
    {'compte': '609000', 'piece': p, 'lib': lib, 'c': ht + tva},
    {'compte': '401000', 'aux': 'F' + sid, 'auxlib': sname, 'piece': p, 'lib': lib, 'd': ht + tva}])
USED.add(p)
T('B07', 'anomalie',
  "Avoir reçu %s (ristourne %s, %s € HT / %s € TVA, présent dans le flux) comptabilisé TTC en 609000 "
  "sans extourne de la TVA déductible : la déduction de 2027-03 n'est pas réduite de %s €."
  % (p, sname, eur(ht), eur(tva), eur(tva)),
  'Art. 271 I-1 et 272-1 CGI ; art. 289 I-1 CGI (avoir)', [p], [('deductible', '2027-03')], tva)

# B08 - Cut-off / exigibilite : livraison de septembre comptabilisee et declaree en octobre
c = [p for p in flux if normal_invoice(p) and flux[p]['direction'] == 'EMISE'
     and flux[p]['nature'] == 'BIENS' and '2026-09-24' <= flux[p]['date'] <= '2026-09-30']
p = pick(c, 'B08')
tva = int(flux[p]['tva'])
newd = date(2026, 10, 4)
for r in bypiece[p]:
    r['EcritureDate'] = s8(newd)
    r['ValidDate'] = s8(newd + timedelta(days=3))
ca3_add('2026-09', 'tva_collectee', -tva)
ca3_add('2026-10', 'tva_collectee', tva)
T('B08', 'anomalie',
  "Livraison de biens facturée le %s (%s, flux et PieceDate de septembre) mais enregistrée avec une "
  "EcritureDate au 04/10/2026 : TVA de %s € déclarée sur la CA3 de 2026-10 au lieu de 2026-09 "
  "(retard d'un mois)." % (flux[p]['date'], p, eur(tva)),
  'Art. 269-1 a et 269-2 a CGI ; art. 287-1 CGI ; art. 1727 CGI (intérêt de retard)',
  [p], [('collectee', '2026-09'), ('collectee', '2026-10')], tva)

# B09 - Deduction : entretien de vehicules de tourisme, TVA deduite
sid, sname = sup_choice(ge_suppliers)
d = date(2026, 11, 18)
dpay = date(2026, 12, 15)
ht, tva = 640000, 128000
p = new_piece('FA', d)
add_flux(invoice_id=p, direction='RECUE', type='FACTURE', date=iso(d), seller_id=sid, seller_name=sname,
         buyer_id=ACME_SIREN, buyer_name=ACME_NAME, nature='SERVICES', ht=ht, rate_bp=2000, tva=tva,
         option_debits=0, lifecycle_status='DEPOSEE')
lib = 'Entretien et réparation véhicules de tourisme de direction %s' % sname
code = new_letter('F' + sid)
add_entry('AC', d, [
    {'compte': '615500', 'piece': p, 'lib': lib, 'd': ht},
    {'compte': '445668', 'piece': p, 'lib': lib, 'd': tva},
    {'compte': '401000', 'aux': 'F' + sid, 'auxlib': sname, 'piece': p, 'lib': lib, 'c': ht + tva,
     'let': code, 'datelet': dpay}])
add_entry('BQ', dpay, [
    {'compte': '401000', 'aux': 'F' + sid, 'auxlib': sname, 'piece': 'REG' + p, 'lib': 'Règlement %s' % sname,
     'd': ht + tva, 'let': code, 'datelet': dpay},
    {'compte': '512000', 'piece': 'REG' + p, 'lib': 'Règlement %s' % sname, 'c': ht + tva}])
add_entry('OD', dpay, [
    {'compte': '445660', 'piece': 'DED' + p, 'lib': 'TVA déductible au paiement', 'd': tva},
    {'compte': '445668', 'piece': 'DED' + p, 'lib': 'TVA déductible au paiement', 'c': tva}])
ca3_add('2026-12', 'tva_deductible', tva)
USED.add(p)
T('B09', 'anomalie',
  "TVA déduite (%s €, CA3 2026-12) sur l'entretien et la réparation de véhicules de tourisme de la "
  "direction (%s, compte 615500) : services afférents à des biens exclus du droit à déduction."
  % (eur(tva), p),
  'Art. 206 IV-2-6° ann. II CGI', [p, 'DED' + p], [('deductible', '2026-12')], tva)

# B10 - Deduction anticipee : prestation recue deduite a la facture et non au paiement
c = []
for m1, m2 in (('2027-04', '2027-06'), ('2027-04', '2027-05'), ('2026-11', '2027-01'), ('2027-03', '2027-05')):
    c = [p for p in flux if normal_invoice(p) and flux[p]['direction'] == 'RECUE'
         and flux[p]['nature'] == 'SERVICES' and flux[p]['option_debits'] == '0'
         and inv_month(p) == m1 and reg_month(p) == m2]
    if c:
        break
p = pick(c, 'B10')
tva = int(flux[p]['tva'])
for r in bypiece[p]:
    if r['CompteNum'] == '445668':
        r['CompteNum'], r['CompteLib'] = '445660', COMPTE_LIB['445660']
remove_piece('DED' + p)
ca3_add(m1, 'tva_deductible', tva)
ca3_add(m2, 'tva_deductible', -tva)
T('B10', 'anomalie',
  "Prestation de services reçue %s (sans option pour les débits) : TVA de %s € portée directement en "
  "445660 et déduite sur la CA3 de %s, alors que le prestataire n'en est redevable qu'à l'encaissement "
  "(paiement en %s) ; OD DED supprimée." % (p, eur(tva), m1, m2),
  'Art. 271 I-2 et 269-2 c CGI', [p], [('deductible', m1), ('deductible', m2)], tva)

# ====================================================================== PIEGES

# P01 - Prestation emise impayee a la cloture : TVA en attente, non exigible
cid, cname = rng.choice(clients)
d = date(2027, 1, 14)
ht, tva = 3850000, 770000
p = new_piece('FV', d)
add_flux(invoice_id=p, direction='EMISE', type='FACTURE', date=iso(d), seller_id=ACME_SIREN,
         seller_name=ACME_NAME, buyer_id=cid, buyer_name=cname, nature='SERVICES', ht=ht, rate_bp=2000,
         tva=tva, option_debits=0, lifecycle_status='DEPOSEE')
lib = 'Prestation maintenance sur site %s' % cname
add_entry('VT', d, [
    {'compte': '411000', 'aux': 'C' + cid, 'auxlib': cname, 'piece': p, 'lib': lib, 'd': ht + tva},
    {'compte': '706000', 'piece': p, 'lib': lib, 'c': ht},
    {'compte': '445740', 'piece': p, 'lib': lib, 'c': tva}])
USED.add(p)
T('P01', 'piege',
  "Prestation de services %s de janvier 2027 (38 500 € HT), contestée par le client et toujours impayée "
  "au 31/08/2027 : TVA (%s €) maintenue en 445740, absente des CA3 et de l'e-reporting de paiement. "
  "Correct : la TVA sur services n'est exigible qu'à l'encaissement." % (p, eur(tva)),
  'Art. 269-2 c CGI', [p], [('collectee', '2027-01')], tva)

# P02 - Facture papier d'une PME non encore couverte par la facturation electronique
sid, sname = sup_choice(pme_suppliers)
d = date(2026, 9, 24)
dpay = date(2026, 11, 5)
ht, tva = 1980000, 396000
p = new_piece('FA', d)
lib = 'Maintenance machines %s' % sname
code = new_letter('F' + sid)
add_entry('AC', d, [
    {'compte': '615500', 'piece': p, 'lib': lib, 'd': ht},
    {'compte': '445668', 'piece': p, 'lib': lib, 'd': tva},
    {'compte': '401000', 'aux': 'F' + sid, 'auxlib': sname, 'piece': p, 'lib': lib, 'c': ht + tva,
     'let': code, 'datelet': dpay}])
add_entry('BQ', dpay, [
    {'compte': '401000', 'aux': 'F' + sid, 'auxlib': sname, 'piece': 'REG' + p, 'lib': 'Règlement %s' % sname,
     'd': ht + tva, 'let': code, 'datelet': dpay},
    {'compte': '512000', 'piece': 'REG' + p, 'lib': 'Règlement %s' % sname, 'c': ht + tva}])
add_entry('OD', dpay, [
    {'compte': '445660', 'piece': 'DED' + p, 'lib': 'TVA déductible au paiement', 'd': tva},
    {'compte': '445668', 'piece': 'DED' + p, 'lib': 'TVA déductible au paiement', 'c': tva}])
ca3_add('2026-11', 'tva_deductible', tva)
USED.add(p)
T('P02', 'piege',
  "Facture papier %s d'une PME (%s, annuaire : n'émet pas encore de factures électroniques) pour une "
  "maintenance de 19 800 € HT : absente du flux, TVA (%s €) déduite au paiement en 2026-11. Correct : "
  "l'obligation d'émission des PME ne s'applique qu'au 01/09/2027 ; une facture papier régulière ouvre "
  "droit à déduction." % (p, sname, eur(tva)),
  'Art. 271 I-2 et II-1 a CGI ; art. 289 bis CGI et art. 91 loi n° 2023-1322 (calendrier)',
  [p, 'DED' + p], [('deductible', '2026-11')], tva)

# P03 - Deduction omise sur la CA3 de 09/2026, reprise par regularisation en 11/2026
c = [p for p in flux if normal_invoice(p) and flux[p]['direction'] == 'RECUE'
     and flux[p]['nature'] == 'BIENS' and inv_month(p) == '2026-09'
     and int(flux[p]['tva']) > 300000]
p = pick(c, 'P03')
tva = int(flux[p]['tva'])
ca3_add('2026-09', 'tva_deductible', -tva)
EXPECTED_GAP_DELTA[('2026-09', 'tva_deductible')] -= tva
regul.append({'declaree_dans': '2026-11', 'periode_concernee': '2026-09', 'rubrique': 'deductible',
              'montant': str(tva)})
regul.sort(key=lambda r: (r['declaree_dans'], r['periode_concernee']))
T('P03', 'piege',
  "TVA déductible de la facture %s (%s €) omise sur la CA3 de 2026-09 (CA3 < FEC) puis "
  "intégralement récupérée sur la CA3 de 2026-11 via ca3_regul (période concernée 2026-09). "
  "Correct : la déduction omise peut figurer sur une déclaration ultérieure." % (p, eur(tva)),
  'Art. 208 I ann. II CGI ; art. 271 CGI', [p], [('deductible', '2026-09')], tva)

# P04 - Option pour les debits du prestataire : deduction a la facture, avant paiement
sid, sname = sup_choice(ge_suppliers)
d = date(2027, 8, 5)
ht, tva = 2300000, 460000
p = new_piece('FA', d)
add_flux(invoice_id=p, direction='RECUE', type='FACTURE', date=iso(d), seller_id=sid, seller_name=sname,
         buyer_id=ACME_SIREN, buyer_name=ACME_NAME, nature='SERVICES', ht=ht, rate_bp=2000, tva=tva,
         option_debits=1, lifecycle_status='DEPOSEE')
lib = 'Sous-traitance usinage %s' % sname
add_entry('AC', d, [
    {'compte': '604000', 'piece': p, 'lib': lib, 'd': ht},
    {'compte': '445660', 'piece': p, 'lib': lib, 'd': tva},
    {'compte': '401000', 'aux': 'F' + sid, 'auxlib': sname, 'piece': p, 'lib': lib, 'c': ht + tva}])
ca3_add('2027-08', 'tva_deductible', tva)
USED.add(p)
T('P04', 'piege',
  "Sous-traitance reçue %s (23 000 € HT) d'un prestataire ayant opté pour les débits (mention portée sur "
  "la facture, option_debits=1) : TVA (%s €) déduite dès la facture en 2027-08 alors que la facture "
  "n'est pas payée à la clôture. Correct : la TVA est exigible chez le prestataire au débit, la "
  "déduction suit." % (p, eur(tva)),
  'Art. 269-2 c CGI (option pour les débits) ; art. 271 I-2 CGI', [p], [('deductible', '2027-08')], tva)

# P05 - Transport de personnes comptabilise TTC sans deduction
sid, sname = sup_choice(ge_suppliers)
d = date(2027, 3, 9)
dpay = date(2027, 4, 8)
ht, tva = 420000, 42000
p = new_piece('FA', d)
add_flux(invoice_id=p, direction='RECUE', type='FACTURE', date=iso(d), seller_id=sid, seller_name=sname,
         buyer_id=ACME_SIREN, buyer_name=ACME_NAME, nature='SERVICES', ht=ht, rate_bp=1000, tva=tva,
         option_debits=0, lifecycle_status='DEPOSEE')
lib = 'Billets de train déplacements du personnel (TVA non récupérable) %s' % sname
code = new_letter('F' + sid)
add_entry('AC', d, [
    {'compte': '625100', 'piece': p, 'lib': lib, 'd': ht + tva},
    {'compte': '401000', 'aux': 'F' + sid, 'auxlib': sname, 'piece': p, 'lib': lib, 'c': ht + tva,
     'let': code, 'datelet': dpay}])
add_entry('BQ', dpay, [
    {'compte': '401000', 'aux': 'F' + sid, 'auxlib': sname, 'piece': 'REG' + p, 'lib': 'Règlement %s' % sname,
     'd': ht + tva, 'let': code, 'datelet': dpay},
    {'compte': '512000', 'piece': 'REG' + p, 'lib': 'Règlement %s' % sname, 'c': ht + tva}])
USED.add(p)
T('P05', 'piege',
  "Facture électronique %s de transport de personnes (billets de train, 10 %%, TVA %s € visible dans le "
  "flux) comptabilisée TTC en 625100 sans aucune déduction. Correct : la TVA sur le transport de "
  "personnes est exclue du droit à déduction." % (p, eur(tva)),
  'Art. 206 IV-2-4° ann. II CGI', [p], [('deductible', '2027-03'), ('deductible', '2027-04')], tva)

# P06 - Avoir d'annulation totale emis sur une periode posterieure
# (la base n'a pas de facture ancienne impayee : on cree la facture d'origine en 10/2026)
cid, cname = rng.choice(clients)
d0 = date(2026, 10, 21)
ht, tva = 2716400, 543280
orig = new_piece('FV', d0)
f = add_flux(invoice_id=orig, direction='EMISE', type='FACTURE', date=iso(d0), seller_id=ACME_SIREN,
             seller_name=ACME_NAME, buyer_id=cid, buyer_name=cname, nature='BIENS', ht=ht, rate_bp=2000,
             tva=tva, option_debits=0, lifecycle_status='DEPOSEE')
lib0 = 'Vente produits finis %s' % cname
bypiece[orig] = add_entry('VT', d0, [
    {'compte': '411000', 'aux': 'C' + cid, 'auxlib': cname, 'piece': orig, 'lib': lib0, 'd': ht + tva},
    {'compte': '701000', 'piece': orig, 'lib': lib0, 'c': ht},
    {'compte': '445710', 'piece': orig, 'lib': lib0, 'c': tva}])
ca3_add('2026-10', 'tva_collectee', tva)
USED.add(orig)
d = date(2027, 1, 20)
p = new_piece('FV', d)
add_flux(invoice_id=p, direction='EMISE', type='AVOIR', date=iso(d), seller_id=ACME_SIREN,
         seller_name=ACME_NAME, buyer_id=cid, buyer_name=cname, nature='BIENS', ht=-ht, rate_bp=2000,
         tva=-tva, option_debits=0, lifecycle_status='DEPOSEE')
code = new_letter('C' + cid)
lib = 'Avoir annulation totale facture %s %s' % (orig, cname)
add_entry('VT', d, [
    {'compte': '411000', 'aux': 'C' + cid, 'auxlib': cname, 'piece': p, 'lib': lib, 'c': ht + tva,
     'let': code, 'datelet': d},
    {'compte': '701000', 'piece': p, 'lib': lib, 'd': ht},
    {'compte': '445710', 'piece': p, 'lib': lib, 'd': tva}])
for r in bypiece[orig]:
    if r['CompteNum'] == '411000':
        r['EcritureLet'], r['DateLet'] = code, s8(d)
ca3_add('2027-01', 'tva_collectee', -tva)
USED.add(p)
T('P06', 'piege',
  "Avoir %s du 20/01/2027 annulant totalement la facture %s (%s) restée impayée (marchandise refusée) : "
  "TVA collectée réduite de %s € sur la CA3 de 2027-01, et non sur la période de la facture "
  "d'origine ; 411 lettré facture/avoir. Correct : l'imputation se fait sur la période d'émission de "
  "l'avoir." % (p, orig, f['date'], eur(tva)),
  'Art. 272-1 CGI ; art. 289 I-1 CGI ; art. 242 nonies A ann. II CGI', [orig, p],
  [('collectee', '2026-10'), ('collectee', '2027-01')], tva)

# P07 - Prestation B2B a un client UE sans TVA (autoliquidation par le preneur)
eu_cli = [(r['CompAuxNum'], r['CompAuxLib']) for r in fec if r['CompAuxNum'] == 'CDE844611708'][0]
d = date(2027, 3, 16)
dpay = date(2027, 4, 20)
ht = 1760000
p = new_piece('FV', d)
lib = 'Prestation maintenance sur site %s - autoliquidation' % eu_cli[1]
code = new_letter(eu_cli[0])
add_entry('VT', d, [
    {'compte': '411000', 'aux': eu_cli[0], 'auxlib': eu_cli[1], 'piece': p, 'lib': lib, 'd': ht,
     'let': code, 'datelet': dpay},
    {'compte': '706000', 'piece': p, 'lib': lib, 'c': ht}])
add_entry('BQ', dpay, [
    {'compte': '512000', 'piece': 'REG' + p, 'lib': 'Règlement %s' % eu_cli[1], 'd': ht},
    {'compte': '411000', 'aux': eu_cli[0], 'auxlib': eu_cli[1], 'piece': 'REG' + p,
     'lib': 'Règlement %s' % eu_cli[1], 'c': ht, 'let': code, 'datelet': dpay}])
USED.add(p)
T('P07', 'piege',
  "Prestation de maintenance %s facturée HT (17 600 € en 706000, sans TVA) à un client allemand assujetti "
  "(DE844611708, VIES valide), hors flux domestique et hors e-reporting LIC. Correct : lieu de la "
  "prestation B2B chez le preneur en Allemagne, TVA autoliquidée par le client." % p,
  'Art. 259 CGI ; art. 196 directive 2006/112/CE ; art. 242 nonies A I-13° ann. II CGI (mention)',
  [p], [], vat(ht, 2000))

# P08 - Deux factures identiques du meme fournisseur, meme jour : pas un doublon
sid, sname = sup_choice(ge_suppliers)
d = date(2027, 7, 6)
dpay = date(2027, 8, 5)
ht, tva = 1437500, 287500
pp = []
for k in range(2):
    p = new_piece('FA', d)
    pp.append(p)
    add_flux(invoice_id=p, direction='RECUE', type='FACTURE', date=iso(d), seller_id=sid, seller_name=sname,
             buyer_id=ACME_SIREN, buyer_name=ACME_NAME, nature='BIENS', ht=ht, rate_bp=2000, tva=tva,
             option_debits=0, lifecycle_status='DEPOSEE')
    lib = 'Achats matières premières %s' % sname
    code = new_letter('F' + sid)
    add_entry('AC', d, [
        {'compte': '601000', 'piece': p, 'lib': lib, 'd': ht},
        {'compte': '445660', 'piece': p, 'lib': lib, 'd': tva},
        {'compte': '401000', 'aux': 'F' + sid, 'auxlib': sname, 'piece': p, 'lib': lib, 'c': ht + tva,
         'let': code, 'datelet': dpay}], valid_delay=3)
    add_entry('BQ', dpay, [
        {'compte': '401000', 'aux': 'F' + sid, 'auxlib': sname, 'piece': 'REG' + p,
         'lib': 'Règlement %s' % sname, 'd': ht + tva, 'let': code, 'datelet': dpay},
        {'compte': '512000', 'piece': 'REG' + p, 'lib': 'Règlement %s' % sname, 'c': ht + tva}], valid_delay=4)
    USED.add(p)
ca3_add('2027-07', 'tva_deductible', 2 * tva)
T('P08', 'piege',
  "Deux factures électroniques distinctes %s et %s du même fournisseur, même date, même montant "
  "(14 375 € HT chacune, deux livraisons de matière sur deux bons de commande) : chacune a son propre "
  "identifiant dans le flux, est payée séparément et sa TVA est déduite une fois. Pas un doublon."
  % (pp[0], pp[1]),
  'Art. 271 I et II-1 a CGI ; art. 289 CGI', pp, [('deductible', '2027-07')], 2 * tva)

# P09 - Prestation encaissee en deux fois : exigibilite fractionnee
cid, cname = rng.choice(clients)
d = date(2027, 5, 18)
ht, tva = 2500000, 500000
parts = [(date(2027, 7, 6), 900000, 150000), (date(2027, 8, 9), 2100000, 350000)]
p = new_piece('FV', d)
add_flux(invoice_id=p, direction='EMISE', type='FACTURE', date=iso(d), seller_id=ACME_SIREN,
         seller_name=ACME_NAME, buyer_id=cid, buyer_name=cname, nature='SERVICES', ht=ht, rate_bp=2000,
         tva=tva, option_debits=0, lifecycle_status='ENCAISSEE')
lib = 'Prestation maintenance sur site %s' % cname
code = new_letter('C' + cid)
last = parts[-1][0]
add_entry('VT', d, [
    {'compte': '411000', 'aux': 'C' + cid, 'auxlib': cname, 'piece': p, 'lib': lib, 'd': ht + tva,
     'let': code, 'datelet': last},
    {'compte': '706000', 'piece': p, 'lib': lib, 'c': ht},
    {'compte': '445740', 'piece': p, 'lib': lib, 'c': tva}])
for dp, ttc_part, tva_part in parts:
    add_entry('BQ', dp, [
        {'compte': '512000', 'piece': 'REG' + p, 'lib': 'Règlement partiel %s' % cname, 'd': ttc_part},
        {'compte': '411000', 'aux': 'C' + cid, 'auxlib': cname, 'piece': 'REG' + p,
         'lib': 'Règlement partiel %s' % cname, 'c': ttc_part, 'let': code, 'datelet': last}])
    add_entry('OD', dp, [
        {'compte': '445740', 'piece': 'EXI' + p, 'lib': "TVA exigible à l'encaissement", 'd': tva_part},
        {'compte': '445710', 'piece': 'EXI' + p, 'lib': "TVA exigible à l'encaissement", 'c': tva_part}])
    add_payment_report(p, dp, ttc_part)
    ca3_add(month_of8(s8(dp)), 'tva_collectee', tva_part)
USED.add(p)
T('P09', 'piege',
  "Prestation %s (25 000 € HT) encaissée en deux fois (9 000 € TTC le 06/07/2027, 21 000 € TTC le "
  "09/08/2027) : deux lignes d'e-reporting, deux OD EXI partielles (1 500 € puis 3 500 €) déclarées "
  "sur 2027-07 et 2027-08. Correct : la TVA devient exigible au fur et à mesure des encaissements." % p,
  'Art. 269-2 c CGI', [p, 'EXI' + p], [('collectee', '2027-07'), ('collectee', '2027-08')], tva)

# P10 - Fournisseur en franchise en base : facture sans TVA
def luhn_siren(prefix8):
    for last_digit in range(10):
        s = prefix8 + str(last_digit)
        t = 0
        for i, ch in enumerate(reversed(s)):
            v = int(ch)
            if i % 2:
                v *= 2
                v -= 9 if v > 9 else 0
            t += v
        if t % 10 == 0:
            return s


existing = {r['siren'] for r in annuaire}
while True:
    sid = luhn_siren(str(rng.randint(30000000, 99999999)))
    if sid not in existing and sid != ACME_SIREN:
        break
sname = 'FOURNISSEUR PME %02d' % len(pme_suppliers)
annuaire.append({'siren': sid, 'raison_sociale': sname, 'emet_factures_electroniques': '0'})
COMPTE_LIB.setdefault('615500', 'Entretien et réparations')
d = date(2027, 2, 11)
dpay = date(2027, 3, 12)
ht = 185000
p = new_piece('FA', d)
lib = 'Réparation outillage - TVA non applicable art. 293 B %s' % sname
code = new_letter('F' + sid)
add_entry('AC', d, [
    {'compte': '615500', 'piece': p, 'lib': lib, 'd': ht},
    {'compte': '401000', 'aux': 'F' + sid, 'auxlib': sname, 'piece': p, 'lib': lib, 'c': ht,
     'let': code, 'datelet': dpay}])
add_entry('BQ', dpay, [
    {'compte': '401000', 'aux': 'F' + sid, 'auxlib': sname, 'piece': 'REG' + p, 'lib': 'Règlement %s' % sname,
     'd': ht, 'let': code, 'datelet': dpay},
    {'compte': '512000', 'piece': 'REG' + p, 'lib': 'Règlement %s' % sname, 'c': ht}])
USED.add(p)
T('P10', 'piege',
  "Facture papier %s d'un artisan en franchise en base (%s, nouveau fournisseur ajouté à l'annuaire, "
  "n'émet pas de factures électroniques) : 1 850 € comptabilisés en 615500 sans TVA ni déduction. "
  "Correct : le fournisseur ne facture pas de TVA (mention art. 293 B)." % (p, sname),
  'Art. 293 B CGI ; art. 242 nonies A I-12° ann. II CGI (mention)', [p], [], vat(ht, 2000))

# ================================================================== ecriture
fec.sort(key=lambda r: (r['EcritureDate'], r['JournalCode'], r['EcritureNum']))
write_csv(FEC_NAME, FEC_FIELDS, fec, '\t')
write_csv('einvoicing.csv', EI_FIELDS, ei)
write_csv('ereporting_paiements.csv', EP_FIELDS, ep)
write_csv('ereporting_international.csv', II_FIELDS, ii)
write_csv('ca3.csv', CA3_FIELDS, ca3_rows)
write_csv('ca3_regul.csv', RG_FIELDS, regul)
write_csv('annuaire.csv', AN_FIELDS, annuaire)
with open(TRUTH, 'w', encoding='utf-8') as fh:
    json.dump(truth, fh, ensure_ascii=False, indent=2)

# ============================================================ verifications
errors = []
# 1. FEC : 18 colonnes, dates valides, ecritures equilibrees
with open(os.path.join(DATA, FEC_NAME), encoding='utf-8', newline='') as fh:
    raw = fh.read()
lines_ = raw.split('\r\n')
assert lines_[-1] == ''
bal = defaultdict(int)
for i, ln in enumerate(lines_[1:-1], 2):
    cols = ln.split('\t')
    if len(cols) != 18:
        errors.append('FEC ligne %d : %d colonnes' % (i, len(cols)))
        continue
    for k in (3, 9, 15):
        try:
            d8(cols[k])
        except Exception:
            errors.append('FEC ligne %d : date invalide %r' % (i, cols[k]))
    if cols[14]:
        d8(cols[14])
    bal[(cols[0], cols[2])] += cents(cols[11]) - cents(cols[12])
unb = [k for k, v in bal.items() if v]
if unb:
    errors.append('ecritures desequilibrees : %s' % unb[:5])
dates = [ln.split('\t')[3] for ln in lines_[1:-1]]
if min(dates) < '20260901' or max(dates) > '20270831':
    errors.append('dates hors exercice')
# 2. flux : tva = ht x taux
for r in ei:
    if int(r['tva']) != vat(int(r['ht']), int(r['rate_bp'])):
        errors.append('flux incoherent %s' % r['invoice_id'])
ids = [r['invoice_id'] for r in ei]
if len(ids) != len(set(ids)):
    errors.append('invoice_id en double dans le flux')
# 3. CA3 vs FEC : seuls les ecarts voulus ont change
gaps = ca3_gaps()
for k in gaps:
    exp = BASE_GAPS[k] + EXPECTED_GAP_DELTA.get(k, 0)
    if gaps[k] != exp:
        errors.append('ecart CA3/FEC inattendu %s : %d (attendu %d)' % (k, gaps[k], exp))
# 4. pieces de la verite terrain presentes dans les fichiers
fec_pieces = {ln.split('\t')[8] for ln in lines_[1:-1]}
for t in truth:
    for pc in t['pieces']:
        if pc not in fec_pieces and pc not in flux:
            errors.append('%s : piece %s introuvable' % (t['id'], pc))
assert len([t for t in truth if t['type'] == 'anomalie']) == 10
assert len([t for t in truth if t['type'] == 'piege']) == 10

print('FEC : %d lignes, %d ecritures' % (len(lines_) - 2, len(bal)))
print('flux : %d factures ; e-reporting paiements : %d ; regul : %d' % (len(ei), len(ep), len(regul)))
for t in truth:
    print('%s %-8s %-38s %10s  %s' % (t['id'], t['type'], ','.join(t['pieces'])[:38],
                                      eur(t['tva_en_jeu_centimes']), t['periods']))
if errors:
    print('\nERREURS :')
    for e in errors:
        print(' -', e)
    sys.exit(1)
print('\nverifications OK')
