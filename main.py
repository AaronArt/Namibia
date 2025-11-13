from src import create_netCDF
from src import comparison_mobilevsfixed
from src import plot_differences_RadvsFixWP
from src import plot_merged_differences
from src import comparing_with_Seviri

def main():
    """
    Main script to automate the data processing workflow for multiple datasets.
    """
    # Define configurations for each day for the calculation workflow
    days_config = [
        {
            "day": "2024-10-14",
            "station_data_file": "input/mobile_data/rad_drive_2024-10-14.dat",
            "gpx_file": "input/mobile_data/rad_drive_2024-10-14.gpx",
            "original_gpx_file": "input/mobile_data/original_rad_drive_2024-10-14.gpx",
            "stationshort": "GBB_D1_20241014_V2",
            "stationshort_original": "GBB_D1_20241014_V2_full",
            "output_nc": "output/netcdf/GBB_D1_20241014_V2_v1.0.nc",
            "output_nc_original": "output/netcdf/GBB_D1_20241014_V2_full_v1.0.nc",
            "output_stats": "output/statistics/GBB_vs_WPP_2024-10-14_stats.nc",
            "output_stats_original": "output/statistics/GBB_vs_WPP_2024-10-14_original_stats.nc"
        },
        {
            "day": "2024-10-15",
            "station_data_file": "input/mobile_data/rad_drive_2024-10-15.dat",
            "gpx_file": "input/mobile_data/activity_2024-10-15.gpx",
            "original_gpx_file": "input/mobile_data/original_activity_2024-10-15.gpx",
            "stationshort": "GBB_D2_20241015_V2",
            "stationshort_original": "GBB_D2_20241015_V2_full",
            "output_nc": "output/netcdf/GBB_D2_20241015_V2_v1.0.nc",
            "output_nc_original": "output/netcdf/GBB_D2_20241015_V2_full_v1.0.nc",
            "output_stats": "output/statistics/GBB_vs_WPP_2024-10-15_stats.nc",
            "output_stats_original": "output/statistics/GBB_vs_WPP_2024-10-15_original_stats.nc"
        }
    ]

    # Define configurations for the raw data for plotting
    raw_data_config = {
        "2024-10-14": {
            "dat_file": "input/mobile_data/rad_drive_2024-10-14.dat",
            "trimmed_gpx": "input/mobile_data/rad_drive_2024-10-14.gpx",
            "original_gpx": "input/mobile_data/original_rad_drive_2024-10-14.gpx"
        },
        "2024-10-15": {
            "dat_file": "input/mobile_data/rad_drive_2024-10-15.dat",
            "trimmed_gpx": "input/mobile_data/activity_2024-10-15.gpx",
            "original_gpx": "input/mobile_data/original_activity_2024-10-15.gpx"
        }
    }

    # Common configuration
    common_config = {
        "outpath": "output",
        "version": "1.0",
        "title": "LST Drive Measurements",
        "location": "Namib Desert, Namibia",
        "station_w_file": "input/fixed_stations/GT_MDB_IS_GBB_W-20241014_0000XX-KKIT-0.00X0.00-V.2.0.nc",
        "station_p_file": "input/fixed_stations/GT_MDB_IS_GBB_P-20241014_0000XX-KKIT-0.00X0.00-V.1.0.nc"
    }

    station_paths = {
        "station_w_file": common_config["station_w_file"],
        "station_p_file": common_config["station_p_file"],
    }
    day_lookup = {cfg["day"]: cfg for cfg in days_config}
    day_order = [cfg["day"] for cfg in days_config]

    # --- Step 1: Create NetCDF files for each day (trimmed and original tracks) ---
    print("--- Running Step 1: Create NetCDF files ---")
    output_nc_files = {}
    for config in days_config:
        day = config["day"]
        print(f"\nProcessing day: {day} (trimmed track)")
        trimmed_nc = create_netCDF.create_netcdf(
            dat_file=config["station_data_file"],
            gpx_file=config["gpx_file"],
            outpath=common_config["outpath"],
            stationshort=config["stationshort"],
            version=common_config["version"],
            title=common_config["title"],
            location=common_config["location"]
        )
        output_nc_files[day] = {"trimmed": trimmed_nc}

        if config.get("original_gpx_file"):
            print(f"Processing day: {day} (original track)")
            original_short = config.get("stationshort_original", f"{config['stationshort']}_original")
            original_nc = create_netCDF.create_netcdf(
                dat_file=config["station_data_file"],
                gpx_file=config["original_gpx_file"],
                outpath=common_config["outpath"],
                stationshort=original_short,
                version=common_config["version"],
                title=common_config["title"],
                location=common_config["location"]
            )
            output_nc_files[day]["original"] = original_nc

    # --- Step 2: Run comparison between mobile and fixed stations (trimmed) ---
    print("\n--- Running Step 2: Comparison mobile vs fixed (trimmed tracks) ---")
    comparison_config = {
        "paths": {
            "station_w_file": common_config["station_w_file"],
            "station_p_file": common_config["station_p_file"],
            "mobile_day1": output_nc_files[day_order[0]]["trimmed"],
            "mobile_day2": output_nc_files[day_order[1]]["trimmed"],
            "output_stats_day1": day_lookup[day_order[0]]["output_stats"],
            "output_stats_day2": day_lookup[day_order[1]]["output_stats"],
        },
        "settings": {
            "day1": day_order[0],
            "day2": day_order[1],
        },
    }
    comparison_mobilevsfixed.run_comparison(comparison_config)

    # --- Step 2b: Comparison for original (untrimmed) tracks ---
    day_keys = (comparison_config["settings"]["day1"], comparison_config["settings"]["day2"])
    originals_ready = all(
        "original" in output_nc_files.get(day, {}) and "output_stats_original" in day_lookup[day]
        for day in day_keys
    )
    if originals_ready:
        print("\n--- Running Step 2b: Comparison mobile vs fixed (original tracks) ---")
        comparison_config_original = {
            "paths": {
                "station_w_file": common_config["station_w_file"],
                "station_p_file": common_config["station_p_file"],
                "mobile_day1": output_nc_files[day_keys[0]]["original"],
                "mobile_day2": output_nc_files[day_keys[1]]["original"],
                "output_stats_day1": day_lookup[day_keys[0]]["output_stats_original"],
                "output_stats_day2": day_lookup[day_keys[1]]["output_stats_original"],
            },
            "settings": {
                "day1": day_keys[0],
                "day2": day_keys[1],
            },
        }
        comparison_mobilevsfixed.run_comparison(comparison_config_original)

    # --- Step 3: Plot differences (enhanced) ---
    print("\n--- Running Step 3: Plotting differences ---")
    plot_files = {
        days_config[0]['day']: days_config[0]['output_stats'],
        days_config[1]['day']: days_config[1]['output_stats'],
    }
    plot_differences_RadvsFixWP.plot_all_differences(plot_files, raw_data_config, station_paths)

    # --- Step 4: Plot merged differences (enhanced) ---
    print("\n--- Running Step 4: Plotting merged differences ---")
    plot_merged_differences.generate_plots(plot_files, raw_data_config, station_paths)

    # --- Step 5: SEVIRI/MODIS comparison plots ---
    print("\n--- Running Step 5: SEVIRI/MODIS comparison plots ---")
    seviri_config = {
        "paths": {
            "station_w_file": common_config["station_w_file"],
            "station_p_file": common_config["station_p_file"],
            "output_stats_day1": days_config[0]["output_stats"],
            "output_stats_day2": days_config[1]["output_stats"],
            "output_plot_day1": "output/plots/lst_comparison_with_SEVIRI_MODIS_2024-10-14.png",
            "output_plot_day2": "output/plots/lst_comparison_with_SEVIRI_MODIS_2024-10-15.png",
            "seviri_day1_dir": "input/SEVIRI/14102024",
            "seviri_day2_dir": "input/SEVIRI/15102024",
            "modis_day1_dir": "input/MODIS/14102024",
            "modis_day2_dir": "input/MODIS/15102024",
        },
        "settings": {
            "day1": "2024-10-14",
            "day2": "2024-10-15",
        },
        "raw_mobile": {
            "2024-10-14": {
                "dat_file": "input/mobile_data/rad_drive_2024-10-14.dat",
                "original_gpx": "input/mobile_data/original_rad_drive_2024-10-14.gpx",
            },
            "2024-10-15": {
                "dat_file": "input/mobile_data/rad_drive_2024-10-15.dat",
                "original_gpx": "input/mobile_data/original_activity_2024-10-15.gpx",
            },
        },
    }
    comparing_with_Seviri.generate_plots(seviri_config)
    print("\nWorkflow finished successfully!")

if __name__ == "__main__":
    main()

