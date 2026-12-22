"""
Data Loader  Load and clean CICIDS2017 dataset CSV files.

Handles:
  - Loading all 8 day-wise CSV files
  - Cleaning column names, handling encoding issues
  - Dropping identifier columns
  - Replacing inf/NaN values
  - Consolidating labels to 7 categories
  - Caching processed data
"""
import os
import pandas as pd
import numpy as np
from tqdm import tqdm
import warnings
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config

warnings.filterwarnings("ignore")


def load_single_csv(filepath: str) -> pd.DataFrame:
    """Load a single CSV file with error handling."""
    try:
        df = pd.read_csv(filepath, encoding="utf-8", low_memory=False)
    except UnicodeDecodeError:
        df = pd.read_csv(filepath, encoding="latin-1", low_memory=False)

    # Strip whitespace from column names
    df.columns = df.columns.str.strip()
    return df


def load_all_csvs(data_dir: str = None) -> pd.DataFrame:
    """
    Load all CICIDS2017 CSV files from the raw data directory.

    Parameters
    ----------
    data_dir : str, optional
        Path to directory containing CSV files. Defaults to config.RAW_DATA_DIR.

    Returns
    -------
    pd.DataFrame
        Combined DataFrame from all CSV files.
    """
    if data_dir is None:
        data_dir = config.RAW_DATA_DIR

    all_dfs = []
    csv_files = [f for f in os.listdir(data_dir) if f.endswith(".csv")]

    if not csv_files:
        raise FileNotFoundError(
            f"No CSV files found in {data_dir}. "
            f"Please download the CICIDS2017 dataset and place CSV files in: {data_dir}"
        )

    print(f"[INFO] Found {len(csv_files)} CSV files in {data_dir}")

    for filename in tqdm(csv_files, desc="Loading CSV files"):
        filepath = os.path.join(data_dir, filename)
        df = load_single_csv(filepath)
        print(f"   * {filename}: {len(df):,} rows, {len(df.columns)} cols")
        all_dfs.append(df)

    combined = pd.concat(all_dfs, ignore_index=True)
    print(f"\n[INFO] Combined dataset: {len(combined):,} rows, {len(combined.columns)} columns")
    return combined


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the raw CICIDS2017 DataFrame.

    Steps:
      1. Drop identifier/non-feature columns
      2. Replace infinite values with NaN
      3. Drop rows with NaN (or fill with 0)
      4. Ensure all feature columns are numeric
      5. Consolidate labels to 7 categories

    Parameters
    ----------
    df : pd.DataFrame
        Raw combined DataFrame.

    Returns
    -------
    pd.DataFrame
        Cleaned DataFrame.
    """
    print("\n[INFO] Cleaning data...")
    initial_rows = len(df)

    # Step 1: Ensure Label column exists
    label_col = None
    for col in df.columns:
        if col.strip().lower() == "label":
            label_col = col
            break

    if label_col is None:
        raise ValueError(f"Label column not found. Available columns: {df.columns.tolist()}")

    # Rename to standardized name
    if label_col != config.LABEL_COLUMN:
        df = df.rename(columns={label_col: config.LABEL_COLUMN})

    # Step 2: Drop identifier columns
    cols_to_drop = [c for c in config.DROP_COLUMNS if c in df.columns]
    if cols_to_drop:
        df = df.drop(columns=cols_to_drop)
        print(f"   * Dropped {len(cols_to_drop)} identifier columns: {cols_to_drop}")

    # Step 3: Separate features and labels
    labels = df[config.LABEL_COLUMN].copy()
    features = df.drop(columns=[config.LABEL_COLUMN])

    # Step 4: Convert all feature columns to numeric
    for col in features.columns:
        features[col] = pd.to_numeric(features[col], errors="coerce")

    # Step 5: Replace infinite values with NaN, then drop NaN rows
    features = features.replace([np.inf, -np.inf], np.nan)
    valid_mask = features.notna().all(axis=1)
    features = features[valid_mask]
    labels = labels[valid_mask]
    print(f"   * Removed {initial_rows - len(features):,} rows with inf/NaN values")

    # Step 6: Drop zero-variance columns
    zero_var_cols = features.columns[features.std() == 0].tolist()
    if zero_var_cols:
        features = features.drop(columns=zero_var_cols)
        print(f"   * Dropped {len(zero_var_cols)} zero-variance columns")

    # Step 7: Consolidate labels
    labels = labels.str.strip()
    labels = labels.map(config.LABEL_MAP)

    # Drop any unmapped labels
    unmapped = labels.isna()
    if unmapped.any():
        unique_unmapped = df.loc[unmapped.index[unmapped], config.LABEL_COLUMN].unique()
        print(f"   [WARNING] Dropping {unmapped.sum():,} rows with unmapped labels: {unique_unmapped}")
        features = features[~unmapped]
        labels = labels[~unmapped]

    # Recombine
    df_clean = features.copy()
    df_clean[config.LABEL_COLUMN] = labels.values

    print(f"   * Final dataset: {len(df_clean):,} rows, {len(df_clean.columns)} columns")
    print(f"   * Feature columns: {len(df_clean.columns) - 1}")
    print(f"\n[INFO] Label distribution:")
    label_counts = df_clean[config.LABEL_COLUMN].value_counts()
    for label, count in label_counts.items():
        pct = count / len(df_clean) * 100
        print(f"      {label:.<20s} {count:>8,} ({pct:.1f}%)")

    return df_clean


def load_and_clean(data_dir: str = None, use_cache: bool = True) -> pd.DataFrame:
    """
    Full pipeline: load CSVs  clean  cache.

    Parameters
    ----------
    data_dir : str, optional
        Path to raw CSV directory.
    use_cache : bool
        If True, loads from cached processed file if it exists.

    Returns
    -------
    pd.DataFrame
        Cleaned, processed DataFrame.
    """
    cache_path = config.PROCESSED_CSV_PATH

    if use_cache and os.path.exists(cache_path):
        print(f"[INFO] Loading cached processed data from {cache_path}")
        df = pd.read_csv(cache_path, low_memory=False)
        print(f"   * Loaded {len(df):,} rows, {len(df.columns)} columns")
        return df

    # Full pipeline
    df_raw = load_all_csvs(data_dir)
    df_clean = clean_data(df_raw)

    # Cache the result
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    df_clean.to_csv(cache_path, index=False)
    print(f"\n[INFO] Cached processed data to {cache_path}")

    return df_clean


if __name__ == "__main__":
    df = load_and_clean()
    print(f"\n[SUCCESS] Data loading complete: {df.shape}")
