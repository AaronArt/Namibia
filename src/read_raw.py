# read_raw.py

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import cftime
import xml.etree.ElementTree as ET

# Reference date for conversion: days since 2000-01-01 00:00:00
REF_DATE = datetime(2000, 1, 1, 0, 0, 0)

def days_to_human(numeric_days):
    """
    Convert days‐since‐2000 to a human‐readable string.
    """
    dt = REF_DATE + timedelta(days=float(numeric_days))
    return dt.strftime("%Y-%m-%d %H:%M:%S")

def parse_gpx(gpx_file):
    tree = ET.parse(gpx_file)
    root = tree.getroot()
    ns = {'default': 'http://www.topografix.com/GPX/1/1'}
    times, latitudes, longitudes, elevations = [], [], [], []
    for trkpt in root.findall(".//default:trkpt", ns):
        lat = float(trkpt.attrib['lat'])
        lon = float(trkpt.attrib['lon'])
        ele_text = trkpt.find("default:ele", ns).text
        ele = float(ele_text) if ele_text is not None else np.nan
        time_elem = trkpt.find("default:time", ns)
        if time_elem is not None:
            timestamp = datetime.strptime(time_elem.text, '%Y-%m-%dT%H:%M:%S.%fZ')
            numeric_time = cftime.date2num(timestamp, 'days since 2000-01-01 00:00:00')
            times.append(numeric_time)
            latitudes.append(lat)
            longitudes.append(lon)
            elevations.append(ele)
    return np.array(times), np.array(latitudes), np.array(longitudes), np.array(elevations)

def getData(infile_name, gpx_file):
    # Read the raw radiometer file using pandas.
    # The radiometer file timestamps are recorded in local time (UTC+2).
    # We subtract 2 hours to convert to UTC.
    df = pd.read_csv(infile_name, skiprows=4, header=None, delimiter=",", na_values="NAN")
    df[0] = df[0].str.strip('"')
    dt = pd.to_datetime(df[0], format='%Y-%m-%d %H:%M:%S') - pd.Timedelta(hours=2)
    station_date = dt.dt.strftime('%Y%m%d').tolist()
    station_time = dt.dt.strftime('%H%M%S').tolist()

    lsbt_kt1     = (df[2].astype(float) + 273.15).to_numpy()
    lsbt_kt1581  = (df[3].astype(float) + 273.15).to_numpy()
    sky_bt_kt2   = (df[4].astype(float) + 273.15).to_numpy()

    # Convert radiometer times to numeric (days since 2000-01-01)
    radiometer_times = np.array([
        cftime.date2num(x.to_pydatetime(), 'days since 2000-01-01 00:00:00')
        for x in dt
    ])

    # Read GPX data
    gpx_times, gps_lat, gps_lon, gps_ele = parse_gpx(gpx_file)
    gpx_df = pd.DataFrame({
        'time': gpx_times,
        'lat': gps_lat,
        'lon': gps_lon,
        'ele': gps_ele
    })
    print(f"Number of GPS fixes: {len(gpx_times)}")

    # Report station vs. GPX time ranges
    st_min, st_max = radiometer_times.min(), radiometer_times.max()
    print("Station times (numeric, days since 2000-01-01):", st_min, "to", st_max)
    print("  First:", days_to_human(st_min))
    print("  Last: ", days_to_human(st_max))

    gpx_min, gpx_max = gpx_df['time'].min(), gpx_df['time'].max()
    print("GPX times (numeric, days since 2000-01-01):", gpx_min, "to", gpx_max)
    print("  First:", days_to_human(gpx_min))
    print("  Last: ", days_to_human(gpx_max))

    # Interpolate GPS onto radiometer times
    interp_lat = np.interp(radiometer_times, gpx_df['time'], gpx_df['lat'])
    interp_lon = np.interp(radiometer_times, gpx_df['time'], gpx_df['lon'])
    interp_ele = np.interp(radiometer_times, gpx_df['time'], gpx_df['ele'])

    return {
        'station_jd': radiometer_times,
        'lsbt_kt1': lsbt_kt1,
        'lsbt_kt1581': lsbt_kt1581,
        'sky_bt_kt2': sky_bt_kt2,
        'latitude': interp_lat,
        'longitude': interp_lon,
        'altitude': interp_ele,
        'gpx_time': gpx_df['time'].values
    }

def trim_to_gpx(data):
    """
    Keeps only records where station_jd falls within the GPX time window.
    """
    min_gpx = data['gpx_time'].min()
    max_gpx = data['gpx_time'].max()
    mask = (data['station_jd'] >= min_gpx) & (data['station_jd'] <= max_gpx)
    out = {}
    for k, arr in data.items():
        if isinstance(arr, np.ndarray) and arr.shape == data['station_jd'].shape:
            out[k] = arr[mask]
        else:
            out[k] = arr
    return out


def main():
    print('Done!')

if __name__ == "__main__":
    main()