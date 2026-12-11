$date = Get-Date -Format yyyy-MM-dd
New-Item -ItemType Directory -Force backups | Out-Null
docker compose exec -T db pg_dump -U odoo -Fc ensiasd -f /tmp/ensiasd.dump
docker compose cp db:/tmp/ensiasd.dump "backups/db_ensiasd_$date.dump"
docker compose cp odoo:/var/lib/odoo/filestore/ensiasd "backups/filestore_ensiasd_$date"
Write-Host "Sauvegarde terminee : $date"