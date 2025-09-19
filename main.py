#!/usr/bin/env python3
"""
Main orchestrator for the LST comparison workflow.

This script runs the entire pipeline:
1. Reads the central configuration file (config.ini).
2. Runs the mobile vs. fixed station comparison.
3. Generates the final plots including SEVIRI and MODIS data.
"""

import configparser
from comparison_mobilevsfixed import run_comparison
from comparing_with_Seviri import generate_plots

def main():
    """Main function to run the LST analysis pipeline."""
    print("--- Starting LST Comparison Workflow ---")

    # Read configuration
    config = configparser.ConfigParser()
    config.read('config.ini')
    print("Configuration file 'config.ini' loaded.")

    # --- Step 1: Process and compare mobile vs. fixed station data ---
    print("\n--- Step 1: Running Mobile vs. Fixed Station Comparison ---")
    run_comparison(config)

    # --- Step 2: Generate final plots with all data sources ---
    print("\n--- Step 2: Generating Final Comparison Plots ---")
    generate_plots(config)

    print("\n--- Workflow Finished Successfully ---")

if __name__ == '__main__':
    main()
