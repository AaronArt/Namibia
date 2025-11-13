# LST Comparison Project - Namibia Field Campaign

## Overview

This project performs comprehensive Land Surface Temperature (LST) validation by comparing measurements from:
- Mobile ground-based radiometers (KT1581 and KT1585)
- Fixed weather stations (Station P and Station W)
- Satellite data (SEVIRI and MODIS)

The analysis was conducted as part of a field campaign in the Namib Desert, Gobabeb, Namibia (October 2024).

## Project Structure

```
namibia/
├── main.py                      # Main workflow orchestrator
├── src/                         # Core processing modules
│   ├── create_netCDF.py         # NetCDF file generation from raw data
│   ├── comparison_mobilevsfixed.py  # Mobile vs fixed station comparison
│   ├── plot_differences_RadvsFixWP.py  # Detailed difference plots
│   ├── plot_merged_differences.py      # Merged comparison plots
│   ├── comparing_with_Seviri.py        # Satellite data comparison
│   ├── LST_Frank.py             # LST calculation functions
│   ├── planck.py                # Planck's law functions
│   └── read_raw.py              # Raw data reading utilities
├── input/                       # Input data
│   ├── mobile_data/             # Mobile radiometer data (.dat, .gpx)
│   ├── fixed_stations/          # Fixed station NetCDF files
│   ├── SEVIRI/                  # SEVIRI satellite data
│   └── MODIS/                   # MODIS satellite data
├── output/                      # All outputs
│   ├── netcdf/                  # Processed NetCDF files
│   ├── statistics/              # Statistical comparison files
│   ├── plots/                   # All visualization outputs
│   └── csv/                     # CSV export files
└── archive/                     # Development/debug scripts (not used in workflow)
```

## Installation

### Prerequisites
- Python 3.8+
- conda or pip for package management

### Setup

1. Clone or download this repository

2. Install required packages:
```bash
pip install -r requirements.txt
```

Or using conda:
```bash
conda create -n namibia_lst python=3.9
conda activate namibia_lst
pip install -r requirements.txt
```

## Usage

### Running the Complete Workflow

Simply run the main script:

```bash
python main.py
```

This will execute all processing steps in sequence:
1. Create NetCDF files from raw mobile radiometer data
2. Compare mobile measurements with fixed stations
3. Generate detailed difference plots
4. Generate merged comparison plots
5. Compare with SEVIRI/MODIS satellite data

### Output Files

After execution, you will find:
- **`output/netcdf/`**: Processed mobile radiometer data in NetCDF format
- **`output/statistics/`**: Statistical comparison files (NetCDF)
- **`output/plots/`**: All generated plots (PNG)
- **`output/csv/`**: CSV files with comparison statistics

## Key Processing Steps

### 1. LST Calculation
Mobile radiometer brightness temperatures are converted to LST using:
- Emissivity correction (surface-specific values)
- Sky radiation correction (using measured sky brightness temperature)
- Planck's law for thermal radiation

### 2. Temporal Alignment
Mobile data is resampled to 1-minute bins aligned with fixed station timestamps.

### 3. Comparison Metrics
- Mean bias
- Standard deviation
- Time series visualization
- Spatial distribution analysis

## Results Summary

Based on the quality review:
- **Station P comparison**: Mean differences of ~0.3–1.3 K (within expected uncertainty)
- **Station W comparison**: Persistent +3–4 K warm bias (structural offset, likely due to different surface/emissivity)
- **Satellite comparison**: Documented in output plots

The Station W bias is attributed to site-dependent factors (different surface type or emissivity mismatch) rather than data quality issues.

## Data Files

### Input Data Format
- **Mobile radiometer**: `.dat` files with brightness temperatures + GPS `.gpx` tracks
- **Fixed stations**: NetCDF files with LST time series
- **Satellite data**: NetCDF files in respective SEVIRI/MODIS folders

### Configuration
Edit `input/config.ini` for metadata and file paths (legacy - most config now in `main.py`).

## Notes

- The `archive/` folder contains development scripts that are not part of the main workflow
- All paths in `main.py` are relative to the project root
- Emissivity values are hardcoded based on field measurements (0.933 for KT1585, 0.894 for KT1581)

## Contact

**Author**: Aaron Artunduaga  
**Email**: uitei@student.kit.edu  
**Institution**: Karlsruhe Institute of Technology (KIT)

## Acknowledgments

Data collected in collaboration with the Gobabeb Research Institute, Namibia.
