"""Charge les huit CSV dans l’ORM Odoo et contrôle les résultats en transaction."""

import csv
from pathlib import Path

from odoo import Command, release


ORDRE_IMPORT = (
    ("01_filieres.csv", "ensiasd.filiere"),
    ("02_professeurs.csv", "res.users"),
    ("03_modules.csv", "ensiasd.module"),
    ("04_etudiants.csv", "ensiasd.etudiant"),
    ("05_horaires.csv", "ensiasd.seance"),
    ("06_controles.csv", "ensiasd.evaluation"),
    ("07_examens.csv", "ensiasd.evaluation"),
    ("08_notes.csv", "ensiasd.note"),
)


def charger(env, dossier):
    resultats = {}
    for fichier, modele in ORDRE_IMPORT:
        with (dossier / fichier).open(encoding="utf-8", newline="") as flux:
            lecteur = csv.reader(flux)
            champs = next(lecteur)
            lignes = list(lecteur)
        objet = env[modele].with_context(import_file=True, no_reset_password=True, tracking_disable=True)
        resultat = objet.load(champs, lignes)
        erreurs = [message["message"] for message in resultat["messages"] if message["type"] == "error"]
        if erreurs or len(resultat["ids"] or []) != len(lignes):
            raise ValueError(f"{fichier} : {' | '.join(erreurs) or 'effectif inattendu'}")
        env.flush_all()
        par_id_externe = {ligne[0]: env.ref(ligne[0]) for ligne in lignes}
        if set(resultat["ids"]) != {rec.id for rec in par_id_externe.values()}:
            raise ValueError(f"{fichier} : discordance entre enregistrements chargés et ID externes")
        resultats[fichier] = par_id_externe
        print(f"{fichier} | {len(lignes)} chargées | {len(resultat['messages'])} message(s)")
    return resultats


def verifier_notes(dossier, resultats):
    chemin = dossier / "08_notes.csv"
    notes = resultats[chemin.name]
    with chemin.open(encoding="utf-8", newline="") as flux:
        for ligne in csv.DictReader(flux):
            note = notes[ligne["id"]]
            controle, examen = float(ligne["note_controle"]), float(ligne["note_examen"])
            etudiant = resultats["04_etudiants.csv"][ligne["etudiant_id/id"]]
            module = resultats["03_modules.csv"][ligne["module_id/id"]]
            poids = module.poids_controle
            finale = round(controle * poids + examen * (1 - poids), 2)
            if (
                note.etudiant_id != etudiant or note.module_id != module
                or (note.note_controle, note.note_examen) != (controle, examen)
                or note.note_finale != finale
            ):
                raise ValueError(f"Notes : comparaison Odoo–CSV échouée pour {ligne['id']}")
    print(f"Notes | {len(notes)} relations et calculs vérifiés dans Odoo")


def verifier_acces(env, resultats):
    notes = env["ensiasd.note"].browse([rec.id for rec in resultats["08_notes.csv"].values()])
    seances = env["ensiasd.seance"].browse([rec.id for rec in resultats["05_horaires.csv"].values()])
    etudiant = next(iter(resultats["04_etudiants.csv"].values()))
    professeur = next(iter(resultats["02_professeurs.csv"].values()))
    interne = env.ref("base.group_user")
    role_etudiant = env.ref("ensiasd_gestion.group_etudiant")
    compte = env["res.users"].with_context(no_reset_password=True).create({
        "name": "Étudiant témoin de recette",
        "login": "ensiasd.recette.temoin",
        "group_ids": [Command.set([interne.id, role_etudiant.id])],
    })
    etudiant.user_id = compte
    notes_vues = notes.with_user(compte).search([("id", "in", notes.ids)])
    notes_attendues = notes.filtered(lambda note: note.etudiant_id == etudiant)
    seances_vues = seances.with_user(professeur).search([("id", "in", seances.ids)])
    seances_attendues = seances.filtered(lambda seance: seance.professeur_id == professeur)
    if not notes_attendues or set(notes_vues.ids) != set(notes_attendues.ids):
        raise ValueError("Recette des droits : visibilité des notes de l’étudiant incorrecte")
    if not seances_attendues or set(seances_vues.ids) != set(seances_attendues.ids):
        raise ValueError("Recette des droits : visibilité des séances du professeur incorrecte")
    print(f"Rôles | étudiant : {len(notes_vues)} notes | professeur : {len(seances_vues)} séances")


def executer_recette_odoo(env, dossier):
    print(f"Odoo {release.version} | base {env.cr.dbname}")
    try:
        premier = charger(env, dossier)
        verifier_notes(dossier, premier)
        second = charger(env, dossier)
        if premier != second:
            raise ValueError("La réimportation a changé les identifiants des enregistrements")
        print(f"Réimportation | {sum(map(len, second.values()))} enregistrements réutilisés")
        verifier_acces(env, second)
    finally:
        env.cr.rollback()
        print("Transaction annulée après la recette.")


def importer_odoo(env, dossier, donner_acces_admin=False):
    """Enregistre les données dans la base de démonstration sélectionnée."""
    try:
        print(f"Odoo {release.version} | base {env.cr.dbname}")
        module = env["ir.module.module"].search([("name", "=", "ensiasd_gestion")], limit=1)
        if module.state != "installed":
            raise ValueError("Installer l’application ENSIASD - Gestion de la scolarité dans cette base.")
        resultats = charger(env, dossier)
        verifier_notes(dossier, resultats)
        if donner_acces_admin:
            administrateur = env.ref("base.user_admin")
            groupe = env.ref("ensiasd_gestion.group_admin_ens")
            administrateur.group_ids = [Command.link(groupe.id)]
            print(f"Accès Administrateur ENSIASD accordé à {administrateur.login}.")
        env.cr.commit()
        print(f"Import enregistré | {sum(map(len, resultats.values()))} enregistrements")
    except Exception:
        env.cr.rollback()
        raise


# Le shell Odoo initialise `env`. Cette entrée utilise son répertoire de travail.
if "env" in globals():
    executer_recette_odoo(env, Path("migration/import_odoo").resolve())
