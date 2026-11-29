# Mouse dans KPMG Digital Gateway — ce qui existe, ce qui est à construire

> Les briques « existantes » sont celles que KPMG présente publiquement : Digital Gateway, DG GenAI / Claude sur Azure, Contract AI. Leur périmètre exact est **à confirmer avec l'équipe Tax Transformation & Technology** (inventaire). Les charges sont des **estimations** pour le POC et la bêta.

```
          Plateforme agréée du client ──(connecteur, à construire)──┐
                                                                     ▼
 ┌──────────────────────── KPMG Digital Gateway (existant) ─────────────────────────┐
 │  Accès client, partitions, sécurité Azure · DG GenAI / Claude · Contract AI       │
 │                                                                                   │
 │   [Ingestion FEC/CA3/flux] → [Moteur de tests + CA3 miroir] → [Écran avocat] →    │
 │         (à construire)             (à construire)             (à construire)      │
 │                    ▲                                                   │          │
 │        [Bibliothèque de tests TVA, fiches versionnées] (à construire)  ▼          │
 │                                                     [Restitution client, statut]  │
 └───────────────────────────────────────────────────────────────────────────────────┘
```

| Brique | Statut | Responsable | Charge estimée (POC + bêta) |
|---|---|---|---|
| Accès client, authentification, partitions, hébergement Azure | **Existant** (Digital Gateway) | Tax Transformation & Technology | Configuration : 5 j-h |
| DG GenAI / Claude (classification des libellés, RAG, rédaction de projets) | **Existant** (plateforme) ; cas d'usage à construire | Data Analytics | 20 j-h |
| Contract AI (lecture des conventions intra-groupe) | **Existant** ; branchement à construire | Data Analytics | 10 j-h |
| Connecteur plateforme agréée (Factur-X / UBL / CII, statuts, paiements) | **À construire** (simulé dans le prototype) | Data engineering | 30 j-h |
| Ingestion et contrôle qualité FEC / CA3 | **À construire** (prototype réel) | Data engineering | 15 j-h |
| Moteur de tests et CA3 miroir | **À construire** (prototype réel, 11 tests) | Data engineering + avocat TVA | 40 j-h |
| Bibliothèque de tests (fiches, versions, double signature) | **À construire** (8 fiches V0) | Avocat TVA responsable | 30 j-h d'avocat |
| Écran avocat (valider, amender, rejeter, journal, temps) | **À construire** | Data engineering / produit | 25 j-h |
| Restitution client et Mouse Dossier | **À construire** | Produit | 20 j-h |
| DPIA, revue d'indépendance, sécurité | Processus existants | DPO, Risk Management | 10 j-h |

**Lecture des charges.** Les jours-homme ci-dessus sont le **développement net** par brique, soit environ 205 j-h. Le business case chiffre les **équipes complètes** (POC 3 mois, bêta 6 mois, industrialisation 3 mois), soit environ 475 j-h : il inclut coordination, tests, revue juridique, sécurité et marge d'incertitude. Le second sert au budget, le premier au découpage du travail.

**Équipe du POC** (3 mois, hypothèse) : 2 data engineers, 1 avocat TVA à mi-temps, 1 associé sponsor (revue), et l'appui de l'équipe Data Analytics pour la double signature.

**Pilote** : 3 ETI déjà clientes e-invoicing de l'équipe Indirect Tax, **non auditées par KPMG** (contrôle d'indépendance préalable), un Check puis 6 mois de Readiness.
