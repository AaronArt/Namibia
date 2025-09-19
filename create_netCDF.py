# create_netCDF.py

import configparser
import netCDF4
import numpy as np
import datetime
import read_raw  # your module from above
import LST_Frank
import os

def create_netcdf(dat_file, gpx_file, outpath, stationshort, version, title, location):
    """
    Creates a NetCDF file from raw station data.
    """
    # 1) get raw & trim
    station_data = read_raw.getData(dat_file, gpx_file)
    station_data = read_raw.trim_to_gpx(station_data)

    # Report
    times = station_data['station_jd']
    print("Final radiometer time range (days since 2000):",
          times.min(), "to", times.max())
    print("  First:", read_raw.days_to_human(times.min()))
    print("  Last: ", read_raw.days_to_human(times.max()))
    n = len(times)
    print(f"Number of records = {n}")

    # 2) compute LST
    LST_kt1585 = LST_Frank.calc_LST_kt1585(
        station_data['lsbt_kt1'], station_data['sky_bt_kt2'], emis_kt1585=0.933)
    LST_kt1581 = LST_Frank.calc_LST_kt1581(
        station_data['lsbt_kt1581'], station_data['sky_bt_kt2'], emis_kt1581=0.894)

    # 3) write netCDF
    if not os.path.exists(outpath):
        os.makedirs(outpath)
    out = f"{outpath}/{stationshort}_v{version}.nc"
    ds = netCDF4.Dataset(out,'w',format='NETCDF4')
    ds.createDimension('time', n)

    # time var: convert days→seconds
    tv = ds.createVariable('time','f8',('time',))
    tv.standard_name = "time"
    tv.units = "seconds since 2000-01-01 00:00:00"
    tv[:]   = station_data['station_jd'] * 86400.0

    def cf(vn, arr, ln, units):
        v = ds.createVariable(vn,'f4',('time',),fill_value=np.nan)
        v.long_name = ln
        v.units     = units
        v[:]        = arr
        return v

    cf('lsbt_kt1585', station_data['lsbt_kt1'], 
       "Land Surface BT (KT1585)","K")
    cf('lsbt_kt1581', station_data['lsbt_kt1581'],
       "Land Surface BT (KT1581)","K")
    cf('sky_bt_kt1585',station_data['sky_bt_kt2'],
       "Sky Brightness Temp","K")
    cf('latitude',  station_data['latitude'],
       "GPS latitude","degrees_north")
    cf('longitude', station_data['longitude'],
       "GPS longitude","degrees_east")
    cf('altitude',  station_data['altitude'],
       "GPS altitude","m")
    cf('emis_kt1585', np.full(n,0.933),
       "Emissivity KT1585","1")
    cf('emis_kt1581', np.full(n,0.894),
       "Emissivity KT1581","1")
    cf('LST_kt1585', LST_kt1585,
       "LST from KT1585","K")
    cf('LST_kt1581', LST_kt1581,
       "LST from KT1581","K")

    # Global attrs
    ds.Conventions = "CF-1.6"
    ds.title       = title
    ds.location    = location
    ds.date_created= datetime.datetime.utcnow().isoformat()+"Z"
    ds.close()
    print(f"NetCDF written: {out}")
    return out

def main():
    # This main function now reads from config.ini for standalone execution.
    # The new main script will call create_netcdf directly.
    cfg = configparser.ConfigParser()
    cfg.read("input/config.ini")
    P = cfg["Parameters"]

    dat_file = P["station_data_file"]
    gpx_file = P["gpx_file"]
    outpath  = P.get("outpath", "output")
    stationshort = P.get("stationshort","GBB_D")
    version  = P.get("version","1.0")
    title = P.get("title","LST Drive Measurements")
    location = P.get("Location","")

    create_netcdf(dat_file, gpx_file, outpath, stationshort, version, title, location)

if __name__== "__main__":
    main()