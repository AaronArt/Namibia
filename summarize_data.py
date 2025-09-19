from netCDF4 import Dataset
import numpy as np
from datetime import datetime, timedelta

# Define the common reference date: 2000-01-01 00:00:00 UTC
ref_date = datetime(2000, 1, 1, 0, 0, 0)

def seconds_to_human(seconds):
    """
    Converts seconds (since 2000-01-01 00:00:00) into a human-readable datetime string.
    """
    return (ref_date + timedelta(seconds=seconds)).strftime("%Y-%m-%d %H:%M:%S")

def summarize_time_range(numeric_time, label):
    """
    Prints the first and last time values in both numeric and human-readable form.
    """
    if len(numeric_time) == 0:
        print(f"{label}: No time data.")
    else:
        first_num = numeric_time[0]
        last_num  = numeric_time[-1]
        first_human = seconds_to_human(first_num)
        last_human  = seconds_to_human(last_num)
        print(f"{label}:")
        print(f"  Numeric time range: {first_num:.2f} -> {last_num:.2f} (s since 2000-01-01 00:00:00)")
        print(f"  Human-readable:     {first_human} -> {last_human}")

# --------------------------
# Summarize Fixed Station W
# --------------------------
def summarize_station_W(nc_path):
    print(f"\n--- Summarizing Station W file: {nc_path} ---")
    with Dataset(nc_path, 'r') as ds:
        LST      = ds.variables['LST'][:]
        raw_jd   = ds.variables['jul_date'][:]
        # Convert jul_date (days since 2000-01-01 00:00:00) to seconds
        station_time = (raw_jd - 2451544.5) * 86400.0
        print(f"  LST: shape={LST.shape}, min={np.nanmin(LST):.2f} K, max={np.nanmax(LST):.2f} K")
        summarize_time_range(station_time, "Station W time")

# --------------------------
# Summarize Fixed Station P
# --------------------------
def summarize_station_P(nc_path):
    print(f"\n--- Summarizing Station P file: {nc_path} ---")
    with Dataset(nc_path, 'r') as ds:
        LST      = ds.variables['LST'][:]
        raw_time = ds.variables['time'][:]
        # Station P time units: seconds since 1981-01-01 00:00:00
        offset = (np.datetime64("2000-01-01T00:00:00Z") 
                - np.datetime64("1981-01-01T00:00:00Z")) / np.timedelta64(1, "s")
        station_time = raw_time - float(offset)
        print(f"  LST: shape={LST.shape}, min={np.nanmin(LST):.2f} K, max={np.nanmax(LST):.2f} K")
        summarize_time_range(station_time, "Station P time")

# --------------------------
# Summarize Mobile File
# --------------------------
def summarize_mobile(nc_path):
    print(f"\n--- Summarizing Mobile file: {nc_path} ---")
    with Dataset(nc_path, 'r') as ds:
        # print basic stats for each radiometer
        for sensor_var in ['LST_kt1581', 'LST_kt1585']:
            if sensor_var in ds.variables:
                data = ds.variables[sensor_var][:]
                print(f"  {sensor_var}: shape={data.shape}, min={np.nanmin(data):.2f} K, "
                      f"max={np.nanmax(data):.2f} K, mean={np.nanmean(data):.2f} K, std={np.nanstd(data):.2f} K")
            else:
                print(f"  {sensor_var} not found.")
        
        # time handling
        if 'time' in ds.variables:
            time_data = ds.variables['time'][:]
            print(f"  Mobile time: shape={time_data.shape}, first={time_data[0]:.2f}, last={time_data[-1]:.2f} "
                  "(s since 2000-01-01 00:00:00)")
            summarize_time_range(time_data, "Mobile raw time")
            
            # --- NEW: peek at first 10 samples for each sensor ---
            print("\n  First 10 raw samples:")
            for sensor_var in ['LST_kt1581', 'LST_kt1585']:
                if sensor_var in ds.variables:
                    data = ds.variables[sensor_var][:]
                    print(f"    {sensor_var}:")
                    for i in range(min(10, len(time_data))):
                        num_t = time_data[i]
                        print(f"      [{i:2d}] {seconds_to_human(num_t)} → {data[i]:.2f} K")
            # --- end peek ---
            
            # and also show resampled 1-min bins (group=6 samples of 10s each)
            n       = len(time_data)
            window  = 6
            n_grp   = n // window
            t_trim  = time_data[:n_grp * window]
            t_resh  = t_trim.reshape(n_grp, window)
            t_res   = np.nanmean(t_resh, axis=1)
            summarize_time_range(t_res, "Mobile resampled time")
        else:
            print("  Mobile time variable not found.")

# --------------------------
# Main
# --------------------------
if __name__ == "__main__":
    station_w_file     = r'input\GT_MDB_IS_GBB_W-20241014_0000XX-KKIT-0.00X0.00-V.2.0.nc'
    station_p_file     = r'input\GT_MDB_IS_GBB_P-20241014_0000XX-KKIT-0.00X0.00-V.1.0.nc'
    mobile_day14_file  = r'output\GBB_D1_20241014_V2_v1.0.nc'
    mobile_day15_file  = r'output\GBB_D2_20241015_V2_v1.0.nc'
    
    print("### Fixed Station W Summary")
    summarize_station_W(station_w_file)
    
    print("\n### Fixed Station P Summary")
    summarize_station_P(station_p_file)
    
    print("\n### Mobile File Summary for 14.10.2024")
    summarize_mobile(mobile_day14_file)
    
    print("\n### Mobile File Summary for 15.10.2024")
    summarize_mobile(mobile_day15_file)
    
    print("\nAll summaries completed.")
