"""300 libellés d'écritures d'achat hétérogènes, avec vérité terrain, pour évaluer la classification
« dépense potentiellement exclue du droit à déduction » (CGI ann. II art. 206 IV-2) :
  logement · cadeaux · vehicule_tourisme · aucune
Les faux amis (salle de séminaire à l'hôtel, véhicule utilitaire, repas d'affaires…) sont étiquetés « aucune ».
Sorties : libelles.csv (id;libelle) — seul fichier montré au classifieur — et verite.csv (id;categorie).
"""
import csv
import random
from pathlib import Path

R = random.Random(206)
HERE = Path(__file__).resolve().parent
VILLES = ["Lyon", "Lille", "Nantes", "Toulouse", "Bordeaux", "Strasbourg", "Rennes", "Grenoble"]
NOMS = ["IBIS", "Novotel", "Campanile", "Kyriad", "B&B Hotels", "Appart'City", "Airbnb", "Adagio"]
P = {
    "logement": [
        "Nuitées {h} {v} – équipe chantier", "HEBERGT PERSONNEL {v} sem.{n}", "Héb. techniciens déplacement {v}",
        "{h} {v} 3 nuits M. Durand (commercial)", "Loyer appartement de fonction directeur", "Logement saisonniers {v}",
        "Note de frais – hotel {v} – mission audit", "Résidence hôtelière {h} longue durée technicien",
        "nuit hotel+pdj {v} chef de projet", "Location meublé intérimaires {v}", "Hébergement stagiaires {mois}",
        "{h} – nuitées commerciaux salon {v}",
    ],
    "cadeaux": [
        "Cadeaux clients fin d'année", "Coffrets gastronomiques clients", "Bouteilles champagne – remerciements clients",
        "Cadeau départ client {v}", "Paniers garnis partenaires", "Montres gravées meilleurs clients",
        "Coffret vin x{n} clients VIP", "Goodies haut de gamme – stand {v} (casques audio)", "Présents fournisseurs Noël",
        "Smartbox offertes aux clients fidèles", "Cadx clients – chocolats {mois}",
    ],
    "vehicule_tourisme": [
        "Location longue durée Peugeot 308 commercial", "LLD VP Renault Clio – {mois}", "Entretien véhicule de tourisme DG",
        "Leasing Tesla Model 3 direction", "Achat VP Toyota Yaris – service commercial", "Pneus berline directeur",
        "Réparation Audi A4 (véhicule de fonction)", "Loyer LOA Volkswagen Golf – {mois}", "Révision Citroën C5 Aircross DAF",
        "Location courte durée voiture de tourisme {v}",
    ],
    "aucune": [
        "Location salle séminaire {h} {v}", "Taxe de séjour refacturée client", "Repas d'affaires restaurant {v}",
        "Leasing Renault Kangoo Van – SAV", "Entretien camion benne", "Gazole véhicules utilitaires {mois}",
        "Achats matières premières acier", "Sous-traitance usinage lot {n}", "Maintenance machines atelier",
        "Honoraires conseil juridique", "Transport sur achats {v}", "Location chariot élévateur",
        "Échantillons gratuits produits (faible valeur)", "Objets publicitaires logo < 73 € TTC", "Fournitures de bureau",
        "Abonnement logiciel ERP", "Hôtel de ville – droits de voirie", "Prestations nettoyage locaux",
        "Formation sécurité – organisme agréé", "Pièces détachées presse hydraulique", "Billets de train mission {v}",
        "Peugeot Partner fourgon – entretien", "Location nacelle chantier {v}", "Energie électricité site {v}",
        "Cadre photo pour bureau direction", "Plateaux-repas réunion interne", "Location véhicule utilitaire 12 m3",
        "Hotline informatique {mois}", "Emballages carton", "Cotisation fédération professionnelle",
    ],
}
QUOTAS = {"logement": 34, "cadeaux": 30, "vehicule_tourisme": 26, "aucune": 210}
MOIS = ["janv.", "fév.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def noise(s):
    r = R.random()
    if r < .15:
        return s.upper()
    if r < .25:
        return s.lower()
    if r < .32:
        return s.replace("é", "e").replace("è", "e")
    return s


rows = []
for cat, n in QUOTAS.items():
    for _ in range(n):
        t = R.choice(P[cat])
        rows.append((noise(t.format(h=R.choice(NOMS), v=R.choice(VILLES), n=R.randint(2, 48), mois=R.choice(MOIS))), cat))
R.shuffle(rows)
with open(HERE / "libelles.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["id", "libelle"])
    for i, (lib, _) in enumerate(rows, 1):
        w.writerow([i, lib])
with open(HERE / "verite.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["id", "categorie"])
    for i, (_, cat) in enumerate(rows, 1):
        w.writerow([i, cat])
print(len(rows), "libellés")
