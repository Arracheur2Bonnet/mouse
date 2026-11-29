import sqlite3, sys
from collections import Counter
c = sqlite3.connect(sys.argv[1]); seq = c.execute("select max(id_trait) from suivi_alim").fetchone()[0]
types = dict(c.execute("select id_type,fixe_log from log_type"))
fix = lambda s: s.encode("latin-1", "replace").decode("utf-8", "replace") if isinstance(s, str) else s
cnt = Counter(r[0] for r in c.execute("select type_log from log_alim where id_trait=?", (seq,)))
print("compte par type :", dict(cnt))
for t, tx, v1, v2 in c.execute("select type_log,texte_log,val1,val2 from log_alim where id_trait=? and type_log in ('E','A','O') limit 12", (seq,)):
    print(" ", t, "|", str(types.get(tx, tx))[:140], "|", v1, "|", v2)
for tx, v1 in c.execute("select texte_log,val1 from log_alim where id_trait=? and type_log='I' and (texte_log in (select id_type from log_type where fixe_log like 'Nb lignes%' or fixe_log like 'Cumul%'))", (seq,)):
    print(" ", str(types.get(tx))[:30], v1)
