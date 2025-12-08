# ASTRAS

ASTRAS is the ASAS-SN Time-series Run Analysis and Spectral-windows pipeline.

ASTRAS implements a compact, tested and reproducible workflow to produce ASAS-SN photometric light curves from ASAS data. The pipeline focuses on robust preprocessing, run-aware handling of observations, Lomb–Scargle periodograms with analytic false alarm thresholds, and spectral window estimation for sampling diagnostics.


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
Configurable Parameters:

MAD_SIGMA clipping threshold in units of median absolute deviation. Points outside n_sigma * 1.4826 * MAD are removed (Default: 3.0)

DO_DAY_BINNING when enabled averages observations within each integer day to produce one point per day. Use this to suppress sub-day sampling aliases. (Default: Disabled)

DO_RUN_NORMALIZATION divides each observing run by its median flux to reduce inter-run offsets. (Default: Disabled)

MIN_PERIOD_D minimum period in days considered scientifically relevant. Shorter peaks may be de-emphasized by the automated selection. (Default: 5.0 days)

MAX_FREQ maximum frequency in cycles per day scanned by the periodogram.

N_FREQ number of frequency samples for the Lomb–Scargle computation.

FAP_LEVELS analytic false alarm probability levels used for display.


Example output:

<img width="2500" height="3000" alt="TYC331908921_raw_clip_norm_ls" src="https://github.com/user-attachments/assets/130fbf46-c3df-4eb7-89df-60bf5b57b368" />


