# ASTRAS

ASTRAS is the ASAS-SN Time-series Run Analysis and Spectral-windows pipeline.

ASTRAS implements a compact, tested and reproducible workflow to turn ASAS-SN style photometric light curves into publication quality diagnostic figures and summary tables. The pipeline focuses on robust preprocessing, run-aware handling of observations, Lomb–Scargle periodograms with analytic false alarm thresholds, and spectral window estimation for sampling diagnostics.


## Installation

Minimum requirements
- Python 3.9 or newer



```bash
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```
After the installation, you can run the pipeline with:

```bash

python scripts/run_pipeline.py --input-dir /your/input/directory/ --output-dir /your/output/directory/ --targets TYC56 TYC57

```
IMPORTANT:
Specifying the input directory is required while the output directory is optional. If the output directory is not specified, the pipeline will make a plots folder in the input directory. Make sure that your csv file name contains a string of your target name with TYC ID (e.g. light_curve_TYCXXXX). Additionally, to do one-day binning, simply do:

```bash

python scripts/run_pipeline.py --input-dir --do-day-binning /your/input/directory/ --targets TYC56 TYC57

```
for per run normalization, you can invoke:
```bash

python scripts/run_pipeline.py --input-dir --do-run-normalization /your/input/directory/ --targets TYC56 TYC57

```
