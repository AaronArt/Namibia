from netCDF4 import Dataset
import numpy as np

def safe_float(x):
    """Try to convert x to float; return NaN if not possible."""
    try:
        return float(x)
    except Exception:
        return np.nan

# Vectorize the safe_float function so it can be applied elementwise.
convert_to_float = np.vectorize(safe_float)

def main():
    # Update the path to your Station W file as needed.
    file_path = r'input/GT_MDB_IS_GBB_W-20241014_0000XX-KKIT-0.00X0.00-V.2.0.nc'
    
    with Dataset(file_path, 'r') as ds:
        # Use .data to force the underlying array in case it is masked.
        lst = ds.variables['LST'][:].data.copy()
        time_var = ds.variables['jul_date'][:].copy()

    total_elements = lst.size
    print("Before conversion:")
    print(f"  Total elements in LST: {total_elements}")

    # Count elements that are either not convertible or NaN.
    non_numeric_count = 0
    for v in np.nditer(lst, flags=['refs_ok']):
        try:
            val = float(v)
            if np.isnan(val):
                non_numeric_count += 1
        except Exception:
            non_numeric_count += 1
    print(f"  Non-numeric or NaN values in LST: {non_numeric_count}")

    # Convert all LST values to float using the vectorized function.
    lst_converted = convert_to_float(lst)

    # Count the number of NaNs after conversion.
    nan_count = np.sum(np.isnan(lst_converted))
    print("\nAfter conversion to float:")
    print(f"  Total elements in LST: {lst_converted.size}")
    print(f"  NaN values in LST: {nan_count}")

    # Compute basic statistics (ignoring NaNs).
    mean_lst = np.nanmean(lst_converted)
    std_lst = np.nanstd(lst_converted)
    print(f"  Mean LST (ignoring NaNs): {mean_lst:.2f}")
    print(f"  Std LST (ignoring NaNs): {std_lst:.2f}")

if __name__ == '__main__':
    main()
