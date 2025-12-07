# ASTRAS

ASTRAS is the ASAS-SN Time-series Run Analysis and Spectral-windows pipeline.

ASTRAS implements a compact, tested and reproducible workflow to turn ASAS-SN style photometric light curves into publication quality diagnostic figures and summary tables. The pipeline focuses on robust preprocessing, run-aware handling of observations, Lomb–Scargle periodograms with analytic false alarm thresholds, and spectral window estimation for sampling diagnostics.


---

## Quick summary

- **Purpose** Compute Lomb–Scargle periodograms, spectral windows and diagnostic plots for ASAS-SN style light curves  
- **Input** CSV light curves with a time column and either flux or magnitude columns  
- **Output** Multi-panel PNG diagnostic plots and a `ls_top3_summary.csv` file with the top candidate periods per target  
- **Package name** `astras`  
- **CLI** `scripts/run_pipeline.py` (or `astras` CLI after installation)  
- **License** MIT

---

## Scientific context and references

The periodogram algorithm follows the Lomb and Scargle formalism and uses the `astropy.timeseries.LombScargle` implementation for computation and analytic false alarm probability thresholds. Spectral window estimation is computed directly from observation timestamps and is provided to diagnose sampling aliases and artefacts. For publication grade inference augment analytic FAP estimates with bootstrap or injection and recovery tests.

Key references
- Lomb N. R., 1976, Astrophysics and Space Science, 39, 447  
- Scargle J. D., 1982, Astrophysical Journal, 263, 835  
- VanderPlas J. T., 2018, Understanding the Lomb–Scargle Periodogram, ApJS (tutorial and practical notes)  
- Astropy Collaboration, `astropy.timeseries.LombScargle` documentation

---

## Installation

Minimum requirements
- Python 3.9 or newer

Create and activate a virtual environment then install dependencies

```bash
cd ~/Desktop/ASTRAS
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
