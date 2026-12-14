"""Vérifie les livrables de migration et génère le rapport de contrôle qualité."""

import argparse
from collections import Counter
import csv
from datetime import date
from itertools import combinations
import json
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference

from fichiers import DOSSIER, SOURCES, ajouter_feuille, lire_sources
from nettoyer import id_odoo


EXPORTS = {
    "Filières": ("01_filieres.csv", "filiere", ("code",)),
    "Professeurs": ("02_professeurs.csv", "prof", ("matricule",)),
    "Modules": ("03_modules.csv", "module", ("code",)),
    "Étudiants": ("04_etudiants.csv", "etudiant", ("cne",)),
    "Horaires": ("05_horaires.csv", "seance", ("reference",)),
    "Contrôles": ("06_controles.csv", "controle", ("reference",)),
    "Examens": ("07_examens.csv", "examen", ("reference",)),
    "Notes": ("08_notes.csv", "note", ("cne", "module")),
}
RELATIONS = {
    "filiere_id/id": "Filières", "enseignant_ids/id": "Professeurs", "professeur_id/id": "Professeurs",
    "surveillant_ids/id": "Professeurs", "module_id/id": "Modules", "etudiant_id/id": "Étudiants",
}
JOURS = ("Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche")


def lire_feuille(feuille):
    lignes = feuille.values
    champs = next(lignes)
    return [dict(zip(champs, ligne)) for ligne in lignes]


def lire_csv(dossier):
    exports = {}
    for feuille, (fichier, _, _) in EXPORTS.items():
        with (dossier / fichier).open(encoding="utf-8", newline="") as flux:
            exports[feuille] = list(csv.DictReader(flux))
    return exports


def comparer_source(sources, propres, journal):
    erreurs = [f"Feuille inconnue dans le journal : {ligne['Feuille']}" for ligne in journal if ligne["Feuille"] not in SOURCES]
    for feuille, (fichier, champs) in SOURCES.items():
        brutes = dict(sources[feuille])
        traces = [ligne for ligne in journal if ligne["Feuille"] == feuille]
        index = {ligne["Ligne Excel"]: ligne for ligne in traces}
        if len(index) != len(traces) or not index.keys() <= brutes.keys():
            erreurs.append(f"{feuille} : ligne de journal dupliquée ou introuvable")
        reconstruites = []
        for numero, brute in brutes.items():
            ligne = {champ: brute[champ] for champ in champs.split()}
            trace = index.get(numero)
            if trace:
                decision = trace["Décision"]
                avant = json.loads(trace["Valeurs brutes"])
                # Le journal sérialise les cellules Excel de date et d’heure en texte.
                brute_json = json.loads(json.dumps(brute, default=str))
                if trace["Fichier"] != fichier or any(k not in brute_json or brute_json[k] != v for k, v in avant.items()):
                    erreurs.append(f"{feuille}, ligne {numero} : valeurs brutes du journal incohérentes")
                if decision in ("Doublon", "Rejetée"):
                    continue
                if decision != "Corrigée":
                    erreurs.append(f"{feuille}, ligne {numero} : décision inconnue")
                else:
                    ligne.update(json.loads(trace["Valeurs retenues"]))
            reconstruites.append({champ: None if valeur == "" else valeur for champ, valeur in ligne.items()})
        if propres[feuille] != reconstruites:
            erreurs.append(f"{feuille} : la feuille nettoyée diffère du résultat décrit par le journal")
    return erreurs


def comparer_exports(propres, exports):
    attendus = {
        feuille: {id_odoo(type_, "_".join(ligne[champ] for champ in cle)): ligne for ligne in propres[feuille]}
        for feuille, (_, type_, cle) in EXPORTS.items()
    }
    erreurs_id = []
    erreurs_liens = []
    ids = set()
    for feuille, lignes in exports.items():
        externes = {ligne["id"] for ligne in lignes}
        if len(externes) != len(lignes) or ids.intersection(externes) or externes != attendus[feuille].keys():
            erreurs_id.append(feuille)
        ids.update(externes)
        for ligne in lignes:
            for champ in RELATIONS.keys() & ligne.keys():
                cibles = set(ligne[champ].split(",")) if ligne[champ] else set()
                if not cibles <= attendus[RELATIONS[champ]].keys():
                    erreurs_liens.append(f"{ligne['id']} ({champ})")
    return attendus, erreurs_id, erreurs_liens


def verifier_notes(propres, exports, attendus):
    modules = {ligne["code"]: ligne for ligne in propres["Modules"]}
    etudiants = {ligne["cne"]: ligne for ligne in propres["Étudiants"]}
    observe = set()
    erreurs = []
    for ligne in exports["Notes"]:
        source = attendus["Notes"].get(ligne["id"])
        if source is None:
            erreurs.append(ligne["id"])
            continue
        cne, code = source["cne"], source["module"]
        module = modules.get(code)
        etudiant = etudiants.get(cne)
        controle, examen = float(ligne["note_controle"]), float(ligne["note_examen"])
        if not module or not etudiant or etudiant["filiere"] != module["filiere"]:
            erreurs.append(ligne["id"])
            continue
        poids = module["poids_controle"]
        if (
            ligne["etudiant_id/id"] != id_odoo("etudiant", cne)
            or ligne["module_id/id"] != id_odoo("module", code)
            or not (0 <= controle <= 20 and 0 <= examen <= 20)
            or (controle, examen) != (source["controle"], source["examen"])
            or round(controle * poids + examen * (1 - poids), 2) != source["finale"]
            or (cne, code) in observe
        ):
            erreurs.append(ligne["id"])
        observe.add((cne, code))
    return erreurs


def verifier_horaires(propres):
    modules = {ligne["code"]: ligne["filiere"] for ligne in propres["Modules"]}
    affectations = {ligne["matricule"]: ligne["modules"].split(",") for ligne in propres["Professeurs"]}
    calendrier = {}
    erreurs = []
    seances = propres["Horaires"]
    evaluations = propres["Contrôles"] + propres["Examens"]
    for ligne in seances:
        if ligne["module"] not in affectations.get(ligne["professeur"], ()):
            erreurs.append(f"{ligne['reference']} : professeur sans affectation")
        ressources = {("salle", ligne["salle"]), ("filiere", modules[ligne["module"]]), ("prof", ligne["professeur"])}
        calendrier.setdefault(("cours", ligne["jour"]), []).append((ligne, ressources))
    for ligne in evaluations:
        surveillants = set(ligne["surveillants"].split(","))
        ressources = {("salle", ligne["salle"]), ("filiere", ligne["filiere"])}
        ressources.update(("prof", surveillant) for surveillant in surveillants)
        calendrier.setdefault(("évaluation", ligne["date"]), []).append((ligne, ressources))
        jour = JOURS[date.fromisoformat(ligne["date"]).weekday()]
        for seance in seances:
            if seance["jour"] == jour and seance["professeur"] in surveillants and chevauche(seance, ligne):
                erreurs.append(f"{ligne['reference']} : surveillant en cours ({seance['reference']})")
    for creneaux in calendrier.values():
        for ligne, _ in creneaux:
            if not 0 <= ligne["debut"] < ligne["fin"] <= 24:
                erreurs.append(f"{ligne['reference']} : intervalle invalide")
        for (ligne, ressources), (autre, autres) in combinations(creneaux, 2):
            if ressources & autres and chevauche(ligne, autre):
                erreurs.append(f"{ligne['reference']} et {autre['reference']} : ressources en conflit")
    return erreurs


def chevauche(ligne, autre):
    return ligne["debut"] < autre["fin"] and autre["debut"] < ligne["fin"]


def couverture_parcours(propres):
    effectifs = Counter(ligne["filiere"] for ligne in propres["Étudiants"])
    modules = {ligne["code"]: ligne["filiere"] for ligne in propres["Modules"]}
    nb_modules = Counter(modules.values())
    notes = Counter(modules[ligne["module"]] for ligne in propres["Notes"])
    couverture = []
    for parcours in propres["Filières"]:
        code = parcours["code"]
        attendues = effectifs[code] * nb_modules[code]
        couverture.append((code, effectifs[code], nb_modules[code], attendues, notes[code],
                           notes[code] / attendues if attendues else None))
    return couverture


def ecrire_rapport(chemin, indicateurs, controles, journal, couverture):
    rapport = Workbook()
    rapport.remove(rapport.active)
    ajouter_feuille(rapport, "Indicateurs", [
        "Feuille", "Lues", "Retenues", "Corrigées parmi les retenues", "Doublons", "Rejetées", "Taux de conservation",
    ], indicateurs)
    synthese = rapport["Indicateurs"]
    for cellule in synthese["G"][1:]:
        cellule.number_format = "0.0%"
    graphique = BarChart()
    graphique.type = "bar"
    graphique.title = "Lignes écartées par feuille"
    graphique.x_axis.title = "Lignes"
    graphique.add_data(Reference(synthese, min_col=5, max_col=6, min_row=1, max_row=len(indicateurs)), titles_from_data=True)
    graphique.set_categories(Reference(synthese, min_col=1, min_row=2, max_row=len(indicateurs)))
    graphique.width = 22
    synthese.add_chart(graphique, "A13")
    ajouter_feuille(rapport, "Couverture", [
        "Parcours", "Étudiants", "Modules", "Notes attendues", "Notes retenues", "Couverture",
    ], couverture)
    for cellule in rapport["Couverture"]["F"][1:]:
        cellule.number_format = "0.0%"
    ajouter_feuille(rapport, "Contrôles", ["Contrôle", "Résultat", "Constat"], controles)
    rejets = Counter((ligne["Feuille"], ligne["Motif"]) for ligne in journal if ligne["Décision"] == "Rejetée")
    ajouter_feuille(rapport, "Motifs de rejet", ["Feuille", "Motif", "Lignes"], (
        (feuille, motif, nombre) for (feuille, motif), nombre in rejets.items()
    ))
    rapport.save(chemin)


def executer(source, dossier):
    sources = lire_sources(source)
    classeur = load_workbook(dossier / "resultats_nettoyage.xlsx", read_only=True, data_only=True)
    try:
        propres = {feuille: lire_feuille(classeur[feuille]) for feuille in SOURCES}
        journal = lire_feuille(classeur["Journal"])
        bilan = list(classeur["Bilan"].values)[1:]
    finally:
        classeur.close()
    exports = lire_csv(dossier / "import_odoo")
    controles = []

    def enregistrer(nom, erreurs, constat):
        controles.append((nom, "ÉCHEC" if erreurs else "OK", " | ".join(erreurs[:5]) if erreurs else constat))

    indicateurs = []
    ecarts = []
    for feuille in SOURCES:
        statuts = Counter(ligne["Décision"] for ligne in journal if ligne["Feuille"] == feuille)
        lues, retenues = len(sources[feuille]), len(propres[feuille])
        corrigees, doublons, rejetees = (statuts[statut] for statut in ("Corrigée", "Doublon", "Rejetée"))
        indicateurs.append((feuille, lues, retenues, corrigees, doublons, rejetees, retenues / lues if lues else 0))
        if lues != retenues + doublons + rejetees or corrigees > retenues:
            ecarts.append(feuille)
    sommes = [sum(ligne[i] for ligne in indicateurs) for i in range(1, 6)]
    indicateurs.append(("Total", *sommes, sommes[1] / sommes[0] if sommes[0] else 0))
    if Counter(ligne[:6] for ligne in indicateurs) != Counter(bilan):
        ecarts.append("Totaux différents du bilan du nettoyage")
    enregistrer("Réconciliation des volumes", ecarts, f"{sommes[0]} lues = {sommes[1]} retenues + {sommes[3]} doublons + {sommes[4]} rejets")
    enregistrer("Traçabilité du nettoyage", comparer_source(sources, propres, journal), f"{len(journal)} décisions vérifiées dans les sources")
    attendus, erreurs_id, erreurs_liens = comparer_exports(propres, exports)
    enregistrer("Unicité et exhaustivité des ID externes", erreurs_id, f"{sum(map(len, exports.values()))} ID dans 8 CSV")
    enregistrer("Intégrité des références des CSV", erreurs_liens, "Les relations pointent vers les ID du modèle attendu.")
    enregistrer("Notes et correspondance Excel–CSV", verifier_notes(propres, exports, attendus), f"{len(propres['Notes'])} notes contrôlées")
    enregistrer("Affectations et conflits de créneau", verifier_horaires(propres), "Séances, contrôles et examens vérifiés sur le jeu nettoyé.")
    couverture = couverture_parcours(propres)
    enregistrer("Couverture des notes du semestre", [
        f"{code} : {notes} sur {attendues}" for code, _, _, attendues, notes, _ in couverture if notes != attendues
    ], f"{len(propres['Notes'])} notes attendues pour {len(couverture)} parcours dans ce scénario.")
    chemin = dossier / "controle_qualite.xlsx"
    ecrire_rapport(chemin, indicateurs, controles, journal, couverture)
    print(*(" | ".join(controle) for controle in controles), sep="\n")
    print(chemin)
    return all(statut == "OK" for _, statut, _ in controles)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DOSSIER / "donnees_brutes")
    parser.add_argument("--resultats", type=Path, default=DOSSIER)
    args = parser.parse_args()
    try:
        ok = executer(args.source, args.resultats)
    except (OSError, KeyError, ValueError) as erreur:
        parser.exit(1, f"Contrôle interrompu : {erreur}\n")
    raise SystemExit(0 if ok else 1)
