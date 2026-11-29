### Chaîne « droit → test » exercée sur un texte réel : exigibilité des AIC (CGI art. 269-2 d ; CIBS art. L. 214-3)

**Protocole**
1. **Entrée** : le texte de l'art. 269-2 d (version 2023–2026) et le contrat de données, rien d'autre. Un agent LLM (Claude) n'a vu ni le moteur, ni les autres fiches, ni les données.
2. **Proposition de l'IA**, produite en **2 min 12 s** (13:49:58 → 13:52:10) : une fiche de test complète avec ses incertitudes, une fonction d'exigibilité, un test sur les données, et 12 cas unitaires qui passent.
3. **Relecture** par l'équipe projet, et non par un avocat : à refaire par l'avocat responsable et un data analyst (double signature). Le code a été **accepté sans modification** et exécuté sur trois jeux de données.

**Résultats**

| Jeu | Constats du test généré | Lecture |
|---|---|---|
| Référence | 5 mois à −84 000 € (sept. 2026, déc. 2026, mars, juin et août 2027) | Ce sont exactement les 5 AIC non autoliquidées de l'anomalie A09. Aucune fausse alerte. |
| Aveugle n°2, base | les mêmes 5 mois | Anomalie de base A09. |
| Aveugle n°2, données | les mêmes + **mai 2027 : −7 700 €** | **C01 détectée au montant exact**, alors que le V0.1 ne la signalait qu'avec un montant faussé. **Pas de fausse alerte sur le piège P07** (AIC livrée en décembre, facturée en janvier, déclarée en janvier : correct). C'est justement le piège qui produisait la fausse alerte ±8 237 € du V0.1. |

**Ce que la relecture garde ouvert** (à trancher par l'avocat, signalé par l'IA elle-même)
- Une facture datée **avant** la livraison rend-elle la taxe exigible dès la facture ? Le test retient la livraison par défaut ; l'option est paramétrable.
- La « délivrance » de la facture est approchée par la `PieceDate` du FEC.
- La portée de l'amende de l'art. 1788 A-4 en cas de simple décalage de période.

**Ce que cela montre, et ce que cela ne montre pas**
- **Montré** : sur un texte réel, l'IA produit en quelques minutes un test exécutable, juste sur les cas testés, qui corrige une faiblesse mesurée du moteur. L'avocat n'a plus qu'à trancher les incertitudes qu'elle a elle-même listées.
- **Pas montré** : un taux de réussite. C'est **un seul cas** (n = 1). Le protocole cible, critère de sortie du POC, porte sur 10 changements de textes réels et passés, avec des cas écrits **avant** la génération, et publie la part des tests acceptés, modifiés ou rejetés.
- Le test n'est **pas intégré** au moteur gelé V0.1, pour ne pas fausser la mesure en aveugle. Il entre dans le V0.2.
