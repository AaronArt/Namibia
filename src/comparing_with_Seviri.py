import csv
import glob
import math
import os
from datetime import datetime, timedelta
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import netCDF4
import numpy as np
from netCDF4 import Dataset, num2date

MOD_INFO = {
    "2024-10-14": (datetime(2024, 10, 14, 8, 52, 30), 312.54, 312.72),
    "2024-10-15": (datetime(2024, 10, 15, 7, 52, 30), 300.72, 301.06),
}

EPOCH2000 = datetime(2000, 1, 1)


def read_netcdf(filepath):
    """Return comparison arrays from a stats NetCDF."""
    with netCDF4.Dataset(filepath, "r") as ds:
        t = ds.variables["time"][:]
        a1 = ds.variables["avg_lst_kt1581"][:]
        a5 = ds.variables["avg_lst_kt1585"][:]
        w = ds.variables["lst_w"][:]
        p = ds.variables["lst_p"][:]
    return t, a1, a5, w, p


def to_datetime(seconds):
    """Convert seconds since 2000-01-01 UTC to datetime objects."""
    base = EPOCH2000
    return np.array([base + timedelta(seconds=float(s)) for s in seconds])


def seconds_from_datetime(dt):
    """Seconds since 2000-01-01 UTC for a datetime."""
    return (dt - EPOCH2000).total_seconds()


def annotate_stats(ax, mobile, fixed):
    diff = mobile - fixed
    mean = np.nanmean(diff)
    std = np.nanstd(diff)
    ax.text(
        0.95,
        0.05,
        f"Mean diff: {mean:.2f} K\nStd diff:  {std:.2f} K",
        ha="right",
        va="bottom",
        transform=ax.transAxes,
        bbox={"facecolor": "white", "alpha": 0.7},
        fontsize=9,
    )


def extract_seviri_timeseries(
    seviri_folder,
    station_lat,
    station_lon,
    lst_var="LST",
    time_var="time",
    lat_var="lat",
    lon_var="lon",
):
    """Read SEVIRI files and return timestamp/value arrays at the closest pixel."""
    files = sorted(glob.glob(os.path.join(seviri_folder, "*.nc")))
    if not files:
        raise FileNotFoundError(f"No SEVIRI .nc files found in {seviri_folder}")

    with Dataset(files[0]) as ds0:
        lat_raw = ds0.variables[lat_var][:]
        lon_raw = ds0.variables[lon_var][:]
        if lat_raw.ndim == 1 and lon_raw.ndim == 1:
            lat2d, lon2d = np.meshgrid(lat_raw, lon_raw, indexing="ij")
        else:
            lat2d, lon2d = lat_raw, lon_raw
        dist2 = (lat2d - station_lat) ** 2 + (lon2d - station_lon) ** 2
        ii, jj = np.unravel_index(np.nanargmin(dist2), dist2.shape)

    seviri_records = []
    for fname in files:
        with Dataset(fname) as ds:
            t_raw = ds.variables[time_var][0]
            t_dt = num2date(
                t_raw,
                ds.variables[time_var].units,
                only_use_cftime_datetimes=False,
            )
            arr = ds.variables[lst_var]
            if arr.ndim == 3:
                lst_val = arr[0, ii, jj]
            else:
                lst_val = arr[ii, jj]
            lst_val = float(lst_val) if not np.ma.is_masked(lst_val) else np.nan
        seviri_records.append((t_dt, lst_val + 273.15))

    seviri_records.sort(key=lambda x: x[0])
    times, values = zip(*seviri_records)
    return np.array(times), np.array(values)


def _derive_original_path(trimmed_path):
    path = Path(trimmed_path)
    if path.stem.endswith("_stats"):
        original_name = path.stem.replace("_stats", "_original_stats") + path.suffix
        candidate = path.with_name(original_name)
        if candidate.exists():
            return str(candidate)
    raise FileNotFoundError(
        f"Could not locate original stats file for {trimmed_path}."
    )


def _load_day(trim_path, orig_path):
    t_trim, m1_trim, m5_trim, w_trim, p_trim = read_netcdf(trim_path)
    t_orig, m1_orig, m5_orig, w_orig, p_orig = read_netcdf(orig_path)

    if t_trim.size == 0:
        raise ValueError(f"Trimmed file {trim_path} has no samples.")

    dt_trim = to_datetime(t_trim)
    dt_orig = to_datetime(t_orig)

    trim_start_sec = float(t_trim[0])
    pre_mask = t_orig < trim_start_sec
    post_mask = t_orig >= trim_start_sec

    if post_mask.sum() < t_trim.size or not np.allclose(t_orig[post_mask][: t_trim.size], t_trim):
        raise ValueError(
            "Trimmed and original timelines do not align after trim start."
        )

    data = {
        "trim": {
            "sec": t_trim,
            "dt": dt_trim,
            "m1": m1_trim,
            "m5": m5_trim,
            "w": w_trim,
            "p": p_trim,
        },
        "pre": {
            "sec": t_orig[pre_mask],
            "dt": dt_orig[pre_mask],
            "m1": m1_orig[pre_mask],
            "m5": m5_orig[pre_mask],
            "w": w_orig[pre_mask],
            "p": p_orig[pre_mask],
        },
        "full": {
            "sec": t_orig,
            "dt": dt_orig,
            "m1": m1_orig,
            "m5": m5_orig,
            "w": w_orig,
            "p": p_orig,
        },
        "trim_start_sec": trim_start_sec,
        "trim_start_dt": dt_trim[0],
    }

    return data


def _plot_pair(ax, trim_dt, trim_mob, trim_fix, pre_dt, pre_mob, pre_fix, trim_start, title, show_trim_label):
    mobile_line, = ax.plot(trim_dt, trim_mob, label="Mobile", lw=1)
    mobile_color = mobile_line.get_color()
    if pre_dt.size:
        ax.plot(pre_dt, pre_mob, lw=1, ls="--", color=mobile_color, label="_nolegend_")

    station_line, = ax.plot(trim_dt, trim_fix, label="Fixed station", lw=1)
    station_color = station_line.get_color()
    if pre_dt.size:
        ax.plot(pre_dt, pre_fix, lw=1, ls="--", color=station_color, label="_nolegend_")

    ax.axvline(
        trim_start,
        color="red",
        lw=1.5,
        ls="--",
        label="Trim start" if show_trim_label else "_nolegend_",
    )
    ax.set_title(title)
    ax.set_ylabel("LST (K)")


def _fmt(value):
    if value is None:
        return ""
    if isinstance(value, (float, np.floating)):
        if math.isnan(value):
            return ""
        return f"{value:.2f}"
    return str(value)


def _interp_at(time_sec, values, target_sec):
    time_sec = np.asarray(time_sec, dtype=float)
    values = np.asarray(values, dtype=float)
    valid = np.isfinite(time_sec) & np.isfinite(values)
    if not np.any(valid):
        return np.nan
    time_valid = time_sec[valid]
    values_valid = values[valid]
    order = np.argsort(time_valid)
    time_valid = time_valid[order]
    values_valid = values_valid[order]
    if target_sec < time_valid[0] or target_sec > time_valid[-1]:
        return np.nan
    return float(np.interp(target_sec, time_valid, values_valid))


def _write_csv(path, header, rows):
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(header)
        writer.writerows(rows)


def _write_seviri_table(day_label, day_data, sev_times, sev_values, table_path):
    header = [
        "timestamp_iso",
        "seviri_lst_K",
        "mobile_kt1581_K",
        "mobile_kt1585_K",
        "station_W_K",
        "station_P_K",
    ]
    full_sec = day_data["full"]["sec"]
    rows = []
    for stamp, sev_val in zip(sev_times, sev_values):
        target_sec = seconds_from_datetime(stamp)
        row = [
            stamp.isoformat(),
            _fmt(sev_val),
            _fmt(_interp_at(full_sec, day_data["full"]["m1"], target_sec)),
            _fmt(_interp_at(full_sec, day_data["full"]["m5"], target_sec)),
            _fmt(_interp_at(full_sec, day_data["full"]["w"], target_sec)),
            _fmt(_interp_at(full_sec, day_data["full"]["p"], target_sec)),
        ]
        rows.append(row)
    _write_csv(table_path, header, rows)
    print(f"  Saved SEVIRI table for {day_label}: {Path(table_path).name}")


def _write_modis_table(day_label, day_data, sev_times, sev_values, mod_time, mod11, mod21, table_path):
    if mod_time is None:
        return
    header = [
        "timestamp_iso",
        "mod11_lst_K",
        "mod21_lst_K",
        "seviri_lst_K",
        "mobile_kt1581_K",
        "mobile_kt1585_K",
        "station_W_K",
        "station_P_K",
    ]
    target_sec = seconds_from_datetime(mod_time)
    full_sec = day_data["full"]["sec"]
    seviri_sec = np.array([seconds_from_datetime(dt) for dt in sev_times]) if len(sev_times) else np.array([])
    seviri_val = np.nan
    if seviri_sec.size:
        seviri_val = _interp_at(seviri_sec, sev_values, target_sec)
    row = [
        mod_time.isoformat(),
        _fmt(mod11),
        _fmt(mod21),
        _fmt(seviri_val),
        _fmt(_interp_at(day_data["full"]["sec"], day_data["full"]["m1"], target_sec)),
        _fmt(_interp_at(day_data["full"]["sec"], day_data["full"]["m5"], target_sec)),
        _fmt(_interp_at(day_data["full"]["sec"], day_data["full"]["w"], target_sec)),
        _fmt(_interp_at(day_data["full"]["sec"], day_data["full"]["p"], target_sec)),
    ]
    _write_csv(table_path, header, [row])
    print(f"  Saved MODIS table for {day_label}: {Path(table_path).name}")


def make_plot(day_label, day_data, sev_t, sev_v, mod_t, mod11, mod21, output_path, location_note):
    fig, axs = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
    axs = axs.flatten()
    datefmt = mdates.DateFormatter("%H:%M")

    combos = [
        (axs[0], "m1", "w", "KT1581 vs. Station W"),
        (axs[1], "m1", "p", "KT1581 vs. Station P"),
        (axs[2], "m5", "w", "KT1585 vs. Station W"),
        (axs[3], "m5", "p", "KT1585 vs. Station P"),
    ]

    for idx, (ax, mob_key, fix_key, title) in enumerate(combos):
        _plot_pair(
            ax,
            day_data["trim"]["dt"],
            day_data["trim"][mob_key],
            day_data["trim"][fix_key],
            day_data["pre"]["dt"],
            day_data["pre"][mob_key],
            day_data["pre"][fix_key],
            day_data["trim_start_dt"],
            title,
            show_trim_label=(idx == 0),
        )
        ax.scatter(sev_t, sev_v, marker="d", color="green", label="SEVIRI", s=30)
        ax.scatter([mod_t], [mod11], marker="o", color="red", s=50, label="MOD11_L2")
        ax.scatter([mod_t], [mod21], marker="^", color="purple", s=50, label="MOD21_L2")
        ax.xaxis.set_major_formatter(datefmt)
        annotate_stats(ax, day_data["trim"][mob_key], day_data["trim"][fix_key])
        ax.legend(loc="upper right", fontsize=8)

    axs[2].set_xlabel("Time (HH:MM)")
    axs[3].set_xlabel("Time (HH:MM)")
    fig.suptitle(f"LST Time Series Comparison - {day_label}", fontsize=14)
    plt.tight_layout(rect=[0, 0.04, 1, 0.96])
    fig.text(0.5, 0.01, location_note, ha="center", fontsize=10)
    plt.savefig(output_path, dpi=300)
    plt.close(fig)


def _prepare_inputs(config):
    if config is None:
        return {
            "days": [
                {
                    "label": "2024-10-14",
                    "trim_stats": "output/GBB_vs_WPP_2024-10-14_stats.nc",
                    "orig_stats": "output/GBB_vs_WPP_2024-10-14_original_stats.nc",
                    "output_plot": "lst_comparison_with_SEVIRI_MODIS_2024-10-14.png",
                    "seviri_dir": "input/SEVIRI/14102024",
                    "seviri_table": "output/SEVIRI_vs_inSitu_2024-10-14.csv",
                    "mod_table": "output/MODIS_vs_inSitu_2024-10-14.csv",
                    "mod_time": MOD_INFO["2024-10-14"][0],
                    "mod11": MOD_INFO["2024-10-14"][1],
                    "mod21": MOD_INFO["2024-10-14"][2],
                },
                {
                    "label": "2024-10-15",
                    "trim_stats": "output/GBB_vs_WPP_2024-10-15_stats.nc",
                    "orig_stats": "output/GBB_vs_WPP_2024-10-15_original_stats.nc",
                    "output_plot": "lst_comparison_with_SEVIRI_MODIS_2024-10-15.png",
                    "seviri_dir": "input/SEVIRI/15102024",
                    "seviri_table": "output/SEVIRI_vs_inSitu_2024-10-15.csv",
                    "mod_table": "output/MODIS_vs_inSitu_2024-10-15.csv",
                    "mod_time": MOD_INFO["2024-10-15"][0],
                    "mod11": MOD_INFO["2024-10-15"][1],
                    "mod21": MOD_INFO["2024-10-15"][2],
                },
            ],
            "station": {"lat": -23.54, "lon": 15.17},
        }

    paths = config.get("paths", {})
    settings = config.get("settings", {})
    station_cfg = config.get("station", {})

    day_labels = [
        settings.get("day1", "2024-10-14"),
        settings.get("day2", "2024-10-15"),
    ]

    days = []
    for idx, label in enumerate(day_labels, start=1):
        trim_key = f"output_stats_day{idx}"
        orig_key = f"output_stats_day{idx}_original"
        plot_key = f"output_plot_day{idx}"
        seviri_key = f"seviri_day{idx}_dir"
        seviri_table_key = f"seviri_table_day{idx}"
        mod_table_key = f"mod_table_day{idx}"

        trim_stats = paths[trim_key]
        orig_stats = paths.get(orig_key) or _derive_original_path(trim_stats)
        output_plot = paths.get(plot_key, f"lst_comparison_with_SEVIRI_MODIS_{label}.png")
        seviri_dir = paths.get(seviri_key, f"input/SEVIRI/{label.replace('-', '')}")
        seviri_table = paths.get(seviri_table_key, f"output/SEVIRI_vs_inSitu_{label}.csv")
        mod_table = paths.get(mod_table_key, f"output/MODIS_vs_inSitu_{label}.csv")
        mod_time, mod11, mod21 = MOD_INFO.get(
            label,
            (datetime.fromisoformat(f"{label}T00:00:00"), 0.0, 0.0),
        )

        days.append(
            {
                "label": label,
                "trim_stats": trim_stats,
                "orig_stats": orig_stats,
                "output_plot": output_plot,
                "seviri_dir": seviri_dir,
                "seviri_table": seviri_table,
                "mod_table": mod_table,
                "mod_time": mod_time,
                "mod11": mod11,
                "mod21": mod21,
            }
        )

    station_lat = station_cfg.get("lat", -23.54)
    station_lon = station_cfg.get("lon", 15.17)

    return {"days": days, "station": {"lat": station_lat, "lon": station_lon}}


def generate_plots(config=None):
    inputs = _prepare_inputs(config)
    station_lat = inputs["station"]["lat"]
    station_lon = inputs["station"]["lon"]

    location_note = f"Satellite LST extracted at SEVIRI pixel (lat {station_lat:.2f}, lon {station_lon:.2f})"
    print(f"Satellite data extracted at lat {station_lat:.2f}, lon {station_lon:.2f}")

    for day in inputs["days"]:
        print(f"\nProcessing {day['label']}")
        day_data = _load_day(day["trim_stats"], day["orig_stats"])
        sev_times, sev_values = extract_seviri_timeseries(
            day["seviri_dir"], station_lat, station_lon
        )
        mask = (sev_times >= day_data["full"]["dt"][0]) & (sev_times <= day_data["full"]["dt"][-1])
        if mask.any():
            sev_t = sev_times[mask]
            sev_v = sev_values[mask]
        else:
            sev_t = sev_times
            sev_v = sev_values

        make_plot(
            day["label"],
            day_data,
            sev_t,
            sev_v,
            day["mod_time"],
            day["mod11"],
            day["mod21"],
            day["output_plot"],
            location_note,
        )

        _write_seviri_table(day["label"], day_data, sev_t, sev_v, day["seviri_table"])
        _write_modis_table(
            day["label"],
            day_data,
            sev_t,
            sev_v,
            day.get("mod_time"),
            day.get("mod11"),
            day.get("mod21"),
            day["mod_table"],
        )

    print("\nPlots saved as:")
    for day in inputs["days"]:
        print(f"  {Path(day['output_plot']).name}")


if __name__ == "__main__":
    generate_plots()
