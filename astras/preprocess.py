"""
Preprocessing utilities. Contains MAD clipping, integer day binning and run splitting
"""

from typing import Tuple, Optional, List, Dict
import numpy as np

def mad_mask(x: np.ndarray, n_sigma: float = 3.0) -> np.ndarray:
    med = np.nanmedian(x)
    mad = np.nanmedian(np.abs(x - med))
    if not np.isfinite(mad) or mad == 0:
        return np.ones_like(x, dtype=bool)
    threshold = n_sigma * 1.4826 * mad
    return np.abs(x - med) <= threshold

def bin_by_integer_day(t: np.ndarray, y: np.ndarray, yerr: Optional[np.ndarray] = None) -> Tuple[np.ndarray, np.ndarray, Optional[np.ndarray]]:
    days = np.floor(t).astype(int)
    uniq_days = np.unique(days)
    t_b = []
    y_b = []
    yerr_b = [] if yerr is not None else None
    for d in uniq_days:
        mask = days == d
        if not np.any(mask):
            continue
        t_b.append(np.mean(t[mask]))
        y_b.append(np.mean(y[mask]))
        if yerr is not None:
            e = np.sqrt(np.sum((yerr[mask])**2)) / np.sum(mask)
            yerr_b.append(e)
    t_b = np.array(t_b)
    y_b = np.array(y_b)
    if yerr is not None:
        yerr_b = np.array(yerr_b)
    return t_b, y_b, yerr_b

def split_runs_by_night(t: np.ndarray) -> List[Dict]:
    """
    Splits clipped time array into runs using integer night gaps greater than 1 day
    Returns list of dicts with start_idx, end_idx indices and start_time end_time
    """
    if len(t) == 0:
        return []
    nights = np.floor(t).astype(int)
    run_starts = [0]
    for j in range(1, len(t)):
        if nights[j] - nights[j-1] > 1:
            run_starts.append(j)
    run_starts.append(len(t))
    runs = []
    for r in range(len(run_starts)-1):
        s = run_starts[r]
        e = run_starts[r+1]
        runs.append({'start_idx': s, 'end_idx': e, 'n_points': e-s, 'start_time': t[s], 'end_time': t[e-1]})
    return runs

