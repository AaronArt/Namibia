#!/usr/bin/env python3
"""
read_plot_SEVIRI.py

Scans a folder of SEVIRI .nc files, finds the pixel nearest to a given
station latitude/longitude, then for each file extracts that pixel’s
LST value and the file’s timestamp (respecting its “seconds since …” units).
Prints a table of <timestamp | LST> and makes a time-series plot.
"""

import glob
import os
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
from netCDF4 import Dataset, num2date

# -------------------------------------------------
# User settings
# -------------------------------------------------
folder      = r'input/SEVIRI/15102024'   # path containing .nc files
station_lat = -23.54
station_lon =  15.17

# Variable names inside your SEVIRI files
time_var = 'time'    # 1D variable, units like "seconds since YYYY-MM-DDThh:mm:ssZ"
lat_var  = 'lat'     # could be 1D (y,) or 2D (y,x)
lon_var  = 'lon'     # could be 1D (x,) or 2D (y,x)
lst_var  = 'LST'     # 3D variable (time, y, x) or 2D if time dimension is 1

# -------------------------------------------------
# 1. Find all .nc files
# -------------------------------------------------
nc_files = sorted(glob.glob(os.path.join(folder, '*.nc')))
if not nc_files:
    raise FileNotFoundError(f"No .nc files found in folder: {folder}")

# -------------------------------------------------
# 2. Read first file’s geolocation to pick nearest pixel
# -------------------------------------------------
with Dataset(nc_files[0]) as ds0:
    lat_raw = ds0.variables[lat_var][:]
    lon_raw = ds0.variables[lon_var][:]

# if lat/lon are 1D vectors, build a meshgrid
if lat_raw.ndim == 1 and lon_raw.ndim == 1:
    lat2d, lon2d = np.meshgrid(lat_raw, lon_raw, indexing='ij')
else:
    lat2d, lon2d = lat_raw, lon_raw

# compute squared distance and find argmin
dist2 = (lat2d - station_lat)**2 + (lon2d - station_lon)**2
ii, jj = np.unravel_index(np.nanargmin(dist2), dist2.shape)
print(f"Nearest pixel → row={ii}, col={jj}  (Δ≈{np.sqrt(dist2[ii,jj]):.4f}°)")

# -------------------------------------------------
# 3. Loop over each file, extract timestamp + LST
# -------------------------------------------------
records = []
for fname in nc_files:
    with Dataset(fname) as ds:
        # --- time: use num2date to respect “seconds since …” units ---
        t_raw = ds.variables[time_var][0]  # scalar
        t_dt  = num2date(
            t_raw,
            ds.variables[time_var].units,
            only_use_cftime_datetimes=False
        )
        # --- LST: extract at [time_index, ii, jj] ---
        arr = ds.variables[lst_var]
        # if arr.ndim==3: time dimension first
        if arr.ndim == 3:
            lst_val = arr[0, ii, jj]
        else:
            lst_val = arr[ii, jj]
        # mask fill values
        lst_val = float(lst_val) if not np.ma.is_masked(lst_val) else np.nan

    records.append((t_dt, lst_val+273.15))

# sort by timestamp
records.sort(key=lambda x: x[0])

# -------------------------------------------------
# 4. Print a table of <Timestamp | LST>
# -------------------------------------------------
print("\n{:<20s} | {:>8s}".format("Timestamp (UTC)", "LST [K]"))
print("-" * 32)
for t, v in records:
    print(f"{t:%Y-%m-%d %H:%M:%S} | {v:8.2f}")

# -------------------------------------------------
# 5. Plot time series
# -------------------------------------------------
times, values = zip(*records)
plt.figure(figsize=(10,4))
plt.plot(times, values, marker='o', linestyle='-')
plt.title(f"SEVIRI LST at ({station_lat:.2f}, {station_lon:.2f})")
plt.ylabel("LST (K)")
plt.xlabel("UTC Time")
plt.grid(True, linestyle='--', alpha=0.5)
plt.gcf().autofmt_xdate()
plt.tight_layout()
plt.savefig("seviri_lst_timeseries.png", dpi=300)
plt.show()

print("\n✔ Plot saved as: seviri_lst_timeseries.png")
