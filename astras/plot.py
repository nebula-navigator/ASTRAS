"""
Plotting routines producing a multi-panel figure. Raw data + MAD Clipped (and binned) + Periodogram with spectral window
Here I used standard inputs produced by loader + preprocess + periodogram modules.
"""

from typing import Dict, List, Optional
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

def plot_target(target: str,
                t: np.ndarray, y_raw: np.ndarray,
                t_clip_orig: np.ndarray, y_clip_orig: np.ndarray,
                t_clip: np.ndarray, y_clip: np.ndarray,
                run_info: List[Dict],
                freq: np.ndarray, power: np.ndarray, W_scaled: np.ndarray,
                fap_pows: np.ndarray, top_periods: List[float], top_powers: List[float], top_flags: List[bool],
                output_path: str,
                do_run_normalization: bool = False,
                do_day_binning: bool = True,
                cmap = None):
    if cmap is None:
        cmap = plt.get_cmap('tab10')
    color = cmap(hash(target) % 10)

    if do_run_normalization:
        fig, axes = plt.subplots(4, 1, figsize=(10, 14), sharex=False, gridspec_kw={'height_ratios':[1,1,1,1]})
    else:
        fig, axes = plt.subplots(3, 1, figsize=(10, 12), sharex=False, gridspec_kw={'height_ratios':[1,1,1]})

    ax0 = axes[0]
    ax0.scatter(t, y_raw, s=8, color=color, alpha=0.6)
    ax0.set_title(f'{target} — raw ({len(y_raw)} points)')
    ax0.set_xlabel('HJD'); ax0.set_ylabel('flux (raw)')

    ax1 = axes[1]
    ax1.scatter(t_clip_orig, y_clip_orig, s=8, color=color, alpha=0.6, label='clipped')
    if do_day_binning:
        ax1.scatter(t_clip, y_clip, s=80, facecolors='none', edgecolors='k', linewidths=1.0, label='1-day binned')
    ax1.set_title(f'{target} — MAD-clipped ({len(t_clip_orig)} points)')
    ax1.set_xlabel('HJD'); ax1.set_ylabel('flux (clipped)')
    if do_day_binning:
        ax1.legend(fontsize='small')

    if do_run_normalization:
        ax2 = axes[2]
        ax2.scatter(t_clip, y_raw[:len(t_clip)], s=8, color=color, alpha=0.9)
        for r in run_info[:-1]:
            ax2.axvline(r['end_time'] + 0.2, color='k', alpha=0.25, lw=0.6)
        ax2.set_title('Run normalized flux')
        ax2.set_xlabel('HJD'); ax2.set_ylabel('normalized flux')
        ax_ls = axes[3]
    else:
        ax_ls = axes[2]

    per = 1.0 / freq
    sort_idx = np.argsort(per)
    ax_ls.plot(per[sort_idx], power[sort_idx], color=color, lw=1.2, label='LS power')
    ax_ls.set_xscale('log')
    ax_ls.set_xlim(0.1, min(1500.0, per.max()))
    ax_ls.set_xlabel('Period [days]'); ax_ls.set_ylabel('LS power'); ax_ls.set_title('Lomb-Scargle periodogram with spectral window')

    ax_ls.plot(per[sort_idx], W_scaled[sort_idx], color='k', linestyle='--', lw=1.0, label='Spectral window')

    ax_ls.axvspan(12.0, 16.0, color='gray', alpha=0.15)
    ax_ls.axvspan(27.0, 31.0, color='gray', alpha=0.15)

    linestyles = [':', '--', '-.']
    for lvl, pwr, lsstyle in zip([0.1, 0.01, 0.001], fap_pows, linestyles):
        if np.isfinite(pwr):
            ax_ls.axhline(pwr, color='k', linestyle=lsstyle, alpha=0.9, label=f'FAP_analytic={lvl:.3f}')

    y_max = np.nanmax(power); y_min = np.nanmin(power)
    y_range = y_max - y_min if np.isfinite(y_max) and np.isfinite(y_min) else 1.0
    for k, (pp, pw, flag) in enumerate(zip(top_periods, top_powers, top_flags)):
        passed = False
        for lvl, thr in sorted(zip([0.1,0.01,0.001], fap_pows), key=lambda x: x[0]):
            if np.isfinite(thr) and pw > thr:
                passed = True
                fap_suffix = f'(FAP<{lvl:.3f})'
                break
        if not passed:
            continue
        ax_ls.axvline(pp, color=color, linestyle='--', alpha=0.9)
        yr = y_min + 0.85 * y_range - k * 0.08 * y_range
        label_text = f'{pp:.3f} d {fap_suffix}'
        if flag:
            label_text += ' (lunar alias)'
        ax_ls.text(pp, yr, label_text, rotation=90, va='center', ha='right', color=color, fontsize=9, bbox=dict(facecolor='white', alpha=0.6, edgecolor='none'))

    handles, labels = ax_ls.get_legend_handles_labels()
    lunar_patch = Patch(facecolor='gray', alpha=0.15, label='lunar alias regions')
    handles.append(lunar_patch); labels.append('lunar alias regions')
    seen = set(); dedup_h = []; dedup_l = []
    for h, l in zip(handles, labels):
        if l in seen: continue
        seen.add(l); dedup_h.append(h); dedup_l.append(l)
    ax_ls.legend(dedup_h, dedup_l, fontsize='small', loc='upper left')

    plt.tight_layout()
    plt.savefig(output_path, dpi=250)
    plt.close()

