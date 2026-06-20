# PERÚ-NOWCAST PoC · Quickstart (Windows + uv)
# Corre todo el pipeline desde cero. Tiempo estimado: 30-60 min (sin GPU).

$ErrorActionPreference = "Stop"
$VENV = "$env:LOCALAPPDATA\peru-nowcast-venv"
$PY = "$VENV\Scripts\python.exe"
$UV = "C:\Users\Dqiego\.local\bin\uv.exe"

Write-Host "=== PERÚ-NOWCAST PoC · Quickstart ===" -ForegroundColor Cyan

# Paso 1: venv
if (-not (Test-Path $PY)) {
    Write-Host "[1/5] Creando venv en $VENV..."
    & $UV venv --python 3.11 $VENV
}

# Paso 2: dependencias
Write-Host "[2/5] Instalando dependencias..."
& $UV pip install --python $PY -r requirements.txt

# Paso 3: descarga PDF INEI (si no existe)
if (-not (Test-Path "data/raw/inei_mapa_pobreza_2018.pdf")) {
    Write-Host "[3/5] Descargando Mapa de Pobreza INEI 2018 (42 MB)..."
    New-Item -ItemType Directory -Force -Path "data/raw" | Out-Null
    Invoke-WebRequest -Uri "https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1718/Libro.pdf" -OutFile "data/raw/inei_mapa_pobreza_2018.pdf"
} else {
    Write-Host "[3/5] PDF INEI ya descargado, skip."
}

# Paso 4: extraer tabla distrital
if (-not (Test-Path "data/labels/peru_distrital_2018.csv")) {
    Write-Host "[4/5] Extrayendo tabla distrital del PDF (5-15 min)..."
    & $PY src/data/extract_inei_pdf.py --pdf data/raw/inei_mapa_pobreza_2018.pdf --output data/labels/peru_distrital_2018.csv
} else {
    Write-Host "[4/5] Tabla distrital ya extraída, skip."
}

# Paso 5: validación rápida
Write-Host "[5/5] Validando datos extraídos..."
& $PY -c "import pandas as pd; df = pd.read_csv('data/labels/peru_distrital_2018.csv'); print(f'Distritos extraidos: {len(df)}'); print(df.head()); print('OK' if len(df) > 1500 else 'WARNING: pocos distritos extraidos')"

Write-Host ""
Write-Host "=== Listo ===" -ForegroundColor Green
Write-Host "Siguientes pasos manuales:"
Write-Host "  1. earthengine authenticate (cuenta Google Earth Engine)"
Write-Host "  2. python src/data/earth_engine_download.py --config config.yaml"
Write-Host "  3. python src/data/make_tiles.py ..."
Write-Host "  4. python src/train.py --features data/processed/lima_2018_features.parquet"
