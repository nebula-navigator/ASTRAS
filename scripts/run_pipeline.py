#!/usr/bin/env python3
"""
Command line runner for the ASAS Lomb Scargle pipeline.
Simple usage:
  python scripts/run_pipeline.py --input-dir ~/Desktop/asas --targets TYC56 TYC33601801
"""

import os
import sys
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

from asas_pkg.data_loader import load_asas_csv, LoaderError
from asas_pkg.preprocess import mad_mask, bin_by_integer_day, split_runs_by_night
from asas_pkg.periodogram import compute_frequency_grid, compute_ls, spectral_window
from asas_pkg.plotting import plot_target

def main():
    parser = argparse.ArgumentParser(
        description="ASAS Lomb Scargle pipeline. Produce multi panel figures and top period summaries.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Example usage\n"
            "  python scripts/run_pipeline.py --input-dir ~/Desktop/asas --targets TYC56 TYC33601801\n"
            "\n"
            "Notes\n"
            "  --input-dir must point to the folder containing your CSV files\n"
            "  --targets accepts one or more target identifiers or exact filenames\n"
        )
    )
    parser.add_argument('--input-dir', required=True)
    parser.add_argument('--output-dir', default=None)
    parser.add_argument('--targets', nargs='+', required=True)
    parser.add_argument('--do-day-binning', action='store_true')
    parser.add_argument('--do-run-normalization', action='store_true')
    parser.add_argument('--min-points', type=int, default=30)

    # Print help and exit when no arguments supplied
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)

    args = parser.parse_args()

    input_dir = Path(args.input_dir).expanduser()
    if args.output_dir:
        outdir = Path(args.output_dir).expanduser()
    else:
        outdir = input_dir / 'ASAS_plots'
    outdir.mkdir(parents=True, exist_ok=True)

    summary_rows = []

    for target in args.targets:
        print('Processing', target)
        # any CSV that contains the target name as substring if exact filename not provided
        candidates = list(input_dir.glob(f'*{target}*.csv'))
        if len(candidates) == 0:
            # fallback to exact light_curve_{target}.csv if present
            fallback = input_dir / f'light_curve_{target}.csv'
            if fallback.exists():
                candidates = [fallback]
        if len(candidates) == 0:
            print('  no CSV found for', target)
            print(" Please make sure to have a CSV that contains the target name as substring if exact filename not provided")
            continue
        path = str(candidates[0])
        try:
            df, meta = load_asas_csv(path, verbose=True)
        except LoaderError as e:
            print('  loader error:', e)
            continue

        # same parsing as before
        t = df['hjd'].values.astype(float)
        if meta['use_flux']:
            y_raw = df['flux'].values.astype(float)
            y_err = df['flux_err'].values.astype(float) if meta.get('flux_err_col') else None
        else:
            mag = df['mag'].values.astype(float)
            mag_med = np.nanmedian(mag)
            y_raw = 10 ** (-0.4 * (mag - mag_med))
            y_err = None

        if len(t) < args.min_points:
            print('  too few points, skipping')
            continue

        # MAD clipping
        mask = mad_mask(y_raw, n_sigma=3.0)
        t_clip_orig = t[mask]
        y_clip_orig = y_raw[mask]
        y_err_clip_orig = y_err[mask] if y_err is not None else None

        if args.do_day_binning:
            t_clip, y_clip, y_err_clip = bin_by_integer_day(t_clip_orig, y_clip_orig, y_err_clip_orig)
            print('  binned to', len(t_clip))
            if len(t_clip) < args.min_points:
                print('  too few after binning, skipping')
                continue
        else:
            t_clip = t_clip_orig; y_clip = y_clip_orig; y_err_clip = y_err_clip_orig

        run_info = split_runs_by_night(t_clip)

        # run normalization option preserved but off by default
        y_used = np.copy(y_clip)
        yerr_used = np.copy(y_err_clip) if y_err_clip is not None else None
        if args.do_run_normalization:
            for r in run_info:
                s, e = r['start_idx'], r['end_idx']
                median_run = np.nanmedian(y_clip[s:e]) or 1.0
                y_used[s:e] = y_clip[s:e] / median_run
                if yerr_used is not None:
                    yerr_used[s:e] = y_err_clip[s:e] / median_run

        freq = compute_frequency_grid(t_clip, max_freq=10.0, n_freq=20000)
        freq, power, ls = compute_ls(t_clip, y_used, yerr=yerr_used, freq=freq)
        try:
            fap_pows = ls.false_alarm_level([0.1, 0.01, 0.001])
        except Exception:
            fap_pows = np.array([np.nan, np.nan, np.nan])

        W = spectral_window(freq, t_clip)
        y_max = np.nanmax(power)
        W_scaled = W * 0.8 * (y_max if np.isfinite(y_max) else 1.0)

        # find peaks
        from scipy.signal import find_peaks
        peak_idxs, _ = find_peaks(power)
        if len(peak_idxs) == 0:
            sorted_idx = np.argsort(power)[::-1]
            peak_idxs = sorted_idx[:200]
        peak_order = peak_idxs[np.argsort(power[peak_idxs])[::-1]]

        # choose top 3 non lunar
        from asas_pkg.utils import is_lunar_period
        top_periods = []; top_powers = []; top_flags = []
        for idxp in peak_order:
            p = 1.0 / freq[idxp]
            if is_lunar_period(p):
                continue
            if p >= 5.0:
                if all(abs(p - p0) / p0 > 0.02 for p0 in top_periods):
                    top_periods.append(p); top_powers.append(power[idxp]); top_flags.append(False)
            if len(top_periods) >= 3:
                break
        if len(top_periods) < 3:
            for idxp in peak_order:
                p = 1.0 / freq[idxp]
                if any(abs(p - p0) / p0 <= 0.02 for p0 in top_periods):
                    continue
                if p >= 5.0:
                    top_periods.append(p); top_powers.append(power[idxp]); top_flags.append(is_lunar_period(p))
                if len(top_periods) >= 3:
                    break

        outfn = os.path.join(outdir, f'{target}_raw_clip_norm_ls_modular.png')
        plot_target(target,
                    t, y_raw,
                    t_clip_orig, y_clip_orig,
                    t_clip, y_clip,
                    run_info,
                    freq, power, W_scaled,
                    fap_pows, top_periods, top_powers, top_flags,
                    outfn,
                    do_run_normalization=args.do_run_normalization,
                    do_day_binning=args.do_day_binning)
        print('  saved', outfn)

        # summary rows
        for rank in range(3):
            summary = {
                'target': target,
                'rank': rank+1,
                'period_d': float(top_periods[rank]) if rank < len(top_periods) else np.nan,
                'power': float(top_powers[rank]) if rank < len(top_powers) else np.nan,
                'is_lunar_alias': bool(top_flags[rank]) if rank < len(top_flags) else np.nan,
                'n_points_raw': int(len(t)),
                'n_points_clipped': int(len(t_clip)),
                'n_runs': int(len(run_info)),
            }
            # store in a CSV per run to keep memory small
            summary_csv = os.path.join(outdir, 'ls_top3_summary.csv')
            if not os.path.exists(summary_csv):
                import pandas as pd
                pd.DataFrame([summary]).to_csv(summary_csv, index=False)
            else:
                import pandas as pd
                dfprev = pd.read_csv(summary_csv)
                dfprev = pd.concat([dfprev, pd.DataFrame([summary])], ignore_index=True)
                dfprev.to_csv(summary_csv, index=False)

if __name__ == '__main__':
    main()

