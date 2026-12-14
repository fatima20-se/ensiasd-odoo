# Données de départ, migration et contrôle qualité

La migration simule le remplacement de sept fichiers Excel dispersés par un référentiel commun dans Odoo. Le jeu représente le premier semestre du cycle préparatoire et des cinq filières du cycle ingénieur. Chaque parcours compte huit étudiants fictifs et quatre modules dans le scénario. Les notes, les coordonnées et les affectations sont simulées.

## Règles de traitement

| Donnée | Clé ou règle | Traitement appliqué |
| --- | --- | --- |
| Étudiants | CNE unique et filière existante | Normalisation du CNE, des coordonnées et de la date de naissance. Rejet si l’identifiant ou la filière manque. |
| Professeurs et modules | Matricule professeur et code module uniques | Contrôle des références. Les affectations sont converties en relations entre utilisateurs et modules dans Odoo. |
| Horaires et évaluations | Référence unique, intervalle valide et ressources disponibles | Harmonisation des dates et des heures. Rejet des chevauchements portant sur une salle, une filière ou un enseignant selon le type de créneau. |
| Notes | Couple étudiant–module unique | Contrôle de l’appartenance à la filière et des bornes de 0 à 20. Recalcul de la finale avec le poids du contrôle du module. |

Les formats corrigés, les doublons et les rejets sont tracés avec le numéro de ligne du classeur source. Lorsque des valeurs obligatoires sont absentes ou ambiguës, la ligne est écartée avec son motif. Une coordonnée facultative invalide reste vide après nettoyage.

## Résultats mesurés

| Indicateur | Résultat | Périmètre |
| --- | ---: | --- |
| Taux de conservation | 94,9 % | 354 lignes retenues sur 373 lues |
| Corrections | 2,8 % | 10 lignes corrigées parmi les 354 retenues |
| Doublons | 1,1 % | 4 doublons sur 373 lignes lues |
| Rejets | 4,0 % | 15 rejets sur 373 lignes lues |
| Couverture des notes | 100 % | 192 notes sur 192 attendues, soit 32 par parcours |

Les sept contrôles locaux de la [recette qualité](controle_qualite.xlsx) ont abouti. Les 354 identifiants externes sont uniques et les relations des huit CSV pointent vers le modèle attendu. Les 29 décisions du journal sont cohérentes avec les sources et les feuilles nettoyées. Deux altérations introduites dans une copie de test ont été détectées, une référence vers un module inexistant et une note de 25/20.

La ligne 3 du fichier brut des notes illustre le recalcul. Pour l’étudiant `X000000002` dans le module Analyse (`AP-01`), le contrôle vaut 7,25/20 et l’examen 18,75/20. La finale saisie était 2/20. Avec un poids de 40 % pour le contrôle, le calcul donne **0,40 × 7,25 + 0,60 × 18,75 = 14,15/20**. Le journal conserve les deux valeurs.

## Recette dans Odoo

Les essais ont été exécutés sur **Odoo 19.0-20261203**, dans la base Docker `ensiasd_demo`. Le lot de 354 enregistrements est enregistré dans cette base. Odoo crée également 60 contacts associés aux fiches étudiantes et aux comptes professeurs. [Sortie de la recette Odoo 19](recette_odoo19_resultat.txt)

| Scénario | Résultat observé |
| --- | --- |
| Charger les huit CSV dans l’ordre des dépendances | 354 enregistrements chargés, zéro message de l’importeur. |
| Rejouer le chargement | Les 354 identifiants d’enregistrement sont réutilisés. |
| Contrôler les notes après chargement | Les valeurs et relations des 192 notes correspondent aux CSV. Les 192 finales sont recalculées et comparées. |
| Tester les droits sur les données importées | L’étudiant témoin voit les 4 notes attendues. Le professeur témoin voit les 2 séances attendues. |
| Tenter de saisir 25/20 | Odoo rejette la note. |
| Vérifier l’annulation de la transaction de test | Les 354 enregistrements importés restent présents et le compte étudiant temporaire est supprimé par l’annulation. |
| Consulter les données avec le compte administrateur ENSIASD via le serveur web | 48 étudiants et 192 notes accessibles. |

Le test de la borne basse a révélé un point à corriger dans Odoo. Avec 0/20 au contrôle, 15/20 à l’examen et un poids de 40 % pour le contrôle, la finale est correctement calculée à 9/20. Le statut affiché est « Incomplet », alors que les deux notes sont présentes et que le résultat attendu est « Ajourné ». Le script de nettoyage conserve les zéros valides.

## Preuves à citer dans le rapport

| Preuve | Ce qu’elle permet de montrer |
| --- | --- |
| [Fichier brut des notes](donnees_brutes/07_notes.xlsx) et [journal](resultats_nettoyage.xlsx) | Traçabilité entre l’anomalie brute et la décision de nettoyage. |
| [Classeur qualité](controle_qualite.xlsx), onglets **Indicateurs** et **Couverture** | Conservation des lignes, rejets par feuille et couverture des notes du semestre. |
| [Correspondance des CSV](README.md#correspondance-et-ordre-dimport-dans-odoo-19) | Ordre de chargement et liens entre les modèles. |
| [Sortie de la recette Odoo 19](recette_odoo19_resultat.txt) | Chargement persistant, réimportation, calcul des notes et visibilité des données. |

Le jeu simule un seul semestre et un effectif réduit. Les notes permettent de vérifier les calculs et les règles de gestion. Elles décrivent uniquement le scénario généré.
