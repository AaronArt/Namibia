import create_netCDF
import comparison_mobilevsfixed
import plot_differences_RadvsFixWP
import plot_merged_differences

def main():
    """
    Main script to automate the data processing workflow for multiple datasets.
    """
    # Define configurations for each day
    days_config = [
        {
            "day": "2024-10-14",
            "station_data_file": "input/rad_drive_2024-10-14.dat",
            "gpx_file": "input/rad_drive_2024-10-14.gpx",
            "stationshort": "GBB_D1_20241014_V2",
            "output_nc": "output/GBB_D1_20241014_V2_v1.0.nc",
            "output_stats": "output/GBB_vs_WPP_2024-10-14_stats.nc"
        },
        {
            "day": "2024-10-15",
            "station_data_file": "input/rad_drive_2024-10-15.dat",
            "gpx_file": "input/activity_2024-10-15.gpx",
            "stationshort": "GBB_D2_20241015_V2",
            "output_nc": "output/GBB_D2_20241015_V2_v1.0.nc",
            "output_stats": "output/GBB_vs_WPP_2024-10-15_stats.nc"
        }
    ]

    # Common configuration
    common_config = {
        "outpath": "output",
        "version": "1.0",
        "title": "LST Drive Measurements",
        "location": "Namib Desert, Namibia",
        "station_w_file": "input/GT_MDB_IS_GBB_W-20241014_0000XX-KKIT-0.00X0.00-V.2.0.nc",
        "station_p_file": "input/GT_MDB_IS_GBB_P-20241014_0000XX-KKIT-0.00X0.00-V.1.0.nc"
    }

    # --- Step 1: Create NetCDF files for each day ---
    print("--- Running Step 1: Create NetCDF files ---")
    output_nc_files = {}
    for config in days_config:
        print(f"\nProcessing day: {config['day']}")
        output_nc = create_netCDF.create_netcdf(
            dat_file=config["station_data_file"],
            gpx_file=config["gpx_file"],
            outpath=common_config["outpath"],
            stationshort=config["stationshort"],
            version=common_config["version"],
            title=common_config["title"],
            location=common_config["location"]
        )
        output_nc_files[config['day']] = output_nc

    # --- Step 2: Run comparison between mobile and fixed stations ---
    print("\n--- Running Step 2: Comparison mobile vs fixed ---")
    comparison_config = {
        'paths': {
            'station_w_file': common_config['station_w_file'],
            'station_p_file': common_config['station_p_file'],
            'mobile_day1': output_nc_files['2024-10-14'],
            'mobile_day2': output_nc_files['2024-10-15'],
            'output_stats_day1': days_config[0]['output_stats'],
            'output_stats_day2': days_config[1]['output_stats'],
        },
        'settings': {
            'day1': '2024-10-14',
            'day2': '2024-10-15',
        }
    }
    comparison_mobilevsfixed.run_comparison(comparison_config)

    # --- Step 3: Plot differences ---
    print("\n--- Running Step 3: Plotting differences ---")
    plot_files = {
        days_config[0]['day']: days_config[0]['output_stats'],
        days_config[1]['day']: days_config[1]['output_stats'],
    }
    plot_differences_RadvsFixWP.plot_all_differences(plot_files)

    # --- Step 4: Plot merged differences ---
    print("\n--- Running Step 4: Plotting merged differences ---")
    plot_merged_differences.generate_plots(plot_files)

    print("\nWorkflow finished successfully!")

if __name__ == "__main__":
    main()
