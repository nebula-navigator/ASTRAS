"""
Lomb-Scargle wrapper and spectral window utilities.
"""

from typing import Tuple, List, Dict
import numpy as np
from astropy.timeseries import LombScargle

def compute_frequency_grid(t: np.ndarray, max_freq: float = 10.0, n_freq: int = 20000) -> np.ndarray:
    baseline = np.nanmax(t) - np.nanmin(t)
    if baseline <= 0:
        raise ValueError('Bad baseline for frequency grid')
    min_freq = 1.0 / baseline
    return np.linspace(min_freq, max_freq, n_freq)

def compute_ls(t: np.ndarray, y: np.ndarray, yerr: np.ndarray = None, freq: np.ndarray = None) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    if freq is None:
        freq = compute_frequency_grid(t)
    if yerr is not None:
        ferr = np.array(yerr, dtype=float)
        ferr[~np.isfinite(ferr)] = np.nanmedian(ferr[np.isfinite(ferr)]) if np.any(np.isfinite(ferr)) else 1e-6
        ls = LombScargle(t, y, ferr)
    else:
        ls = LombScargle(t, y)
    power = ls.power(freq)
    return freq, power, ls

def spectral_window(freq: np.ndarray, t: np.ndarray) -> np.ndarray:
    # basically spectral window here is computed using S(f) = sum_j exp(2*pi*i*f*t_j), described in Roberts et al. 1987
    S = np.sum(np.exp(2j * np.pi * np.outer(freq, t)), axis=1)
    W = np.abs(S)**2
    if np.all(W == 0):
        return np.zeros_like(W)
    return (W / np.nanmax(W)).astype(float)

