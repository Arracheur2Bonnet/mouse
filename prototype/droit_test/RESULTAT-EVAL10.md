### Mini-évaluation sur 10 règles fiscales réelles (cas gelés avant la génération)

**Protocole** (`droit_test/eval10/`)
1. L'équipe résume 10 règles à partir des sources primaires vérifiées (`ENONCES.md`) :
   - amendes de facturation électronique et d'e-reporting (CGI 1737 III et V, 1788 D) ;
   - exigibilité des services (269-2 c) ;
   - délai d'imputation (ann. II art. 208) ;
   - seuil des cadeaux (73 € TTC) ;
   - intérêt de retard et ses réductions (1727, 1727 V, LPF L.62) ;
   - amende d'autoliquidation (1788 A-4) ;
   - exonération des LIC (262 ter I) ;
   - amende FEC (1729 D).
2. L'équipe écrit **44 cas attendus** et les **gèle par empreinte SHA-256** avant toute génération (`GEL-CAS.txt`, 29/11/2026 13:02 UTC).
3. Un agent LLM (Claude), qui n'a vu que les énoncés, écrit les 10 fonctions **en environ 1 minute**.

**Résultat** : **10 règles sur 10 entièrement correctes, 44 cas sur 44** (`python cas_attendus.py proposition/regles.py`). Aucune règle à modifier ni à rejeter.

**Incertitudes signalées par l'IA elle-même** (pertinentes, à trancher par l'avocat) :
- option pour les débits en cas d'acompte encaissé avant la facture ;
- cumul de la réduction de l'art. 1727 V et de celle de L.62 ;
- plafonds par année civile quand les factures relèvent de plusieurs années.

**Limites, à lire avec le résultat**
- Les énoncés ont été **résumés par l'équipe** à partir des textes : une partie de l'interprétation était déjà faite. Ces règles sont aussi surtout arithmétiques.
- Le cas de l'art. 269-2 d (§ précédent), où l'IA partait du texte lui-même et produisait un test sur les données, est plus exigeant.
- Le jugement d'exactitude repose sur des cas écrits par l'équipe, **pas par un avocat**.
- Critère de sortie du POC : 10 textes **bruts**, cas écrits par l'avocat responsable, double signature.
