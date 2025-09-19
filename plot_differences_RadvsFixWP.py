import netCDF4
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta

def read_netcdf(filepath):
    """Reads data from a NetCDF file."""
    with netCDF4.Dataset(filepath, 'r') as ds:
        time = ds.variables['time'][:]
        avg_lst_kt1581 = ds.variables['avg_lst_kt1581'][:]
        avg_lst_kt1585 = ds.variables['avg_lst_kt1585'][:]
        lst_w = ds.variables['lst_w'][:]
        lst_p = ds.variables['lst_p'][:]
    return time, avg_lst_kt1581, avg_lst_kt1585, lst_w, lst_p

def convert_time_to_datetime(time_array):
    """Converts time to datetime objects."""
    start = datetime(2000, 1, 1, 0, 0, 0)
    return [start + timedelta(seconds=t) for t in time_array]

def annotate_stats(ax, mobile, fixed):
    """Computes and annotates statistics on a plot."""
    diff = mobile - fixed
    mean_diff = np.nanmean(diff)
    std_diff = np.nanstd(diff)
    textstr = f"Mean diff: {mean_diff:.2f} K\nStd diff: {std_diff:.2f} K"
    ax.text(0.95, 0.05, textstr, transform=ax.transAxes,
            fontsize=9, verticalalignment="bottom", horizontalalignment="right",
            bbox=dict(facecolor='white', alpha=0.7))

def create_comparison_plot(day_label, time_dt, kt1581, kt1585, w, p):
    """Creates a 2x2 comparison plot for a single day."""
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
    axes = axes.flatten()

    plot_data = [
        (kt1581, w, "KT1581 vs. Station W"),
        (kt1581, p, "KT1581 vs. Station P"),
        (kt1585, w, "KT1585 vs. Station W"),
        (kt1585, p, "KT1585 vs. Station P"),
    ]

    for i, (mobile_data, fixed_data, title) in enumerate(plot_data):
        ax = axes[i]
        ax.plot(time_dt, mobile_data, label=f"Mobile (KT15{81 if 'KT1581' in title else 85})")
        ax.plot(time_dt, fixed_data, label="Station W" if "Station W" in title else "Station P")
        ax.set_title(title)
        ax.set_ylabel("LST (K)")
        ax.legend(loc="upper right")
        annotate_stats(ax, mobile_data, fixed_data)
        if i >= 2:
            ax.set_xlabel("Time (hh:mm)")

    for ax in axes:
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))

    fig.autofmt_xdate()
    fig.suptitle(f"LST Time Series Comparison - {day_label}", fontsize=14)
    plt.tight_layout()
    output_filename = f"lst_comparison_{day_label}.png"
    plt.savefig(output_filename, dpi=300)
    plt.close(fig)
    print(f"Plot created: {output_filename}")

def plot_all_differences(files):
    """
    Generates comparison plots for all days specified in the files dictionary.
    """
    for day_label, filepath in files.items():
        time, kt1581, kt1585, w, p = read_netcdf(filepath)
        time_dt = convert_time_to_datetime(time)
        create_comparison_plot(day_label, time_dt, kt1581, kt1585, w, p)

if __name__ == '__main__':
    # This allows the script to be run standalone with hardcoded paths.
    # The main automation script will call plot_all_differences directly.
    files = {
        "2024-10-14": "output/GBB_vs_WPP_2024-10-14_stats.nc",
        "2024-10-15": "output/GBB_vs_WPP_2024-10-15_stats.nc"
    }
    plot_all_differences(files)