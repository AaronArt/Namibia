from netCDF4 import Dataset
import xarray as xr
import numpy as np

# Path to your .nc file
#nc_path = 'input/GT_MDB_IS_GBB_W-20241014_0000XX-KKIT-0.00X0.00-V.2.0.nc' # W
#nc_path = 'input/GT_MDB_IS_GBB_P-20241014_0000XX-KKIT-0.00X0.00-V.1.0.nc' # P
nc_path = 'output/GBB_D1_20241014_V2_v1.0.nc'
#nc_path = 'output/GBB_D2_20241015_V2_v1.0.nc'
#nc_path = 'output/GBB_vs_WPP_2024-10-15_stats.nc'
#nc_path = 'output/GBB_vs_WPP_2024-10-14_stats.nc'

# --- Open using xarray for high-level analysis ---
ds_xr = xr.open_dataset(nc_path)

# --- Open using netCDF4 to get raw attributes ---
ds_nc = Dataset(nc_path, 'r')

# --- 1. Metadata (global attributes) ---
print(" Global Metadata:")
for attr, value in ds_xr.attrs.items():
    print(f"  {attr}: {value}")

# --- 2. List all variable names ---
print("\n Variable Names:")
print(list(ds_xr.variables))

# --- 3. Identify time variable ---
time_var_name = None
for var in ds_xr.variables:
    if 'time' or 'timestamp' or 'julian_day' in var.lower():
        time_var_name = var
        break

if time_var_name is None:
    print("\n No time variable found.")
else:
    print(f"\n Detected Time Variable: '{time_var_name}'")

    time_data = ds_xr[time_var_name].values
    LST_data = ds_xr.variables['LST_kt1585'].values

    # --- 4. Internal dtype and shape ---
    print(f" Internal dtype: {time_data.dtype}")
    print(f"Shape: {time_data.shape}")

    # --- 5. Time range and sample ---
    print(f"Time range: {time_data[0]} to {time_data[-1]}")
    print(f"First 5 timestamps:\n{time_data[:5]}")
    print(f"Last 5 timestamps:\n{time_data[-5:]}")
    print(f"First 5 LST values:\n{LST_data[:5]}")

    

    # --- 6. Time units and calendar from netCDF4 backend ---
    time_var_nc = ds_nc.variables[time_var_name]
    print(f"\nTime Units: {getattr(time_var_nc, 'units', 'Not found')}")
    print(f"Calendar: {getattr(time_var_nc, 'calendar', 'Not found')}")

    print("All attributes of 'time':", time_data.ncattrs())



# --- Close files ---
ds_nc.close()
ds_xr.close()

