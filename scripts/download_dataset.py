"""
Download Script  Fetch CICIDS2017 dataset from Kaggle.

Usage:
    python scripts/download_dataset.py

Requires either:
  1. Kaggle API credentials (kaggle.json)  preferred
  2. Manual download from: https://www.kaggle.com/datasets/cicdataset/cicids2017
"""
import os
import sys
import zipfile
import shutil

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def download_from_kaggle():
    """Download CICIDS2017 dataset using Kaggle API."""
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi

        api = KaggleApi()
        api.authenticate()

        dataset_slug = "cicdataset/cicids2017"
        print(f" Downloading {dataset_slug} from Kaggle...")
        api.dataset_download_files(
            dataset_slug,
            path=config.RAW_DATA_DIR,
            unzip=True,
        )
        print(f" Downloaded and extracted to {config.RAW_DATA_DIR}")
        return True

    except ImportError:
        print("  Kaggle API not installed. Install with: pip install kaggle")
        return False
    except Exception as e:
        print(f"  Kaggle download failed: {e}")
        return False


def extract_nested_csvs(directory: str):
    """
    Find and move all CSV files from nested directories to the target directory.
    CICIDS2017 sometimes has CSVs inside a MachineLearningCVE subfolder.
    """
    for root, dirs, files in os.walk(directory):
        for f in files:
            if f.endswith(".csv"):
                src = os.path.join(root, f)
                dst = os.path.join(directory, f)
                if src != dst:
                    shutil.move(src, dst)
                    print(f"   Moved: {f}")

    # Clean up empty subdirectories
    for root, dirs, files in os.walk(directory, topdown=False):
        for d in dirs:
            dir_path = os.path.join(root, d)
            if not os.listdir(dir_path):
                os.rmdir(dir_path)


def check_dataset() -> bool:
    """Check if dataset CSV files exist in the raw data directory."""
    if not os.path.exists(config.RAW_DATA_DIR):
        return False

    csv_files = [f for f in os.listdir(config.RAW_DATA_DIR) if f.endswith(".csv")]
    return len(csv_files) >= 1


def main():
    print("=" * 60)
    print("  CICIDS2017 Dataset Downloader")
    print("=" * 60)
    print()

    if check_dataset():
        csv_files = [f for f in os.listdir(config.RAW_DATA_DIR) if f.endswith(".csv")]
        print(f" Dataset already exists! Found {len(csv_files)} CSV files in:")
        print(f"   {config.RAW_DATA_DIR}")
        for f in csv_files:
            size_mb = os.path.getsize(os.path.join(config.RAW_DATA_DIR, f)) / (1024 * 1024)
            print(f"    {f} ({size_mb:.1f} MB)")
        return

    os.makedirs(config.RAW_DATA_DIR, exist_ok=True)

    # Try Kaggle API first
    print("Attempting Kaggle API download...")
    if download_from_kaggle():
        extract_nested_csvs(config.RAW_DATA_DIR)
        return

    # Provide manual instructions
    print()
    print("=" * 60)
    print("  MANUAL DOWNLOAD INSTRUCTIONS")
    print("=" * 60)
    print()
    print("Please download the CICIDS2017 dataset manually:")
    print()
    print("  Option 1  Kaggle (Recommended):")
    print("    1. Go to: https://www.kaggle.com/datasets/cicdataset/cicids2017")
    print("    2. Click 'Download' (you may need a Kaggle account)")
    print("    3. Extract the ZIP file")
    print(f"    4. Place all CSV files in: {config.RAW_DATA_DIR}")
    print()
    print("  Option 2  UNB Official:")
    print("    1. Go to: https://www.unb.ca/cic/datasets/ids-2017.html")
    print("    2. Download 'MachineLearningCSV.zip'")
    print("    3. Extract and place CSVs in the same directory")
    print()
    print(f"  Target directory: {config.RAW_DATA_DIR}")
    print()


if __name__ == "__main__":
    main()
