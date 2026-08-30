# PERÚ-NOWCAST · Proof of Concept (Lima Metropolitana)

> Estimación de pobreza monetaria distrital en Lima Metropolitana a partir de imágenes satelitales Sentinel-2 y validación contra el Mapa de Pobreza Monetaria del INEI 2018.

**Estado:** PoC público para apoyar la propuesta a las Becas Leonardo Fundación BBVA (Perú 2026).
**Autor:** [Tu nombre] · [Afiliación] · [Email]
**Licencia:** Apache 2.0 (código) · CC-BY 4.0 (datos derivados publicados)

---

## ¿Qué hace este PoC?

1. **Descarga** mosaicos Sentinel-2 sin nubes para los 43 distritos de la Provincia de Lima (año 2018, mismo año del Mapa INEI de referencia).
2. **Carga** la verdad-terreno: porcentaje de pobreza monetaria distrital del Mapa INEI 2018 ([Lib1718](https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1718/Libro.pdf)).
3. **Extrae** features de cada distrito: nightlights VIIRS, NDVI, NDBI, área construida, embeddings de ResNet18 preentrenado en ImageNet sobre tiles RGB+NIR.
4. **Entrena** dos modelos: (a) XGBoost sobre features tabulares, (b) ResNet18 fine-tuneado sobre tiles.
5. **Valida** con k-fold espacial (deja distritos enteros fuera) y reporta MAE, R², y matriz de confusión binaria.
6. **Publica** los resultados en `results/` con figuras reproducibles.

> Este PoC **demuestra factibilidad técnica** del proyecto completo PERÚ-NOWCAST, no es la implementación final. La propuesta de beca cubre la extensión nacional (3M de manzanas), la frecuencia mensual, la fusión multimodal (CDR + admin) y la validación causal con DML.

---

## Estado actual

| Componente | Estado |
|---|:--:|
| Etiquetas INEI 2018 (1.873 distritos Perú + 43 Lima) | ✅ |
| Pipeline ML validado vía smoke test (MAE 4.83, R² 0.602, AUC 0.928 sobre sintético) | ✅ |
| Notebook de exploración Lima ([abrir](notebooks/01_explore_lima.ipynb)) | ✅ |
| Choropleth interactivo Lima ([HTML](results/figures/05_choropleth_lima.html)) | ✅ |
| Descarga Sentinel-2 vía Earth Engine | Pendiente |
| Features distritales reales | Pendiente |
| XGBoost entrenado con datos reales | Pendiente |
| ResNet18 fine-tuned | Pendiente |

## Resultados esperados (a completar tras corrida con datos reales)

| Modelo | MAE (pp) | R² | Accuracy binaria | AUC |
|---|---:|---:|---:|---:|
| Smoke test (datos sintéticos, sanity check) | 4.83 | 0.602 | 0.870 | 0.928 |
| Baseline media nacional | TBD | TBD | TBD | TBD |
| ELL replicado (Elbers-Lanjouw-Lanjouw 2003) | TBD | TBD | TBD | TBD |
| **XGBoost sobre features Sentinel-2** | TBD | TBD | TBD | TBD |
| **ResNet18 fine-tuned** | TBD | TBD | TBD | TBD |

Métrica clave: error absoluto medio del porcentaje de pobreza monetaria distrital. Meta: <5 pp en Lima Metropolitana (área más densa y mejor mapeada del país).

## Experimento cero — Relative Wealth Index de Meta vs. INEI 2018

Antes de invertir en la arquitectura pesada, validamos el [Relative Wealth Index de Meta](https://data.humdata.org/dataset/relative-wealth-index) (Chi et al., 2022, *PNAS*) contra el Mapa de Pobreza Distrital INEI 2018 en Lima Metropolitana. Es el "piso de desempeño" que PERÚ-NOWCAST debe superar.

| Métrica | Valor |
|---|---|
| Distritos analizados | 38 (Lima Metropolitana) |
| Celdas RWI (~2,4 km) usadas | 319 |
| Correlación de Pearson (RWI vs. pobreza) | **−0,529** (p = 6·10⁻⁴) |
| Correlación de Spearman | **−0,564** (p = 2·10⁻⁴) |
| Varianza explicada (R²) | ~0,28 |

**Lectura:** el RWI ya captura señal de pobreza distrital (correlación negativa fuerte y significativa), pero deja **~72 % de varianza sin explicar** — margen amplio para que la fusión multimodal de PERÚ-NOWCAST mejore. Reproducir: `python notebooks/06_experimento_cero_rwi.py`.

![Experimento cero: RWI vs pobreza INEI 2018](results/figures/08_experimento_cero_rwi.png)

## Hallazgos de la exploración inicial

A partir del Mapa de Pobreza INEI 2018 (43 distritos de Lima Metropolitana), el [notebook de exploración](notebooks/01_explore_lima.ipynb) muestra:

- **Mediana de pobreza monetaria en Lima:** 11.4 % (vs 34.3 % nacional)
- **6 distritos pobres** (>20 % headcount): Pucusana 23.7 %, Puente Piedra 22.7 %, Santa Rosa 22.0 %, Independencia 20.6 %, Villa El Salvador 20.2 %, Pachacámac ~24 %
- **5 distritos casi sin pobreza** (<1 %): San Isidro 0.06, Miraflores 0.09, San Borja 0.46, Jesús María 0.52, Pueblo Libre 0.78
- **Ancho promedio del IC95 en Lima:** 6.0 pp (vs 19.4 pp nacional — refleja mejor cobertura ENAHO en zona urbana)

La distribución espacial confirma el patrón conocido: cono sur y cono norte concentran la pobreza, el corredor financiero central la elimina prácticamente.

---

## Estructura del repositorio

```
peru-nowcast-poc/
├── README.md                      # Este archivo
├── requirements.txt               # Dependencias Python
├── config.yaml                    # Parámetros del experimento
├── .gitignore
├── data/
│   ├── raw/                       # Sentinel-2, VIIRS originales (gitignored)
│   ├── processed/                 # Tiles 256x256 listos para entrenar
│   └── labels/                    # Mapa INEI 2018 (CSV con headcount por distrito)
├── notebooks/
│   ├── 01_download_data.ipynb     # Tutorial paso a paso de descarga
│   ├── 02_explore_labels.ipynb    # EDA del Mapa INEI 2018 para Lima
│   ├── 03_train_baseline.ipynb    # Entrenamiento XGBoost + ResNet18
│   └── 04_validation_results.ipynb # Métricas finales + figuras
├── src/
│   ├── data/
│   │   ├── earth_engine_download.py   # Descarga Sentinel-2 via GEE
│   │   ├── load_mapa_inei.py          # Parser del Mapa de Pobreza 2018
│   │   └── make_tiles.py              # Genera tiles 256x256 por distrito
│   ├── models/
│   │   ├── baseline_xgboost.py
│   │   ├── resnet18_finetune.py
│   │   └── ell_replication.py         # Replicación del método ELL clásico
│   ├── train.py                       # Pipeline de entrenamiento
│   └── evaluate.py                    # Spatial k-fold + métricas
└── results/
    ├── figures/                       # PNG/PDF para README y memoria
    └── metrics/                       # JSON con resultados por experimento
```

---

## Cómo correr el PoC (paso a paso)

### 0. Requisitos previos

- Python 3.11+
- Cuenta de Google Earth Engine ([registro gratuito académico](https://earthengine.google.com/))
- ~10 GB de espacio en disco
- Opcional pero recomendado: GPU con ≥8 GB para fine-tuning ResNet18 (CPU también funciona, más lento)

### 1. Setup (Windows + `uv`, recomendado)

```powershell
# 1.1 Clonar el repo
git clone https://github.com/[usuario]/peru-nowcast-poc.git
cd peru-nowcast-poc

# 1.2 Crear venv en AppData (NO dentro de Google Drive — el sync rompe los .pyd)
uv venv --python 3.11 "$env:LOCALAPPDATA\peru-nowcast-venv"
$env:VENV = "$env:LOCALAPPDATA\peru-nowcast-venv"

# 1.3 Instalar dependencias (uv pip evita el problema de pip ausente en venvs uv)
uv pip install --python "$env:VENV\Scripts\python.exe" -r requirements.txt

# 1.4 Autenticar Earth Engine (opcional, solo si vas a descargar Sentinel-2)
& "$env:VENV\Scripts\python.exe" -m earthengine authenticate
```

**Linux/macOS:**

```bash
git clone https://github.com/[usuario]/peru-nowcast-poc.git
cd peru-nowcast-poc
uv venv --python 3.11 ~/.local/share/peru-nowcast-venv
uv pip install --python ~/.local/share/peru-nowcast-venv/bin/python -r requirements.txt
~/.local/share/peru-nowcast-venv/bin/python -m earthengine authenticate
```

> **Por qué fuera de Google Drive:** la sincronización en vivo de Drive bloquea
> archivos `.pyd` y rompe instalaciones de paquetes binarios (pandas, geopandas,
> rasterio). El proyecto vive en Drive, el venv en `AppData\Local` (Windows) o
> `~/.local/share` (Linux/macOS).

### 2. Descarga de datos

```bash
python src/data/earth_engine_download.py --config config.yaml
python src/data/load_mapa_inei.py --output data/labels/lima_2018.csv
python src/data/make_tiles.py --tile-size 256 --output data/processed/
```

Tiempo estimado: 30–60 minutos según ancho de banda.

### 3. Entrenamiento

```bash
python src/train.py --model xgboost --config config.yaml
python src/train.py --model resnet18 --config config.yaml --epochs 30
```

Tiempo estimado: XGBoost ~5 min, ResNet18 ~30 min en GPU / ~3 h en CPU.

### 4. Evaluación

```bash
python src/evaluate.py --model xgboost --output results/metrics/xgboost.json
python src/evaluate.py --model resnet18 --output results/metrics/resnet18.json
```

### 5. Reproducir las figuras

```bash
jupyter notebook notebooks/04_validation_results.ipynb
```

---

## Datos: fuentes y licencias

| Fuente | Producto | Licencia | URL |
|---|---|---|---|
| ESA Copernicus | Sentinel-2 L2A | CC-BY-SA 3.0 IGO | https://scihub.copernicus.eu |
| NOAA | VIIRS DNB nightlights | Open data | https://eogdata.mines.edu/products/vnl/ |
| INEI Perú | Mapa Pobreza Distrital 2018 | Open data oficial | https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1718/Libro.pdf |
| GADM | Límites distritales Perú | CC-BY-SA 4.0 (uso no comercial) | https://gadm.org/download_country.html |

---

## Limitaciones del PoC

Reconocidas explícitamente:

1. **Solo Lima Metropolitana** (43 distritos). El proyecto completo cubre 1.874 distritos y ~3M de manzanas.
2. **Solo año 2018** (mismo año del Mapa INEI). El proyecto completo abarca 2018–2026 con nowcasting mensual.
3. **Solo Sentinel-2 + VIIRS** (sin CDR, sin registros administrativos). El proyecto completo fusiona 7 modalidades.
4. **Granularidad distrital** (no manzana). El proyecto completo llega a manzana urbana y centro poblado rural.
5. **Sin auditoría de equidad** (Lima es relativamente homogéneo lingüística y étnicamente). El proyecto completo audita por sierra/selva/lengua originaria.

---

## Citas si usas este PoC

```bibtex
@misc{peru-nowcast-poc-2026,
  author = {[Tu nombre]},
  title = {PERÚ-NOWCAST Proof of Concept: District-Level Monetary Poverty Estimation in Lima from Sentinel-2 Imagery},
  year = {2026},
  publisher = {GitHub},
  url = {https://github.com/[usuario]/peru-nowcast-poc}
}
```

---

## Trabajo en progreso

El PoC se actualiza activamente como parte de la preparación de la propuesta a las Becas Leonardo Fundación BBVA — Perú 2026 (cierre: 31 de agosto de 2026). Issues y pull requests bienvenidos.

**Contacto:** [tu email]
