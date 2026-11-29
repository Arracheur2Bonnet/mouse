# Mouse — system card (V0)

| | |
|---|---|
| **Finalité** | Contrôler en continu la cohérence des données TVA d'une entreprise (flux de facturation électronique, CA3, FEC) et transformer chaque écart en régularisation validée par un avocat. **Pas de prédiction de contrôle, pas de décision automatisée sur une personne.** |
| **Utilisateurs** | Avocats TVA de KPMG Avocats (qualification, consultation) ; directions fiscales et financières clientes (consultation des écarts, statut de chaque écart). |
| **Hors périmètre** | Évitement du contrôle ; profilage de personnes ; benchmark entre clients ; tout entraînement sur des données client. |
| **Version** | Règles `2027.01-v0.1` (V0 archivé dans `engine_v0.py`) ; moteur gelé (empreinte SHA-256 dans `prototype/out/GEL-MOTEUR.txt`). |

## Données
| Source | Usage | Entraînement d'un modèle ? |
|---|---|---|
| Textes, doctrine, jurisprudence publics ; bases sous licence | Fiches de la Bibliothèque, corpus du RAG (cible) | Non : référence et recherche, pas d'apprentissage |
| Open data (INSEE, DGFiP), CbCR public, données achetées sous licence | Contexte sectoriel | Non |
| Savoir-faire général des avocats KPMG (nettoyé de toute donnée de mission) | Rédaction des fiches | Non |
| **Données de l'abonné** (flux, CA3, FEC) | Analyse de cet abonné uniquement, dans sa partition | **Jamais** (règle KPMG Avocats, étendue aux sous-traitants : zéro rétention) |
| Dossiers clients KPMG | Aucun | **Jamais** |

## Composants
| Composant | Type | Statut |
|---|---|---|
| Ingestion, rapprochements, CA3 miroir, 11 tests | **Déterministe** (code versionné) | Réel (prototype) |
| Classification des libellés | Règles en V0 ; LLM (DG GenAI / Claude) en cible | Règles réelles ; LLM évalué hors moteur (libellés), non intégré |
| RAG juridique daté, vérification des citations | LLM + contrôle automatique | Cible |
| Chaîne « droit → test » | LLM propose ; avocat + data analyst signent | Exercée sur l'art. 269-2 d (test généré en 2 min, juste sur les 3 jeux), puis sur 10 règles réelles (10/10, 44/44 cas gelés avant génération) ; énoncés et cas rédigés par l'équipe, pas par un avocat |
| Qualification, exposition, voie de régularisation | **Humain (avocat)** | Toujours |

## Évaluation (prototype, données fictives)
- **Jeu de référence** (15 anomalies, plus de 190 situations pièges) :
  - rappel 100 %, précision 100 %, 0 faux positif ;
  - la **revue classique FEC ↔ CA3 rate 7 anomalies sur 15**.
- **Ablations** (faux positifs évités par chaque règle) :
  - filtre de couverture : 142 ;
  - exigibilité : 10 ;
  - régularisations : 4 ;
  - choix de déduction : 2.
- **Robustesse** : 25 jeux (20 graines, plus un profil prestataire de services), résultats identiques. La robustesse fait varier le bruit, pas la difficulté : seuls les jeux en aveugle mesurent la généralisation.
- **Jeux en aveugle** (agents IA indépendants, moteur gelé, notation stricte) :
  - jeu n°1, moteur V0 : 4 anomalies sur 10, précision 67 % ;
  - jeu n°2, moteur V0.1 : **9 sur 12 (IC 95 % de Wilson : 47–91 %), précision 82 % (14/17, IC 95 % : 59–94 %)**.
  Les échecs et le backlog V0.2 sont dans `prototype/out/RAPPORT.md` §5.
- **Avertissement** : un rappel mesuré sur données synthétiques n'est pas une performance réelle. La mesure réelle est le taux de constats jugés pertinents par l'avocat en bêta (cible ≥ 70 %).
- **Libellés, jeu indépendant (mesuré)** : 100 libellés rédigés par un agent IA indépendant ; mots-clés 17 % de rappel, LLM 97 % de rappel et 100 % de précision, avec le même prompt.
- **Flux UBL 2.1** : 2 609 documents valides contre le schéma OASIS **et le schematron EN 16931** (0 erreur, 0 avertissement), relus à l'identique, constats du moteur identiques.
- **FEC** : passé dans **Test Compta Demat**, le testeur officiel de la DGFiP (sources publiques, version 1_00_06), dont le code est exécuté **sans aucune modification** ; seule l'interface graphique est remplacée par un module vide. Le rapport PDF du testeur conclut que la structure du fichier « **apparaît conforme** aux dispositions de l'article A.47 A-1 du LPF ». Les 18 champs sont reconnus. Le testeur relève **0 erreur, 0 avertissement**. Débit et crédit totalisent chacun 105 874 537,03 €, un montant que l'on retrouve en recalculant indépendamment. Deux témoins négatifs (colonne renommée, dates invalides) sont bien rejetés. Limite : l'exécutable Windows actuel (1.00.10b) n'a pas été lancé. Preuves : `prototype/out/test-compta-demat/` (PDF, log brut, harnais, témoins, provenance).
- **Libellés, premier jeu (mesuré)** : sur 300 libellés synthétiques étiquetés, les mots-clés atteignent 37 % de rappel et 77 % de précision ; le LLM (Claude, zero-shot, sans étiquettes) 100 % et 100 %. Le jeu est construit à partir de modèles de phrases par la même équipe que le prompt : ce résultat montre la faisabilité, pas la performance réelle.
- **Protocoles prévus pour les composants LLM** :
  - **libellés** : 300 libellés **réels** anonymisés, étiquetés par deux avocats ; précision et rappel du LLM, comparés aux mots-clés ;
  - **droit → test** : 10 changements de textes réels et passés ; part des propositions acceptées telles quelles, modifiées ou rejetées ; temps gagné.

## Autonomie et supervision humaine
| Action | Qui | Autonomie | Rend la main quand |
|---|---|---|---|
| Ingestion, rapprochements, publication d'un écart de données | Code | Totale, **sans qualification** | Écart au-dessus du seuil : escalade avocat ; exigibilité non vérifiable : pas de publication |
| Classement des libellés, recherche des sources, projets de documents | LLM | Propose seulement | Confiance faible ou citation non concordante : revue ou abstention |
| Nouveau test issu de la veille | LLM | Propose | Toujours : double signature avocat + data analyst, déploiement en observation |
| Qualification, exposition, voie de régularisation | Avocat | — | Toujours humain |

## Limites connues
- France et TVA seulement en V0 ; pas de B2C, d'exportations, d'importations ni de redevables partiels.
- Couverture partielle des flux avant le 01/09/2027 (factures papier des PME, reprises du FEC).
- Dépend de la qualité de l'annuaire de couverture et de la `PieceRef` du FEC.
- Classification des libellés par mots-clés, fragile.
- Aucune donnée réelle testée.

## Gouvernance
- **Règles** : versionnées, un avocat responsable par impôt, revue à chaque loi de finances et mise à jour majeure du BOFiP, journal des changements.
- **Signature des tests** : avocat (règle) + data analyst (code, non-régression).
- **Critères d'arrêt en bêta** : pertinence < 70 % ; revue > 20 min par constat ; moins de 2 clients prêts à payer.
- **Conformité** :
  - AI Act : standard haut risque appliqué volontairement (art. 10, 14, journalisation) ; aucun profilage (art. 5) ;
  - RGPD : DPIA, minimisation, pseudonymisation, responsable de traitement KPMG Avocats ;
  - indépendance : EIP auditées par KPMG exclues.
