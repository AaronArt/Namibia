import netCDF4
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta

from . import read_raw
from . import LST_Frank
from . import comparison_mobilevsfixed

EPOCH_2000 = datetime(2000, 1, 1)
STATION_COLOR = '#636363'
TRIM_LINE_STYLE = (0, (6, 6))
MIN_AXIS_SPAN = 0.5


def seconds_to_datetime(time_array):
    """Convert seconds since 2000-01-01 to datetime objects."""
    return np.array([EPOCH_2000 + timedelta(seconds=float(t)) for t in time_array])


def get_resampled_mobile(dat_file, gpx_file):
    """Resample raw mobile data (dat + GPX) onto 1-minute bins for plotting."""
    full_data = read_raw.getData(dat_file, gpx_file)
    lst_kt1581_full = LST_Frank.calc_LST_kt1581(
        full_data['lsbt_kt1581'], full_data['sky_bt_kt2'], emis_kt1581=0.894)
    lst_kt1585_full = LST_Frank.calc_LST_kt1585(
        full_data['lsbt_kt1'], full_data['sky_bt_kt2'], emis_kt1585=0.933)
    resampled_kt1581, resampled_time = comparison_mobilevsfixed.resample_mobile(
        lst_kt1581_full, full_data['station_jd'] * 86400.0)
    resampled_kt1585, _ = comparison_mobilevsfixed.resample_mobile(
        lst_kt1585_full, full_data['station_jd'] * 86400.0)
    return resampled_time, resampled_kt1581, resampled_kt1585


def load_station_series(station_paths):
    """Load Station W and P series (seconds since 2000, Kelvin)."""
    w_lst, w_time = comparison_mobilevsfixed.read_station_W(station_paths['station_w_file'])
    p_lst, p_time = comparison_mobilevsfixed.read_station_P(station_paths['station_p_file'])
    return (np.asarray(w_time, dtype=float), np.asarray(w_lst, dtype=float)), \
           (np.asarray(p_time, dtype=float), np.asarray(p_lst, dtype=float))


def interpolate_series(source_time_sec, source_values, target_time_sec):
    """Interpolate a series onto a new time grid, returning NaN outside the range."""
    source_time_sec = np.asarray(source_time_sec, dtype=float)
    source_values = np.asarray(source_values, dtype=float)
    target_time_sec = np.asarray(target_time_sec, dtype=float)

    valid = np.isfinite(source_time_sec) & np.isfinite(source_values)
    if not np.any(valid):
        return np.full_like(target_time_sec, np.nan, dtype=float)

    src_time = source_time_sec[valid]
    src_values = source_values[valid]
    order = np.argsort(src_time)
    src_time = src_time[order]
    src_values = src_values[order]

    out = np.full_like(target_time_sec, np.nan, dtype=float)
    inside = (target_time_sec >= src_time[0]) & (target_time_sec <= src_time[-1])
    out[inside] = np.interp(target_time_sec[inside], src_time, src_values)
    return out


def interpolate_to_trim(full_time_sec, full_values, trimmed_time_sec):
    """Project full-resolution values onto the trimmed timeline."""
    return interpolate_series(full_time_sec, full_values, trimmed_time_sec)


def plot_diff_segments(ax, time_sec, values, trim_time_sec, *,
                       color, post_label, pre_label=None,
                       linewidth=1.2, pre_alpha=0.45, zorder=3):
    if len(time_sec) == 0:
        return
    time_sec = np.asarray(time_sec, dtype=float)
    values = np.asarray(values, dtype=float)
    order = np.argsort(time_sec)
    time_sec = time_sec[order]
    values = values[order]
    time_dt = seconds_to_datetime(time_sec)

    mask_pre = time_sec < trim_time_sec
    mask_post = ~mask_pre

    if np.any(mask_pre):
        ax.plot(time_dt[mask_pre], values[mask_pre], linestyle=(0, (6, 6)),
                linewidth=linewidth, color=color, alpha=pre_alpha,
                label=pre_label, zorder=zorder)
    if np.any(mask_post):
        ax.plot(time_dt[mask_post], values[mask_post], linestyle='-',
                linewidth=linewidth + 0.2, color=color, label=post_label,
                zorder=zorder + 0.1)


def annotate_stats(ax, diff1_trim, diff2_trim):
    """Annotate mean/std metrics for the trimmed (solid) portion only."""
    def _stats(arr):
        valid = np.isfinite(arr)
        if not np.any(valid):
            return np.nan, np.nan
        return np.nanmean(arr[valid]), np.nanstd(arr[valid])

    mean1, std1 = _stats(diff1_trim)
    mean2, std2 = _stats(diff2_trim)
    ax.text(0.97, 0.05,
            f"KT1581: mean {mean1:.2f} K, std {std1:.2f} K\n"
            f"KT1585: mean {mean2:.2f} K, std {std2:.2f} K",
            transform=ax.transAxes, fontsize=9, ha='right', va='bottom',
            bbox=dict(facecolor='white', alpha=0.75, edgecolor='none'))


def auto_axis_limits(*series):
    """Return symmetric limits around zero that include all series values."""
    concat = np.concatenate([s[np.isfinite(s)] for s in series if s is not None])
    if concat.size == 0:
        return (-MIN_AXIS_SPAN, MIN_AXIS_SPAN)
    span = np.nanmax(np.abs(concat))
    span = max(span * 1.1, MIN_AXIS_SPAN)
    return (-span, span)


def plot_merged_differences_enhanced(day_label,
                                     full_time_sec,
                                     diff_w_kt1581,
                                     diff_w_kt1585,
                                     diff_p_kt1581,
                                     diff_p_kt1585,
                                     trim_start_sec,
                                     diff_w_trim_kt1581,
                                     diff_w_trim_kt1585,
                                     diff_p_trim_kt1581,
                                     diff_p_trim_kt1585):
    if len(full_time_sec) == 0:
        raise ValueError(f"No mobile samples available for {day_label}.")

    fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharex=True)
    trim_start_dt = seconds_to_datetime(np.array([trim_start_sec]))[0]

    plot_diff_segments(
        axes[0], full_time_sec, diff_w_kt1581, trim_start_sec,
        color='#1f77b4', post_label='KT1581 - Station W',
        pre_label='Pre-trim (KT1581 - W)', zorder=4)
    plot_diff_segments(
        axes[0], full_time_sec, diff_w_kt1585, trim_start_sec,
        color='#ff7f0e', post_label='KT1585 - Station W',
        pre_label='Pre-trim (KT1585 - W)', zorder=5)
    axes[0].axvline(trim_start_dt, color='#d62728', linestyle=TRIM_LINE_STYLE,
                    linewidth=2.4, label='Trim start', zorder=6)
    axes[0].set_title('Station W Differences')
    axes[0].set_ylabel('LST difference (K)')
    axes[0].axhline(0, color=STATION_COLOR, linestyle=':', linewidth=1)
    axes[0].grid(True, linestyle=':', alpha=0.35)
    axes[0].legend(loc='upper left', fontsize=8, frameon=True)

    plot_diff_segments(
        axes[1], full_time_sec, diff_p_kt1581, trim_start_sec,
        color='#1f77b4', post_label='KT1581 - Station P',
        pre_label=None, zorder=4)
    plot_diff_segments(
        axes[1], full_time_sec, diff_p_kt1585, trim_start_sec,
        color='#ff7f0e', post_label='KT1585 - Station P',
        pre_label=None, zorder=5)
    axes[1].axvline(trim_start_dt, color='#d62728', linestyle=TRIM_LINE_STYLE,
                    linewidth=2.4, label='Trim start', zorder=6)
    axes[1].set_title('Station P Differences')
    axes[1].set_xlabel('Time (HH:MM)')
    axes[1].axhline(0, color=STATION_COLOR, linestyle=':', linewidth=1)
    axes[1].grid(True, linestyle=':', alpha=0.35)
    axes[1].legend(loc='upper left', fontsize=8, frameon=True)

    for ax in axes:
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))

    ymin, ymax = auto_axis_limits(diff_w_kt1581, diff_w_kt1585,
                                  diff_p_kt1581, diff_p_kt1585)
    axes[0].set_ylim(ymin, ymax)
    axes[1].set_ylim(ymin, ymax)

    annotate_stats(axes[0], diff_w_trim_kt1581, diff_w_trim_kt1585)
    annotate_stats(axes[1], diff_p_trim_kt1581, diff_p_trim_kt1585)

    fig.autofmt_xdate()
    fig.suptitle(f'LST Differences for {day_label}\n(LST_mobile - LST_station)', fontsize=16)
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    outfile = f'lst_diff_merged_{day_label}.png'
    plt.savefig(outfile, dpi=300)
    plt.close(fig)
    print(f'Plot created: {outfile}')


def generate_plots(files, raw_data_config, station_paths):
    (w_time, w_lst), (p_time, p_lst) = load_station_series(station_paths)

    for day_label, stats_path in files.items():
        with netCDF4.Dataset(stats_path, 'r') as ds:
            trimmed_time = ds.variables['time'][:]
        if len(trimmed_time) == 0:
            print(f'Skipping {day_label}: no trimmed samples available.')
            continue

        trim_start_sec = float(trimmed_time[0])
        raw_files = raw_data_config[day_label]
        full_time_sec, full_kt1581, full_kt1585 = get_resampled_mobile(
            raw_files['dat_file'], raw_files['original_gpx'])

        full_station_w = interpolate_series(w_time, w_lst, full_time_sec)
        full_station_p = interpolate_series(p_time, p_lst, full_time_sec)

        diff_w_kt1581 = full_kt1581 - full_station_w
        diff_w_kt1585 = full_kt1585 - full_station_w
        diff_p_kt1581 = full_kt1581 - full_station_p
        diff_p_kt1585 = full_kt1585 - full_station_p

        diff_w_trim_kt1581 = interpolate_to_trim(full_time_sec, diff_w_kt1581, trimmed_time)
        diff_w_trim_kt1585 = interpolate_to_trim(full_time_sec, diff_w_kt1585, trimmed_time)
        diff_p_trim_kt1581 = interpolate_to_trim(full_time_sec, diff_p_kt1581, trimmed_time)
        diff_p_trim_kt1585 = interpolate_to_trim(full_time_sec, diff_p_kt1585, trimmed_time)

        plot_merged_differences_enhanced(
            day_label,
            full_time_sec,
            diff_w_kt1581,
            diff_w_kt1585,
            diff_p_kt1581,
            diff_p_kt1585,
            trim_start_sec,
            diff_w_trim_kt1581,
            diff_w_trim_kt1585,
            diff_p_trim_kt1581,
            diff_p_trim_kt1585,
        )


if __name__ == '__main__':
    print('This script is intended to be run from main.py')
