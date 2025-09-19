#!/usr/bin/env python3
"""
Functions to compare mobile radiometer data against fixed stations by
resampling mobile data into 1-minute bins.
"""

import numpy as np
from netCDF4 import Dataset
from datetime import datetime, timedelta, timezone

# -----------------------------------------------------------------------------
# Epoch-2000 conversion helper
# -----------------------------------------------------------------------------
EPOCH2000 = datetime(2000, 1, 1, tzinfo=timezone.utc)

def dt2000(sec):
    """Convert seconds since 2000-01-01 UTC to a datetime object."""
    return EPOCH2000 + timedelta(seconds=float(sec))

# -----------------------------------------------------------------------------
# Data Reading Functions
# -----------------------------------------------------------------------------

def read_mobile(path, var):
    """Read a variable and time from a mobile radiometer NetCDF file."""
    with Dataset(path) as ds:
        data = ds.variables[var][:].astype(float)
        time = ds.variables['time'][:].astype(float)
    return data, time

def read_station_W(path):
    """Read LST and time from Station W, converting Julian Date to seconds."""
    with Dataset(path) as ds:
        lst = ds.variables['LST'][:].astype(float)
        jd = ds.variables['jul_date'][:].astype(float)
    # Convert Julian Date to seconds since 2000-01-01
    time = (jd - 2451544.5) * 86400.0
    return lst, time

def read_station_P(path):
    """Read LST and time from Station P, converting seconds from 1981 to 2000 epoch."""
    with Dataset(path) as ds:
        lst = ds.variables['LST'][:].astype(float)
        raw_time = ds.variables['time'][:].astype(float)
    # Calculate offset between 1981 and 2000 epochs
    offset = (np.datetime64("2000-01-01T00:00:00Z") - np.datetime64("1981-01-01T00:00:00Z")) / np.timedelta64(1, "s")
    return lst, raw_time - float(offset)

# -----------------------------------------------------------------------------
# Data Processing Functions
# -----------------------------------------------------------------------------

def resample_mobile(data, time):
    """
    Resample high-frequency mobile data into 1-minute bins.
    The first bin is special, from the first timestamp to the start of the next minute.
    Subsequent bins are regular 1-minute intervals.
    """
    if len(time) == 0:
        return np.array([]), np.array([])

    t0, t_last = time[0], time[-1]
    first_end = np.ceil(t0 / 60) * 60

    bin_starts = [t0]
    bin_ends = [first_end]

    t = first_end
    while t < t_last:
        bin_starts.append(t)
        t += 60
        bin_ends.append(t)

    vals = []
    mins = []
    for ts, te in zip(bin_starts, bin_ends):
        mask = (time >= ts) & (time < te)
        vals.append(np.nanmean(data[mask]) if mask.any() else np.nan)
        mins.append(np.floor(ts / 60) * 60)

    print("  Resampled mobile data:")
    print(f"    Time range: {dt2000(t0)} to {dt2000(t_last)}")
    print(f"    Total bins created: {len(vals)}")

    return np.array(vals), np.array(mins)

def match_series(tA, dA, tB, dB, nameA, nameB):
    """
    Find the overlapping time period for two time series and trim them to the same length.
    """
    tmin, tmax = max(tA[0], tB[0]), min(tA[-1], tB[-1])
    iA = np.where((tA >= tmin) & (tA <= tmax))[0]
    iB = np.where((tB >= tmin) & (tB <= tmax))[0]
    N = min(len(iA), len(iB))

    print(f"  Matched {nameA} and {nameB}:")
    print(f"    Overlap from {dt2000(tmin).strftime('%H:%M')} to {dt2000(tmax).strftime('%H:%M')}, n={N}")

    return (tA[iA[:N]], dA[iA[:N]], tB[iB[:N]], dB[iB[:N]])

def calculate_stats(a, b):
    """Calculate mean and standard deviation of the difference between two arrays."""
    diff = a - b
    return np.nanmean(diff), np.nanstd(diff)

# -----------------------------------------------------------------------------
# Output Function
# -----------------------------------------------------------------------------

def write_netcdf(filepath, day, t, v1, v2, w, p):
    """Write the matched and binned LST data to a NetCDF file."""
    with Dataset(filepath, 'w') as nc:
        nc.description = f"Comparison of mobile (KT1581, KT1585) and fixed (W, P) LST for {day}"
        nc.createDimension('time', len(t))
        
        time_var = nc.createVariable('time', 'f8', ('time',))
        time_var[:] = t
        time_var.units = "seconds since 2000-01-01 00:00:00 UTC"

        nc.createVariable('avg_lst_kt1581', 'f4', ('time',))[:] = v1
        nc.createVariable('avg_lst_kt1585', 'f4', ('time',))[:] = v2
        nc.createVariable('lst_w', 'f4', ('time',))[:] = w
        nc.createVariable('lst_p', 'f4', ('time',))[:] = p
    print(f"  Saved stats to: {filepath}")

# -----------------------------------------------------------------------------
# Main execution function
# -----------------------------------------------------------------------------

def run_comparison(config):
    """
    Executes the full mobile vs. fixed station comparison workflow.
    Reads paths from the config, processes data for both days, and saves the results.
    """
    paths = config['paths']
    W_file = paths['station_w_file']
    P_file = paths['station_p_file']

    mobile_files = {
        config['settings']['day1']: paths['mobile_day1'],
        config['settings']['day2']: paths['mobile_day2'],
    }
    output_files = {
        config['settings']['day1']: paths['output_stats_day1'],
        config['settings']['day2']: paths['output_stats_day2'],
    }

    print("Reading fixed station data...")
    W_lst, W_t = read_station_W(W_file)
    P_lst, P_t = read_station_P(P_file)

    for day, mpath in mobile_files.items():
        print(f"\n=== Processing {day} ===")
        k1, t_m = read_mobile(mpath, 'LST_kt1581')
        k2, _ = read_mobile(mpath, 'LST_kt1585')

        r1, t_bin = resample_mobile(k1, t_m)
        r2, _ = resample_mobile(k2, t_m)

        # Match against Station P
        _, d1p, _, dp = match_series(t_bin, r1, P_t, P_lst, "Mobile", "Station P")
        _, d2p, _, _ = match_series(t_bin, r2, P_t, P_lst, "Mobile", "Station P")
        m1p, s1p = calculate_stats(d1p, dp)
        m2p, s2p = calculate_stats(d2p, dp)

        # Match against Station W
        _, d1w, _, dw = match_series(t_bin, r1, W_t, W_lst, "Mobile", "Station W")
        _, d2w, _, _ = match_series(t_bin, r2, W_t, W_lst, "Mobile", "Station W")
        m1w, s1w = calculate_stats(d1w, dw)
        m2w, s2w = calculate_stats(d2w, dw)

        print("  Statistics:")
        print(f"    P vs KT1581 -> mean={m1p:.2f}, std={s1p:.2f}")
        print(f"    P vs KT1585 -> mean={m2p:.2f}, std={s2p:.2f}")
        print(f"    W vs KT1581 -> mean={m1w:.2f}, std={s1w:.2f}")
        print(f"    W vs KT1585 -> mean={m2w:.2f}, std={s2w:.2f}")

        # Write output, ensuring all arrays have the same length
        N = min(len(d1p), len(d1w))
        write_netcdf(output_files[day], day, t_bin[:N], d1p[:N], d2p[:N], dw[:N], dp[:N])

    print("\nComparison processing complete.")