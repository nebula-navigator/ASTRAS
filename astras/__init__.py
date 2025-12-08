"""
ASTRAS: ASAS-SN Time-series Run Analysis and Spectral-windows pipeline
"""

__version__ = "1.0"

from .preprocess import mad_mask, split_runs_by_night, bin_by_integer_day
from .periodogram import compute_frequency_grid, spectral_window, compute_ls
from .plot import plot_target
from .data import LoaderError, load_asas_csv


