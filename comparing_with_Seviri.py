#!/usr/bin/env python3
"""
Generates plots comparing mobile, fixed, SEVIRI, and MODIS LST data.
Reads processed data and satellite files based on a configuration file.
"""

import glob
import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
from netCDF4 import Dataset, num2date

# ─────────────────────────────────────────────────────────────────────────────
# Data Reading Functions
# ─────────────────────────────────────────────────────────────────────────────

def read_comparison_data(filepath):
    """Reads the processed comparison NetCDF file."""
    with Dataset(filepath) as ds:
        t = ds.variables['time'][:]
        a1 = ds.variables['avg_lst_kt1581'][:]
        a5 = ds.variables['avg_lst_kt1585'][:]
        w = ds.variables['lst_w'][:]
        p = ds.variables['lst_p'][:]
    return t, a1, a5, w, p

def to_datetime(sec):
    """Converts seconds since 2000-01-01 to datetime objects."""
    base = datetime(2000, 1, 1)
    return np.array([base + timedelta(seconds=float(s)) for s in sec])

def read_seviri_data(directory, station_lat, station_lon):
    """Scans a directory for SEVIRI .nc files and extracts LST time series for a given coordinate."""
    nc_files = sorted(glob.glob(os.path.join(directory, '*.nc')))
    if not nc_files:
        print(f"Warning: No SEVIRI .nc files found in {directory}")
        return [], []

    with Dataset(nc_files[0]) as ds0:
        lat2d, lon2d = np.meshgrid(ds0.variables['lat'][:], ds0.variables['lon'][:], indexing='ij')
        dist2 = (lat2d - station_lat)**2 + (lon2d - station_lon)**2
        ii, jj = np.unravel_index(np.nanargmin(dist2), dist2.shape)

    records = []
    for fname in nc_files:
        with Dataset(fname) as ds:
            t_raw = ds.variables['time'][0]
            t_dt = num2date(t_raw, ds.variables['time'].units, only_use_cftime_datetimes=False)
            lst_val = ds.variables['LST'][0, ii, jj]
            lst_val = float(lst_val) if not np.ma.is_masked(lst_val) else np.nan
            records.append((t_dt, lst_val + 273.15 if not np.isnan(lst_val) else np.nan))
    
    records.sort(key=lambda x: x[0])
    times, values = zip(*records)
    return list(times), list(values)

def read_modis_data(modis_dir, station_lat, station_lon):
    """Reads MODIS LST data for a given day and coordinate."""
    try:
        mod03_file = glob.glob(os.path.join(modis_dir, 'MOD03', '*.hdf'))[0]
        mod11_file = glob.glob(os.path.join(modis_dir, 'MOD11', '*.hdf'))[0]
        mod21_file = glob.glob(os.path.join(modis_dir, 'MOD21', '*.hdf'))[0]
    except IndexError:
        print(f"Warning: MODIS files not found in {modis_dir}")
        return None, np.nan, np.nan

    # Extract timestamp from filename
    fname = os.path.basename(mod11_file)
    parts = fname.split('.')
    year = parts[1][1:5]
    day_of_year = parts[1][5:]
    hhmm = parts[2]
    mod_time = datetime.strptime(f"{year}{day_of_year}{hhmm}", '%Y%j%H%M')

    def extract_lst(lst_path, geo_path, lat, lon):
        with Dataset(geo_path) as ds_geo:
            lat_arr, lon_arr = ds_geo.variables['Latitude'][:], ds_geo.variables['Longitude'][:] 
        with Dataset(lst_path) as ds_lst:
            lst_var = ds_lst.variables['LST']
            fill = lst_var._FillValue
            lst = lst_var[:].astype(float)
            lst[lst == fill] = np.nan
        
        dist2 = (lat_arr - lat)**2 + (lon_arr - lon)**2
        i, j = np.unravel_index(np.nanargmin(dist2), dist2.shape)
        return lst[i, j]

    mod11_val = extract_lst(mod11_file, mod03_file, station_lat, station_lon)
    mod21_val = extract_lst(mod21_file, mod03_file, station_lat, station_lon)
    
    return mod_time, mod11_val, mod21_val

# ─────────────────────────────────────────────────────────────────────────────
# Plotting Functions
# ─────────────────────────────────────────────────────────────────────────────

def annotate_stats(ax, mobile, fixed):
    """Annotates plots with mean and standard deviation of differences."""
    d = mobile - fixed
    m, s = np.nanmean(d), np.nanstd(d)
    ax.text(.95, .05, f"Mean diff: {m:.2f} K\nStd diff:  {s:.2f} K",
            ha='right', va='bottom', transform=ax.transAxes,
            bbox=dict(facecolor='white', alpha=0.7), fontsize=9)

def create_comparison_plot(day_label, dt, m1, m5, w, p, sev_t, sev_v, mod_t, mod11, mod21, trim_time, output_path):
    """Creates and saves a single day's comparison plot."""
    fig, ax = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
    ax = ax.flatten()
    fmt = mdates.DateFormatter('%H:%M')
    
    specs = [
        (m1,w, "KT1581 vs Station W"),
        (m1,p, "KT1581 vs Station P"),
        (m5,w, "KT1585 vs Station W"),
        (m5,p, "KT1585 vs Station P"),
    ]

    for a, (mob, fix, title) in zip(ax, specs):
        pre_trim_mask = dt < trim_time
        post_trim_mask = dt >= trim_time
        
        a.plot(dt[pre_trim_mask], mob[pre_trim_mask], lw=1, linestyle='--', color='gray')
        a.plot(dt[pre_trim_mask], fix[pre_trim_mask], lw=1, linestyle='--', color='darkgray')

        a.plot(dt[post_trim_mask], mob[post_trim_mask], label="Mobile", lw=1)
        a.plot(dt[post_trim_mask], fix[post_trim_mask], label="Fixed", lw=1)

        if sev_t:
            a.plot(sev_t, sev_v, 'o', c='green', label="SEVIRI")
        if mod_t:
            a.scatter([mod_t], [mod11], marker='o', c='red', s=50, label="MOD11_L2")
            a.scatter([mod_t], [mod21], marker='^', c='purple', s=50, label="MOD21_L2")
        
        a.axvline(x=trim_time, color='r', linestyle='--', linewidth=1, label='Trimming Point')

        a.set_title(title)
        a.legend(loc='upper right', fontsize=8)
        annotate_stats(a, mob, fix)
        a.xaxis.set_major_formatter(fmt)
        a.set_ylabel("LST (K)")

    for i in [2, 3]: ax[i].set_xlabel("Time")
    
    title = f"LST Comparison – {day_label}"
    fig.suptitle(title, fontsize=14)
    
    fig.autofmt_xdate()
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(output_path, dpi=300)
    plt.close(fig)
    print(f"Saved plot to: {output_path}")

# ─────────────────────────────────────────────────────────────────────────────
# Main Execution Function
# ─────────────────────────────────────────────────────────────────────────────

def generate_plots(config):
    """
    Main function to generate comparison plots for all configured days.
    """
    paths = config['paths']
    settings = config['settings']
    station_lat, station_lon = -23.54, 15.17 # Gobabeb station coordinates

    trim_time_14 = datetime.strptime('2024-10-14T10:21:51', '%Y-%m-%dT%H:%M:%S')
    trim_time_15 = datetime.strptime('2024-10-15T07:28:17', '%Y-%m-%dT%H:%M:%S')

    # --- Process Day 1 ---
    day1 = settings['day1']
    t14, m1_14, m5_14, w14, p14 = read_comparison_data(paths['output_stats_day1'])
    dt14 = to_datetime(t14)
    
    sev14_t, sev14_v = read_seviri_data(paths['seviri_day1_dir'], station_lat, station_lon)
    mod14_t, mod14_m11, mod14_m21 = read_modis_data(paths['modis_day1_dir'], station_lat, station_lon)

    create_comparison_plot(day1, dt14, m1_14, m5_14, w14, p14,
                           sev14_t, sev14_v, mod14_t, mod14_m11, mod14_m21,
                           trim_time_14, paths['output_plot_day1'])

    # --- Process Day 2 ---
    day2 = settings['day2']
    t15, m1_15, m5_15, w15, p15 = read_comparison_data(paths['output_stats_day2'])
    dt15 = to_datetime(t15)

    sev15_t, sev15_v = read_seviri_data(paths['seviri_day2_dir'], station_lat, station_lon)
    mod15_t, mod15_m11, mod15_m21 = read_modis_data(paths['modis_day2_dir'], station_lat, station_lon)

    create_comparison_plot(day2, dt15, m1_15, m5_15, w15, p15,
                           sev15_t, sev15_v, mod15_t, mod15_m11, mod15_m21,
                           trim_time_15, paths['output_plot_day2'])

    print("\nPlot generation complete.")