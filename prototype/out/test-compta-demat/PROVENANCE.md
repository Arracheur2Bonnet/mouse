# Test Compta Demat — passage du FEC fictif d'Acme dans le testeur officiel de la DGFiP

## Résultat
- Rapport PDF produit par le testeur lui-même : `rapport-officiel-testeur.pdf` (captures `rapport-officiel-p1..3.png`).
- Verdict du rapport : « La structure du fichier des écritures comptables remis **apparaît conforme** aux dispositions de l'article A.47 A-1 du Livre des procédures fiscales. » Le rapport ajoute lui-même que cette conformité structurelle ne présage pas de la régularité de la comptabilité et ne constitue pas une attestation.
- Log brut du testeur (`log-passage-acme.tsv`) :
  - 18 champs sur 18 reconnus, au bon format ;
  - 14 619 lignes, en-tête compris ;
  - **0 erreur (E), 0 avertissement (A), 0 champ obligatoire absent (O)** ;
  - cumul débit = cumul crédit = 105 874 537,03 €.
- Contre-vérification indépendante : en sommant les colonnes Debit et Credit du FEC en Python, on retrouve 105 874 537,03 € de chaque côté, au centime près.

## Témoins négatifs (le harnais détecte bien les erreurs)
| Témoin | Défaut injecté | Réaction du testeur |
|---|---|---|
| t1 | En-tête : `Debit` renommé `DebitX` | 1 champ obligatoire absent (O) et 1 champ inconnu (S) |
| t2 | 2 dates d'écriture invalides (`20271345`) ; 3 lignes avec débit et crédit renseignés | **2 erreurs bloquantes (E)** sur les dates ; 2 avertissements (A) débit/crédit sur une même ligne (la 3ᵉ ligne n'avait pas de débit, elle est restée correcte) |

Fichiers et logs des témoins : dossier `temoins/`.

## Provenance et méthode
- **Sources du testeur** : https://github.com/DISIC/Test-Compta-Demat, commit `35ab77cd0ea009e12cd14fcc1585fb2cd3d3c9fa` (18/06/2019). Licence CeCILL V2.1, © DGFiP 2014. Version interne `1_00_06`.
- **Interpréteur** : Strawberry Perl 5.42.3 portable, avec DBI et DBD::SQLite (fournis), Net::LDAP et PDF::API2 (installés depuis le CPAN). Il faut aussi **PDF::Table 0.9.10** : `alto2_pdf.pl` utilise l'API de cette époque.
- **Code du testeur : aucune ligne modifiée.** Le harnais `harnais/tcd_harness.pl` refait les étapes non graphiques d'`init.pl` :
  1. création du journal (`init_dossier`, copie conforme des lignes 629 à 679) ;
  2. copie du FEC dans `temp/` ;
  3. appel de la fonction officielle `sub_entete`, qui traduit l'en-tête du FEC en noms de colonnes ;
  4. lancement de `trt_txt.pl` tel quel, avec les paramètres « PCG » et « BIC/IS » et le mode « CTL » (contrôle).
- **Seul remplacement** : le module graphique Tk est remplacé par un module factice de 8 lignes (`harnais/stub/`). Aucune fenêtre ne s'ouvre, et dans le cas nominal le testeur n'en ouvre pas avant la production du PDF.
- **Paramètre `alpage`** : dans l'interface, il est vide en mode testeur, ce qui décale les arguments de la ligne de commande construite par `init.pl`. Le harnais passe `testeur`, ce qui place chaque argument à la position attendue par `trt_txt.pl`.

## Limites
- Les sources publiques sont en version **1_00_06**. L'exécutable Windows diffusé aujourd'hui sur economie.gouv.fr est en version 1.00.10b ; il n'a pas été exécuté ici, car son téléchargement automatisé est bloqué et il ne fonctionne qu'en interface graphique. Pour le faire, il suffit à un membre de l'équipe de le lancer sur `prototype/out/data/530000001FEC20270831.txt` et de joindre son PDF.
- Le testeur vérifie la **structure** (champs, formats, dates, montants), pas la régularité comptable.

## Tentative précédente, écartée
Un premier passage en mode batch avait sauté l'étape `sub_entete`. Le testeur avait alors déclaré absents les champs obligatoires et lu des cumuls à 0. Ce passage n'est pas une preuve et a été écarté ; seul le passage ci-dessus compte.

## Reproduire
```
perl harnais/tcd_harness.pl <dossier src/testeur du dépôt> prototype/out/data/530000001FEC20270831.txt PCG BIC
```
Le PDF s'écrit dans `../rapports/`, et le log dans `<testeur>/log/altoweb2.db` (à lire avec `harnais/summarize.py`).
