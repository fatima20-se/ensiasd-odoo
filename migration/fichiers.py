from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


DOSSIER = Path(__file__).resolve().parent
SOURCES = {
    "Étudiants": ("01_etudiants.xlsx", "cne nom prenom email telephone date_naissance filiere"),
    "Professeurs": ("02_professeurs.xlsx", "matricule nom prenom email telephone modules"),
    "Filières": ("03_modules_filieres.xlsx", "code intitule cycle duree_ans"),
    "Modules": ("03_modules_filieres.xlsx", "code intitule filiere semestre coefficient poids_controle"),
    "Horaires": ("04_horaires.xlsx", "reference module professeur jour debut fin salle"),
    "Contrôles": ("05_controles.xlsx", "reference module filiere date debut fin salle surveillants"),
    "Examens": ("06_examens.xlsx", "reference module filiere date debut fin salle surveillants"),
    "Notes": ("07_notes.xlsx", "cne module controle examen finale"),
}
COLONNES_FACULTATIVES = {"Filières": {"cycle", "duree_ans"}}


def lire_sources(dossier):
    sources = {}
    for nom, (fichier, champs) in SOURCES.items():
        classeur = load_workbook(dossier / fichier, read_only=True, data_only=True)
        try:
            lignes = classeur[nom].values
            colonnes = list(next(lignes, ()))
            facultatives = COLONNES_FACULTATIVES.get(nom, set())
            obligatoires = set(champs.split()) - facultatives
            if len(colonnes) != len(set(colonnes)) or not obligatoires <= set(colonnes):
                raise ValueError(f"{fichier}, feuille {nom} : en-têtes absents ou en double.")
            sources[nom] = [
                (numero, {**dict.fromkeys(facultatives), **dict(zip(colonnes, valeurs))})
                for numero, valeurs in enumerate(lignes, 2)
                if any(valeur is not None and valeur != "" for valeur in valeurs)
            ]
        finally:
            classeur.close()
    return sources


def ajouter_feuille(classeur, nom, colonnes, lignes):
    feuille = classeur.create_sheet(nom)
    feuille.append(colonnes)
    for ligne in lignes:
        feuille.append(ligne)
        for cellule in feuille[feuille.max_row]:
            if cellule.data_type in ("f", "e"):
                cellule.data_type = "s"
    for cellule in feuille[1]:
        cellule.fill = PatternFill("solid", fgColor="184E52")
        cellule.font = Font(bold=True, color="FFFFFF")
    feuille.freeze_panes = "A2"
    feuille.auto_filter.ref = feuille.dimensions
    for index, cellules in enumerate(feuille.columns, 1):
        largeur = max(len(str(c.value)) for c in cellules if c.value is not None)
        feuille.column_dimensions[get_column_letter(index)].width = min(largeur + 3, 76)
