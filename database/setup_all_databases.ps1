$ErrorActionPreference = "Stop"

Write-Host "=== TriDB Task Engine: Setup All Databases ===" -ForegroundColor Cyan

$projectRoot = Split-Path -Parent $PSScriptRoot
$postgresScript = Join-Path $projectRoot "database\postgres\init_postgres.sql"
$mariaScript = Join-Path $projectRoot "database\mariadb\init_mariadb.sql"
$mongoScript = Join-Path $projectRoot "database\mongodb\init_mongodb.js"

$psqlExe = "F:\PostgreSQL\18\bin\psql.exe"
$mongoshExe = "F:\MongoDB\mongosh-2.8.2-win32-x64\bin\mongosh.exe"
$mysqlExe = "F:\xampp\mysql\bin\mysql.exe"

if (-not (Test-Path $postgresScript)) { throw "Missing file: $postgresScript" }
if (-not (Test-Path $mariaScript)) { throw "Missing file: $mariaScript" }
if (-not (Test-Path $mongoScript)) { throw "Missing file: $mongoScript" }

if (-not (Test-Path $psqlExe)) { throw "psql not found: $psqlExe" }
if (-not (Test-Path $mongoshExe)) { throw "mongosh not found: $mongoshExe" }
if (-not (Test-Path $mysqlExe)) { throw "mysql not found: $mysqlExe" }

Write-Host ""
Write-Host "[1/3] Import PostgreSQL..." -ForegroundColor Yellow
& $psqlExe -U postgres -f $postgresScript

Write-Host ""
Write-Host "[2/3] Import MariaDB..." -ForegroundColor Yellow
Write-Host "If MariaDB root has password, command line will prompt for it."
Get-Content $mariaScript | & $mysqlExe -u root

Write-Host ""
Write-Host "[3/3] Import MongoDB..." -ForegroundColor Yellow
Get-Content $mongoScript | & $mongoshExe

Write-Host ""
Write-Host "All database initialization scripts completed." -ForegroundColor Green
Write-Host "You can now test APIs with:"
Write-Host "  /api/tasks?db=postgres"
Write-Host "  /api/tasks?db=maria"
Write-Host "  /api/tasks?db=mongo"
