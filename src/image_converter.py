"""
Image Converter  Convert network flow feature vectors to RGB images using OpenCV.

Algorithm:
  1. Take 78 normalized feature values (uint8, 0255)
  2. Pad to 81 values (99 grid)
  3. Split into 3 groups of 27  reshape to 3(39)  R, G, B channels
  4. Stack into 993 RGB image
  5. Resize to 224224 using OpenCV bicubic interpolation
  6. Save as PNG in class-labeled directories
"""
import os
import cv2
import numpy as np
from tqdm import tqdm
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def flow_to_image(
    feature_vector: np.ndarray,
    base_size: int = None,
    target_size: tuple = None,
) -> np.ndarray:
    """
    Convert a single flow's feature vector to an RGB image.

    Parameters
    ----------
    feature_vector : np.ndarray
        1D array of normalized feature values (uint8, 0255).
    base_size : int
        Base image dimension (default: 9 for 99).
    target_size : tuple
        Target resize dimensions (default: (224, 224)).

    Returns
    -------
    np.ndarray
        RGB image of shape (target_size[0], target_size[1], 3), uint8.
    """
    if base_size is None:
        base_size = config.IMAGE_BASE_SIZE
    if target_size is None:
        target_size = config.IMAGE_TARGET_SIZE

    total_pixels = base_size * base_size  # 81
    num_features = len(feature_vector)

    # Pad to fill the grid
    if num_features < total_pixels:
        padded = np.zeros(total_pixels, dtype=np.uint8)
        padded[:num_features] = feature_vector.astype(np.uint8)
    else:
        padded = feature_vector[:total_pixels].astype(np.uint8)

    # Split into 3 channels (27 values each for 99)
    pixels_per_channel = total_pixels // 3  # 27

    # Distribute features across channels
    channel_r = padded[0:pixels_per_channel]
    channel_g = padded[pixels_per_channel : 2 * pixels_per_channel]
    channel_b = padded[2 * pixels_per_channel : 3 * pixels_per_channel]

    # Reshape each to a partial grid and tile to fill base_size  base_size
    # 27  39  pad/tile to 99
    r = np.zeros((base_size, base_size), dtype=np.uint8)
    g = np.zeros((base_size, base_size), dtype=np.uint8)
    b = np.zeros((base_size, base_size), dtype=np.uint8)

    # Fill row by row
    for i in range(base_size):
        for j in range(base_size):
            idx = i * base_size + j
            if idx < pixels_per_channel:
                r[i, j] = channel_r[idx]
            if idx < pixels_per_channel:
                g[i, j] = channel_g[idx] if idx < len(channel_g) else 0
            if idx < pixels_per_channel:
                b[i, j] = channel_b[idx] if idx < len(channel_b) else 0

    # Stack channels to form RGB image
    img = np.stack([r, g, b], axis=-1)

    # Resize to target size using bicubic interpolation
    img_resized = cv2.resize(img, target_size, interpolation=cv2.INTER_CUBIC)

    return img_resized


def flow_to_colormap_image(
    feature_vector: np.ndarray,
    base_size: int = None,
    target_size: tuple = None,
    colormap: int = cv2.COLORMAP_JET,
) -> np.ndarray:
    """
    Convert a flow to a colormap-enhanced image for visualization.

    Creates a grayscale image from features, then applies a colormap.
    """
    if base_size is None:
        base_size = config.IMAGE_BASE_SIZE
    if target_size is None:
        target_size = config.IMAGE_TARGET_SIZE

    total_pixels = base_size * base_size

    # Pad
    padded = np.zeros(total_pixels, dtype=np.uint8)
    n = min(len(feature_vector), total_pixels)
    padded[:n] = feature_vector[:n].astype(np.uint8)

    # Reshape to 2D grayscale
    gray = padded.reshape(base_size, base_size)

    # Resize
    gray_resized = cv2.resize(gray, target_size, interpolation=cv2.INTER_CUBIC)

    # Apply colormap
    color_img = cv2.applyColorMap(gray_resized, colormap)

    # Convert BGR to RGB (OpenCV uses BGR)
    color_img = cv2.cvtColor(color_img, cv2.COLOR_BGR2RGB)

    return color_img


def save_images_batch(
    features: np.ndarray,
    labels: np.ndarray,
    output_dir: str,
    prefix: str = "",
) -> dict:
    """
    Convert and save a batch of flow vectors as images into class-labeled directories.

    Parameters
    ----------
    features : np.ndarray
        Feature matrix (N, F), uint8 normalized.
    labels : np.ndarray
        Label array (N,).
    output_dir : str
        Base output directory (e.g., data/images/train).
    prefix : str
        Filename prefix for uniqueness.

    Returns
    -------
    dict
        Summary with counts per class.
    """
    summary = {}

    # Create class directories
    for class_name in config.CLASS_NAMES:
        class_dir = os.path.join(output_dir, class_name)
        os.makedirs(class_dir, exist_ok=True)

    # Track per-class index for filenames
    class_counters = {c: 0 for c in config.CLASS_NAMES}

    print(f"\n  Converting {len(features):,} flows to images  {output_dir}")

    for i in tqdm(range(len(features)), desc="Generating images"):
        label = labels[i]
        if label not in config.CLASS_NAMES:
            continue

        img = flow_to_image(features[i])
        idx = class_counters[label]
        filename = f"{prefix}{label}_{idx:06d}.png"
        filepath = os.path.join(output_dir, label, filename)

        # OpenCV saves in BGR, but our image is already RGB  convert
        img_bgr = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        cv2.imwrite(filepath, img_bgr)

        class_counters[label] += 1

    summary = {k: v for k, v in class_counters.items() if v > 0}
    print(f"   * Generated images: {sum(summary.values()):,} total")
    for cls, count in summary.items():
        print(f"      {cls:.<20s} {count:>6,}")

    return summary


def generate_all_images(preprocessed_data: dict) -> dict:
    """
    Generate train and test image sets from preprocessed data.

    Parameters
    ----------
    preprocessed_data : dict
        Output from preprocessor.preprocess_pipeline().

    Returns
    -------
    dict with train_summary and test_summary.
    """
    train_summary = save_images_batch(
        preprocessed_data["X_train"],
        preprocessed_data["y_train"],
        config.TRAIN_IMAGE_DIR,
        prefix="train_",
    )

    test_summary = save_images_batch(
        preprocessed_data["X_test"],
        preprocessed_data["y_test"],
        config.TEST_IMAGE_DIR,
        prefix="test_",
    )

    return {"train": train_summary, "test": test_summary}


def load_sample_images(image_dir: str, n_per_class: int = 5) -> dict:
    """
    Load a few sample images per class for visualization.

    Returns
    -------
    dict
        {class_name: [list of (filepath, image_array)]}
    """
    samples = {}
    for class_name in config.CLASS_NAMES:
        class_dir = os.path.join(image_dir, class_name)
        if not os.path.exists(class_dir):
            continue

        files = sorted(os.listdir(class_dir))[:n_per_class]
        images = []
        for f in files:
            fp = os.path.join(class_dir, f)
            img = cv2.imread(fp)
            if img is not None:
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                images.append((fp, img))
        if images:
            samples[class_name] = images

    return samples
