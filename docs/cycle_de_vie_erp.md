# Cycle de vie du projet ERP ENSIASD Taroudant

**Dossier de travail pour le rapport et la recette · 15 décembre 2026**

L’ENSIASD Taroudant est étudiée dans le scénario proposé par le sujet ERP. Sept classeurs Excel représentent le système de départ. L’ERP doit centraliser les inscriptions, les affectations, les séances, les contrôles, les examens et les notes, puis permettre à l’étudiant de consulter un résumé de cours généré dans Odoo.

La démonstration utilise **Odoo 19 sur Docker**, la base **`ensiasd_demo`** et des données fictives d’un semestre. Les volumes, résultats de migration et essais observés sont indiqués comme tels. L’étude économique, la consultation, la formation et le déploiement institutionnel sont des scénarios de travail à valider.

**Calendrier proposé pour les 15 jours du sujet** · J1 à J3 pour cadrer, J4 à J6 pour concevoir, J7 à J11 pour réaliser et tester, puis J12 à J15 pour former et présenter la démonstration. Les étapes de support, d’évaluation en usage et de maintenance se poursuivent sur la période de pilote.

## Vue d’ensemble des 14 étapes

| Phase | Étape et livrable | État du projet |
| --- | --- | --- |
| Cadrage | 1. Étude de faisabilité | Chiffrage pédagogique et risques documentés |
| Cadrage | 2. Analyse des besoins et CCF | AS IS et exigences identifiées. Validation métier à organiser |
| Cadrage | 3. RFI / RFP | Présélection et grille de consultation simulées |
| Cadrage | 4. Choix de l’ERP | Odoo désigné dans le sujet. Décision argumentée pour le rapport |
| Conception | 5. Blueprint et TO BE | Processus cible décrit et schémas disponibles |
| Conception | 6. Analyse des écarts | Écarts, arbitrages et preuves attendues identifiés |
| Réalisation | 7. Paramétrage | Applications et rôles de démonstration en place. Usages standard à prouver |
| Réalisation | 8. Migration | Import des données et réconciliation vérifiés |
| Réalisation | 9. Tests et PV de recette | Tests techniques et intégration documentés. UAT et validation finale à réaliser |
| Mise en œuvre | 10. Formation | Programme, exercices et critères préparés |
| Mise en œuvre | 11. Go-Live et stabilisation | Démonstration locale accessible. Plan de bascule institutionnelle proposé |
| Après | 12. Support | Rôles, niveaux et circuit de traitement proposés |
| Après | 13. Évaluation | Qualité de migration mesurée. Indicateurs d’usage à mesurer en pilote |
| Après | 14. Maintenance évolutive | Registre des évolutions et procédure de changement proposés |

## 1. Faisabilité

**Décision à instruire** · Lancer un pilote sur les données fictives pour vérifier la compatibilité du module avec Odoo 19, la reprise des données, les droits de chaque rôle et le parcours de résumé. Évaluer un déploiement durable à partir des mesures du pilote.

| Poste du scénario | Hypothèse pédagogique | Montant |
| --- | --- | ---: |
| Investissement initial | Intégration 12 000, préparation des formations 2 000, mise en service 2 000 | 16 000 MAD |
| Coût récurrent | Hébergement, support et enveloppe de consommation IA | 5 000 MAD/an |
| Gain de consolidation et de planification | 3 h/semaine × 40 semaines × 100 MAD/h | 12 000 MAD/an |
| Gain de correction et de suivi | 50 h/an × 100 MAD/h, activités comptées séparément | 5 000 MAD/an |
| Bilan sur trois ans | 51 000 MAD de gains et 31 000 MAD de coûts | **20 000 MAD de gain net** |

Dans cette simulation, le ROI sur trois ans est d’environ **64,5 %** et le délai de retour est de **16 mois**, sous hypothèse de gains réguliers. Une baisse de 40 % des gains donne un résultat net de **−400 MAD** sur trois ans. L’équipe pourra valider les gains en mesurant le temps de traitement d’un planning et d’un lot de notes avant et pendant le pilote.

| Risque | Réponse proposée | Responsable |
| --- | --- | --- |
| Références incohérentes entre classeurs | Mappage, journal des rejets et contrôle du nombre de lignes | Données |
| Accès excessif aux notes ou aux supports | Comptes nominatifs et scénarios avec deux filières et plusieurs rôles | Paramétrage et recette |
| API indisponible ou résumé inexact | Tester le parcours d’erreur et faire relire des résumés à un professeur | Module IA |
| Poste Docker inaccessible aux collègues | Tester l’accès depuis un second appareil et définir l’hébergement du pilote | Paramétrage et recette |

## 2. Besoins et cahier des charges fonctionnel

Le scénario **AS IS** repose sur la saisie et le rapprochement des sept fichiers par l’administration et les professeurs. Les difficultés se concentrent sur les identifiants, les formats, les conflits de créneau et la diffusion des notes. Le [schéma AS IS](../livrables/02_processus_actuels_as_is.pdf), la [liste des acteurs](../livrables/01_liste_des_acteurs.pdf) et les [limites d’Excel](../livrables/03_limites_excel.pdf) servent de support aux ateliers proposés.

| Atelier proposé | Participants | Validation attendue |
| --- | --- | --- |
| Scolarité et reprise Excel | Administration et responsable données | Codes de référence, champs obligatoires et traitement des rejets |
| Planning, notes et cours | Professeurs, administration et responsable IA | Affectations, collisions, barème, génération et visibilité des résumés |
| Consultation et confidentialité | Étudiant témoin et responsable recette | Informations à afficher par rôle et parcours de consultation |

### CCF v0.1 · Exigences et critères d’acceptation

| ID | Titre | Description | Critère d’acceptation | MoSCoW |
| --- | --- | --- | --- | --- |
| F01 | Référentiel de scolarité | Gérer étudiants, professeurs, filières et modules liés | Le CNE est unique et chaque module est relié à une filière | Must |
| F02 | Planification | Gérer séances, contrôles, examens et surveillances | Un conflit de salle, de filière ou de ressource applicable au créneau est refusé | Must |
| F03 | Notes | Saisir deux notes sur 20 et calculer la finale pondérée | 7,25 et 18,75 avec un poids de 40 % donnent 14,15. Une note de 0 est traitée comme une note saisie | Must |
| F04 | Accès par rôle | Limiter l’accès aux données selon l’affectation et la fiche étudiante | L’étudiant voit ses notes. Le professeur saisit les notes de ses modules. L’administrateur gère le référentiel | Must |
| F05 | Reprise Excel | Nettoyer les sept sources, documenter les décisions et importer les relations | Pour le lot de démo, 354 lignes cibles sont chargées et réutilisées au réimport | Must |
| F06 | Résumé par IA | Depuis Odoo, le professeur dépose un PDF textuel et déclenche Gemini | Avec une clé valide, un résumé français est enregistré avec le modèle et la date. Le contrôle porte sur trois supports | Must |
| F07 | Consultation du résumé | Afficher les résumés générés de la filière de l’étudiant | Le compte étudiant lié voit un résumé généré de sa filière. Un brouillon reste réservé aux rôles habilités | Must |
| F08 | Applications standard | Démontrer au moins trois usages standard reliés au projet | Captures de Contacts, d’un support eLearning et de la page publiée via Site Web, avec justification de chaque usage | Must |
| F09 | Calendrier complémentaire | Étudier une vue synchronisée des séances et des épreuves | Un scénario d’affichage est validé si cette extension entre dans le périmètre | Could |
| N01 | Confidentialité | Limiter les accès et réserver les essais IA aux supports autorisés | Contrôler les droits avec deux étudiants et vérifier le contenu transmis lors de l’appel IA | Must |
| N02 | Réactivité | Mesurer les lectures courantes et la génération | Cibles de recette proposées. 95 % des lectures en 2 s sur cinq sessions et un résumé court en 30 s | Should |
| N03 | Disponibilité | Vérifier les volumes Docker et la reprise sur incident | Restaurer un ZIP dans une base de test et réconcilier les effectifs. Objectifs de reprise et de perte maximale à valider | Should |
| N04 | Ergonomie | Rendre les opérations principales accessibles depuis les menus par rôle | Chaque utilisateur témoin termine son exercice avec le guide et identifie les messages d’erreur | Should |

**Périmètre du CCF** · Ce tableau fixe les résultats attendus. Les choix d’implémentation apparaissent dans le Blueprint. Les [besoins fonctionnels](../livrables/04_besoins_fonctionnels.pdf) et [non fonctionnels](../livrables/05_besoins_non_fonctionnels.pdf) complètent les scénarios.

## 3. RFI / RFP

L’exercice de consultation sert à expliquer la présélection dans le rapport. Le sujet académique désigne Odoo. La comparaison est menée sur dossier, à titre pédagogique.

| Profil étudié dans le RFI | Informations demandées | Présélection simulée |
| --- | --- | --- |
| Odoo 19 et module ENSIASD | Déploiement Docker, droits détaillés, import tableur, extensibilité et accès au code | Retenu pour la grille |
| ERPNext avec Frappe Education | Couverture pédagogique, hébergement, mécanismes d’import, rôles et modalités d’extension IA | Retenu pour la grille |
| Développement entièrement interne | Charge de réalisation, calendrier de maintenance, sécurité et support | Écarté pour le pilote de 15 jours |

Le **RFP** demande de répondre à chaque exigence du CCF avec le mode de couverture, le délai, le coût sur trois ans et une preuve. La démonstration imposerait un lot Excel contenant une anomalie, un conflit de séance, une note à calculer, un dépôt PDF suivi d’un résumé et trois comptes de contrôle des droits.

Sources publiques pour les solutions étudiées. [Documentation Odoo 19](https://www.odoo.com/documentation/19.0/) · [Documentation Frappe Education](https://docs.frappe.io/education/introduction)

## 4. Choix de la solution

| Critère du cours | Poids | Odoo 19 + ENSIASD | ERPNext + Frappe Education |
| --- | ---: | ---: | ---: |
| Couverture fonctionnelle | 40 | 36 | 30 |
| Coût | 20 | 16 | 16 |
| Technique | 15 | 14 | 12 |
| Références clients | 10 | 0 | 0 |
| Planning | 10 | 7 | 6 |
| Démonstration | 5 | 3 | 0 |
| **Score de l’exercice sur 100** | **100** | **76** | **64** |

**Sens des notes** · Fonctionnel, coût, technique et planning sont estimés sur dossier. Dans les lignes Références et Démonstration, zéro correspond à une preuve en attente. Les 3 points de démonstration d’Odoo reflètent le référentiel, l’import et les contrôles de scolarité observés. Les deux autres points sont réservés au parcours Gemini réel et à la validation métier.

**Décision de cadrage** · Retenir Odoo 19, conformément au sujet, avec une extension de scolarité et une extension de résumé. Le comité de pilotage pédagogique devra confirmer le périmètre de démo et les critères de recette.

## 5. Conception et Blueprint

**Blueprint v0.1 proposé** · Architecture Docker avec Odoo 19 et PostgreSQL 16. Une base commune `ensiasd_demo` sert à l’équipe. L’administration prépare le référentiel, le professeur saisit les notes et lance le résumé, l’étudiant consulte les données de sa filière et ses notes personnelles.

```mermaid
flowchart LR
    X["Sept Excel bruts"] --> E["Nettoyage et journal Python"]
    E --> O["Référentiel et planning Odoo 19"]
    A["Administration"] --> O
    P["Professeur"] --> N["Notes par étudiant et module"]
    P --> D["Cours lié à un module et dépôt PDF"]
    D --> T["Extraction du texte avec pypdf"]
    T --> G["Appel à Gemini"]
    G --> R["Résumé et statut dans Odoo"]
    O --> U["Étudiant connecté"]
    N --> U
    R --> U
```

| Décision du Blueprint | Flux ciblé et règle de gestion | CCF |
| --- | --- | --- |
| Référentiel de scolarité | Fiche étudiant liée à Contacts. Professeurs liés à des comptes Odoo. Affectations portées par les modules | F01, F04 |
| Planning | Séances et évaluations gérées dans ENSIASD. Contrôles et examens partagent le modèle d’évaluation avec deux types | F02 |
| Notes | Une note par couple étudiant–module. Calcul pondéré selon le module et barème de 0 à 20 | F03 |
| Reprise des données | Référentiels d’abord, puis données dépendantes reliées par identifiants externes | F05 |
| Résumé | Le formulaire **Cours et résumés IA** porte le PDF et le résumé dans `ensiasd.cours`. Le statut **Résumé généré** permet la lecture par les étudiants de la filière | F06, F07, N01 |
| Parcours standard | Contacts pour les fiches. eLearning pour publier un support de référence. Site Web pour ouvrir la page du cours avec les droits convenus | F08 |

Au niveau conceptuel, le [modèle de données](../livrables/08_modele_de_donnees.pdf) distingue support et résumé. L’implémentation actuelle les stocke sur la même fiche `ensiasd.cours`. La relecture avant publication, envisagée dans les premiers schémas, fait l’objet d’un écart en étape 6.

Références du Blueprint. [Architecture](../livrables/07_schema_architecture.pdf) · [Choix des modules](../livrables/06_choix_des_modules_odoo.pdf) · [Matrice des droits](../livrables/09_roles_et_droits_acces.pdf) · [Code de génération du résumé](../addons/ensiasd_resume_ia/models/cours.py)

## 6. Analyse des écarts

| Écart | Standard ou situation observée | Décision | Suivi |
| --- | --- | --- | --- |
| G01 · Référentiel et CNE | Contacts couvre les coordonnées. La scolarité ajoute CNE, filière et affectations | Étendre le standard avec `ensiasd_gestion` | Réalisé pour le lot de démo |
| G02 · Planning académique | Séances et épreuves sont propres aux filières, modules, salles et surveillants | Gérer les contraintes dans ENSIASD. Étudier Calendrier si une vue synchronisée est demandée | Socle réalisé. Synchronisation optionnelle |
| G03 · Statut avec 0/20 | La finale est calculée, puis une note de 0 entraîne le statut **Incomplet** | Corriger la distinction entre note absente et note nulle avant validation de F03 | Défaut reproduit en recette |
| G04 · Résumé avec Gemini | Le module accepte le PDF et les tests simulent Gemini. La clé est renseignée dans la base commune. L’essai réel du 15 décembre a dépassé le délai de lecture | Diagnostiquer le délai, puis exécuter le parcours réel sur trois supports de test | Génération avec le fournisseur à valider |
| G05 · Publication du résumé | Le statut **Résumé généré** ouvre automatiquement la consultation aux étudiants de la filière | Valider ce parcours ou soumettre un état de relecture avant publication au comité | Arbitrage de conception et UAT |
| G06 · eLearning et Site Web | Les deux applications sont installées. La base commune comptait zéro cours et zéro contenu eLearning au relevé du 15 décembre. Le résumé IA est consulté via le menu ENSIASD | Configurer un support et une page de cours pour la démo standard. Traiter tout raccord automatique comme une extension | Preuves d’usage F08 à collecter |
| G07 · PDF image | L’extraction donne une erreur lisible quand le PDF est dépourvu de texte | Retenir un PDF textuel pour le pilote. Étudier l’OCR en maintenance évolutive | Cas limite vérifié |

## 7. Paramétrage et réalisation

| Élément | Choix du projet | Preuve ou contrôle |
| --- | --- | --- |
| Version et environnement | Odoo 19, PostgreSQL 16, projet Docker `ensiasd19` et base `ensiasd_demo` | [Dockerfile](../Dockerfile), [Compose](../docker-compose.yml) et [guide de déploiement](../migration/README.md) |
| Modules installés | Contacts, Employés, Site Web, eLearning, ENSIASD – Scolarité et Résumé IA. Calendrier est optionnel | État lu dans `ensiasd_demo` le 15 décembre |
| Usages standard | Contacts porte les coordonnées. eLearning et Site Web servent à démontrer l’accès à un support de cours publié | Preuve obtenue pour Contacts. Préparer les captures du cours et de sa page web pour F08 |
| Rôles et utilisateurs | Étudiant, Professeur et Administrateur ENSIASD. Le compte étudiant est lié à sa fiche | Tester les restrictions avec des comptes témoins et des filières distinctes |
| Paramètres académiques | Référentiels, affectations, salles, jours et heures, pondération contrôle/examen | Cas vérifié avec un poids du contrôle de 40 % dans Analyse |
| Extension IA | `ensiasd_resume_ia` lit un PDF textuel, peut découper le texte, appelle Gemini et enregistre le résumé, le modèle, la date et le statut | URL, modèle et présence de la clé vérifiés dans la base commune. Appel réel en échec au relevé du 15 décembre |

Références sur les applications standard. [Contacts Odoo 19](https://www.odoo.com/documentation/19.0/applications/essentials/contacts.html) · [eLearning et publication sur Site Web](https://www.odoo.com/documentation/19.0/applications/websites/elearning.html)

## 8. Migration

| Étape ETL | Application au projet | Contrôle |
| --- | --- | --- |
| Extraction | Lire sept fichiers Excel du semestre de démonstration | 373 lignes lues et journal rattaché aux sources |
| Mappage | Identifier codes de filière et de module, matricule professeur, CNE et couple étudiant–module | Types, clés et liens contrôlés avant transformation |
| Nettoyage | Normaliser les formats, traiter les doublons, vérifier références, notes et créneaux | 10 lignes corrigées parmi les retenues, 4 doublons et 15 rejets |
| Transformation | Produire huit CSV UTF-8 et les identifiants externes Odoo | 354 lignes cibles et références cohérentes |
| Chargement | Importer filières, professeurs, modules, étudiants, horaires, contrôles, examens, notes | 354 enregistrements persistants et 60 contacts associés créés par Odoo |
| Réconciliation | Relancer l’import, rapprocher effectifs et notes | Mêmes 354 enregistrements réutilisés et 192 finales comparées |

Les entrées et sorties sont traçables dans le [classeur de nettoyage](../migration/resultats_nettoyage.xlsx), le [contrôle qualité](../migration/controle_qualite.xlsx), le [guide d’intégration](../migration/README.md) et la [preuve d’import Odoo 19](../migration/recette_odoo19_resultat.txt).

## 9. Tests, UAT et PV de recette

**Résultat exécuté le 15 décembre** · Sur Odoo 19.0-20261203, commit `495b6e2`, base dédiée `ensiasd_ia_recette`, **15 tests automatisés réussis**, dont 4 pour la scolarité et 11 pour le résumé IA. Les requêtes de génération de la suite IA sont simulées.

```powershell
docker compose -p ensiasd19 exec -T odoo odoo -d ensiasd_ia_recette -u ensiasd_gestion,ensiasd_resume_ia --test-enable "--test-tags=/ensiasd_gestion,/ensiasd_resume_ia" --stop-after-init --http-interface=127.0.0.1 --http-port=8074 --db_host=db --db_user=odoo --db_password=odoo
```

| Type | Scénario et contrôle attendu | Exigence | Résultat de travail |
| --- | --- | --- | --- |
| Unitaire | Barème, calcul pondéré, cohérence étudiant–module et chevauchement | F02, F03 | Tests dans le [module Scolarité](../addons/ensiasd_gestion/tests/test_regles.py). Le cas du zéro reste ouvert dans la recette détaillée |
| Unitaire et intégration simulée | Extraction, découpage, retour API, erreurs, droits d’accès au cours et génération du résumé | F06, F07 | Tests dans le [module IA](../addons/ensiasd_resume_ia/tests/test_cours.py). Un PDF réel a aussi été lu lors d’un essai avec réponse API simulée |
| Intégration | Charger l’intégralité du lot, contrôler les liens et relancer l’import | F01, F05 | 354 lignes chargées et réutilisées. 192 notes comparées |
| Intégration | Tester trois supports textuels avec Gemini réel et classer les erreurs | F06, N01 | Le 15 décembre, le PDF fictif d’Analyse a été lu par Odoo. L’appel réel a dépassé le délai de lecture (`ReadTimeout`). Aucun résumé n’a été validé sur les trois attendus |
| UAT administration | Retrouver le lot, vérifier un rejet et tester un créneau incompatible | F02, F05 | À exécuter avec l’administration témoin |
| UAT professeur et étudiant | Déposer un PDF, générer, puis consulter depuis un compte de la filière. Tester un compte d’une autre filière | F04, F06, F07 | À exécuter avec deux comptes étudiants et un professeur |
| UAT outils standard | Démontrer la fiche Contacts, le support eLearning et sa page Site Web | F08 | À documenter par captures |
| UAT sauvegarde | Restaurer dans un environnement de test et vérifier les effectifs | N03 | Restauration à exécuter |

**Qualité des résumés à mesurer** · Renseigner pour chaque support le modèle exact, le temps de génération, la fidélité au PDF sur 4 points, la couverture des idées sur 4, la lisibilité sur 2 et le français sur 2. Cible proposée de 9/12, avec revue des ajouts factuels par le professeur.

**PV de recette à compléter en séance** · Indiquer la date, la version Git, la base, les participants, les scénarios exécutés, les résultats, les réserves et leurs responsables. Le comité choisit **accepté**, **accepté avec réserves** ou **à reprendre**, puis signe. F03, le test Gemini réel et F08 doivent faire l’objet d’une décision explicite.

## 10. Formation

| Public | Durée proposée | Exercice pratique | Critère |
| --- | ---: | --- | --- |
| Administration | 45 min | Importer une copie de test, lire le journal et corriger une affectation | Retrouver une ligne rejetée, son motif et le bon référentiel |
| Professeurs | 35 min | Consulter un créneau, saisir une note et déclencher un résumé | Associer chaque action au bon module et identifier le statut du cours |
| Étudiants | 20 min | Consulter l’emploi du temps, une note et un résumé autorisé | Réussir les trois actions avec le compte de test |

Préparer une fiche par rôle avec captures et un exercice sur la base de démonstration. Recueillir les difficultés lors de la session pilote et ajuster les guides avant une bascule.

## 11. Go-Live et stabilisation

La base partagée `ensiasd_demo` sert à la démonstration de l’équipe. Le plan ci-dessous décrit une bascule institutionnelle à organiser avec la direction et les utilisateurs.

| Moment | Opération et décision | Contrôle attendu |
| --- | --- | --- |
| J−2 | Valider le PV, les accès, la configuration Gemini et le créneau de bascule | Réserves Must traitées ou décision écrite du comité |
| J−1 | Figer le lot source, vérifier la sauvegarde et tester la restauration sur une base isolée | ZIP intact, inventaire et temps de reprise enregistrés |
| Jour J | Charger le lot final, rapprocher les effectifs, ouvrir les accès et tester les parcours essentiels | Contrôle administration, professeur et étudiant |
| Repli | Suspendre la diffusion et revenir à la sauvegarde validée selon le plan de reprise | Comparer les données reprises et informer les utilisateurs concernés |
| J+1 à J+14 | Hypercare de deux semaines avec suivi rapproché des anomalies | Bilan quotidien au démarrage, puis sortie lorsque les parcours prioritaires sont stables |

Une sauvegarde ZIP avec filestore a été créée et son intégrité testée avant l’installation du module IA dans `ensiasd_demo`. Un essai de restauration complète reste à documenter.

Pour la base commune, la procédure vérifiée utilise `odoo db dump ensiasd_demo <archive.zip>` dans le service Odoo du projet Docker `ensiasd19`, puis copie le ZIP sur le poste hôte et teste son intégrité. Cibler explicitement `ensiasd_demo` lors de la sauvegarde. [Documentation Odoo 19 sur les sauvegardes](https://www.odoo.com/documentation/19.0/developer/reference/cli.html#db-dump-save-a-database-dump)

## 12. Support

| Niveau | Responsable proposé | Exemple | Mesure |
| --- | --- | --- | --- |
| Fonctionnel | Administration de scolarité | Affectation, accès au cours, note visible selon le rôle | Première réponse et nombre de tickets récurrents |
| Technique | Équipe Odoo et données | Service Docker arrêté, import bloqué, rôle à corriger | Disponibilité, délai de correction et dernier contrôle de sauvegarde |
| IA | Responsable du module IA | PDF illisible, authentification Gemini, quota ou qualité de réponse | Taux d’échec, délai de génération et nombre de relances |

Le ticket contient la date, le rôle, le module, les étapes de reproduction, le résultat attendu et le résultat observé. Pendant l’hypercare, l’équipe traite d’abord les incidents qui bloquent les parcours Must. En régime normal, elle suit les incidents ouverts, le temps de réponse et les actions récurrentes.

## 13. Évaluation avant / après

| Indicateur | Avant, sur le lot simulé | Après ou mesure à réaliser |
| --- | --- | --- |
| Lignes étudiées et chargées | 373 lignes sources | 354 lignes cibles, soit 94,9 % de conservation |
| Doublons identifiés | 4 lignes sur 373 | 4 écartées. Les identifiants cibles retenus passent le contrôle d’unicité |
| Couverture des notes attendues | Lot avec anomalies identifiées par le journal | 192 notes sur 192 attendues pour les six parcours du scénario |
| Temps de diffusion du planning | Chronométrer le rapprochement et la diffusion d’un planning Excel | Rejouer les mêmes opérations dans Odoo avec les mêmes ressources |
| Qualité d’un résumé | Une synthèse manuelle relue par un professeur sert de référence | Appliquer la même grille aux trois résumés Gemini et consigner les écarts |
| Adoption | Suivre les tâches terminées avant la formation | Mesurer exercices réussis, tickets et recours aux classeurs pendant le pilote |

Les taux observés concernent le jeu fictif. Le pilote doit mesurer les gains métier avant de les comparer aux hypothèses de faisabilité.

## 14. Évolutions et demandes de changement

Lorsqu’il est validé, toute modification du Blueprint passe par une **Change Request** instruite par l’équipe et arbitrée par le comité de pilotage.

| Champ de la demande | Contenu attendu |
| --- | --- |
| Identification | ID, demandeur, date, besoin et exigence CCF concernée |
| Analyse d’impact | Périmètre, données, droits, coût, délai, risque et tests à reprendre |
| Décision | Acceptée, reportée ou refusée, avec justification et responsable |
| Traçabilité | Version du Blueprint mise à jour, commit, documentation et scénario de régression |

| Évolution candidate | Exemple d’impact à analyser |
| --- | --- |
| OCR des supports scannés | Exploitation, confidentialité, temps de réponse et contrôle du texte |
| Publication après validation du professeur | Nouveaux statuts, droits, règles de visibilité et mise à jour des schémas |
| Liaison automatique eLearning–résumé | Mappage des cours et inscrits, affichage des résumés et droits de lecture |
| Vue Calendrier Odoo | Synchronisation, créneaux récurrents et gestion des doublons |

## Plan du rapport final

Le sujet demande un rapport PDF de **25 pages maximum**, avec captures, répartition du travail et lien vers le code. Le dossier ci-dessus sert de référence de travail, les annexes et scripts sont accessibles par liens depuis le rapport.

| Partie | Pages cibles |
| --- | ---: |
| Couverture et sommaire | 2 |
| Étapes 1 à 4 · faisabilité, CCF, consultation et choix | 5 |
| Étapes 5 à 6 · Blueprint, schémas utiles et analyse des écarts | 5 |
| Étapes 7 à 9 · paramétrage, migration, module IA et recette | 7 |
| Étapes 10 à 11 · formation et mise en œuvre | 3 |
| Étapes 12 à 14 · support, évaluation et évolutions | 2 |
| Conclusion, répartition des travaux et lien GitHub | 1 |
| **Maximum prévu** | **25** |

**Répartition retenue pour le projet** · A prépare les données, les scripts, l’import et le contrôle qualité. B prend en charge le paramétrage, les droits et la coordination de recette. C développe et évalue le résumé IA. Chaque membre relit les livrables des deux autres et apporte ses preuves au PV.
