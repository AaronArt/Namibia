import netCDF4
import numpy as np
import folium
from folium import plugins
import branca.colormap as cm
from datetime import datetime, timedelta

# --- CONFIG -------------------------------------------------------------
# Paths to your resampled NetCDFs
MOBILE_DAY14 = "output/GBB_D1_20241014_V2_v1.0.nc"
MOBILE_DAY15 = "output/GBB_D2_20241015_V2_v1.0.nc"

# Correct fixed station coords
STATION_W = {"name": "Station W", "lat": -23.55096,  "lon": 15.05138}
STATION_P = {"name": "Station P", "lat": -23.519389, "lon": 15.083284}

# Reference epoch for 'time' variable in MOBILE_NC
EPOCH = datetime(2000,1,1,0,0,0)

# ------------------------------------------------------------------------

def seconds_to_dt(sec):
    """Convert seconds since 2000-01-01 00:00:00 to datetime."""
    return EPOCH + timedelta(seconds=float(sec))

def load_mobile(nc_path):
    """Load time, avg_lst_kt1581, avg_lst_kt1585, lat, lon from a mobile NetCDF."""
    ds = netCDF4.Dataset(nc_path)
    t_s   = ds.variables['time'][:]            
    lst1  = ds.variables['LST_kt1581'][:]
    lst2  = ds.variables['LST_kt1585'][:]
    lat   = ds.variables['latitude'][:]
    lon   = ds.variables['longitude'][:]
    ds.close()
    # convert
    times = [seconds_to_dt(t) for t in t_s]
    return times, lst1, lst2, lat, lon

# 1) Prepare map
# center on Namibia drive mid‐point of Day 14
times14, l1_14, l2_14, lat14, lon14 = load_mobile(MOBILE_DAY14)
center = (float(np.nanmean(lat14)), float(np.nanmean(lon14)))

m = folium.Map(location=center, zoom_start=12,
               tiles=None, control_scale=True)

# add Esri Satellite basemap
folium.TileLayer(
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
    attr="Esri World Imagery", name="Esri Satellite", overlay=False, control=True
).add_to(m)

# 2) Color scale (shared)
vmin, vmax = np.nanmin(l1_14), np.nanmax(l1_14)
cmap = cm.LinearColormap(
    ["blue","cyan","yellow","orange","red"],
    vmin=vmin, vmax=vmax,
    caption="KT1581 LST (K)"
)
m.add_child(cmap)

# 3) Day 14 layer
day14_layer = folium.FeatureGroup(name="Drive Day 14", show=True)
for t, t1, t2, la, lo in zip(times14, l1_14, l2_14, lat14, lon14):
    if np.isnan(la) or np.isnan(lo): continue
    folium.CircleMarker(
        location=(la, lo), radius=3,
        color=cmap(t1), fill=True, fill_color=cmap(t1), fill_opacity=0.8,
        popup=f"<b>{t:%Y-%m-%d %H:%M:%S}</b><br>"
              f"KT1581: {t1:.2f} K<br>"
              f"KT1585: {t2:.2f} K"
    ).add_to(day14_layer)
m.add_child(day14_layer)

# 4) Day 15 layer (off by default)
times15, l1_15, l2_15, lat15, lon15 = load_mobile(MOBILE_DAY15)
day15_layer = folium.FeatureGroup(name="Drive Day 15", show=False)
for t, t1, t2, la, lo in zip(times15, l1_15, l2_15, lat15, lon15):
    if np.isnan(la) or np.isnan(lo): continue
    folium.CircleMarker(
        location=(la, lo), radius=3,
        color=cmap(t1), fill=True, fill_color=cmap(t1), fill_opacity=0.8,
        popup=f"<b>{t:%Y-%m-%d %H:%M:%S}</b><br>"
              f"KT1581: {t1:.2f} K<br>"
              f"KT1585: {t2:.2f} K"
    ).add_to(day15_layer)
m.add_child(day15_layer)

# 5) Fixed stations
station_layer = folium.FeatureGroup(name="Fixed Stations", show=True)
for st in (STATION_W, STATION_P):
    folium.RegularPolygonMarker(
        location=(st["lat"], st["lon"]),
        number_of_sides=3,
        radius=8,
        color="black", fill=True, fill_color="white", fill_opacity=1.0,
        popup=f"<b>{st['name']}</b><br>"
              f"{st['lat']:.5f}, {st['lon']:.5f}"
    ).add_to(station_layer)
m.add_child(station_layer)

# 6) Add layer control & save
folium.LayerControl(collapsed=False).add_to(m)
m.save("drive_map_2024-10.html")
print("Wrote drive_map_2024-10.html – open in your browser!")
