import netCDF4
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta

def read_netcdf(filepath):
    #Reads time, avg_lst_kt1581, avg_lst_kt1585, lst_w, and lst_p from a NetCDF file.
    with netCDF4.Dataset(filepath, 'r') as ds:
        time = ds.variables['time'][:]
        avg_lst_kt1581 = ds.variables['avg_lst_kt1581'][:]
        avg_lst_kt1585 = ds.variables['avg_lst_kt1585'][:]
        lst_w = ds.variables['lst_w'][:]
        lst_p = ds.variables['lst_p'][:]
    return time, avg_lst_kt1581, avg_lst_kt1585, lst_w, lst_p

def convert_time_to_datetime(time_array):
    
    #Converts 'seconds since 2000-01-01 00:00:00' to Python datetime objects.
    
    start = datetime(2000, 1, 1, 0, 0, 0)
    return [start + timedelta(seconds=t) for t in time_array]

def annotate_stats(ax, mobile, fixed, label_mobile, label_fixed):
    #Computes statistics (mean and std of difference) and adds them as text at the bottom-right of the axis.
    diff = mobile - fixed
    mean_diff = np.nanmean(diff)
    std_diff = np.nanstd(diff)
    textstr = f"Mean diff: {mean_diff:.2f} K\nStd diff: {std_diff:.2f} K"
    # Place the text in the bottom-right corner in axis coordinates
    ax.text(0.95, 0.05, textstr, transform=ax.transAxes,
            fontsize=9, verticalalignment="bottom", horizontalalignment="right",
            bbox=dict(facecolor='white', alpha=0.7))

# ------------------------------------------------------------------------
# Read the two netCDF output files for 2024-10-14 and 2024-10-15
# ------------------------------------------------------------------------
nc_day14 = "output/GBB_vs_WPP_2024-10-14_stats.nc"
nc_day15 = "output/GBB_vs_WPP_2024-10-15_stats.nc"

(time14, kt1581_14, kt1585_14, w_14, p_14) = read_netcdf(nc_day14)
(time15, kt1581_15, kt1585_15, w_15, p_15) = read_netcdf(nc_day15)

# Convert numeric times to datetime objects
time14_dt = convert_time_to_datetime(time14)
time15_dt = convert_time_to_datetime(time15)

# ------------------------------------------------------------------------
# Create Figure for Day 2024-10-14
# ------------------------------------------------------------------------
fig1, axes1 = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
axes1 = axes1.flatten()

# Top-left subplot: Mobile KT1581 vs Station W
axes1[0].plot(time14_dt, kt1581_14, label="Mobile (KT1581)")
axes1[0].plot(time14_dt, w_14, label="Station W")
axes1[0].set_title("KT1581 vs. Station W")
axes1[0].set_ylabel("LST (K)")
axes1[0].legend(loc="upper right")
annotate_stats(axes1[0], kt1581_14, w_14, "Mobile (KT1581)", "Station W")

# Top-right subplot: Mobile KT1581 vs Station P
axes1[1].plot(time14_dt, kt1581_14, label="Mobile (KT1581)")
axes1[1].plot(time14_dt, p_14, label="Station P")
axes1[1].set_title("KT1581 vs. Station P")
axes1[1].legend(loc="upper right")
annotate_stats(axes1[1], kt1581_14, p_14, "Mobile (KT1581)", "Station P")

# Bottom-left subplot: Mobile KT1585 vs Station W
axes1[2].plot(time14_dt, kt1585_14, label="Mobile (KT1585)")
axes1[2].plot(time14_dt, w_14, label="Station W")
axes1[2].set_title("KT1585 vs. Station W")
axes1[2].set_xlabel("Time (hh:mm)")
axes1[2].set_ylabel("LST (K)")
axes1[2].legend(loc="upper right")
annotate_stats(axes1[2], kt1585_14, w_14, "Mobile (KT1585)", "Station W")

# Bottom-right subplot: Mobile KT1585 vs Station P
axes1[3].plot(time14_dt, kt1585_14, label="Mobile (KT1585)")
axes1[3].plot(time14_dt, p_14, label="Station P")
axes1[3].set_title("KT1585 vs. Station P")
axes1[3].set_xlabel("Time (hh:mm)")
axes1[3].legend(loc="upper right")
annotate_stats(axes1[3], kt1585_14, p_14, "Mobile (KT1585)", "Station P")

for ax in axes1:
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))

fig1.autofmt_xdate()
fig1.suptitle("LST Time Series Comparison - 2024-10-14", fontsize=14)
plt.tight_layout()
plt.savefig("lst_comparison_2024-10-14.png", dpi=300)
plt.close(fig1)

# ------------------------------------------------------------------------
# Create Figure for Day 2024-10-15
# ------------------------------------------------------------------------
fig2, axes2 = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
axes2 = axes2.flatten()

# Top-left subplot: Mobile KT1581 vs Station W
axes2[0].plot(time15_dt, kt1581_15, label="Mobile (KT1581)")
axes2[0].plot(time15_dt, w_15, label="Station W")
axes2[0].set_title("KT1581 vs. Station W")
axes2[0].set_ylabel("LST (K)")
axes2[0].legend(loc="upper right")
annotate_stats(axes2[0], kt1581_15, w_15, "Mobile (KT1581)", "Station W")

# Top-right subplot: Mobile KT1581 vs Station P
axes2[1].plot(time15_dt, kt1581_15, label="Mobile (KT1581)")
axes2[1].plot(time15_dt, p_15, label="Station P")
axes2[1].set_title("KT1581 vs. Station P")
axes2[1].legend(loc="upper right")
annotate_stats(axes2[1], kt1581_15, p_15, "Mobile (KT1581)", "Station P")

# Bottom-left subplot: Mobile KT1585 vs Station W
axes2[2].plot(time15_dt, kt1585_15, label="Mobile (KT1585)")
axes2[2].plot(time15_dt, w_15, label="Station W")
axes2[2].set_title("KT1585 vs. Station W")
axes2[2].set_xlabel("Time (hh:mm)")
axes2[2].set_ylabel("LST (K)")
axes2[2].legend(loc="upper right")
annotate_stats(axes2[2], kt1585_15, w_15, "Mobile (KT1585)", "Station W")

# Bottom-right subplot: Mobile KT1585 vs Station P
axes2[3].plot(time15_dt, kt1585_15, label="Mobile (KT1585)")
axes2[3].plot(time15_dt, p_15, label="Station P")
axes2[3].set_title("KT1585 vs. Station P")
axes2[3].set_xlabel("Time (hh:mm)")
axes2[3].legend(loc="upper right")
annotate_stats(axes2[3], kt1585_15, p_15, "Mobile (KT1585)", "Station P")

for ax in axes2:
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))

fig2.autofmt_xdate()
fig2.suptitle("LST Time Series Comparison - 2024-10-15", fontsize=14)
plt.tight_layout()
plt.savefig("lst_comparison_2024-10-15.png", dpi=300)
plt.close(fig2)
print("Plots created: lst_comparison_2024-10-14.png and lst_comparison_2024-10-15.png")




# --------------------------------------------------------------------------------------------
# # Create figures comparing differences between mobile and station LST
#  ------------------------------------------------------------------------


# -------------------------------------------------------------------------------------------

import netCDF4
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta

def read_netcdf(filepath):
    """
    Reads the following variables from the netCDF file:
      - time (seconds since 2000-01-01 00:00:00)
      - avg_lst_kt1581 (averaged mobile KT1581 LST)
      - avg_lst_kt1585 (averaged mobile KT1585 LST)
      - lst_w (Station W LST)
      - lst_p (Station P LST)
    """
    with netCDF4.Dataset(filepath, 'r') as ds:
        time = ds.variables['time'][:]  
        avg_lst_kt1581 = ds.variables['avg_lst_kt1581'][:]
        avg_lst_kt1585 = ds.variables['avg_lst_kt1585'][:]
        lst_w = ds.variables['lst_w'][:]
        lst_p = ds.variables['lst_p'][:]
    return time, avg_lst_kt1581, avg_lst_kt1585, lst_w, lst_p

def convert_time_to_datetime(time_array):
    """
    Converts time (in seconds since 2000-01-01 00:00:00) to Python datetime objects.
    """
    start = datetime(2000, 1, 1, 0, 0, 0)
    return [start + timedelta(seconds=t) for t in time_array]

def annotate_stats(ax, diff1, diff2):
    """
    Computes mean and standard deviation (ignoring NaNs) for diff1 and diff2,
    and places a text box at the bottom-right of the subplot.
    """
    mean1, std1 = np.nanmean(diff1), np.nanstd(diff1)
    mean2, std2 = np.nanmean(diff2), np.nanstd(diff2)
    textstr = (f"KT1581: Mean = {mean1:.2f} K, Std = {std1:.2f} K\n"
               f"KT1585: Mean = {mean2:.2f} K, Std = {std2:.2f} K")
    ax.text(0.95, 0.05, textstr, transform=ax.transAxes, fontsize=9,
            verticalalignment="bottom", horizontalalignment="right",
            bbox=dict(facecolor='white', alpha=0.7))

def plot_merged_differences(time_dt, diff_w_kt1581, diff_w_kt1585, diff_p_kt1581, diff_p_kt1585, day_label):
    """
    Creates one plot for the given day containing two subplots:
      - Left: Differences for Station W (mobile - Station W)
      - Right: Differences for Station P (mobile - Station P)
    Each subplot plots two lines: KT1581 differences in blue and KT1585 in orange,
    with axis limits [-10, +10] and a horizontal line at y=0.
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

if __name__ == '__main__':
    # Files for each day
    files = {
        "2024-10-14": "output/GBB_vs_WPP_2024-10-14_stats.nc",
        "2024-10-15": "output/GBB_vs_WPP_2024-10-15_stats.nc"
    }
    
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




# -------------------------------------------------------------------------------------
# -------------------------------------------------------------------------------------



# ------------------------------------------------------------------------------------
# Create figures comparing differences between mobile and station LST, SEVIRI, MODIS

# -------------------------------------------------------------------------------------

# import netCDF4
# import numpy as np
# import matplotlib.pyplot as plt
# import matplotlib.dates as mdates
# from datetime import datetime, timedelta
# from netCDF4 import Dataset, num2date
# import glob
# import os

# # ─────────────────────────────────────────────────────────────────────────────
# # Helper functions
# # ─────────────────────────────────────────────────────────────────────────────
# def read_netcdf(filepath):
#     with netCDF4.Dataset(filepath, 'r') as ds:
#         t = ds.variables['time'][:]
#         a1 = ds.variables['avg_lst_kt1581'][:]
#         a5 = ds.variables['avg_lst_kt1585'][:]
#         w  = ds.variables['lst_w'][:]
#         p  = ds.variables['lst_p'][:]
#     return t, a1, a5, w, p

# def to_datetime(seconds):
#     """Seconds since 2000-01-01 00:00:00 UTC → Python datetime."""
#     base = datetime(2000,1,1)
#     return np.array([base + timedelta(seconds=float(s)) for s in seconds])

# def annotate_stats(ax, mobile, fixed):
#     d = mobile - fixed
#     m, s = np.nanmean(d), np.nanstd(d)
#     ax.text(.95, .05,
#             f"Mean diff: {m:.2f} K\nStd diff:  {s:.2f} K",
#             ha='right', va='bottom', transform=ax.transAxes,
#             bbox=dict(facecolor='white', alpha=0.7), fontsize=9)

# def extract_seviri_timeseries(seviri_folder, station_lat, station_lon,
#                              lst_var='LST', time_var='time', lat_var='lat', lon_var='lon'):
#     """Read SEVIRI .nc files in folder, get (datetime, LST) at closest pixel to (lat,lon)."""
#     files = sorted(glob.glob(os.path.join(seviri_folder, '*.nc')))
#     if not files:
#         raise FileNotFoundError(f"No SEVIRI .nc files found in {seviri_folder}")

#     # Find closest pixel in first file
#     with Dataset(files[0]) as ds0:
#         lat_raw = ds0.variables[lat_var][:]
#         lon_raw = ds0.variables[lon_var][:]
#         if lat_raw.ndim == 1 and lon_raw.ndim == 1:
#             lat2d, lon2d = np.meshgrid(lat_raw, lon_raw, indexing='ij')
#         else:
#             lat2d, lon2d = lat_raw, lon_raw
#         dist2 = (lat2d - station_lat) ** 2 + (lon2d - station_lon) ** 2
#         ii, jj = np.unravel_index(np.nanargmin(dist2), dist2.shape)

#     # Loop over all files and extract LST & timestamp
#     seviri_records = []
#     for fname in files:
#         with Dataset(fname) as ds:
#             t_raw = ds.variables[time_var][0]  # usually a scalar or length-1
#             t_dt = num2date(
#                 t_raw, ds.variables[time_var].units, only_use_cftime_datetimes=False)
#             arr = ds.variables[lst_var]
#             if arr.ndim == 3:
#                 lst_val = arr[0, ii, jj]
#             else:
#                 lst_val = arr[ii, jj]
#             lst_val = float(lst_val) if not np.ma.is_masked(lst_val) else np.nan
#         seviri_records.append((t_dt, lst_val + 273.15))  # convert to K if needed

#     # Sort by timestamp
#     seviri_records.sort(key=lambda x: x[0])
#     # Unzip
#     seviri_times, seviri_values = zip(*seviri_records)
#     return np.array(seviri_times), np.array(seviri_values)

# # ─────────────────────────────────────────────────────────────────────────────
# # 1) Load mobile vs. fixed station stats
# # ─────────────────────────────────────────────────────────────────────────────
# nc14 = "output/GBB_vs_WPP_2024-10-14_stats.nc"
# nc15 = "output/GBB_vs_WPP_2024-10-15_stats.nc"
# t14, m1_14, m5_14, w14, p14 = read_netcdf(nc14)
# t15, m1_15, m5_15, w15, p15 = read_netcdf(nc15)

# dt14 = to_datetime(t14)
# dt15 = to_datetime(t15)

# # ─────────────────────────────────────────────────────────────────────────────
# # 2) Read SEVIRI series from files for both days
# # ─────────────────────────────────────────────────────────────────────────────
# seviri_folder_14 = "input/SEVIRI/14102024"  # adjust if needed
# seviri_folder_15 = "input/SEVIRI/15102024"  # adjust if needed
# station_lat_14, station_lon_14 = -23.54, 15.17
# station_lat_15, station_lon_15 = -23.54, 15.17

# sev14_times, sev14_vals = extract_seviri_timeseries(seviri_folder_14, station_lat_14, station_lon_14)
# sev15_times, sev15_vals = extract_seviri_timeseries(seviri_folder_15, station_lat_15, station_lon_15)

# # Trim SEVIRI to the time range of your data (optional, but helps clarity)
# mask14 = (sev14_times >= dt14[0]) & (sev14_times <= dt14[-1])
# sev14_times_trimmed = sev14_times[mask14]
# sev14_vals_trimmed = sev14_vals[mask14]

# mask15 = (sev15_times >= dt15[0]) & (sev15_times <= dt15[-1])
# sev15_times_trimmed = sev15_times[mask15]
# sev15_vals_trimmed = sev15_vals[mask15]

# # ─────────────────────────────────────────────────────────────────────────────
# # 3) Define MODIS L2 point estimates
# # ─────────────────────────────────────────────────────────────────────────────
# # Day 14: overpass 08:50–08:55 → approximate at 08:52:30
# mod14_time = datetime(2024,10,14,8,52,30)
# mod14_m11  = 312.54
# mod14_m21  = 312.72

# # Day 15: overpass 07:50–07:55 → approximate at 07:52:30
# mod15_time = datetime(2024,10,15,7,52,30)
# mod15_m11  = 300.72
# mod15_m21  = 301.06

# # ─────────────────────────────────────────────────────────────────────────────
# # 4) Plotting function
# # ─────────────────────────────────────────────────────────────────────────────
# def make_plot(day_label, dt, m1, m5, w, p, sev_t, sev_v,
#               mod_t=None, mod11=None, mod21=None):
#     fig, axs = plt.subplots(2,2,figsize=(12,8), sharex=True)
#     axs = axs.flatten()
#     datefmt = mdates.DateFormatter('%H:%M')
    
#     for ax, mob, fix, title in [
#         (axs[0], m1, w, "KT1581 vs. Station W"),
#         (axs[1], m1, p, "KT1581 vs. Station P"),
#         (axs[2], m5, w, "KT1585 vs. Station W"),
#         (axs[3], m5, p, "KT1585 vs. Station P"),
#     ]:
#         # mobile vs fixed
#         ax.plot(dt, mob, label="Mobile", lw=1)
#         ax.plot(dt, fix, label="Fixed station", lw=1)
#         # SEVIRI
#         ax.scatter(sev_t, sev_v, marker='d', color='green', label="SEVIRI", s=30)
#         # MODIS points (optional)
#         if (mod_t is not None) and (mod11 is not None) and (mod21 is not None):
#             # Support passing a list/array of MODIS points OR a single point
#             if np.isscalar(mod_t):
#                 mod_t = [mod_t]
#                 mod11 = [mod11]
#                 mod21 = [mod21]
#             ax.scatter(mod_t, mod11, marker='o', color='red',   s=50, label="MOD11_L2")
#             ax.scatter(mod_t, mod21, marker='^', color='purple',s=50, label="MOD21_L2")
        
#         ax.set_title(title)
#         ax.legend(loc='upper right', fontsize=8)
#         annotate_stats(ax, mob, fix)
#         ax.xaxis.set_major_formatter(datefmt)
#         ax.set_ylabel("LST (K)")
    
#     axs[2].set_xlabel("Time (HH:MM)")
#     axs[3].set_xlabel("Time (HH:MM)")
#     fig.suptitle(f"LST Time Series Comparison – {day_label}", fontsize=14)
#     fig.autofmt_xdate()
#     plt.tight_layout(rect=[0,0,1,0.96])
#     plt.savefig(f"lst_comparison_with_SEVIRI_MODIS_{day_label}.png", dpi=300)
#     plt.close(fig)


# # ─────────────────────────────────────────────────────────────────────────────
# # 5) Make the two figures
# # ─────────────────────────────────────────────────────────────────────────────


# make_plot("2024-10-14", dt14, m1_14, m5_14, w14, p14,
#            sev14_times_trimmed, sev14_vals_trimmed)

# make_plot("2024-10-15", dt15, m1_15, m5_15, w15, p15,
#           sev15_times_trimmed, sev15_vals_trimmed, mod15_time, mod15_m11, mod15_m21)

# print("Plots saved as:")
# print("  lst_comparison_with_SEVIRI_MODIS_2024-10-14.png")
# print("  lst_comparison_with_SEVIRI_MODIS_2024-10-15.png")
