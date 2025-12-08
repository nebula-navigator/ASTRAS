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
    """
    Multi panel plot:
      panel 0 raw data
      panel 1 MAD clipped data with optional 1-day binned markers and legend
      panel 2 optional run-normalized series or omitted
      panel LS Lomb Scargle with spectral window overplotted on top
    """

    if cmap is None:
        cmap = plt.get_cmap('tab10')
    color = cmap(abs(hash(target)) % 10)

    # layout
    if do_run_normalization:
        fig, axes = plt.subplots(4, 1, figsize=(10, 14), sharex=False, gridspec_kw={'height_ratios':[1,1,1,1]})
    else:
        fig, axes = plt.subplots(3, 1, figsize=(10, 12), sharex=False, gridspec_kw={'height_ratios':[1,1,1]})

    # panel 0 raw
    ax0 = axes[0]
    ax0.scatter(t, y_raw, s=8, color=color, alpha=0.6, zorder=1)
    ax0.set_title(f'{target} — raw ({len(y_raw)} points)')
    ax0.set_xlabel('HJD'); ax0.set_ylabel('flux (raw)')

    # panel 1 MAD clipped and binned
    ax1 = axes[1]
    # clipped points
    ax1.scatter(t_clip_orig, y_clip_orig, s=12, color=color, alpha=0.7, label='clipped', zorder=2)

    # binned points: large outlined markers, drawn on top
    if do_day_binning and t_clip is not None and y_clip is not None and len(t_clip) > 0:
        # large marker so it is clearly visible
        ax1.scatter(t_clip, y_clip, s=150, marker='o',
                    facecolors='none', edgecolors='k', linewidths=1.2,
                    label='1-day binned', zorder=4)

    ax1.set_title(f'{target} — MAD-clipped ({len(t_clip_orig)} points)')
    ax1.set_xlabel('HJD'); ax1.set_ylabel('flux (clipped)')

    # ensure the legend in panel 1 contains clipped and binned entries and avoid duplicates
    h1, l1 = ax1.get_legend_handles_labels()
    seen = set()
    dedup_h = []
    dedup_l = []
    for hh, ll in zip(h1, l1):
        if ll in seen: continue
        seen.add(ll)
        dedup_h.append(hh)
        dedup_l.append(ll)
    if dedup_h:
        ax1.legend(dedup_h, dedup_l, fontsize='small')

    # panel 2 run normalized if requested
    if do_run_normalization:
        ax2 = axes[2]
        # plot clipped/binned series or run-normalized series if caller provides one
        ax2.scatter(t_clip, y_clip, s=8, color=color, alpha=0.9, zorder=1)
        for r in run_info[:-1]:
            ax2.axvline(r['end_time'] + 0.2, color='k', alpha=0.25, lw=0.6, zorder=0)
        ax2.set_title('Run-normalized flux (or clipped series)')
        ax2.set_xlabel('HJD'); ax2.set_ylabel('normalized flux')
        ax_ls = axes[3]
    else:
        ax_ls = axes[2]

    # Lomb Scargle panel
    per = 1.0 / freq
    sort_idx = np.argsort(per)

    # plot LS power first
    ax_ls.plot(per[sort_idx], power[sort_idx], color=color, lw=1.2, label='LS power', zorder=1)
    ax_ls.set_xscale('log')
    ax_ls.set_xlim(0.1, min(1500.0, per.max()))
    ax_ls.set_xlabel('Period [days]'); ax_ls.set_ylabel('LS power')
    ax_ls.set_title('Lomb-Scargle periodogram with spectral window')

    # then plot spectral window on top so it is always visible
    ax_ls.plot(per[sort_idx], W_scaled[sort_idx], color='k', linestyle='--', lw=1.4, label='Spectral window', zorder=5)

    # lunar alias shading
    ax_ls.axvspan(12.0, 16.0, color='gray', alpha=0.15, zorder=0)
    ax_ls.axvspan(27.0, 31.0, color='gray', alpha=0.15, zorder=0)

    # analytic FAP lines
    linestyles = [':', '--', '-.']
    for lvl, pwr, lsstyle in zip([0.1, 0.01, 0.001], fap_pows, linestyles):
        if np.isfinite(pwr):
            ax_ls.axhline(pwr, color='k', linestyle=lsstyle, alpha=0.9, label=f'FAP_analytic={lvl:.3f}', zorder=0)

    # annotate top periods only if they exceed analytic thresholds
    y_max = np.nanmax(power); y_min = np.nanmin(power)
    y_range = y_max - y_min if np.isfinite(y_max) and np.isfinite(y_min) else 1.0
    for k, (pp, pw, flag) in enumerate(zip(top_periods, top_powers, top_flags)):
        # check strictest significance first
        passed = False
        fap_suffix = ''
        for lvl, thr in sorted(zip([0.001, 0.01, 0.1], fap_pows)):
            if np.isfinite(thr) and pw > thr:
                passed = True
                fap_suffix = f'(FAP<{lvl:.3f})'
                break
        if not passed:
            continue
        ax_ls.axvline(pp, color=color, linestyle='--', alpha=0.9, zorder=4)
        yr = y_min + 0.85 * y_range - k * 0.08 * y_range
        label_text = f'{pp:.3f} d {fap_suffix}'
        if flag:
            label_text += ' (lunar alias)'
        ax_ls.text(pp, yr, label_text, rotation=90, va='center', ha='right', color=color, fontsize=9,
                   bbox=dict(facecolor='white', alpha=0.6, edgecolor='none'), zorder=6)

    # build LS legend and ensure lunar patch is present and legend entries are unique
    handles, labels = ax_ls.get_legend_handles_labels()
    lunar_patch = Patch(facecolor='gray', alpha=0.15, label='lunar alias regions')
    handles.append(lunar_patch); labels.append('lunar alias regions')

    seen = set(); dedup_h = []; dedup_l = []
    for h, l in zip(handles, labels):
        if l in seen: continue
        seen.add(l); dedup_h.append(h); dedup_l.append(l)
    if dedup_h:
        ax_ls.legend(dedup_h, dedup_l, fontsize='small', loc='upper left')

    plt.tight_layout()
    plt.savefig(output_path, dpi=250)
    plt.close(fig)

