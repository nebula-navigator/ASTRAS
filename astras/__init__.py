"""
ASTRAS: ASAS-SN Time-series Run Analysis and Spectral-windows pipeline
"""

__version__ = "1.0"

from .preprocess import load_and_clean, run_split, day_binning
from .periodogram import compute_ls, compute_window
from .plot import plot_periodogram, plot_window, plot_lightcurve
from .data import load_target


