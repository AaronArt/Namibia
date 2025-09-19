#!/usr/bin/env python3
# ================================================================
#   Quick‑look of raw KT radiometer data for 14‑Oct‑2024 drive
#   –   loads the .dat directly (no NetCDF, no GPX, no resampling)
#   –   converts the local timestamps (UTC+2 in file header)
#       to real UTC datetime objects
#   –   adds 273.15 to get Kelvin            (for eye‑ball check)
#   –   shows three panels:
#           KT1585 land‑surface BT     (lsbt_kt1)
#           KT1581 land‑surface BT     (lsbt_kt1581)
#           KT2    sky brightness BT   (sky_bt_kt2)
# ================================================================

import pandas as pd, numpy as np, matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime, timedelta
import cftime

#RAW_FILE = Path("input/rad_drive_2024-10-14.dat")     # --- edit if needed
RAW_FILE = Path("input/rad_drive_2024-10-15.dat") 

# ----------------------------------------------------------------
# 0)  tiny helper
# ----------------------------------------------------------------
REF_DATE = datetime(2000, 1, 1, 0, 0, 0)

def jdsec_to_dt(seconds):
    """seconds since 2000‑01‑01 → python datetime (UTC)"""
    return REF_DATE + timedelta(seconds=float(seconds))

# ----------------------------------------------------------------
# 1)  read the .dat exactly once
# ----------------------------------------------------------------
def read_raw_radiometer(path: Path):
    """
    Returns a dict with:
        'utc_dt'        list[datetime]
        'jd_sec'        np.ndarray   (seconds since 2000‑01‑01)
        'lsbt_kt1'      np.ndarray   (KT1585)  [K]
        'lsbt_kt1581'   np.ndarray   (KT1581)  [K]
        'sky_bt_kt2'    np.ndarray   (sky)     [K]
    """
    df = pd.read_csv(path, skiprows=4, header=None,
                     delimiter=",", na_values="NAN")

    # --- timestamps -------------------------------------------------
    ts_local = pd.to_datetime(df[0].str.strip('"'),
                              format='%Y-%m-%d %H:%M:%S')
    ts_utc   = ts_local - pd.Timedelta(hours=2)          # local → UTC
    jd_days  = np.array([cftime.date2num(t.to_pydatetime(),
                                         "days since 2000-01-01") for t in ts_utc])
    jd_sec   = jd_days * 86400.0

    # --- convert °C → K --------------------------------------------
    lsbt_kt1     = df[2].astype(float).to_numpy() + 273.15
    lsbt_kt1581  = df[3].astype(float).to_numpy() + 273.15
    sky_bt_kt2   = df[4].astype(float).to_numpy() + 273.15

    return dict(utc_dt=list(ts_utc),
                jd_sec=jd_sec,
                lsbt_kt1=lsbt_kt1,
                lsbt_kt1581=lsbt_kt1581,
                sky_bt_kt2=sky_bt_kt2)

data = read_raw_radiometer(RAW_FILE)

# ----------------------------------------------------------------
# 2)  quick numeric print‑out (first & last 10 rows)
# ----------------------------------------------------------------
print("\nFirst 10 raw brightness‑temperature samples (already in Kelvin):")
for i in range(10):
    t = data['utc_dt'][i].strftime("%H:%M:%S")
    print(f"{t:>8}   "
          f"Tb185={data['lsbt_kt1'][i]:6.2f}  "
          f"Tb1581={data['lsbt_kt1581'][i]:6.2f}  "
          f"Tb_sky={data['sky_bt_kt2'][i]:6.2f}")

print("\nLast 10 samples:")
for i in range(-10, 0):
    t = data['utc_dt'][i].strftime("%H:%M:%S")
    print(f"{t:>8}   "
          f"Tb185={data['lsbt_kt1'][i]:6.2f}  "
          f"Tb1581={data['lsbt_kt1581'][i]:6.2f}  "
          f"Tb_sky={data['sky_bt_kt2'][i]:6.2f}")

# ----------------------------------------------------------------
# 3)  plot full time series
# ----------------------------------------------------------------
fig, ax = plt.subplots(3, 1, figsize=(11, 7), sharex=True,
                       gridspec_kw=dict(hspace=0.05))

time_axis = data['utc_dt']                   # x‑axis as datetime

ax[0].plot(time_axis, data['lsbt_kt1'],     label="KT1585 LSBT", color="C0")
ax[1].plot(time_axis, data['lsbt_kt1581'],  label="KT1581 LSBT", color="C1")
ax[2].plot(time_axis, data['sky_bt_kt2'],   label="Sky BT KT2",  color="C2")

for a in ax:
    a.grid(ls="--", lw=0.4, alpha=.6)
    a.legend(loc="upper left")
    a.set_ylabel("Brightness‑T (K)")

ax[-1].set_xlabel("UTC time on 2024‑10‑14")

fig.suptitle("Raw KT Radiometer Brightness Temperature – 15 Oct 2024 (no processing)")
plt.tight_layout()
plt.show()
