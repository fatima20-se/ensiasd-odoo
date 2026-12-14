# ENSIASD Resume IA



Module Odoo 19 permettant de générer automatiquement des résumés pédagogiques de supports de cours PDF à l'aide de l'API Gemini.



## Fonctionnalités



- Importation de supports de cours au format PDF.

- Extraction automatique du texte avec pypdf.

- Découpage des documents longs en plusieurs parties.

- Génération de résumés en français avec Gemini.

- Gestion des erreurs et des limitations de requêtes API (HTTP 429).

- Contrôle des accès selon les rôles : étudiant, professeur et administrateur.

- Affichage des résumés générés aux étudiants de la filière concernée.



## Dépendances



- Odoo 19

- Module `ensiasd\_gestion`

- Python `requests`

- Python `pypdf`



## Configuration



Dans Odoo, ouvrir \*\*Paramètres → Paramètres techniques → Paramètres système\*\* et configurer :



| Clé | Description |

|---|---|

| `ensiasd\_resume\_ia.api\_url` | URL de l'API Gemini compatible OpenAI |

| `ensiasd\_resume\_ia.api\_key` | Clé API Gemini |

| `ensiasd\_resume\_ia.model` | Identifiant du modèle Gemini |



Exemple d'URL :



`https://generativelanguage.googleapis.com/v1beta/openai/chat/completions`



La clé API doit être configurée directement dans Odoo. Ne jamais l'ajouter au code source ou au dépôt Git.



## Installation



1\. Placer le dossier `ensiasd\_resume\_ia` dans le répertoire des addons.

2\. Vérifier que `ensiasd\_gestion` est installé.

3\. Installer la dépendance `pypdf` dans l'environnement Python d'Odoo.

4\. Mettre à jour la liste des applications Odoo.

5\. Installer le module \*\*ENSIASD Resume IA\*\*.



## Tests



Lancer les tests du module avec :



```bash

odoo -d NOM\_BASE -u ensiasd\_resume\_ia --test-enable --stop-after-init

```



## Équipe



Projet académique ENSIASD — Gestion pédagogique avec Odoo 19.
