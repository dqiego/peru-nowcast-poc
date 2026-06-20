# Empuja el repo a GitHub (corre una vez)
# Requiere: gh auth login (interactivo, una vez por usuario)

$ErrorActionPreference = "Stop"

if (-not (gh auth status 2>$null)) {
    Write-Host "[!] No estás autenticado en GitHub CLI."
    Write-Host "    Corre 'gh auth login' en una terminal interactiva primero."
    exit 1
}

# 1. Commit inicial
git add -A
git status --short
git commit -m "Initial commit: PoC skeleton for Peru-Nowcast (Lima Metropolitana)" 2>&1 | Select-Object -Last 3

# 2. Crear repo público en GitHub
$repoName = "peru-nowcast-poc"
$description = "Estimation of monetary poverty at district level in Lima Metropolitana from Sentinel-2 imagery + ENAHO/INEI labels. PoC supporting a BBVA Foundation Leonardo Grant proposal (Peru 2026)."

gh repo create $repoName --public --description $description --source=. --remote=origin --push

Write-Host ""
Write-Host "=== Listo ===" -ForegroundColor Green
gh repo view --web
