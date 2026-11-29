# Mouse in KPMG Digital Gateway — what exists, what needs to be built

> The "existing" building blocks are those KPMG presents publicly: Digital Gateway, DG GenAI / Claude on Azure, Contract AI. Their exact scope is **to be confirmed with the Tax Transformation & Technology team** (inventory). Workloads are **estimates** for the POC and the beta.

```
          Client's plateforme agréée ──(connector, to be built)─────┐
                                                                     ▼
 ┌──────────────────────── KPMG Digital Gateway (existing) ─────────────────────────┐
 │  Client access, partitions, Azure security · DG GenAI / Claude · Contract AI      │
 │                                                                                   │
 │   [FEC/CA3/flow ingestion] → [Test engine + mirror CA3] → [Lawyer screen] →       │
 │         (to be built)            (to be built)              (to be built)         │
 │                    ▲                                                   │          │
 │        [VAT test library, versioned sheets] (to be built)              ▼          │
 │                                                     [Client report, status]       │
 └───────────────────────────────────────────────────────────────────────────────────┘
```

| Building block | Status | Owner | Estimated workload (POC + beta) |
|---|---|---|---|
| Client access, authentication, partitions, Azure hosting | **Existing** (Digital Gateway) | Tax Transformation & Technology | Configuration: 5 person-days |
| DG GenAI / Claude (label classification, RAG, drafting) | **Existing** (platform); use case to be built | Data Analytics | 20 person-days |
| Contract AI (reading intra-group agreements) | **Existing**; connection to be built | Data Analytics | 10 person-days |
| Plateforme agréée (approved e-invoicing platform) connector (Factur-X / UBL / CII, statuses, payments) | **To be built** (simulated in the prototype) | Data engineering | 30 person-days |
| FEC / CA3 ingestion and quality control | **To be built** (real prototype) | Data engineering | 15 person-days |
| Test engine and mirror CA3 | **To be built** (real prototype, 11 tests) | Data engineering + VAT lawyer | 40 person-days |
| Test library (sheets, versions, dual sign-off) | **To be built** (8 V0 sheets) | Responsible VAT lawyer | 30 lawyer person-days |
| Lawyer screen (validate, amend, reject, log, time) | **To be built** | Data engineering / product | 25 person-days |
| Client report and Mouse Dossier | **To be built** | Product | 20 person-days |
| DPIA, independence review, security | Existing processes | DPO, Risk Management | 10 person-days |

**Reading the workloads.** The person-days above are **net development** per building block, about 205 person-days in total. The business case costs **full teams** (POC 3 months, beta 6 months, industrialisation 3 months), about 475 person-days: this includes coordination, testing, legal review, security and an uncertainty margin. The second figure is for the budget, the first for splitting up the work.

**POC team** (3 months, assumption): 2 data engineers, 1 VAT lawyer half-time, 1 sponsoring partner (review), and support from the Data Analytics team for the dual sign-off.

**Pilot**: 3 mid-sized companies (ETI) that are already e-invoicing clients of the Indirect Tax team, **not audited by KPMG** (prior independence check), one Check followed by 6 months of Readiness.
