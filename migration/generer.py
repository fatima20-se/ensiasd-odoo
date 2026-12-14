"""Génère les sept classeurs fictifs du scénario de migration ENSIASD."""

import argparse
from datetime import date, time, timedelta
from pathlib import Path
from random import Random

from openpyxl import Workbook

from fichiers import DOSSIER, SOURCES, ajouter_feuille


NOMS = ("Alaoui", "Amrani", "Bennani", "Benjelloun", "El Fassi", "Idrissi", "Lahlou", "Mansouri", "Tazi")
PRENOMS = ("Meryem", "Youssef", "Salma", "Ilyas", "Hajar", "Anas", "Inès", "Adam", "Nour")
PROFESSEURS = (
    ("Sara", "El-Ateif"), ("Basma", "Saad"), ("Adil", "Baqach"),
    ("Imad", "El Hanouti"), ("Mohamed Saad", "Azizi"), ("Safae", "Smiri"),
    ("Latifa", "Rassam"), ("Loubna", "Karbil"), ("Said", "Ait Temghart"),
    ("Mohcine", "Boudhane"), ("Hasnae", "L’Amrani"), ("Hind", "Ait Mait"),
)
PARCOURS = (
    ("AP", "Cycle préparatoire", "Préparatoire", 2),
    ("IL", "Ingénierie Logicielle", "Ingénieur", 3),
    ("SDBDIA", "Sciences des Données, Big Data & IA", "Ingénieur", 3),
    ("SITCN", "Sécurité IT et Confiance Numérique", "Ingénieur", 3),
    ("DEIS", "Data Engineering and Intelligent Systems", "Ingénieur", 3),
    ("MGSI", "Management et Gouvernance des Systèmes d’Information", "Ingénieur", 3),
)
MATIERES = {
    "AP": ("Analyse", "Algèbre", "Physique", "Algorithmique et programmation"),
    "IL": ("Mathématiques appliquées", "Algorithmes et programmation", "POO en Java", "Réseaux informatiques"),
    "SDBDIA": ("Mathématiques pour l’intelligence artificielle", "Analyse numérique matricielle et statistique",
               "Algorithmique et programmation", "Réseaux informatiques"),
    "SITCN": ("Architecture des ordinateurs et systèmes d’exploitation", "Algorithmes et POO en Java",
              "Structures de données et Python", "Réseaux informatiques"),
    "DEIS": ("Probability and Statistics for Data Science", "Software Engineering Fundamentals",
             "Technical English Communication", "Learning Skills and Critical Thinking"),
    "MGSI": ("Stratégie d’entreprise et SI", "Réseaux et administration des systèmes",
             "Algorithmique et programmation", "Mathématiques appliquées"),
}
JOURS = ("Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi")
EFFECTIF_PAR_PARCOURS = 8
DEBUT_CONTROLES = date(2026, 10, 19)
DEBUT_EXAMENS = date(2026, 12, 7)


def donnees():
    hasard = Random(42)
    tables = {nom: [] for nom in SOURCES}
    tables["Filières"] = [list(parcours) for parcours in PARCOURS]
    affectations = [[] for _ in PROFESSEURS]
    for f, (filiere, _, cycle, _) in enumerate(PARCOURS):
        salle = f"A{101 + f}"
        for index, intitule in enumerate(MATIERES[filiere]):
            module = f"{filiere}-{index + 1:02d}"
            poids = (0.4, 0.35, 0.5)[index % 3]
            rang_module = len(tables["Modules"])
            tables["Modules"].append([module, intitule, filiere, "S1", 2 + index % 2, poids])
            prof = rang_module % len(PROFESSEURS)
            affectations[prof].append(module)
            tranche, jour = divmod(rang_module, len(JOURS))
            debut = 8 + 1.5 * tranche
            tables["Horaires"].append(
                [f"H-{module}", module, f"P{prof+1:03d}", JOURS[jour], debut, debut + 1.5, salle]
            )
            surveillants = f"P{prof+1:03d}"
            if index == 0:
                surveillants += f",P{(prof + 1) % len(PROFESSEURS) + 1:03d}"
            semaine, jour = divmod(rang_module // 2, len(JOURS))
            debut = 14 + 2 * (rang_module % 2)
            for feuille, prefixe, premier_jour, duree in (
                ("Contrôles", "C", DEBUT_CONTROLES, 1.5),
                ("Examens", "E", DEBUT_EXAMENS, 2),
            ):
                jour_epreuve = premier_jour + timedelta(days=7 * semaine + jour)
                tables[feuille].append(
                    [f"{prefixe}-{module}", module, filiere, jour_epreuve.isoformat(),
                     debut, debut + duree, salle, surveillants]
                )
            for rang in range(EFFECTIF_PAR_PARCOURS):
                cne = f"X{f * EFFECTIF_PAR_PARCOURS + rang + 1:09d}"
                controle = hasard.randrange(28, 77) / 4
                examen = hasard.randrange(28, 77) / 4
                finale = round(controle * poids + examen * (1 - poids), 2)
                tables["Notes"].append([cne, module, controle, examen, finale])
        for rang in range(EFFECTIF_PAR_PARCOURS):
            numero = f * EFFECTIF_PAR_PARCOURS + rang + 1
            nom = NOMS[(rang + f * 3) % len(NOMS)]
            prenom = PRENOMS[(rang * 2 + rang // len(NOMS) + f) % len(PRENOMS)]
            premiere_annee_naissance = 2007 if cycle == "Préparatoire" else 2004
            naissance = date(premiere_annee_naissance + numero % 2, 1 + numero % 12, 1 + numero % 28)
            tables["Étudiants"].append(
                [f"X{numero:09d}", nom, prenom, f"etudiant{numero:02d}@ensiasd.example",
                 f"+212600000{numero:03d}", naissance.isoformat(), filiere]
            )
    for numero, ((prenom, nom), modules) in enumerate(zip(PROFESSEURS, affectations), 1):
        tables["Professeurs"].append(
            [f"P{numero:03d}", nom, prenom, f"prof{numero:02d}@ensiasd.example",
             None, ",".join(modules)]
        )
    injecter_anomalies(tables)
    return tables


def injecter_anomalies(tables):
    tables["Filières"].append([" ap ", " Cycle préparatoire ", "Préparatoire", 2])

    etudiants = tables["Étudiants"]
    etudiants.append(etudiants[0].copy())
    etudiants[0][0] = " x000000001 "
    naissance = date.fromisoformat(etudiants[0][5])
    etudiants[0][3:6] = [" ETUDIANT01@ENSIASD.EXAMPLE ", "06 00 00 00 01", naissance.strftime("%d/%m/%Y")]
    etudiants[1][3] = "email-oublie-arobase"
    etudiants[2][4] = None
    etudiants.append([None, "Hamidi", "Sara", "sara@ensiasd.example", None, None, "AP"])
    etudiants.append(["X000000099", "Rami", "Ali", None, None, "2005-03-12", "BIO"])

    profs = tables["Professeurs"]
    profs.append(profs[0].copy())
    profs[0][0] = " p001 "
    profs[0][3] = " PROF01@ENSIASD.EXAMPLE "
    profs[0][5] = " " + profs[0][5].lower().replace(",", " ; ") + " "
    profs.append(["P099", "Aziz", "Leïla", None, None, "AP-99"])

    modules = tables["Modules"]
    modules[0][2:] = [" ap ", " s1 ", "2,0", "40 %"]
    modules.append(["AP-99", "Atelier de programmation", "AP", "S1", 2, "140 %"])

    horaires = tables["Horaires"]
    horaires[0][3:] = [" lundi ", time(8), "09h30", " a101 "]
    horaires.append(["H-EXTRA-1", "AP-01", "P001", "Lundi", "09:00", "10:00", "A101"])
    horaires.append(["H-EXTRA-2", "AP-02", "P001", "Jeudi", "13:00", "14:30", "A102"])
    horaires.append(["H-EXTRA-3", "AP-01", "P001", "Jeudi", "14:30", "13:00", "A102"])

    controles = tables["Contrôles"]
    jour_controle = DEBUT_CONTROLES.strftime("%d/%m/%Y")
    controles[0][3:] = [jour_controle, "14:00", "15,50", " a101 ", " p001 ; p002 "]
    controles.append(["C-EXTRA-1", "AP-02", "AP", jour_controle, 14, 15, "A101", "P003"])
    controles.append(["C-EXTRA-2", "AP-01", "AP", jour_controle, 8, 9, "A102", "P001"])

    examens = tables["Examens"]
    examens[0][3:6] = [DEBUT_EXAMENS.strftime("%d-%m-%Y"), "14h00", time(16)]
    examens.append(["E-EXTRA-1", "SDBDIA-02", "SDBDIA", "31/11/2026", 10, 12, "A103", "P005"])
    examens.append(["E-EXTRA-2", "SDBDIA-02", "SDBDIA", "08/12/2026", 10, 12, "A103", "P099"])

    notes = tables["Notes"]
    notes.append(notes[0].copy())
    notes[0][2] = str(notes[0][2]).replace(".", ",")
    notes[1][4] = 2
    notes[2][4] = None
    notes.append(["X000000001", "AP-02", 22, 15, 18])
    notes.append(["X000000002", "AP-02", 12, None, None])
    notes.append(["X000000999", "AP-02", 15, 15, 15])
    notes.append(["X000000001", "SDBDIA-01", 12, 13, 12.6])


def generer(dossier):
    dossier.mkdir(parents=True, exist_ok=True)
    classeurs = {}
    for nom, lignes in donnees().items():
        fichier, champs = SOURCES[nom]
        if fichier not in classeurs:
            classeur = Workbook()
            classeur.remove(classeur.active)
            classeurs[fichier] = classeur
        ajouter_feuille(classeurs[fichier], nom, champs.split(), lignes)
    for fichier, classeur in classeurs.items():
        classeur.save(dossier / fichier)
    print(f"{len(classeurs)} classeurs générés dans {dossier}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sortie", type=Path, default=DOSSIER / "donnees_brutes")
    generer(parser.parse_args().sortie)
