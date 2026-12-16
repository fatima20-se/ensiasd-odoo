# Migration des données ENSIASD

La migration correspond à l’étape 8 du [dossier des 14 étapes du cycle de vie ERP](../docs/cycle_de_vie_erp.md).

Les sept fichiers de [données brutes](donnees_brutes/) simulent la scolarité de l’ENSIASD Taroudant sur un premier semestre de chaque cycle. Le jeu comprend 48 étudiants fictifs, soit 8 par parcours, et 24 modules, soit 4 par parcours. Chaque module a une séance hebdomadaire, un contrôle, un examen et une ligne de notes par étudiant inscrit.

| Code | Parcours | Cycle | Durée |
| --- | --- | --- | ---: |
| AP | Cycle préparatoire | Préparatoire | 2 ans |
| IL | Ingénierie Logicielle | Ingénieur | 3 ans |
| SDBDIA | Sciences des Données, Big Data & IA | Ingénieur | 3 ans |
| SITCN | Sécurité IT et Confiance Numérique | Ingénieur | 3 ans |
| DEIS | Data Engineering and Intelligent Systems | Ingénieur | 3 ans |
| MGSI | Management et Gouvernance des Systèmes d’Information | Ingénieur | 3 ans |

Les intitulés et la durée des cycles s’appuient sur les publications de l’école et le catalogue universitaire. [Emplois du temps de l’ENSIASD](https://ensiasd.uiz.ac.ma/2026/09/11/emplois-du-temps-1%CA%B3%E1%B5%89-annee-cycle-ingenieur-cycle-preparatoire-session-dautomne-annee-universitaire-2026-2027/), [cycle préparatoire](https://formations.uiz.ac.ma/formations/139/), [fiche DEIS](https://formations.uiz.ac.ma/formations/202/)

Le jeu contient les neuf noms transmis et trois noms issus de sources publiques, Mohcine Boudhane, Hasnae L’Amrani et Hind Ait Mait. L’orthographe « Basma Saad » suit les mentions publiques consultées. Les adresses en `ensiasd.example`, les affectations, les horaires et les notes sont simulés. Les téléphones des professeurs sont laissés vides. [Publication de l’ENSIASD](https://ma.linkedin.com/school/ensiasd/), [programme Morocco Gaming Expo](https://visit.moroccogamingexpo.ma/en/uploaded-docs/69fc968b05c53.pdf#page=31), [mention de Basma Saad et Hind Ait Mait](https://www.linkedin.com/posts/el-khalil-idadoub_ensiasd-ibnzohr-sdbdia-activity-7388123933792694272-6afR)

## Générer et nettoyer

Depuis la racine du dépôt, sous PowerShell, exécuter les commandes suivantes. L’installation de la dépendance est à faire une fois dans l’environnement Python utilisé.

```powershell
python -m pip install -r migration/requirements.txt
python migration/generer.py
python migration/nettoyer.py
python migration/recette.py
```

on a recrée les sept classeurs et reproduit les mêmes anomalies. Pour nettoyer une copie modifiée des fichiers Excel, exécuter seulement `nettoyer.py`. L’option `--source` sélectionne le dossier d’entrée et `--sortie` sélectionne le dossier des résultats.

## Contrôle qualité

Le [classeur de résultats](resultats_nettoyage.xlsx) contient les huit feuilles nettoyées, un onglet **Bilan** et un onglet **Journal**. Le journal indique le fichier d’origine, la feuille, le numéro de ligne Excel, la décision et les valeurs avant et après correction.

Le [classeur de contrôle qualité](controle_qualite.xlsx) est produit par `recette.py` à partir des sept sources, du journal de nettoyage et des huit CSV. Il contient les taux par feuille, la couverture des notes par parcours et les résultats des contrôles. Le script renvoie un échec si une incohérence est détectée. La [section pour le rapport](analyse_migration.md) présente les résultats et leurs limites.

| Feuille | Lues | Retenues | Corrigées parmi les retenues | Doublons | Rejetées |
| --- | ---: | ---: | ---: | ---: | ---: |
| Filières | 7 | 6 | 0 | 1 | 0 |
| Modules | 25 | 24 | 1 | 0 | 1 |
| Professeurs | 14 | 12 | 1 | 1 | 1 |
| Étudiants | 51 | 48 | 2 | 1 | 2 |
| Horaires | 27 | 24 | 1 | 0 | 3 |
| Contrôles | 26 | 24 | 1 | 0 | 2 |
| Examens | 26 | 24 | 1 | 0 | 2 |
| Notes | 197 | 192 | 3 | 1 | 4 |
| **Total** | **373** | **354** | **10** | **4** | **15** |

| Source | Anomalie | Traitement |
| --- | --- | --- |
| Étudiants, ligne 2 | CNE en minuscules, téléphone avec espaces, date au format français | CNE en majuscules, téléphone au format international, date ISO |
| Étudiants, ligne 50 | Même étudiant que la ligne 2 après normalisation | Suppression du doublon |
| Étudiants, ligne 51 | CNE absent | Rejet de la ligne |
| Modules, ligne 2 | Poids du contrôle saisi sous la forme `40 %` | Conversion en `0.4` |
| Horaires, ligne 26 | Salle et créneau déjà utilisés | Rejet du créneau en conflit |
| Notes, lignes 3 et 4 | Note finale incohérente ou absente | Recalcul selon le poids du contrôle du module |
| Notes, lignes 195 et 196 | Note supérieure à 20 ou note d’examen absente | Rejet de la ligne |

Les champs facultatifs absents restent vides. Les coordonnées facultatives invalides sont vidées et la correction est consignée. En cas de doublon ou de conflit, la première ligne valide est retenue et le journal renvoie à la ligne ou au créneau concerné.

## Correspondance et ordre d’import dans Odoo 19

Sur une base de démonstration vierge avec le module `ensiasd_gestion` installé, ouvrir chaque vue liste dans l’ordre indiqué. Choisir **Importer des enregistrements**, vérifier la correspondance des champs, cliquer sur **Tester**, puis sur **Importer** après un test réussi. Les CSV sont encodés en UTF-8, séparés par des virgules et datés au format `AAAA-MM-JJ`. [Documentation Odoo 19 sur l’import](https://www.odoo.com/documentation/19.0/applications/essentials/export_import_data.html)

Le cycle préparatoire est représenté par l’entrée `AP` dans le référentiel des filières d’Odoo. Le cycle et sa durée sont renseignés dans les classeurs Excel. Le CSV des filières reprend les champs disponibles dans le modèle Odoo, qui sont le code et l’intitulé.

| Fichier | Vue Odoo | Modèle | Lignes attendues |
| --- | --- | --- | ---: |
| [01_filieres.csv](import_odoo/01_filieres.csv) | ENSIASD → Configuration → Filières | `ensiasd.filiere` | 6 |
| [02_professeurs.csv](import_odoo/02_professeurs.csv) | Paramètres → Utilisateurs | `res.users` | 12 |
| [03_modules.csv](import_odoo/03_modules.csv) | ENSIASD → Configuration → Modules | `ensiasd.module` | 24 |
| [04_etudiants.csv](import_odoo/04_etudiants.csv) | ENSIASD → Scolarité → Étudiants | `ensiasd.etudiant` | 48 |
| [05_horaires.csv](import_odoo/05_horaires.csv) | ENSIASD → Planning → Emploi du temps | `ensiasd.seance` | 24 |
| [06_controles.csv](import_odoo/06_controles.csv) | ENSIASD → Planning → Contrôles | `ensiasd.evaluation` | 24 |
| [07_examens.csv](import_odoo/07_examens.csv) | ENSIASD → Planning → Examens | `ensiasd.evaluation` | 24 |
| [08_notes.csv](import_odoo/08_notes.csv) | ENSIASD → Notes | `ensiasd.note` | 192 |

Associer `id` à **ID externe** et les colonnes terminées par `/id` à l’ID externe du champ lié. Par exemple, `filiere_id/id` correspond à **Filière / ID externe** et `enseignant_ids/id` à **Enseignants / ID externe**. Afficher les champs relationnels dans les options avancées d’import si nécessaire. Les modules attribués aux professeurs dans Excel alimentent le champ **Enseignants** de chaque module. Les étudiants sont importés comme fiches de scolarité, et Odoo calcule leur note finale à partir des deux notes et du poids du contrôle. [Documentation Odoo 19 sur les relations](https://www.odoo.com/documentation/19.0/applications/essentials/export_import_data.html#import-relation-fields)

### Démonstration partagée sur Odoo 19

La base de démonstration `ensiasd_demo` a été initialisée sur **Odoo 19.0-20261203** et les 354 enregistrements du lot y sont sauvegardés. Le compte administrateur a pu consulter les 48 étudiants et les 192 notes via le serveur web. [Résultat de la recette Odoo 19](recette_odoo19_resultat.txt)

Depuis la racine du dépôt, démarrer la pile du projet. Le nom `ensiasd19` identifie sa propre pile Docker et ses volumes. Odoo écoute sur le port **8070** de l’hôte.

```powershell
docker compose -p ensiasd19 up -d --build
```

Créer la base `ensiasd_demo` dans le [gestionnaire de bases local](http://localhost:8070/web/database/manager), puis installer le module et enregistrer les données. L’option `-AccesAdmin` donne le rôle **Administrateur ENSIASD** au compte administrateur initial de cette base.

```powershell
docker compose -p ensiasd19 exec -T odoo odoo -d ensiasd_demo -i ensiasd_gestion --stop-after-init --no-http --db_host=db --db_user=odoo --db_password=odoo
.\migration\integrer.ps1 -AccesAdmin
```

Pour travailler dans la même base, chaque membre de l’équipe se connecte à `http://ADRESSE_DE_L_HOTE:8070/web/login?db=ensiasd_demo` depuis le réseau qui donne accès à l’hôte Docker. Créer leurs comptes dans **Paramètres → Utilisateurs**, puis attribuer **Administrateur ENSIASD** aux membres qui doivent consulter et gérer toutes les données de démonstration. Les inscriptions sont visibles dans **ENSIASD → Scolarité → Étudiants** et les résultats dans **ENSIASD → Notes**.

L’import peut être relancé dans la base de démonstration. Les identifiants externes stables permettent de mettre à jour les enregistrements du lot. [Documentation Odoo 19 sur l’import](https://www.odoo.com/documentation/19.0/applications/essentials/export_import_data.html)

### Site web, planning et résumés

Sur une base `ensiasd_demo` qui contient déjà la scolarité, appliquer les vues du planning et installer le site et les résumés IA depuis la racine du dépôt.

```powershell
docker compose -p ensiasd19 up -d
docker compose -p ensiasd19 exec -T odoo odoo -d ensiasd_demo -u ensiasd_gestion -i ensiasd_site,ensiasd_resume_ia --stop-after-init --no-http --db_host=db --db_user=odoo --db_password=odoo
docker compose -p ensiasd19 restart odoo
```

Pour mettre à jour les trois modules déjà installés, utiliser `-u ensiasd_gestion,ensiasd_site,ensiasd_resume_ia` à la place des options `-u` et `-i` de cette commande. L’[accueil public](http://localhost:8070/) charge le logo et la photo livrés avec le module `ensiasd_site`. Le bouton **Espace scolarité** mène à la connexion Odoo. La [configuration de Gemini](../addons/ensiasd_resume_ia/README.md) s’effectue dans chaque base Odoo.

Pour créer les fiches Employés après l’import, sélectionner les comptes professeurs dans **Paramètres → Utilisateurs**, puis choisir **Actions → ENSIASD : créer la fiche employé**. Odoo ignore les comptes qui ont déjà une fiche.

### Recette par le shell Odoo

La commande suivante rejoue l’import dans une transaction de test, rapproche les notes avec les enregistrements Odoo et vérifie la stabilité des identifiants. Elle contrôle aussi la visibilité des notes d’un étudiant et des séances d’un professeur, puis annule la transaction. [Documentation Odoo 19 sur le shell](https://www.odoo.com/documentation/19.0/developer/reference/cli.html#shell-open-a-shell)

```powershell
.\migration\integrer.ps1 -Tester
```
