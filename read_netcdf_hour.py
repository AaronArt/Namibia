import xarray as xr
import pandas as pd
from datetime import datetime, timedelta

# ► CONFIG: set your file and target time (HH:MM:SS) or leave TARGET_TIME = None
FILE_PATH     = "output/GBB_vs_WPP_2024-10-14_stats.nc"
TARGET_TIME   = "08:57:00"   # e.g. "08:55:00"  or None

def convert_time_to_datetime(sec_array):
    """
    Seconds since 2000-01-01 00:00:00 → Python datetime
    """
    origin = datetime(2000, 1, 1)
    return [origin + timedelta(seconds=float(s)) for s in sec_array]

def inspect_nc(file_path, target_time=None):
    ds = xr.open_dataset(file_path)
    print(f"\nOpened {file_path}\n")
    
    # 1) list variables
    print("Variables (name : dtype, dims):")
    for v in ds.variables:
        da = ds[v]
        print(f"  • {v} : {da.dtype}, {da.dims}")
    
    # 2) build a DataFrame of time + LST vars
    times = convert_time_to_datetime(ds["time"].values)
    vars_lst = ["avg_lst_kt1581", "avg_lst_kt1585", "lst_w", "lst_p"]
    data = {"time": times}
    for v in vars_lst:
        data[v] = ds[v].values if v in ds else [None]*len(times)
    df = pd.DataFrame(data)
    
    # 3) show first 5 & last 5 rows
    print("\nFirst 5 & last 5 entries including human-readable time:")
    print(pd.concat([df.head(5), df.tail(5)], ignore_index=True))
    
    # 4) if user set a specific time, filter and print
    if target_time:
        tt = datetime.strptime(target_time, "%H:%M:%S").time()
        match = df[df["time"].dt.time == tt]
        print(f"\nValues at {target_time}:")
        if not match.empty:
            print(match.reset_index(drop=True))
        else:
            print("  → No matching timestamp found.")
    
if __name__ == "__main__":
    inspect_nc(FILE_PATH, TARGET_TIME)
