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
    """Load full Station W and Station P time series."""
    w_lst, w_time = comparison_mobilevsfixed.read_station_W(station_paths['station_w_file'])
    p_lst, p_time = comparison_mobilevsfixed.read_station_P(station_paths['station_p_file'])
    return (np.asarray(w_time, dtype=float), np.asarray(w_lst, dtype=float)), \
           (np.asarray(p_time, dtype=float), np.asarray(p_lst, dtype=float))


def window_series(time_sec, values, start, end):
    """Subset a series to [start, end]."""
    time_sec = np.asarray(time_sec, dtype=float)
    values = np.asarray(values, dtype=float)
    mask = (time_sec >= start) & (time_sec <= end)
    if not np.any(mask):
        return time_sec, values
    return time_sec[mask], values[mask]


def interpolate_series(source_time_sec, source_values, target_time_sec):
    """Interpolate onto a new grid, returning NaN outside the source span."""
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


def plot_segmented_series(ax, time_sec, values, trim_time_sec, *,
                          color, post_label, pre_label=None,
                          linewidth=1.8, pre_alpha=0.45, zorder=3):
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


def annotate_stats(ax, mobile_trimmed, station_trimmed):
    valid = np.isfinite(mobile_trimmed) & np.isfinite(station_trimmed)
    if not np.any(valid):
        return
    diff = mobile_trimmed[valid] - station_trimmed[valid]
    mean_diff = np.nanmean(diff)
    std_diff = np.nanstd(diff)
    ax.text(0.97, 0.05, f"Mean diff: {mean_diff:.2f} K\nStd diff: {std_diff:.2f} K",
            transform=ax.transAxes, fontsize=9, ha='right', va='bottom',
            bbox=dict(facecolor='white', alpha=0.75, edgecolor='none'))


def create_enhanced_comparison_plot(day_label,
                                    full_time_sec,
                                    full_kt1581,
                                    full_kt1585,
                                    station_w_series,
                                    station_p_series,
                                    trimmed_time_sec,
                                    trimmed_w,
                                    trimmed_p,
                                    trim_start_sec):
    if len(trimmed_time_sec) == 0:
        raise ValueError(f"No trimmed time samples available for {day_label}.")

    fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
    axes = axes.flatten()

    full_time_dt = seconds_to_datetime(full_time_sec)
    trim_start_dt = seconds_to_datetime(np.array([trim_start_sec]))[0]
    time_min, time_max = full_time_sec[0], full_time_sec[-1]

    plot_specs = [
        (full_kt1581, station_w_series, trimmed_w, 'KT1581 vs. Station W', '#1f77b4', 'Mobile (KT1581)', 'Station W'),
        (full_kt1581, station_p_series, trimmed_p, 'KT1581 vs. Station P', '#1f77b4', 'Mobile (KT1581)', 'Station P'),
        (full_kt1585, station_w_series, trimmed_w, 'KT1585 vs. Station W', '#ff7f0e', 'Mobile (KT1585)', 'Station W'),
        (full_kt1585, station_p_series, trimmed_p, 'KT1585 vs. Station P', '#ff7f0e', 'Mobile (KT1585)', 'Station P'),
    ]

    for idx, (mobile_series, station_series, trimmed_station, title,
              mobile_color, mobile_label, station_label) in enumerate(plot_specs):
        ax = axes[idx]
        station_time_sec, station_values = station_series
        station_time_clip, station_values_clip = window_series(
            station_time_sec, station_values, time_min, time_max)

        plot_segmented_series(
            ax,
            full_time_sec,
            mobile_series,
            trim_start_sec,
            color=mobile_color,
            post_label=mobile_label,
            pre_label='Mobile (pre-trim)' if idx == 0 else None,
            zorder=5,
        )

        plot_segmented_series(
            ax,
            station_time_clip,
            station_values_clip,
            trim_start_sec,
            color=STATION_COLOR,
            post_label=station_label,
            pre_label=None,
            linewidth=1.6,
            pre_alpha=0.55,
            zorder=4,
        )

        ax.axvline(trim_start_dt, color='#d62728', linestyle=TRIM_LINE_STYLE,
                   linewidth=2.4, label='Trim start' if idx == 0 else None, zorder=6)

        ax.set_title(title)
        ax.set_ylabel('LST (K)')
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
        ax.grid(True, linestyle=':', alpha=0.35)

        aligned_mobile_trimmed = np.interp(trimmed_time_sec, full_time_sec, mobile_series,
                                           left=np.nan, right=np.nan)
        annotate_stats(ax, aligned_mobile_trimmed, trimmed_station)

        ax.legend(loc='upper left', fontsize=8, frameon=True)

        if idx >= 2:
            ax.set_xlabel('Time (hh:mm)')

        ax.set_xlim(seconds_to_datetime(np.array([time_min, time_max])))

    fig.autofmt_xdate()
    fig.suptitle(f'LST Time Series Comparison - {day_label}', fontsize=14)
    plt.tight_layout(rect=[0, 0, 1, 0.97])
    output_filename = f'lst_comparison_{day_label}.png'
    plt.savefig(output_filename, dpi=300)
    plt.close(fig)
    print(f'Plot created: {output_filename}')


def read_stats(filepath):
    with netCDF4.Dataset(filepath, 'r') as ds:
        time = ds.variables['time'][:]
        lst_w = ds.variables['lst_w'][:]
        lst_p = ds.variables['lst_p'][:]
        avg_lst_kt1581 = ds.variables['avg_lst_kt1581'][:]
        avg_lst_kt1585 = ds.variables['avg_lst_kt1585'][:]
    return time, avg_lst_kt1581, avg_lst_kt1585, lst_w, lst_p


def plot_all_differences(files, raw_data_config, station_paths):
    (w_time, w_lst), (p_time, p_lst) = load_station_series(station_paths)

    for day_label, stats_path in files.items():
        trimmed_time, avg_kt1581_trimmed, avg_kt1585_trimmed, lst_w_trimmed, lst_p_trimmed = read_stats(stats_path)
        if len(trimmed_time) == 0:
            print(f'Skipping {day_label}: no trimmed samples available.')
            continue

        trim_start_sec = float(trimmed_time[0])

        raw_files = raw_data_config[day_label]
        full_time_sec, full_kt1581, full_kt1585 = get_resampled_mobile(
            raw_files['dat_file'], raw_files['original_gpx'])

        window_start = full_time_sec[0]
        window_end = full_time_sec[-1]
        w_time_window, w_lst_window = window_series(w_time, w_lst, window_start, window_end)
        p_time_window, p_lst_window = window_series(p_time, p_lst, window_start, window_end)

        create_enhanced_comparison_plot(
            day_label,
            full_time_sec,
            full_kt1581,
            full_kt1585,
            (w_time_window, w_lst_window),
            (p_time_window, p_lst_window),
            trimmed_time,
            lst_w_trimmed,
            lst_p_trimmed,
            trim_start_sec,
        )


if __name__ == '__main__':
    print('This script is intended to be run from main.py')
