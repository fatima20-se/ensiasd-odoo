"""Nettoie les classeurs et prépare les fichiers de migration pour Odoo."""

import argparse
import csv
from datetime import date, datetime, time
import json
from math import isfinite
from pathlib import Path
import re
import unicodedata

from openpyxl import Workbook

from fichiers import DOSSIER, SOURCES, ajouter_feuille, lire_sources


JOURS = ("Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi")


def texte(valeur):
    return " ".join(unicodedata.normalize("NFC", str(valeur or "")).split())


def obligatoire(valeur):
    propre = texte(valeur)
    if not propre:
        raise ValueError("valeur obligatoire manquante")
    return propre


def code(valeur):
    propre = obligatoire(valeur).upper()
    if not re.fullmatch(r"[A-Z0-9]+(?:-[A-Z0-9]+)*", propre):
        raise ValueError("code invalide")
    return propre


def liste_codes(valeur):
    codes = (code(item) for item in re.split(r"[,;]", obligatoire(valeur)))
    return ",".join(dict.fromkeys(codes))


def email(valeur):
    propre = texte(valeur).lower()
    return propre if re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", propre) else ""


def telephone(valeur):
    propre = re.sub(r"[\s().-]", "", texte(valeur))
    if re.fullmatch(r"0[567]\d{8}", propre):
        propre = "+212" + propre[1:]
    elif propre.startswith("00212"):
        propre = "+" + propre[2:]
    return propre if re.fullmatch(r"\+212[567]\d{8}", propre) else ""


def date_iso(valeur):
    if isinstance(valeur, datetime):
        return valeur.date().isoformat()
    if isinstance(valeur, date):
        return valeur.isoformat()
    for format_date in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(obligatoire(valeur), format_date).date().isoformat()
        except ValueError:
            pass
    raise ValueError("date manquante ou invalide")


def naissance(valeur):
    return date_iso(valeur) if texte(valeur) else ""


def nombre(valeur):
    try:
        resultat = float(str(valeur).strip().replace(",", "."))
    except ValueError:
        raise ValueError("nombre manquant ou invalide") from None
    if not isfinite(resultat):
        raise ValueError("nombre non fini")
    return resultat


def note(valeur):
    resultat = nombre(valeur)
    if not 0 <= resultat <= 20:
        raise ValueError("note hors des bornes 0–20")
    return round(resultat, 2)


def poids(valeur):
    propre = obligatoire(valeur)
    return nombre(propre[:-1]) / 100 if propre.endswith("%") else nombre(propre)


def duree_ans(valeur):
    if valeur is None or not str(valeur).strip():
        return ""
    duree = nombre(valeur)
    if duree <= 0 or not duree.is_integer():
        raise ValueError("la durée doit être un nombre entier d’années")
    return int(duree)


def heure(valeur):
    if isinstance(valeur, time):
        return valeur.hour + valeur.minute / 60 + valeur.second / 3600
    propre = texte(valeur).lower()
    match = re.fullmatch(r"(\d{1,2})\s*[:h]\s*(\d{2})", propre)
    if match:
        heures, minutes = map(int, match.groups())
        if minutes >= 60:
            raise ValueError("minutes invalides")
        return heures + minutes / 60
    return nombre(valeur)


def jour(valeur):
    propre = obligatoire(valeur).capitalize()
    if propre not in JOURS:
        raise ValueError("jour hors de la période lundi–samedi")
    return propre


FORMATS = {
    **dict.fromkeys(("code", "cne", "filiere", "matricule", "reference", "module", "professeur", "semestre"), code),
    **dict.fromkeys(("modules", "surveillants"), liste_codes),
    **dict.fromkeys(("debut", "fin"), heure),
    **dict.fromkeys(("controle", "examen"), note),
    "email": email,
    "telephone": telephone,
    "date_naissance": naissance,
    "date": date_iso,
    "coefficient": nombre,
    "poids_controle": poids,
    "cycle": texte,
    "duree_ans": duree_ans,
    "salle": lambda valeur: obligatoire(valeur).upper(),
    "jour": jour,
}


def chevauche(ligne, autre):
    return ligne["debut"] < autre["fin"] and autre["debut"] < ligne["fin"]


class Nettoyage:
    def __init__(self, sources):
        self.sources = sources
        self.propres = {}
        self.journal = []
        self.bilan = []

    def normaliser(self, feuille, brute):
        ligne = {}
        for champ in SOURCES[feuille][1].split():
            if champ == "finale":
                continue
            try:
                ligne[champ] = FORMATS.get(champ, obligatoire)(brute[champ])
            except ValueError as erreur:
                raise ValueError(f"{champ} : {erreur}") from None
        return ligne

    def retrouver(self, feuille, identifiant):
        if identifiant not in self.propres[feuille]:
            raise ValueError(f"{feuille} : référence inconnue {identifiant}")
        return self.propres[feuille][identifiant]

    def preparer(self, feuille, ligne):
        if "filiere" in ligne:
            self.retrouver("Filières", ligne["filiere"])
        if "debut" in ligne and not 0 <= ligne["debut"] < ligne["fin"] <= 24:
            raise ValueError("créneau invalide : début et fin doivent être ordonnés entre 0 h et 24 h")

        if feuille == "Modules":
            if ligne["semestre"] not in {"S1", "S2", "S3", "S4", "S5", "S6"}:
                raise ValueError("semestre invalide")
            if ligne["coefficient"] <= 0 or not 0 <= ligne["poids_controle"] <= 1:
                raise ValueError("coefficient non positif ou poids du contrôle hors de 0–1")
        elif feuille == "Professeurs":
            for module in ligne["modules"].split(","):
                self.retrouver("Modules", module)
        elif feuille in ("Horaires", "Contrôles", "Examens", "Notes"):
            module = self.retrouver("Modules", ligne["module"])
            if feuille == "Horaires":
                prof = self.retrouver("Professeurs", ligne["professeur"])
                if ligne["module"] not in prof["modules"].split(","):
                    raise ValueError("ce professeur n’enseigne pas ce module")
            elif feuille == "Notes":
                etudiant = self.retrouver("Étudiants", ligne["cne"])
                if etudiant["filiere"] != module["filiere"]:
                    raise ValueError("le module n’appartient pas à la filière de l’étudiant")
                p = module["poids_controle"]
                ligne["finale"] = round(ligne["controle"] * p + ligne["examen"] * (1 - p), 2)
            else:
                if ligne["filiere"] != module["filiere"]:
                    raise ValueError("la filière de l’évaluation diffère de celle du module")
                for prof in ligne["surveillants"].split(","):
                    self.retrouver("Professeurs", prof)

    def verifier_creneau(self, feuille, ligne, acceptees):
        if feuille == "Horaires":
            filiere = self.propres["Modules"][ligne["module"]]["filiere"]
            for autre in acceptees:
                meme_filiere = filiere == self.propres["Modules"][autre["module"]]["filiere"]
                meme_ressource = (
                    meme_filiere or ligne["professeur"] == autre["professeur"] or ligne["salle"] == autre["salle"]
                )
                if ligne["jour"] == autre["jour"] and meme_ressource and chevauche(ligne, autre):
                    raise ValueError(f"conflit d’horaire avec {autre['reference']}")
        elif feuille in ("Contrôles", "Examens"):
            surveillants = set(ligne["surveillants"].split(","))
            controles = self.propres["Contrôles"].values() if feuille == "Examens" else ()
            for autre in (*controles, *acceptees):
                meme_ressource = (
                    ligne["filiere"] == autre["filiere"]
                    or ligne["salle"] == autre["salle"]
                    or bool(surveillants.intersection(autre["surveillants"].split(",")))
                )
                if ligne["date"] == autre["date"] and meme_ressource and chevauche(ligne, autre):
                    raise ValueError(f"conflit d’évaluation avec {autre['reference']}")
            semaine = date.fromisoformat(ligne["date"]).weekday()
            for seance in self.propres["Horaires"].values():
                if JOURS.index(seance["jour"]) == semaine and seance["professeur"] in surveillants:
                    if chevauche(ligne, seance):
                        raise ValueError(f"surveillant en cours pendant la séance {seance['reference']}")

    def tracer(self, feuille, numero, decision, motif, avant, apres=None):
        self.journal.append((
            SOURCES[feuille][0], feuille, numero, decision, motif,
            json.dumps(avant, ensure_ascii=False, default=str),
            json.dumps(apres, ensure_ascii=False, default=str) if apres is not None else "",
        ))

    def traiter(self, feuille, cle):
        acceptees = {}
        lignes_origine = {}
        corrigees = doublons = rejetees = 0
        for numero, brute in self.sources[feuille]:
            try:
                ligne = self.normaliser(feuille, brute)
                self.preparer(feuille, ligne)
                identifiant = tuple(ligne[champ] for champ in cle.split())
                if len(identifiant) == 1:
                    identifiant = identifiant[0]
                if identifiant in acceptees:
                    origine = lignes_origine[identifiant]
                    if ligne != acceptees[identifiant]:
                        raise ValueError(f"clé déjà présente à la ligne {origine}, valeurs différentes")
                    doublons += 1
                    self.tracer(feuille, numero, "Doublon", f"Identique à la ligne {origine} après nettoyage", brute)
                    continue
                self.verifier_creneau(feuille, ligne, acceptees.values())
            except ValueError as erreur:
                rejetees += 1
                self.tracer(feuille, numero, "Rejetée", str(erreur), brute)
                continue
            acceptees[identifiant] = ligne
            lignes_origine[identifiant] = numero
            changements = {
                champ: valeur for champ, valeur in ligne.items()
                if valeur != brute[champ] and not (valeur == "" and brute[champ] is None)
            }
            if changements:
                corrigees += 1
                avant = {champ: brute[champ] for champ in changements}
                self.tracer(feuille, numero, "Corrigée", ", ".join(changements), avant, changements)
        self.propres[feuille] = acceptees
        self.bilan.append((feuille, len(self.sources[feuille]), len(acceptees), corrigees, doublons, rejetees))

    def executer(self):
        for feuille, cle in (
            ("Filières", "code"), ("Modules", "code"), ("Professeurs", "matricule"),
            ("Étudiants", "cne"), ("Horaires", "reference"), ("Contrôles", "reference"),
            ("Examens", "reference"), ("Notes", "cne module"),
        ):
            self.traiter(feuille, cle)

    def ecrire_bilan(self, chemin):
        classeur = Workbook()
        classeur.remove(classeur.active)
        totaux = [sum(ligne[index] for ligne in self.bilan) for index in range(1, 6)]
        ajouter_feuille(
            classeur, "Bilan", ["Feuille", "Lues", "Retenues", "Corrigées (parmi les retenues)", "Doublons", "Rejetées"],
            [*self.bilan, ("Total", *totaux)],
        )
        ajouter_feuille(
            classeur, "Journal", ["Fichier", "Feuille", "Ligne Excel", "Décision", "Motif", "Valeurs brutes", "Valeurs retenues"],
            self.journal,
        )
        for feuille, lignes in self.propres.items():
            champs = SOURCES[feuille][1].split()
            ajouter_feuille(classeur, feuille, champs, ([ligne[champ] for champ in champs] for ligne in lignes.values()))
        classeur.save(chemin)
        return totaux


def id_odoo(type_objet, code_objet):
    return f"ensiasd_migration.{type_objet}_{code_objet.lower()}"


def ecrire_csv(dossier, fichier, champs, lignes):
    with (dossier / fichier).open("w", encoding="utf-8", newline="") as flux:
        writer = csv.writer(flux)
        writer.writerow(champs.split())
        writer.writerows(lignes)


def exporter_odoo(dossier, propres):
    dossier.mkdir(parents=True, exist_ok=True)
    filieres, professeurs, modules, etudiants, horaires, notes = (
        propres[feuille].values() for feuille in ("Filières", "Professeurs", "Modules", "Étudiants", "Horaires", "Notes")
    )
    ecrire_csv(dossier, "01_filieres.csv", "id code name", (
        (id_odoo("filiere", ligne["code"]), ligne["code"], ligne["intitule"]) for ligne in filieres
    ))
    ecrire_csv(dossier, "02_professeurs.csv", "id login name email phone group_ids/id", (
        (id_odoo("prof", ligne["matricule"]), f"ensiasd.demo.{ligne['matricule'].lower()}",
         f"{ligne['prenom']} {ligne['nom']}", ligne["email"], ligne["telephone"],
         "base.group_user,ensiasd_gestion.group_professeur")
        for ligne in professeurs
    ))
    ecrire_csv(dossier, "03_modules.csv", "id code name filiere_id/id semestre coefficient poids_controle enseignant_ids/id", (
        (id_odoo("module", ligne["code"]), ligne["code"], ligne["intitule"], id_odoo("filiere", ligne["filiere"]),
         ligne["semestre"], ligne["coefficient"], ligne["poids_controle"],
         ",".join(id_odoo("prof", prof["matricule"]) for prof in professeurs if ligne["code"] in prof["modules"].split(",")))
        for ligne in modules
    ))
    ecrire_csv(dossier, "04_etudiants.csv", "id cne name email phone date_naissance filiere_id/id", (
        (id_odoo("etudiant", ligne["cne"]), ligne["cne"], f"{ligne['prenom']} {ligne['nom']}",
         ligne["email"], ligne["telephone"], ligne["date_naissance"], id_odoo("filiere", ligne["filiere"]))
        for ligne in etudiants
    ))
    ecrire_csv(dossier, "05_horaires.csv", "id module_id/id professeur_id/id jour heure_debut heure_fin salle", (
        (id_odoo("seance", ligne["reference"]), id_odoo("module", ligne["module"]), id_odoo("prof", ligne["professeur"]),
         ligne["jour"], ligne["debut"], ligne["fin"], ligne["salle"])
        for ligne in horaires
    ))
    for feuille, fichier, type_ in (
        ("Contrôles", "06_controles.csv", "controle"), ("Examens", "07_examens.csv", "examen"),
    ):
        ecrire_csv(dossier, fichier, "id type module_id/id date heure_debut heure_fin salle surveillant_ids/id", (
            (id_odoo(type_, ligne["reference"]), type_, id_odoo("module", ligne["module"]),
             ligne["date"], ligne["debut"], ligne["fin"], ligne["salle"],
             ",".join(id_odoo("prof", matricule) for matricule in ligne["surveillants"].split(",")))
            for ligne in propres[feuille].values()
        ))
    ecrire_csv(dossier, "08_notes.csv", "id etudiant_id/id module_id/id note_controle note_examen", (
        (id_odoo("note", f"{ligne['cne']}_{ligne['module']}"), id_odoo("etudiant", ligne["cne"]),
         id_odoo("module", ligne["module"]), ligne["controle"], ligne["examen"])
        for ligne in notes
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DOSSIER / "donnees_brutes")
    parser.add_argument("--sortie", type=Path, default=DOSSIER)
    args = parser.parse_args()
    try:
        nettoyage = Nettoyage(lire_sources(args.source))
        nettoyage.executer()
        exporter_odoo(args.sortie / "import_odoo", nettoyage.propres)
        lues, retenues, corrigees, doublons, rejetees = nettoyage.ecrire_bilan(args.sortie / "resultats_nettoyage.xlsx")
    except (OSError, ValueError, KeyError) as erreur:
        parser.exit(1, f"Nettoyage interrompu : {erreur}\n")
    print(f"{lues} lues, {retenues} retenues (dont {corrigees} corrigées), {doublons} doublons, {rejetees} rejetées.")
