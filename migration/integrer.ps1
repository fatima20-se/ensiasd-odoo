param(
    [string]$Base = 'ensiasd_demo',
    [string]$Projet = 'ensiasd19',
    [switch]$Tester,
    [switch]$AccesAdmin
)

$ErrorActionPreference = 'Stop'
$racineDepot = Split-Path -Parent $PSScriptRoot

# Les options ci-dessus sélectionnent la base et le mode. Le code Python reste constant.
$chargement = 'from pathlib import Path; from runpy import run_path; racine = Path("/mnt/ensiasd-migration"); fonctions = run_path(str(racine / "recette_odoo.py")); dossier = racine / "import_odoo"; '
if ($Tester) {
    $instruction = $chargement + 'fonctions["executer_recette_odoo"](env, dossier)'
} elseif ($AccesAdmin) {
    $instruction = $chargement + 'fonctions["importer_odoo"](env, dossier, donner_acces_admin=True)'
} else {
    $instruction = $chargement + 'fonctions["importer_odoo"](env, dossier)'
}

Push-Location -LiteralPath $racineDepot
try {
    $instruction | docker compose -p $Projet exec -T odoo odoo shell --no-http -d $Base --db_host=db --db_user=odoo --db_password=odoo
    if ($LASTEXITCODE -ne 0) {
        throw "L'exécution Odoo a échoué pour la base '$Base' (code $LASTEXITCODE)."
    }
} finally {
    Pop-Location
}
