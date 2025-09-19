import numpy as np
from netCDF4 import Dataset

def read_modis_lst(mod11_l2_path):
    """
    Open a MOD11_L2 (or MYD11_L2) file with netCDF4,
    mask out fill values and return a 2D array of LST in K.
    """
    ds = Dataset(mod11_l2_path, 'r')
    var = ds.variables['LST']            # uint16 array
    fill = var._FillValue                 # usually 0
    lst = var[:].astype(float)            # apply scale_factor automatically
    lst[lst == fill] = np.nan             # mask invalid
    ds.close()
    return lst

def read_modis_geo(mod03_path):
    """
    Open the companion geolocation file (MOD03 or MYD03),
    return 2D latitude and longitude arrays matching the LST grid.
    """
    ds = Dataset(mod03_path, 'r')
    lat = ds.variables['Latitude'][:]     # dims (2030,1354) for 1 km
    lon = ds.variables['Longitude'][:]
    ds.close()
    return lat, lon

def find_nearest_pixel(lat_arr, lon_arr, target_lat, target_lon):
    """
    Compute the squared‐distance to every pixel, pick the minimum.
    Returns the (i,j) index of the closest pixel.
    """
    # Simple euclidean in lat‐lon; for 1 km resolution this is OK.
    dist2 = (lat_arr - target_lat)**2 + (lon_arr - target_lon)**2
    idx = np.unravel_index(np.nanargmin(dist2), dist2.shape)
    return idx

def extract_station_lst(mod11_l2_path, mod03_path, stat_lat, stat_lon):
    """
    Read LST and geolocation, find the pixel under (stat_lat, stat_lon),
    and return its LST value.
    """
    lst = read_modis_lst(mod11_l2_path)
    lat, lon = read_modis_geo(mod03_path)
    i, j = find_nearest_pixel(lat, lon, stat_lat, stat_lon)
    return lst[i, j], (i, j)

# ----------------------------
# example usage
# ----------------------------
if __name__ == '__main__':
    # your station of interest
    station_lat = -23.54
    station_lon =  15.17

    # paths to your L2 and GEO files for a given overpass
    lst_file = 'input/MODIS/15102024/MOD21/MOD21.A2024289.0750.061.2024289192707.hdf'
    geo_file = 'input/MODIS/15102024/MOD03/MOD03.A2024289.0750.061.2024289131253.hdf'

    val, (ii, jj) = extract_station_lst(lst_file, geo_file,
                                        station_lat, station_lon)

    print(f"Nearest‐pixel index = ({ii}, {jj})")
    print(f"MODIS LST @ {station_lat:.2f},{station_lon:.2f} → {val:.2f} K")
