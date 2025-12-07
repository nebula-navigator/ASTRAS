from typing import Optional, Tuple
import os
import pandas as pd
import numpy as np

# readable columns. Any of them must be present in your asas csv file
TIME_COLS = ['hjd', 'time', 't', 'jd', 'mjd', 'hjd_obs']
FLUX_COLS = ['flux', 'flux_obs', 'flux_raw']
FLUX_ERR_COLS = ['flux_err', 'flux_error', 'fluxunc', 'flux_sigma']
MAG_COLS = ['mag', 'magnitude', 'vmag']
MAG_ERR_COLS = ['mag_err', 'mag_error', 'magunc']
FILTER_COLS = ['Filter', 'filter', 'band', 'filt']

REQUIRED_TIME = True
REQUIRED_PHOT = True  # either flux or mag must be present

class LoaderError(Exception):
    pass

def _find_column(df: pd.DataFrame, candidates):
    for c in candidates:
        if c in df.columns:
            return c
    # try case insensitive
    cols_lower = {col.lower(): col for col in df.columns}
    for c in candidates:
        if c.lower() in cols_lower:
            return cols_lower[c.lower()]
    return None

def load_asas_csv(path: str, verbose: bool = True) -> Tuple[pd.DataFrame, dict]:
    
    if not os.path.exists(path):
        raise LoaderError(f'File not found: {path}')

    try:
        df = pd.read_csv(path, comment='#', low_memory=False)
    except Exception as e:
        raise LoaderError(f'Failed to read CSV: {e}')

    # detect columns
    tcol = _find_column(df, TIME_COLS)
    fcol = _find_column(df, FLUX_COLS)
    ferr = _find_column(df, FLUX_ERR_COLS)
    mcol = _find_column(df, MAG_COLS)
    merr = _find_column(df, MAG_ERR_COLS)
    ffilter = _find_column(df, FILTER_COLS)

    if tcol is None and REQUIRED_TIME:
        raise LoaderError('No time column found. Expected one of: ' + ', '.join(TIME_COLS))

    if fcol is None and mcol is None and REQUIRED_PHOT:
        raise LoaderError('No photometric column found. Expected one of flux or mag column names.')

    cols_keep = []
    if tcol is not None:
        cols_keep.append(tcol)
    if fcol is not None:
        cols_keep.append(fcol)
    if ferr is not None:
        cols_keep.append(ferr)
    if mcol is not None:
        cols_keep.append(mcol)
    if merr is not None:
        cols_keep.append(merr)
    if ffilter is not None:
        cols_keep.append(ffilter)

    df = df[cols_keep].copy()
    #here we rename our columns for usable parameters to standard names
    rename_map = {}
    if tcol is not None: rename_map[tcol] = 'hjd'
    if fcol is not None: rename_map[fcol] = 'flux'
    if ferr is not None: rename_map[ferr] = 'flux_err'
    if mcol is not None: rename_map[mcol] = 'mag'
    if merr is not None: rename_map[merr] = 'mag_err'
    if ffilter is not None: rename_map[ffilter] = 'Filter'

    df = df.rename(columns=rename_map)

    # just some extra checks to make sure the data is in numeric format
    for c in ['hjd', 'flux', 'flux_err', 'mag', 'mag_err']:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors='coerce')

    # drop rows with no time
    df = df.dropna(subset=['hjd']).reset_index(drop=True)

    use_flux = 'flux' in df.columns and df['flux'].notna().any()
    meta = {'time_col': 'hjd', 'flux_col': 'flux' if use_flux else None,
            'mag_col': 'mag' if not use_flux else None,
            'flux_err_col': 'flux_err' if 'flux_err' in df.columns else None,
            'mag_err_col': 'mag_err' if 'mag_err' in df.columns else None,
            'filter_col': 'Filter' if 'Filter' in df.columns else None,
            'use_flux': use_flux,
            'n_rows': int(len(df))}

    if verbose:
        info = [f"Loaded {os.path.basename(path)} with {meta['n_rows']} rows"]
        if meta['use_flux']:
            info.append("Detected flux column")
        else:
            info.append("Detected magnitude column")
        if meta['filter_col']:
            info.append(f"Detected filter column {meta['filter_col']}")
        print('  '.join(info))

    return df, meta

