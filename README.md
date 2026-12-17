# Zone-stratified soil nitrogen estimation

Code companion to:

> J. Chawla, Y. Chandiramani, K. Choudhary, K. Chetwani, U. Bharambe, and C. Dhavale,  
> **“Zone-Stratified Estimation of Soil Nitrogen Using Geospatial Regression: A Case Study of Kolhapur District,”**  
> *IEEE India Geoscience and Remote Sensing Symposium (InGARSS)*, 2026.  
> Paper ID: `1571317220`

If you use this repository, **cite the paper** (DOI will be added when IEEE Xplore assigns it). GitHub stars are not citations.

## What this repo is (and is not)

This is the **public method**: zone assignment, 5-fold CV, zone-specific Random Forest, confidence flags, and Moran’s *I*.

It is **not** a dump of the research folder. The 1,702 GPS-referenced lab samples, 62,648 historical soil records, and Soil Health Card extracts are **private** and are **not** included. `data/sample/` is a **synthetic** CSV with the same columns so the pipeline runs.

Paper headline numbers (High-zone \(R^2=0.65\), district-wide \(R^2=0.43\), Moran’s \(I=0.30\) vs \(0.38\)) come from the private ground-truth set. The demo will produce different numbers.

## Method (short)

1. Map each tehsil to an agro-climatic zone from OC–N coupling + land-use context (High / Medium / Low / Inverted / Forest).
2. Train on **15 soil and climate variables + 2 SRTM terrain variables** (elevation, slope).
3. Compare models; Random Forest is the paper’s selected model (`n_estimators=400`, `max_depth=10`, `min_samples_leaf=3`).
4. Report **5-fold CV** district-wide and **per zone**.
5. Attach a **confidence flag** from zone-level \(R^2\) (High/Medium, Low, Low-distributional).
6. Check spatial structure with **Moran’s *I*** on measured vs out-of-fold predicted N.

Sentinel-2 NDVI amplitude was used in the paper as an **independent zone check**, not as a regression feature (spectral indices alone gave \(R^2=0.03\)). GEE extraction scripts and imagery are omitted here.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the demo

```bash
python scripts/run_demo.py
python scripts/run_demo.py --compare-models
```

Point `--input` at your own table if the columns match `data/README.md`. Keep real coordinates and lab files out of git (`data/private/` is ignored).

## Layout

```
src/soil_n/          # zone map, models, CV, Moran’s I
scripts/run_demo.py  # runnable demo
data/sample/         # synthetic CSV only
CITATION.cff         # cite the paper
```

## License

MIT. The IEEE paper remains under IEEE copyright; this repository does not host the IEEE-formatted PDF.
