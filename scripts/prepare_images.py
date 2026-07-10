"""
Prepare Images  Full pipeline to convert CICIDS2017 CSVs to flow images.

Usage:
    python scripts/prepare_images.py
    python scripts/prepare_images.py --sample-size 500
"""
import os
import sys
import argparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from src.data_loader import load_and_clean
from src.preprocessor import preprocess_pipeline
from src.image_converter import generate_all_images


def main():
    parser = argparse.ArgumentParser(description="Prepare flow images from CICIDS2017 dataset")
    parser.add_argument(
        "--sample-size",
        type=int,
        default=config.MAX_SAMPLES_PER_CLASS,
        help=f"Max samples per class (default: {config.MAX_SAMPLES_PER_CLASS})",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Force reload from raw CSVs (ignore cache)",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("  CICIDS2017 Flow-to-Image Converter")
    print("=" * 60)
    print()

    # Step 1: Load and clean data
    print("" * 40)
    print("  Step 1/3: Loading & Cleaning Data")
    print("" * 40)
    df = load_and_clean(use_cache=not args.no_cache)

    # Step 2: Preprocess (normalize, balance, split)
    print()
    print("" * 40)
    print("  Step 2/3: Preprocessing & Balancing")
    print("" * 40)
    preprocessed = preprocess_pipeline(df, max_per_class=args.sample_size)

    # Step 3: Generate images
    print()
    print("" * 40)
    print("  Step 3/3: Generating Flow Images")
    print("" * 40)
    summary = generate_all_images(preprocessed)

    # Summary
    print()
    print("=" * 60)
    print("  [SUCCESS] Pipeline Complete!")
    print("=" * 60)
    print(f"  Train images: {sum(summary['train'].values()):,}")
    print(f"  Test images:  {sum(summary['test'].values()):,}")
    print(f"  Output dir:   {config.IMAGE_DIR}")
    print()


if __name__ == "__main__":
    main()
