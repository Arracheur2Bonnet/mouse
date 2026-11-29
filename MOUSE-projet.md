# MOUSE — document de travail (fond du projet)

> KPMG Hackathon · Topic 02 · KPMG Lawyers · Équipe 01
> Tagline : *Audit-ready by design.*
> Version 5.4 : prototype réel, jeux en aveugle, chaîne droit → test exercée sur 11 règles réelles, flux UBL validé EN 16931, FEC validé par le testeur officiel de la DGFiP, libellés indépendants, business case recalculé, sources primaires vérifiées.

**En 30 secondes**
- **Quoi** : un module de KPMG Digital Gateway qui relit en continu les données TVA d'une entreprise (flux de facturation électronique, CA3, FEC) comme l'administration les lira, et transforme chaque écart en régularisation signée par un avocat.
- **Nouveau** : la chaîne « droit → test exécutable », la CA3 miroir, Mouse Dossier.
- **Garde-fous** :
  - aucune donnée client pour entraîner ;
  - aucune probabilité de contrôle ;
  - toute qualification par un avocat ;
  - entités d'intérêt public auditées par KPMG exclues.
- **Valeur** : TVA récupérée, exposition close, temps gagné.
- **Offre** : Check 10–15 k€ · Readiness 15–70 k€/an.
- **Preuve** : un prototype réel tourne sur les données fictives d'Acme (14 618 lignes de FEC, 2 609 factures). Sur le jeu de référence, il trouve 15 anomalies sur 15, avec 0 fausse alerte ; la revue classique FEC ↔ CA3 en rate 7. **En aveugle** (anomalies conçues par un agent IA indépendant, moteur gelé), le V0.1 en trouve **9 sur 12, avec une précision de 82 %** (§9).

**Pièces jointes**

| Pièce | Fichier |
|---|---|
| Prototype et rapport d'évaluation (traçabilité, comparaison avec la revue classique, ablations, robustesse, jeu en aveugle) | `prototype/` · `prototype/out/RAPPORT.md` |
| Contrat de données | `prototype/CONTRAT-DE-DONNEES.md` |
| 8 fiches de la Bibliothèque de tests TVA | `bibliotheque/FICHES-TVA.md` |
| Business case calculé (ROI d'Acme, compte de résultat sur 3 ans, build, point mort, sensibilité, marché) | `business/BUSINESS-CASE.md` |
| Fiches ajoutées en V0.1 (doublons, avoirs reçus, prestations UE) | `bibliotheque/FICHES-TVA-V01.md` |
| Sources primaires vérifiées ; table CIBS | `revue/SOURCES-VERIFIEES.md` · `revue/CIBS-CONCORDANCE.md` |
| System card | `annexes/SYSTEM-CARD.md` |
| Intégration Digital Gateway (existant / à construire) | `annexes/INTEGRATION-DIGITAL-GATEWAY.md` |
| Annexe pitch (team sheet, script, storyboard, questions-réponses) | `annexes/PITCH.md` |

**Comment utiliser ce doc.** ✅ décidé · ⚠️ ouvert · 🔎 à vérifier. Chantiers ouverts : [§17](#17-chantiers-ouverts-et-faits-à-vérifier).

---

## 1. L'idée

✅ *« Mouse continuously checks a company's VAT data the way the tax authority will read it — e-invoicing flows, VAT returns and the accounting file — and turns each gap into a lawyer-signed remediation. »*

Mouse relit les données TVA d'une entreprise comme l'administration les lira :
- les flux de facturation électronique et d'e-reporting, chaque jour ;
- les déclarations de TVA, à chaque période ;
- le FEC, sur l'exercice.

Il signale chaque écart, le rattache au texte applicable et le transforme, avec un avocat KPMG, en plan de régularisation.

**Anticipate · Explain · Fix.**

✅ **Ce que Mouse n'est pas.**
- Il ne reconstitue pas l'algorithme de ciblage de l'administration (CFVR).
- Il ne prédit pas si une entreprise sera contrôlée.
- Il applique des tests de cohérence écrits par les avocats KPMG.
- Son but est la mise en conformité et la préparation, jamais l'évitement du contrôle.
- Il s'inscrit dans la **relation de confiance** voulue par l'administration : droit à l'erreur (loi ESSOC), accompagnement fiscal, examen de conformité fiscale.

✅ **Où il vit.**
- Mouse est un **module de KPMG Digital Gateway**, porté par l'équipe Indirect Tax & Tax Transformation de KPMG Avocats.
- Il part des analyses de données TVA que l'équipe réalise aujourd'hui en mission, ponctuellement et dossier par dossier. Il **les rend exécutables en continu, sur les flux de facturation électronique, chez tous les clients concernés**.
- C'est une offre nommée et tarifée (§10).

---

## 2. Le problème

- La TVA passe d'un impôt déclaratif à un impôt **piloté par les systèmes et contrôlé en quasi temps réel**, avec à terme une déclaration pré-remplie. L'administration reçoit les flux en continu ; l'entreprise ne les relit pas avec le même regard.
- Les équipes fiscales sont petites face à la masse de règles : CGI, BOFiP, jurisprudence, et la **recodification de la TVA dans le CIBS au 1er janvier 2027** (ordonnance n° 2025-1247).
- La revue pré-contrôle (revue FEC, rapprochements TVA) est une **mission ponctuelle et manuelle**, souvent déclenchée quand l'avis de vérification est déjà arrivé.
- Conséquence : rappels de droits, intérêts de retard, amendes, et des semaines d'urgence pour reconstituer des justificatifs.

---

## 3. L'insight

- En 2024, **56 % des contrôles fiscaux des entreprises ont été programmés à partir de l'IA et du data-mining** (52 % en 2022), au-dessus de la cible de 50 % (DGFiP, rapport annuel de performances 2024, programme 156).
- Ce que l'administration voit de l'entreprise :
  - **les déclarations** : CA3, état récapitulatif des livraisons intracommunautaires ;
  - **depuis le 1er septembre 2026, les flux de facturation électronique et d'e-reporting**. La réception est obligatoire pour toutes les entreprises. L'émission et l'e-reporting le sont pour les grandes entreprises et les ETI. Les PME et micro-entreprises suivent au 1er septembre 2027 (décret 2024-266, art. 2 ; arrêté du 27 juillet 2026).
  - **le FEC**, qui n'est pas transmis en continu : il est remis dès le début des opérations de contrôle, et l'administration peut aussitôt le trier et le recalculer (LPF art. L.47 A ; 15 jours en examen de comptabilité, art. L.47 AA).
- **L'insight** : l'entreprise n'a pas besoin de deviner l'algorithme. Elle peut :
  - **recalculer ce que l'administration peut recalculer à partir de ses flux** ;
  - le rapprocher de ce qu'elle a déclaré et comptabilisé ;
  - lancer sur son FEC les tests que le vérificateur lancera le premier jour.

---

## 4. La solution

| | Ce que fait Mouse | Ce que voit le client |
|---|---|---|
| **Anticipate** | Exécute en continu les tests de cohérence (§8), dont la CA3 miroir | Les **écarts de données**, chacun avec son **montant d'écart** (par ex. « TVA déductible : CA3 − FEC = 182 k€ »), **sans qualification juridique** |
| **Explain** | Rattache chaque écart à sa base légale **datée** : texte en vigueur au fait générateur, correspondance CGI ↔ CIBS, BOFiP, jurisprudence | Dans la **consultation validée par l'avocat** : qualification, **exposition** (droits, intérêts, amendes éventuelles, avec une fourchette selon les hypothèses de qualification), citations, périmètre non couvert, version des règles |
| **Fix** | Propose une voie de régularisation prévue par la loi (§14) et un projet de documentation, validés par un avocat | **Indice de préparation 0–100** (part pondérée des écarts régularisés, documentés ou contestés ; sa fourchette reflète la sensibilité aux pondérations), plan, échéances, responsables |

✅ **La CA3 miroir**
- À partir des flux de facturation électronique et d'e-reporting, Mouse reconstitue la déclaration de TVA que l'administration peut recalculer de son côté. Il la rapproche de la **CA3 déposée** et du **FEC**. Chaque écart entre ces trois termes devient un constat.
- **Elle applique les règles d'exigibilité.** Pour les livraisons de biens, la TVA est exigible à la livraison. Pour les prestations de services, elle l'est à l'encaissement, sauf option pour les débits (CGI art. 269-2 a et c ; CIBS art. L. 214-2, L. 214-6 et L. 214-9 à partir de 2027). Pour les services, Mouse s'appuie donc sur les **données de paiement** de l'e-reporting et sur le statut de cycle de vie « encaissée » transmis par la plateforme. 🔎 Pour la TVA déductible sur services, il s'appuie sur les paiements constatés dans le FEC (comptes fournisseurs lettrés) et sur la mention « option pour le paiement d'après les débits » portée sur la facture. Sans ces données, l'écart est marqué « exigibilité non vérifiable » et n'est pas publié comme anomalie.
- **Couverture affichée.** Pour chaque période, Mouse affiche la part des achats et des ventes couverte par des flux électroniques. Jusqu'au 1er septembre 2027, une partie des achats auprès de PME reste hors flux. Le test « écriture d'achat sans facture électronique » est alors limité aux fournisseurs qui émettent déjà électroniquement, pour éviter les faux positifs.
- C'est la manière concrète de « voir ses données comme l'administration les voit », sans deviner son algorithme. C'est aussi la préparation directe à la future déclaration pré-remplie.

✅ **Ce que Mouse n'affiche jamais**
- Une probabilité d'être contrôlé. Le taux de contrôle publié pour la catégorie d'entreprise apparaît seulement comme contexte.
- « Risque faible » ou « conforme ». Mouse affiche les tests réalisés, leurs résultats et ce qui n'est pas couvert.
- Une exposition fiscale calculée automatiquement. Chiffrer des droits, c'est déjà qualifier l'écart : cela relève de la consultation de l'avocat.

✅ **Mouse Dossier**
- À réception d'un avis de vérification, Mouse génère en un clic le dossier de départ :
  - FEC contrôlé au format de l'art. A.47 A-1 LPF ;
  - rapprochements flux ↔ CA3 ↔ FEC ;
  - écarts et leur statut ;
  - pièces justificatives indexées ;
  - références des consultations rendues.
- Il prépare aussi une demande de remboursement de crédit de TVA, qui déclenche souvent un examen.
- **C'est un document de travail interne.** Rien n'est transmis automatiquement au vérificateur : l'avocat qui assiste le client (mission séparée) choisit ce qui est communiqué.

**Exemple (fictif, « Acme Industrie SAS », ETI, exercice du 01/09/2026 au 31/08/2027, premier exercice sous facturation électronique).** Les montants ci-dessous sont **calculés par le prototype** (§9).

| Écart constaté (ce que voit le client) | Ce que la consultation devra qualifier | Base |
|---|---|---|
| TVA déductible de février 2027 : la CA3 dépasse le FEC et les flux de 182 000 € | Décalage d'exigibilité (intérêts seulement), ou droits définitifs (avoir reçu non régularisé, déduction sans facture, TVA non déductible) | Période 2027 : **CIBS art. L. 221-2 et L. 222-2** (ex-CGI art. 271 II-1 et I-2, table de concordance officielle ; `revue/CIBS-CONCORDANCE.md`) |
| 2,1 M€ d'acquisitions intracommunautaires de biens non autoliquidées | TVA neutre si elle était déductible, mais **amende de 5 % de la TVA non autoliquidée** (environ 21 k€) | CGI art. 256 bis (périodes 2026) ; CIBS art. L. 211-5 (périodes 2027) ; amende CGI art. 1788 A-4 (5 % de la TVA déductible non autoliquidée ; reste au CGI) |
| 40 écritures de TVA collectée de juin 2027 (150 026 €) passées après le dépôt de la CA3 et non reprises en régularisation | Cohérence entre comptabilité et déclaration ; caractère probant de la comptabilité | C. com. art. L.123-12 et suivants 🔎 |
| Factures reçues sur la plateforme en avril et mai 2027 sans écriture d'achat (TVA de 2 960 € et 2 697 €) | Déduction oubliée (en faveur du client) ou opération non enregistrée | Flux e-invoicing ↔ FEC |
| Ajustements de prix de transfert de fin d'exercice sans traitement TVA ni base contractuelle (*non couvert par le prototype V0*) | Un ajustement peut rémunérer une prestation de services taxable ; la déduction suppose de prouver la réalité des services | CJUE, 4 sept. 2025, Arcomet Towercranes, C-726/23 |

Indice de préparation : *illustratif, non calculé en V0* (par ex. 38/100, sensibilité aux pondérations 31–45).

---

## 5. L'actif : la Bibliothèque de tests TVA de KPMG Avocats

✅ C'est l'actif central du projet, et ce qui distingue Mouse d'un outil d'éditeur. Un éditeur peut copier une interface, pas la pratique du contrôle fiscal d'une équipe d'avocats.

✅ **La chaîne « droit → test exécutable »**
1. Un texte paraît : loi de finances, mise à jour du BOFiP, décision de justice. La veille quotidienne (BOFiP, Légifrance, Judilibre, justice administrative, DGFiP, CNIL) le repère.
2. L'IA (DG GenAI) propose :
   - la fiche concernée et la modification de la règle ;
   - le test exécutable (requête sur flux, CA3, FEC) ;
   - des cas de test synthétiques.
3. **Double signature** :
   - l'**avocat responsable** valide la règle et sa base légale ;
   - un membre de l'équipe **Data Analytics** valide le code du test (revue de code, cas synthétiques passés, non-régression).
4. **Déploiement progressif** : d'abord en mode observation chez les abonnés exposés, puis publication des écarts une fois le taux de rejet contrôlé.

**Une heure d'avocat devient un contrôle appliqué en continu à des centaines d'entités.** La connaissance n'est plus livrée une fois dans un mémo : elle s'exécute, elle est versionnée et elle se mesure. C'est la réponse de Mouse à la question du brief.

✅ **Exercée une fois sur un texte réel** (`prototype/droit_test/`) : à partir du seul texte de l'art. 269-2 d (exigibilité des AIC, CIBS art. L. 214-3) et du contrat de données, l'IA a produit en **2 min 12 s** une fiche, un test exécutable et 12 cas unitaires. Le code a été accepté sans modification **par l'équipe projet** (la double signature avocat + data analyst reste à faire). Exécuté sur les données :
- il retrouve exactement l'anomalie A09 du jeu de référence ;
- il détecte **au montant exact** l'anomalie C01 du jeu en aveugle n°2, que le moteur V0.1 ne signalait qu'avec un montant faussé ;
- **il ne se trompe pas** sur le piège qui produisait une fausse alerte du V0.1.

Les trois incertitudes juridiques que l'IA a elle-même signalées restent à trancher par l'avocat.

✅ **Puis sur 10 règles réelles, avec des cas gelés avant la génération** (amendes e-invoicing et e-reporting, exigibilité des services, délai de l'art. 208, seuil des cadeaux, intérêt de retard et ses réductions, amende d'autoliquidation, LIC, amende FEC) : **10 règles sur 10 et 44 cas sur 44 réussis**, code écrit en environ 1 minute. L'IA a signalé d'elle-même des questions de fond à trancher par l'avocat (par exemple le cumul de la réduction de l'intérêt de retard de l'art. 1727 V et de celle de l'art. L.62, ou l'application des plafonds d'amende par année civile).

Limites : énoncés résumés par l'équipe, règles surtout arithmétiques, cas écrits par l'équipe et non par un avocat. Critère de sortie du POC : 10 textes bruts, cas écrits par l'avocat, double signature.

**Une fiche par test**, structurée et versionnée :
- indicateur et seuils ;
- base légale datée (CGI / CIBS, LPF), BOFiP, jurisprudence ;
- rectification type et voie de régularisation ;
- modèle de note de documentation.

Un avocat est responsable par impôt. Les fiches sont revues à chaque loi de finances et à chaque mise à jour majeure du BOFiP.

**Sources internes**, sans aucune donnée de dossier client :
- les tests et scripts d'analyse TVA de l'équipe, **nettoyés de tout paramètre propre à un client** avant d'entrer dans la Bibliothèque (🔎 inventaire avec l'équipe Data Analytics) ;
- les modèles de consultation, de rescrit et de notes ;
- les publications et formations de l'équipe ;
- les contenus TVA du réseau KPMG.

**Provenance de chaque règle** : un texte, la doctrine, la jurisprudence ou la pratique générale des avocats, jamais un dossier client. Chaque version est signée par un associé.

**Retour d'expérience** : les validations et rejets de l'avocat ne servent que comme **métriques agrégées par test** (taux de rejet, temps de revue). Un test trop souvent rejeté est révisé. Aucun modèle n'apprend de ces décisions.

✅ **Trois briques, plusieurs offres.** La Bibliothèque, le moteur et l'écran avocat produisent :
- **Mouse Check** ;
- **Mouse Readiness** ;
- **Check M&A** ;
- **Mouse Dossier** ;
- un **outil interne** : les missions existantes de l'équipe tournent sur le même moteur, plus vite.

**Extensions**
- **Par impôt** : prix de transfert, IS, Pilier 2 / CbCR.
- **Legal, sur les mêmes flux** : les données de facturation électronique permettent aussi de tester les **délais de paiement** (C. com. art. L.441-10 ; amende administrative jusqu'à 2 M€ pour une personne morale, art. L.441-16) et les **mentions obligatoires des factures** (art. L.441-9 🔎). Même Bibliothèque, même chaîne, avec des fiches rédigées par l'équipe droit des affaires : l'architecture sert le *Tax & Legal*.
- **Réseau** : la facturation électronique obligatoire se généralise en Europe (ViDA, Pologne, Belgique, Allemagne… 🔎). Chaque cabinet KPMG peut écrire la Bibliothèque de son pays sur le même moteur. La France sert de **pays pilote**.

---

## 6. Les données — ✅ décision ferme

**Règle : ce qui alimente les règles et le corpus est public ou acheté. Les données de l'abonné servent uniquement à l'analyser, lui.**
KPMG Avocats s'interdit d'utiliser les données de ses clients pour entraîner des modèles. La mise en commun entre abonnés est également exclue par le secret professionnel.

| | Source | Usage | Conditions |
|---|---|---|---|
| ✅ | **Textes, doctrine, jurisprudence** : Légifrance (API PISTE), BOFiP (historique), Judilibre, **open data de la justice administrative** (CE, CAA, TA, compétents pour la TVA et l'IS), bases sous licence | Corpus du RAG, fiches | Textes officiels : domaine public, Licence Ouverte. Bases privées : licence + clauses TDM (directive 2019/790) |
| ✅ | **Open data** DGFiP, INSEE (ESANE par code NAF) | Contexte sectoriel | Licence Ouverte 2.0 |
| ✅ | **CbCR public** (directive UE 2021/2101) | Extension prix de transfert | Groupes de plus de 750 M€ de CA |
| ✅ | **Données privées achetées** : comptes annuels, registres | Ratios de pairs | Licence qui **autorise cet usage** 🔎 |
| ✅ | **Savoir interne KPMG** (§5) | Fiches | Aucune donnée de dossier client |
| ⛔ | **Dossiers clients KPMG** | Aucun | Exclus par principe |
| ⛔ entraînement / ✅ analyse | **Données de l'abonné** : flux e-invoicing et e-reporting, CA3, FEC, données douanières, conventions intra-groupe | Analyse de cet abonné uniquement, dans sa partition | Jamais mises en commun ; conservation limitée à la mission ; Mouse n'est pas un système d'archivage (obligation de conservation de 10 ans du client) 🔎 |

✅ **Pas de comparaison des données de TVA aux pairs.** Elles relèvent du secret fiscal et ne sont disponibles nulle part. Les comparaisons se limitent aux ratios publics.

---

## 7. Fonctionnement : une chaîne de contrôle, avec l'IA à sa juste place

```
Flux e-invoicing / e-reporting · CA3 · FEC · données douanières · conventions intra-groupe
   │
   ▼
[1] Ingestion et qualité ── déterministe
[2] Rapprochements et tests (dont CA3 miroir) ── déterministe, Bibliothèque
[3] IA là où elle apporte quelque chose ── libellés, contrats, sources, rédaction
[4] Revue avocat ── toute qualification fiscale
[5] Restitution dans Digital Gateway ── écarts, consultation, indice, plan, statut, Dossier
```

1. **Ingestion et qualité** (déterministe) :
   - flux de facturation électronique et d'e-reporting, en export quotidien ou hebdomadaire depuis la plateforme agréée du client. Formats Factur-X, UBL et CII, statuts de cycle de vie, données de paiement ; connecteur Digital Gateway 🔎 ;
   - CA3 et état récapitulatif, à chaque période ;
   - FEC (art. A.47 A-1 LPF), sur l'exercice ;
   - contrôle de format et de complétude.
2. **Rapprochements et tests** (déterministe) : CA3 miroir, historique N / N-1 / N-2, fiches de la Bibliothèque (§8).
3. **IA générative, seulement pour ce qui est hétérogène** (DG GenAI, Claude dans Digital Gateway) :
   - **lecture des libellés d'écritures**, pour repérer la TVA non récupérable (cadeaux au-delà du seuil, véhicules de tourisme, logement, CGI ann. II art. 206 IV) ;
   - **lecture des conventions intra-groupe** avec **Contract AI**, pour le test TVA × prix de transfert ;
   - **RAG juridique daté** : texte en vigueur au fait générateur (CGI ↔ CIBS, BOFiP daté, opposabilité de la doctrine selon LPF art. L.80 A), avec vérification automatique que le passage cité soutient la règle. Pas de citation, pas de réponse ;
   - **projets** de note de documentation, de rescrit ou de mémo de régularisation, et préparation à l'entretien avec le vérificateur. **Tout fait mentionné renvoie à une pièce existante** ; sinon le projet l'indique comme « pièce manquante » et ne la remplace jamais par une hypothèse rédigée.
4. **Revue avocat**, selon la matrice ci-dessous, avec :
   - une revue trimestrielle complète ;
   - une escalade sous 10 jours ouvrés au-dessus d'un seuil de montant.
   Fondement : périmètre réservé de la consultation juridique (loi 71-1130, art. 54 et suivants), responsabilité de l'avocat, supervision humaine (AI Act art. 14) appliquée volontairement.
5. **Restitution dans Digital Gateway** : écarts, consultations, indice, plan, échéances, statut par écart (§14), Mouse Dossier.

✅ **Matrice d'autonomie**

| Action | Qui | Autonomie | Rend la main quand |
|---|---|---|---|
| Ingestion, format, rapprochements | Code déterministe | Totale | Fichier rejeté ou incomplet |
| Publication d'un écart de données | Moteur | Totale, sans qualification | Au-dessus du seuil : escalade avocat ; exigibilité non vérifiable : pas de publication |
| Classement des libellés | LLM | Propose | Confiance faible : file de revue |
| Lecture des contrats | Contract AI | Propose | Clause ambiguë : avocat |
| Recherche et vérification des sources | LLM + contrôle automatique des citations | Propose | Passage non concordant : abstention |
| Nouveau test issu de la veille | LLM | Propose | Toujours : double signature avocat + Data Analytics |
| Projets de documents | LLM | Brouillon dans l'espace avocat | Jamais livrés sans signature |
| Qualification fiscale, exposition, voie de régularisation | Avocat | — | Toujours humain |
| Statut de chaque écart | Client, sur conseil | — | Délai dépassé : relance |

✅ **Socle technique existant.** Mouse réutilise :
- Digital Gateway (Azure, DG GenAI / Claude, Contract AI) ;
- le cadre KPMG Trusted AI ;
- la gestion des accès clients.

Il ajoute trois briques : le moteur de tests TVA, la Bibliothèque, l'écran de revue avocat. 🔎 Inventorier ce que Digital Gateway fait déjà, pour l'orchestrer plutôt que le refaire.

**Sécurité et secret professionnel**
- Les fichiers bruts sont traités uniquement par du code déterministe, dans la partition du client.
- Le modèle de langage ne reçoit que des agrégats et des extraits **pseudonymisés**, y compris dans les libellés.
- Fournisseur du modèle : contrat **zéro rétention et aucun entraînement** 🔎. La règle « jamais d'entraînement sur les données client » couvre toute la chaîne de sous-traitance.
- Chiffrement, clés par client, journaux d'accès inaltérables, suppression vérifiable en fin de mission.

---

## 8. Méthode et validation

✅ **Mouse est un système expert mesurable, pas un modèle supervisé.** Personne ne sait quelles entreprises ont été contrôlées : il n'existe pas de labels.

**Trois familles de tests, selon la donnée réellement disponible**

1. **Cohérence interne** (données de l'abonné seulement) :
   - CA3 miroir : flux ↔ CA3 ↔ FEC, avec règles d'exigibilité ;
   - factures reçues sans écriture d'achat ; écritures d'achat sans facture électronique (fournisseurs couverts) ;
   - TVA collectée vs chiffre d'affaires ; TVA déductible vs achats et mentions obligatoires des factures ;
   - **autoliquidations** :
     - acquisitions intracommunautaires de biens (CGI art. 256 bis) ;
     - services de prestataires non établis (CGI art. 283-2) ;
     - sous-traitance BTP (CGI art. 283-2 nonies) ;
     - **importations** (CGI art. 1695 II jusqu'au 31/12/2026, puis CIBS ; données douanières ↔ CA3) ;
   - livraisons intracommunautaires exonérées vers des numéros de TVA invalides au VIES (CGI art. 262 ter I) ;
   - état récapitulatif (CGI art. 289 B) ↔ CA3 et, pour contrôle, EMEBI ;
   - coefficient de déduction et régularisations annuelles des redevables partiels (CGI ann. II art. 205 et suivants) ;
   - factures émises hors plateforme agréée (50 € par facture, plafond 15 000 € par an, CGI art. 1737 III) et e-reporting manquant (500 € par transmission, plafond 15 000 € par an, CGI art. 1788 D) ; la première infraction régularisée dans les 30 jours est exonérée ;
   - écritures de TVA passées après le dépôt de la déclaration de la période et non reprises en régularisation ;
   - conformité du format FEC (défaut de présentation conforme : 5 000 € ou 10 % des droits, CGI art. 1729 D).
2. **Historique de l'abonné** (N vs N-1 et N-2) : crédits de TVA et demandes de remboursement, frais intra-groupe et ajustements de prix de transfert, marge.
3. **Pairs, uniquement sur des données publiques** : ratios INSEE ESANE, comptes annuels publiés. Ils servent au contexte, avec au plus un percentile indicatif.

**Hiérarchisation** : les pondérations sont **élicitées auprès des avocats**. Plusieurs avocats notent séparément, on agrège et on mesure leur dispersion. Les pondérations sont versionnées.

**Validation, sans aucune donnée client**
- Données synthétiques (FEC, CA3, flux) construites par l'équipe, avec **anomalies injectées et connues**, et **jeux en aveugle** conçus par des agents IA indépendants (à terme par les avocats) : rappel et précision, avec intervalles de confiance.
- **Accord inter-experts** (kappa) sur la qualification et la hiérarchie des écarts.
- **Évaluation du RAG** : jeu de 30 à 100 questions TVA avec l'article attendu. On mesure l'exactitude de la citation, la fidélité et le taux d'abstention.
- **Stabilité** d'une version des règles à l'autre.
- **Jamais de recalibrage sur l'issue des contrôles subis par les abonnés** : ce serait entraîner sur leurs données.
- Les règles évoluent par la chaîne du §5, jamais par réentraînement automatique.

---

## 9. Prototype

✅ **Deux pièces complémentaires.**
1. Un **prototype réel**, qui calcule : le moteur, la CA3 miroir et les 11 tests (8 en V0, 3 ajoutés en V0.1 après le jeu en aveugle n°1).
2. Une **démo en motion design (HTML)**, scénarisée de bout en bout, qui montre tout le parcours produit. Tous ses chiffres viennent du prototype.

**Le prototype réel** (`prototype/`, une commande par étape, résultats dans `prototype/out/RAPPORT.md`)
- **Données fictives au format réel** : FEC de 14 618 lignes (art. A.47 A-1 LPF), 2 609 factures électroniques, e-reporting (paiements et intracommunautaire), 12 CA3 avec régularisations, annuaire de couverture, VIES simulé. Le contrat de données est dans `prototype/CONTRAT-DE-DONNEES.md`.
- **15 anomalies injectées** (dont les lignes de l'exemple Acme du §4), et plus de 190 situations pièges légitimes :
  - prestations payées plus tard ;
  - factures papier de PME hors flux ;
  - écritures tardives régularisées ;
  - dépenses comptabilisées TTC ;
  - autoliquidations correctes.
- **Résultats sur le jeu de référence** :
  - **rappel 100 % et précision 100 %** (31 constats, 0 faux positif), en moins d'une seconde ;
  - la **revue classique FEC ↔ CA3**, sans les flux, **rate 7 anomalies sur 15**.
- **Ce que chaque règle évite** (ablations) :
  - sans filtre de couverture : 142 fausses alertes ;
  - sans exigibilité : 10 ;
  - sans prise en compte des régularisations : 4 ;
  - sans prise en compte du choix de déduction : 2.
- **Robustesse** : 25 jeux générés (20 graines, plus un profil prestataire de services), résultats identiques.
- **Jeux en aveugle** (la mesure qui compte) : moteur gelé (empreinte SHA-256), puis anomalies et pièges conçus par un agent IA indépendant (modèle de langage lancé dans un contexte séparé) qui n'a vu ni le code ni ce document. Notation stricte : une détection n'est créditée que si l'écart ajouté égale le montant de l'anomalie.
  - **Jeu n°1, moteur V0** : **4 anomalies sur 10** au montant exact, précision 67 %. L'analyse des échecs a donné six corrections et trois nouveaux tests (doublons, avoirs reçus sans extourne, prestations UE non autoliquidées) : c'est le **V0.1**.
  - **Jeu n°2, moteur V0.1 gelé, second agent IA indépendant** : **9 anomalies sur 12** au montant exact (75 %, IC 95 % de Wilson : 47–91 %), une autre signalée avec un montant faussé, précision **82 %** (14/17, IC 95 % : 59–94 %). Avec si peu de cas, ces intervalles sont larges, et on les montre. La robustesse sur 25 graines fait varier le bruit, pas la difficulté : seuls les jeux en aveugle mesurent la généralisation.
  - **Ce qui reste raté, et pourquoi** : un taux de TVA erroné (il faut un référentiel articles, hors périmètre) ; une facture adressée à une autre société du groupe ; l'exigibilité des AIC facturées après livraison. C'est le backlog V0.2.
  - **La boucle elle-même est le résultat** : mesurer en aveugle, analyser, corriger, re-mesurer sur un nouveau jeu. C'est la gouvernance prévue pour la Bibliothèque (§5, §8).
- **Libellés : mots-clés contre LLM** (300 libellés hétérogènes étiquetés) :
  - premier jeu (300 libellés générés par l'équipe) : mots-clés **37 %** de rappel, LLM (Claude, zero-shot) **100 %** ;
  - **jeu indépendant** (100 libellés réalistes rédigés par un agent IA indépendant qui n'a vu ni le prompt ni le premier jeu ; même prompt, non adapté) : mots-clés **17 %** de rappel et 75 % de précision, LLM **97 % de rappel et 100 % de précision**. Sa seule « erreur » porte sur un véhicule mixte 6 places, dont l'étiquette est elle-même discutable (BOI-TVA-DED-30-30-20).
  - Limite : jeux synthétiques. Critère de sortie du POC : 300 libellés **réels** anonymisés, étiquetés par deux avocats.
- **Traçabilité** : chaque constat porte ses pièces, `EcritureNum`, `ValidDate`, la ligne de CA3, la règle et sa version, et renvoie à une fiche de la Bibliothèque.
- **Flux au format réel** : les 2 609 factures du flux d'Acme ont été converties en **UBL 2.1**. Toutes sont **valides contre le schéma officiel OASIS**, relues à l'identique champ par champ, et le moteur donne des **constats identiques** sur le flux relu (`prototype/ubl/`). **Validation sémantique EN 16931** (schematron officiel du CEN, version 1.3.17) : **2 609 documents sans erreur fatale ni avertissement**, après ajout des adresses et des numéros de TVA que le premier passage (0/200) réclamait. Limite : le profil français de la réforme n'est pas vérifié.
- **Réel / simulé** : le moteur, les tests, la conversion UBL et les classifications de libellés sont réels. Le connecteur vers la plateforme agréée, le RAG, l'écran avocat et le Dossier ne sont pas construits ; le LLM est évalué hors moteur, il n'est pas intégré. **Un rappel mesuré sur données synthétiques n'est pas une performance réelle** : la mesure réelle est la pertinence jugée par l'avocat en bêta (cible ≥ 70 %).
- **FEC** : passé dans **Test Compta Demat**, le testeur officiel de la DGFiP (sources publiques, version 1_00_06), dont le code est exécuté **sans aucune modification** ; seule l'interface graphique est remplacée par un module vide. Le rapport PDF du testeur conclut que la structure du fichier « **apparaît conforme** aux dispositions de l'article A.47 A-1 du LPF ». Les 18 champs sont reconnus. Le testeur relève **0 erreur, 0 avertissement**. Débit et crédit totalisent chacun 105 874 537,03 €, un montant que l'on retrouve en recalculant indépendamment. Deux témoins négatifs (colonne renommée, dates invalides) sont bien rejetés. Limite : l'exécutable Windows actuel (1.00.10b) n'a pas été lancé. Preuves : `prototype/out/test-compta-demat/` (PDF, log brut, harnais, témoins, provenance).

**La démo en motion design** : rien ne tourne en direct, donc rien ne peut casser. Elle déroule le parcours ci-dessous.

Parcours de la démo, habillé comme un module Digital Gateway :
1. **Données fictives au format réel** :
   - un FEC de 14 618 lignes ;
   - 12 CA3 ;
   - des flux de facturation électronique et d'e-reporting (2 609 factures, avec données de paiement).
   Elles contiennent **15 anomalies injectées** ; 7 ne sont visibles qu'avec les flux (la revue classique les rate).
2. **Moteur** : CA3 miroir et les 11 tests TVA.
3. **RAG daté** sur CGI, LPF et BOFiP TVA, avec vérification des citations et correspondance CIBS sur au moins un constat.
4. **Lecture des libellés** par LLM sur un échantillon.
5. **Écran avocat** :
   - valider, amender ou rejeter chaque constat ;
   - journal et **temps de revue affiché comme cible du POC** (≤ 10 min par constat) ;
   - matrice d'autonomie en bandeau.
6. **Export** d'une consultation au format KPMG Avocats.
7. **La chaîne « droit → test », sur le cas réel et calculé** : le texte de l'art. 269-2 d (exigibilité des AIC) → l'IA propose la fiche, le test et ses cas en 2 minutes → validation → le test s'exécute et fait apparaître l'écart C01 de −7 700 € en mai 2027, que le moteur V0.1 ne signalait qu'avec un montant faussé (`prototype/droit_test/`).
8. **Mouse Dossier** à réception d'un avis de vérification fictif : le dossier se constitue en un clic.

**Règle d'honnêteté de la démo**
- Les données d'Acme sont fictives, et la démo le dit.
- Les écarts, les montants et les articles cités doivent être **justes** : un associé TVA les lira comme des vrais.
- Le rappel et la précision du moteur sont présentés comme **mesurés sur données synthétiques**, avec l'avertissement ci-dessus. L'exactitude des citations et le temps de revue restent des **cibles du POC** (§16), puisque le RAG et l'écran avocat ne sont pas construits.
- Chaque écran porte la mention « maquette scénarisée » ou « calculé par le prototype ».
- En Q&A, on montre le rapport du prototype, une fiche de test complète, et on peut relancer `python prototype/run.py evaluate` (environ 1 seconde).

---

## 10. L'offre, la valeur et le modèle économique

✅ Mouse est un **module de KPMG Digital Gateway**, porté par l'équipe Indirect Tax de KPMG Avocats.

| Offre | Prix indicatif | Rôle |
|---|---|---|
| **Mouse Check** : bilan de cohérence d'un exercice, ou à la mise en service de la facturation électronique | forfait 10–15 k€ | Porte d'entrée : « vos flux tournent, voici ce qu'ils disent de vous » |
| **Mouse Readiness** : abonnement | paliers selon le **nombre de numéros de TVA français** : 1 numéro 15 k€ · 2 à 5 numéros 40 k€ · 6 à 10 numéros 70 k€ par an · dégressif au-delà. Le palier d'entrée est ramené de 25 à 15 k€ après le calcul de ROI (`business/BUSINESS-CASE.md`) | Revenu récurrent. Inclut la revue trimestrielle, les escalades et Mouse Dossier |
| **Check M&A** | forfait | Exposition TVA de la cible sur la période non prescrite |
| **Assistance** : régularisation, rescrit, documentation, contrôle | lettre de mission séparée, au temps passé | **Uniquement à la demande du client** |

✅ **Garde-fous déontologiques**
- Méthode et seuils identiques pour tous les abonnés, indépendants de toute offre commerciale.
- Mouse ne propose jamais automatiquement une mission ; le client choisit librement son conseil.
- **Jamais d'honoraires au seul pourcentage de la TVA récupérée.** Le pacte de quota litis est interdit (loi 71-1130, art. 10, qui vise le résultat judiciaire). On applique la même règle au conseil : un complément de résultat n'est possible qu'en plus d'une rémunération des diligences qui ne soit pas dérisoire, et il est exclu pour les clients audités par le réseau.
- Les revenus ne viennent jamais de la vente ou de la mise en commun de données.
- **Benchmarking** :
  - jamais entre abonnés : le secret professionnel l'interdit, et c'est un argument de vente ;
  - repères proposés : contexte sectoriel public, et un référentiel de maturité (indice, délais) dont les cibles sont **fixées à dire d'expert**, jamais calculées sur des données de clients.

**Valeur pour le client : trois montants mesurables**
1. **TVA à récupérer** : écarts en faveur du client (déduction oubliée, factures reçues non comptabilisées, autoliquidation non déduite). Ils se récupèrent par imputation sur une CA3 déposée avant le 31 décembre de la 2ᵉ année suivant l'omission, avec inscription distincte (CGI ann. II art. 208) ou, hors délai, par réclamation (LPF art. L.190 et R*196-1). C'est du cash, mesuré sans contrefactuel.
2. **Exposition close** : montant des écarts régularisés ou documentés. Un écart non traité coûte :
   - les droits, sauf simple décalage ;
   - l'intérêt de retard (0,20 % par mois, CGI art. 1727, soit environ 7,2 % sur 3 ans) ;
   - le cas échéant, des amendes formelles (5 % pour l'autoliquidation, CGI art. 1788 A-4 ; 50 € par facture hors plateforme et 500 € par transmission manquante, CGI art. 1737 et 1788 D).
   La majoration de 40 % ne concerne que le manquement délibéré (CGI art. 1729) : ce n'est pas un argument de vente.
3. **Temps** : durée d'un Check et d'un Mouse Dossier, comparée à la revue manuelle actuelle. Mesuré dès le POC.

**KPI de bêta**, sans contrefactuel :
1. TVA récupérée ;
2. délai entre détection et statut ;
3. part des écarts clos ;
4. temps de constitution du dossier ;
5. temps de revue par constat qualifié ;
6. régularisations spontanées.

On ne promet pas de « pénalités évitées ».

**Économie unitaire.** Unité : **la déclaration de TVA analysée** (un numéro de TVA × une période). Hypothèses à mesurer en POC et en bêta :
- **LLM et infrastructure** : moins de 2 € par déclaration (hypothèse, à mesurer au POC).
- **Revue avocat** : 10 min par constat qualifié, environ 5 constats par entité et par trimestre, soit **environ 20 min par déclaration analysée** en CA3 mensuelle (environ 1 h par entité et par trimestre).
- **Marge brute calculée** : 79 à 84 % selon le temps de revue (10 ou 20 min par constat). Elle inclut la rédaction de la consultation trimestrielle (3 h par client) et la livraison des Checks (10 h chacun), avec une heure d'avocat à 180–250 € de coût complet (hypothèses).

**ROI client calculé sur Acme** (`business/BUSINESS-CASE.md`)
- **Composantes** : 9 090 € de TVA récupérable ; 14 845 € d'intérêts de retard évités (régularisation à environ 3 mois au lieu d'une découverte à environ 24 mois, en contrôle ou par la future CA3 pré-remplie : hypothèses) ; environ 10 660 € de temps finance gagné. Soit une **valeur prudente de 34 594 €**. Les droits, eux, sont dus de toute façon : ce n'est pas une économie.
- **Ratios** :
  - **le Check seul rapporte 2,8 fois son prix** (prudent), 4,4 fois avec l'amende AIC évitée ;
  - la première année (Check + Readiness à 15 k€) : 1,3 fois ;
  - Readiness les années suivantes : 2,3 fois, si un volume d'écarts comparable se reproduit.
- **Conclusion assumée** : la valeur dépend de la taille des écarts. Le Check sert à la mesurer avant l'abonnement.

**Compte de résultat KPMG sur 3 ans** (scénario central : 15, 60 puis 150 abonnés ; revue à 10 min par constat)
- **Construction** : 657 k€ (POC, bêta, industrialisation).
- **Maintenance de la Bibliothèque** : environ 210 k€ par an. Frais commerciaux : 10 % du CA. Plateforme : 150 k€ par an.
- **Résultat** :
  - **cumul −544 k€ en année 1, +655 k€ en année 2 (point mort), +4,1 M€ en année 3** (28 Checks en année 1, comme dans le calcul du bas vers le haut) ;
  - scénario bas : +1,1 M€ cumulés à 3 ans ; haut : +7,8 M€ ;
  - à 20 min par constat, la marge reste à 79 %, et le point mort reste en année 2.
- **Critères d'arrêt** : pertinence < 70 % en bêta, revue > 20 min par constat, ou moins de 2 clients pilotes prêts à payer.
- **Levier de marge** : la baisse du temps de revue par constat à mesure que les règles se stabilisent, pas la suppression de la validation.
- **Adoption** : part des écarts traités dans le délai, utilisation trimestrielle.

**Marché** : environ 7 400 ETI en France en 2023 (INSEE Focus n° 372). Hypothèse an 3 : 150 abonnés non audités par KPMG, panier moyen de 40 k€, soit environ 6 M€ de revenus récurrents annualisés en fin d'année 3 (chiffre d'affaires de l'année 3 : 5,2 M€). Marché construit dans les deux sens (`business/BUSINESS-CASE.md` §3) :
- **du haut vers le bas** : 7 442 ETI → environ 85 % non auditées par KPMG → environ 30 % joignables, soit environ 1 900 adressables ; l'objectif de 150 abonnés en représente environ 8 % ;
- **du bas vers le haut** : plus de 100 clients e-invoicing de l'équipe → environ 70 après filtre d'indépendance → environ 28 Checks → environ 14 abonnés en fin d'année 1, cohérent avec le scénario central.

Toutes ces étapes sont des hypothèses nommées, à confirmer avec l'équipe. **Valeur pour KPMG au-delà des abonnements** (hypothèse) : environ 200 k€ par an de capacité libérée sur les missions existantes.

**Cannibalisation** : le Check remplace une revue pré-contrôle manuelle et peu rentable. Les missions de régularisation et d'assistance restent au temps passé. Les missions existantes gagnent du temps sur le même moteur.

---

## 11. Cibles et déclencheurs

| Segment | Douleur | Acheteur | Déclencheur | Offre |
|---|---|---|---|---|
| **ETI non auditées par KPMG (cœur)** | Le contrôle arrive par surprise ; équipe fiscale réduite | CFO, directeur fiscal | Mise en production de la facturation électronique, changement de DAF | Check puis Readiness |
| **Clients e-invoicing de l'équipe Indirect Tax** et du programme E-invoicing Recovery de KPMG Advisory, **après contrôle d'indépendance** | Les flux tournent, mais personne ne vérifie ce qu'ils disent | Directeur fiscal | Fin du projet e-invoicing | Check |
| **Grands groupes** | Contrôle quasi certain : savoir **sur quoi** | Directeur fiscal | Partenariat fiscal, CbCR public, Pilier 2 | Readiness, puis extensions |
| **M&A, fonds** | Risque caché chez la cible | Deal team | Due diligence | Check M&A (période non prescrite : LPF art. L.176) |

Cas d'usage :
- préparation au contrôle ;
- régularisation spontanée et récupération de TVA ;
- **quantification de l'exposition** pour les positions fiscales incertaines (IFRIC 23 pour l'IS, IAS 37 pour les autres impôts : c'est l'exposition, pas une probabilité de contrôle, qui compte) ;
- reporting au comité d'audit ;
- due diligence.

---

## 12. Concurrence et positionnement

| Acteur | Ce qu'il fait | Ce qui manque |
|---|---|---|
| **KPMG Avocats aujourd'hui** : analyses TVA en mission, revue FEC, assistance au contrôle, e-invoicing, Digital Gateway | Expertise reconnue | Analyses ponctuelles, refaites à chaque dossier, qui ne tournent pas sur les flux. **Mouse les rend exécutables en continu** et les relie au droit daté et à la consultation |
| Autres cabinets (ex. Deloitte Avocats : missions de « cadrage TVA » et de préparation aux contrôles de cohérence liés à la facturation électronique, présentées sur son blog) | Expertise et missions de cadrage | Missions ponctuelles, sans produit continu public identifié dans nos recherches (veille novembre 2026 ; à compléter) |
| **Éditeurs de rapprochement e-invoicing** (ex. VATCalc « E-Reconciliation », ClearTax, Cygnet) | **Rapprochent déjà ERP, factures et déclaration de TVA avant dépôt** | Pas de qualification juridique datée, pas de Bibliothèque d'avocats, pas de consultation, pas d'exigibilité ni de couverture traitées comme règles de droit |
| DGFiP : Test Compta Demat | Conformité formelle du FEC, gratuit | Ni analyse de cohérence ni conseil |
| Outils d'analyse FEC / pré-audits | Anomalies comptables | Pas de qualification juridique datée, ponctuel |
| IA juridiques (Lefebvre Dalloz, LexisNexis, Doctrine, Harvey) | Recherche avec citations | Ne lisent pas les données de l'entreprise |
| Plateformes agréées, éditeurs fiscaux (Vertex, Avalara, Sovos, ONESOURCE) | Transmission, calcul, déclaration | Ni rapprochement à trois termes ni conseil |
| **Mouse** | Flux × déclarations × FEC × Bibliothèque KPMG × droit daté × consultation d'avocat, en continu | France et TVA en V1 |

**Ce qui n'est pas nouveau, et on le dit** : rapprocher les factures, la comptabilité et la déclaration de TVA. Des éditeurs le proposent déjà, et les cabinets le font en mission.

**Ce qui est nouveau** (détail au §4 et au §5) :
1. **la chaîne « droit → test exécutable »** : le savoir des avocats devient un contrôle continu, sous double signature, et chaque écart remonte à sa base légale datée. Exercée sur l'art. 269-2 d : un test produit en 2 min, qui corrige une faiblesse mesurée du moteur (§5) ;
2. **une CA3 miroir qui applique le droit**, et pas seulement un rapprochement de montants : exigibilité des services, couverture des flux, régularisations, choix de déduction. Mesuré, cela évite 154 fausses alertes sur Acme ;
3. **la qualification par un avocat** et **Mouse Dossier**, intégrés à Digital Gateway, là où travaille déjà l'équipe du sponsor.

Sources de la veille : [Deloitte Avocats, contrôles de cohérence de données](https://blog.avocats.deloitte.fr/reforme-de-la-facturation-electronique-comment-se-preparer-a-l-augmentation-des-controles-de-coherence-de-donnees/) · [VATCalc](https://www.vatcalc.com/?p=52040) · [ClearTax, rapprochement e-invoicing ↔ CA3](https://www.cleartax.com/fr/en/france-einvoicing-vat-reconciliation-automation) · [Cygnet](https://www.cygnet.one/products/cygnet-tax/e-invoicing/france/).

---

## 13. Limites assumées

- France et TVA en V1 ; le volet Legal (délais de paiement) arrive en extension.
- Couverture partielle des flux jusqu'au 1er septembre 2027 ; elle est affichée par période.
- Exigibilité non vérifiable sans données de paiement : ces écarts ne sont pas publiés.
- Aucune prédiction de contrôle.
- Marge et taille de marché encore hypothétiques : elles se mesurent en POC et en bêta.

---

## 14. Cadre légal et déontologie

**Indépendance (règle produit)** ✅
- Mouse, et en particulier Mouse Dossier, relève des services fiscaux encadrés par l'art. 5 du règlement (UE) 537/2014 (« support regarding tax inspections », art. 5(1)(a)(v)). Ces règles s'appliquent au commissaire aux comptes d'une EIP **et à tout membre de son réseau**.
- Règles :
  1. contrôle d'indépendance et de conflits avant tout abonnement, intégré au parcours de souscription ;
  2. EIP auditées par KPMG exclues par défaut ;
  3. pour les autres clients audités, accord préalable de Risk Management et, le cas échéant, du comité d'audit ;
  4. règles SEC/PCAOB pour les groupes concernés.
- Cible prioritaire : les entreprises **non auditées par KPMG**.
- 🔎 Option française de l'art. 5(3) et doctrine H2A : faire valider par Risk Management.

**Statut des livrables et secret professionnel** ✅
- Les **écarts de données ne doivent pas être présumés couverts** par le secret : ce sont des données du client.
- La **qualification, l'exposition et le plan** sont une **consultation d'avocat** (loi 71-1130, art. 66-5), sous lettre de mission et marquée comme telle. Limite : en matière de fraude fiscale (CGI art. 1741 et 1743), le secret du conseil n'est pas opposable aux enquêtes lorsque les documents ont servi à commettre ou faciliter l'infraction (CPP art. 56-1-2).
- **Le journal n'enregistre qu'un statut** par écart (régularisé, documenté, contesté, en cours) et la référence de la consultation.
- La **motivation juridique** figure uniquement dans la consultation. Le statut « risque accepté sans motif » n'existe pas.
- Un écart connu et laissé sans suite peut fonder une majoration pour manquement délibéré (CGI art. 1729) : le produit l'empêche. Mouse ne sert jamais à documenter un choix de non-conformité.

**Voies de régularisation** (le Fix)
- régularisation spontanée ou déclaration rectificative (droit à l'erreur, loi ESSOC) : intérêt de retard réduit de 50 % si la rectification est spontanée et accompagnée du paiement (CGI art. 1727 V, sous conditions) ;
- imputation de la TVA omise sur une déclaration ultérieure, avec inscription distincte (CGI ann. II art. 208), puis réclamation (LPF art. L.190 et R*196-1) ;
- régularisation en cours de contrôle, l'intérêt de retard étant ramené à 70 % (LPF art. L.62) ;
- rescrit (LPF art. L.80 B) ;
- documentation (par ex. prix de transfert, LPF art. L.13 AA) ;
- examen de conformité fiscale (décret 2021-25) ou accompagnement fiscal par la DGFiP 🔎 éligibilité.

Le choix de la voie relève du conseil de l'avocat.

**RGPD**
- Le RGPD s'applique aux données personnelles présentes dans les flux et le FEC : minimisation et pseudonymisation (§7).
- Mouse ne prend **aucune décision concernant une personne physique** : l'art. 22 n'est pas en jeu.
- **KPMG Avocats est responsable de traitement** pour le conseil. L'hébergeur et le fournisseur du modèle sont ses sous-traitants (art. 28), sans rétention ni réutilisation. 🔎 Qualification à confirmer avec le DPO.
- AIPD/DPIA (art. 35), droits des personnes, notification de violation sous 72 h.

**EU AI Act (règlement 2024/1689)**
- Mouse n'est probablement pas à haut risque (annexe III ; les outils des administrations fiscales sont eux-mêmes exclus, considérant 59).
- Standard haut risque appliqué **volontairement** : gouvernance des données (art. 10), supervision humaine (art. 14, matrice d'autonomie), journalisation, documentation.
- Facteurs objectifs uniquement, aucun profilage (art. 5).
- Obligations haut risque de l'annexe III repoussées au **2 décembre 2027** par le Digital Omnibus sur l'IA (adopté en 2026).

**Responsabilité** ✅
- La consultation porte sur un **périmètre défini et affiché** : tests, impôts, périodes, version des règles, date des données.
- Elle est couverte par la RCP du cabinet.
- La lettre de mission précise que Mouse est une revue de cohérence, pas une garantie contre un contrôle.

**Droit d'auteur et données** : voir §6.

**Lettre de mission** ⚠️ À rédiger. Elle doit couvrir :
- un traitement uniquement pour fournir le service ;
- aucun entraînement ;
- le client propriétaire de ses données ;
- le partage responsable de traitement / sous-traitants ;
- le périmètre de la consultation ;
- le statut obligatoire par écart ;
- la conservation ;
- les modalités d'honoraires (sans quota litis).

---

## 15. Risques et réponses

| Risque | Réponse |
|---|---|
| Image : « KPMG aide à déjouer le fisc » | Mouse recalcule ce que l'administration peut déjà recalculer ; voies de régularisation légales ; pas d'algorithme reconstitué |
| Le rapport devient une pièce à charge | Écarts sans qualification ; exposition et motivation dans la consultation ; journal limité aux statuts ; Dossier interne |
| Erreur fiscale d'un test | Double signature avocat + Data Analytics, déploiement en observation, anomalies injectées, jamais de « vert » |
| Hallucination ou citation obsolète | RAG daté (CGI ↔ CIBS), vérification du passage, abstention, « pièce manquante » |
| Faux écarts (exigibilité, flux partiels) | Règles d'exigibilité, couverture affichée, tests filtrés par fournisseur |
| Doublon avec l'existant de l'équipe | Mouse part des tests de l'équipe et orchestre les briques Digital Gateway existantes |
| Usage pour l'évasion | Positionnement conformité, refus des demandes d'évasion, journalisation |
| Coût de la revue par l'avocat | Métrique pivot mesurée dès le POC ; elle baisse quand les règles se stabilisent |

---

## 16. Feuille de route

| Étape | Quand | Critère de sortie (seuils proposés, à calibrer) |
|---|---|---|
| **1. POC TVA** | T1 2027 | Rappel ≥ 90 % sur les anomalies injectées ; citations exactes ≥ 95 % ; revue ≤ 10 min par constat qualifié ; revue par 2 associés |
| **2. Bêta** : 3 ETI clientes e-invoicing, non auditées par KPMG | T2–T3 2027 | ≥ 70 % des constats jugés pertinents par l'avocat ; TVA récupérée et temps de revue mesurés ; DPIA et revue d'indépendance validées ; au moins 2 clients prêts à payer |
| **3. Industrialisation dans Digital Gateway** | T4 2027 | Gouvernance des règles et double signature en place ; KPMG Trusted AI ; standard AI Act haut risque appliqué ; couverture complète des flux domestiques B2B (septembre 2027) ; achats internationaux via e-reporting et données douanières |
| **4. Extension** | 2028 | Prix de transfert, IS, Pilier 2 / CbCR ; volet Legal (délais de paiement) ; réseau KPMG, pays par pays. Mêmes critères de sortie |

---

## 17. Ce qui reste à faire

**Faits** :
- prototype et rapport : jeu de référence, jeux en aveugle, chaîne droit → test, flux UBL validé EN 16931 ; FEC validé par le testeur officiel de la DGFiP ;
- 11 fiches ; business case calculé ; contrat de données ; system card ; intégration Digital Gateway ;
- annexe pitch ; démo en motion design ;
- sources primaires vérifiées ; table CIBS.

**Avant l'oral**

| # | À faire | Qui | Statut |
|---|---|---|---|
| 1 | Test Compta Demat : fait avec le testeur officiel non modifié (structure conforme, 0 erreur, 0 avertissement). En option, relancer avec l'exécutable Windows 1.00.10b et joindre son PDF | Équipe | ✅ (option ouverte) |
| 2 | Refaire les slides sur la v5.3 | Projet | ⚠️ |
| 3 | Répétitions chronométrées avec la démo (4 min 50, 7 orateurs) | Équipe | plus tard |

**Après le hackathon : prochaines étapes du projet** (elles complètent la feuille de route du §16)

| # | Étape | Pourquoi | Quand |
|---|---|---|---|
| 4 | Relecture et double signature des 11 fiches (avocat TVA + data analyst), lecture sur Légifrance des numéros CIBS encore marqués 🔎 | Aucune règle ne part chez un client sans signature | Lancement du POC |
| 5 | Inventaire des briques Digital Gateway existantes avec Tax Transformation & Technology | Orchestrer l'existant plutôt que le refaire ; affiner les jours-homme | Lancement du POC |
| 6 | 3 à 5 entretiens (directeurs fiscaux, associés) et durée réelle d'une revue FEC / TVA manuelle | Confirmer l'intention d'achat, les taux du marché et le temps gagné du ROI | Pendant le POC |
| 7 | Moteur V0.2 : exigibilité des AIC facturées après livraison, ventes hors flux avec TVA, lignes AIC de la CA3, identifiant de l'acquéreur ; intégration des tests droit → test ; puis nouveau jeu en aveugle | Corriger les échecs mesurés en aveugle | POC |
| 8 | Protocole droit → test sur 10 textes bruts, cas écrits par l'avocat | Critère de sortie du POC | POC |
| 9 | 300 libellés réels anonymisés, étiquetés par deux avocats | Mesurer le LLM sur des données réelles | POC |
| 10 | Rédiger la clause de la lettre de mission (§14) | Cadre contractuel de la bêta | Avant la bêta |
| 11 | 🔎 Encore à vérifier : option française de l'art. 5(3) du règlement 537/2014 ; C. com. L.441-9 et L.123-12 ; conservation sur 10 ans ; prestataires de l'examen de conformité fiscale ; portée de « infraction exclusive de bonne foi » (1727 V) ; décret 2026-692 sur R*196-1 ; non-rétention de Digital Gateway / du modèle ; profil français de la réforme pour l'UBL | Ne rien citer qui n'ait été lu | Avant la bêta |
