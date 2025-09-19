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

def annotate_stats(ax, diff1, diff2):
    """
    Computes mean and standard deviation (ignoring NaNs) for diff1 and diff2,
    and places a text box at the bottom-right of the subplot.
    """
    mean1, std1 = np.nanmean(diff1), np.nanstd(diff1)
    mean2, std2 = np.nanmean(diff2), np.nanstd(diff2)
    textstr = (
        f"KT1581: Mean = {mean1:.2f} K, Std = {std1:.2f} K\n"
        f"KT1585: Mean = {mean2:.2f} K, Std = {std2:.2f} K"
    )
    ax.text(0.95, 0.05, textstr, transform=ax.transAxes, fontsize=9,
            verticalalignment="bottom", horizontalalignment="right",
            bbox=dict(facecolor='white', alpha=0.7))

def plot_merged_differences(time_dt, diff_w_kt1581, diff_w_kt1585, diff_p_kt1581, diff_p_kt1585, day_label):
    """
    Creates one plot for the given day containing two subplots:
      - Left: Differences for Station W (mobile - Station W)
      - Right: Differences for Station P (mobile - Station P)
    """
    fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharex=True)
    
    # Station W
    axes[0].plot(time_dt, diff_w_kt1581, color='blue', label="KT1581 - W")
    axes[0].plot(time_dt, diff_w_kt1585, color='orange', label="KT1585 - W")
    axes[0].set_title("Station W Differences")
    axes[0].set_ylabel("Difference (K)")
    axes[0].set_ylim(-10, 10)
    axes[0].axhline(0, color='gray', linestyle='--', linewidth=1)
    axes[0].legend(loc="upper right")
    annotate_stats(axes[0], diff_w_kt1581, diff_w_kt1585)
    
    # Station P
    axes[1].plot(time_dt, diff_p_kt1581, color='blue', label="KT1581 - P")
    axes[1].plot(time_dt, diff_p_kt1585, color='orange', label="KT1585 - P")
    axes[1].set_title("Station P Differences")
    axes[1].set_xlabel("Time (HH:MM)")
    axes[1].set_ylim(-10, 10)
    axes[1].axhline(0, color='gray', linestyle='--', linewidth=1)
    axes[1].legend(loc="upper right")
    annotate_stats(axes[1], diff_p_kt1581, diff_p_kt1585)
    
    for ax in axes:
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
    
    fig.autofmt_xdate()
    fig.suptitle(f"LST Differences for {day_label}\n(LST_mobile - LST_station)", fontsize=16)
    plt.tight_layout()
    outfile = f"lst_diff_merged_{day_label}.png"
    plt.savefig(outfile, dpi=300)
    plt.close(fig)
    print(f"Plot created: {outfile}")

def generate_plots(files):
    """
    Generates merged difference plots for all days specified in the files dictionary.
    """
    for day_label, filepath in files.items():
        time, avg_lst_kt1581, avg_lst_kt1585, lst_w, lst_p = read_netcdf(filepath)
        time_dt = convert_time_to_datetime(time)
        
        # Compute differences
        diff_w_kt1581 = avg_lst_kt1581 - lst_w
        diff_w_kt1585 = avg_lst_kt1585 - lst_w
        diff_p_kt1581 = avg_lst_kt1581 - lst_p
        diff_p_kt1585 = avg_lst_kt1585 - lst_p
        
        # Plot merged differences
        plot_merged_differences(time_dt, diff_w_kt1581, diff_w_kt1585,
                                diff_p_kt1581, diff_p_kt1585, day_label)

if __name__ == '__main__':
    # This allows the script to be run standalone with hardcoded paths.
    files = {
        "2024-10-14": "output/GBB_vs_WPP_2024-10-14_stats.nc",
        "2024-10-15": "output/GBB_vs_WPP_2024-10-15_stats.nc"
    }
    generate_plots(files)
