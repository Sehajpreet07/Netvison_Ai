"""
Page 2: Flow Visualization — Convert network flows to images and visualize patterns.

Features:
  - Flow-to-image conversion pipeline
  - Image gallery per attack class
  - Side-by-side comparison
  - Colormap visualization
  - Feature-to-pixel mapping explanation
"""
import streamlit as st
import os
import sys
import numpy as np
import cv2
import pandas as pd
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from src.data_loader import load_and_clean
from src.preprocessor import preprocess_pipeline, normalize_features, balance_classes, save_preprocessing_artifacts
from src.image_converter import (
    flow_to_image,
    flow_to_colormap_image,
    save_images_batch,
    load_sample_images,
)

# ─── Page Config ─────────────────────────────────────────────────────────────────
st.set_page_config(page_title="Flow Visualization | NetVision", page_icon="🖼️", layout="wide")

from src.ui_theme import load_custom_css
load_custom_css()

st.markdown("""
<div class="page-header">
    <h2>🖼️ Flow-to-Image Visualization</h2>
    <p>Transform network flow feature vectors into RGB images for DenseNet121 classification</p>
</div>
""", unsafe_allow_html=True)

# ─── Pipeline Explanation ────────────────────────────────────────────────────────
with st.expander("📖 How Flow-to-Image Conversion Works", expanded=False):
    st.markdown("""
    ### Conversion Algorithm

    Each network flow in the CICIDS2017 dataset has **78 numerical features** (packet lengths, durations, flag counts, etc.).
    To feed this data into DenseNet121 (a CNN designed for images), we convert each flow into an RGB image:

    | Step | Description |
    |------|-------------|
    | **1. Normalize** | Scale all 78 features to the range [0, 255] using MinMax normalization |
    | **2. Pad** | Pad the 78-value vector to 81 values (9×9 grid requires 81 pixels) |
    | **3. Split Channels** | Divide 81 values into 3 groups of 27 → Red, Green, Blue channels |
    | **4. Reshape** | Reshape each 27-value group into a partial 9×9 grid |
    | **5. Stack** | Stack R, G, B channels → 9×9×3 RGB image |
    | **6. Resize** | Upscale to 224×224 using OpenCV bicubic interpolation |

    Different attack types produce **visually distinct patterns** because they have different feature distributions
    (e.g., DoS attacks have high packet rates, while port scans have many short flows).
    """)


# ─── Sidebar Controls ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🖼️ Visualization Controls")
    st.markdown("---")

    action = st.radio(
        "Action",
        ["View Existing Images", "Generate New Images", "Single Flow Preview"],
        index=0,
    )

    if action == "Generate New Images":
        max_samples = st.slider("Max Samples per Class", 100, 6000, 2000, 100)
        generate_btn = st.button("🚀 Generate Images", type="primary", use_container_width=True)
    elif action == "Single Flow Preview":
        colormap_options = {
            "RGB (Default)": None,
            "Jet": cv2.COLORMAP_JET,
            "Hot": cv2.COLORMAP_HOT,
            "Viridis": cv2.COLORMAP_VIRIDIS,
            "Inferno": cv2.COLORMAP_INFERNO,
            "Plasma": cv2.COLORMAP_PLASMA,
        }
        selected_colormap = st.selectbox("Colormap", list(colormap_options.keys()))


# ─── View Existing Images ───────────────────────────────────────────────────────
if action == "View Existing Images":
    st.markdown("### 📁 Generated Image Gallery")

    images_exist = (
        os.path.exists(config.TRAIN_IMAGE_DIR)
        and os.listdir(config.TRAIN_IMAGE_DIR)
    )

    if not images_exist:
        st.warning(
            "No images generated yet! Use the sidebar to **Generate New Images** first, "
            "or run: `python scripts/prepare_images.py`"
        )
        st.stop()

    # Load samples
    n_samples = st.slider("Images per Class", 3, 20, 8)
    samples = load_sample_images(config.TRAIN_IMAGE_DIR, n_per_class=n_samples)

    if not samples:
        st.warning("No images found in the training directory.")
        st.stop()

    # Count totals
    total_images = 0
    for cls in os.listdir(config.TRAIN_IMAGE_DIR):
        cls_dir = os.path.join(config.TRAIN_IMAGE_DIR, cls)
        if os.path.isdir(cls_dir):
            total_images += len(os.listdir(cls_dir))

    st.info(f"📊 Total training images: **{total_images:,}** across **{len(samples)}** classes")

    # Display gallery per class
    for class_name, image_list in samples.items():
        color = config.CLASS_COLORS.get(class_name, "#60A5FA")
        st.markdown(f"""
        <div style="
            border-left: 4px solid {color};
            padding-left: 1rem;
            margin: 1rem 0 0.5rem;
        ">
            <span style="color: {color}; font-weight: 700; font-size: 1.1rem;">
                {class_name}
            </span>
            <span style="color: #94a3b8; font-size: 0.85rem; margin-left: 0.5rem;">
                ({len(image_list)} samples shown)
            </span>
        </div>
        """, unsafe_allow_html=True)

        cols = st.columns(min(len(image_list), 8))
        for idx, (fp, img) in enumerate(image_list):
            with cols[idx % len(cols)]:
                st.image(img, caption=f"#{idx+1}", use_container_width=True)

    st.markdown("---")

    # Side-by-side comparison
    st.markdown("### 🔄 Side-by-Side Comparison")
    col1, col2 = st.columns(2)

    available_classes = list(samples.keys())
    with col1:
        class_a = st.selectbox("Class A", available_classes, index=0)
    with col2:
        class_b = st.selectbox("Class B", available_classes, index=min(1, len(available_classes) - 1))

    if class_a in samples and class_b in samples:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**{class_a}**")
            if samples[class_a]:
                st.image(samples[class_a][0][1], use_container_width=True)
        with col2:
            st.markdown(f"**{class_b}**")
            if samples[class_b]:
                st.image(samples[class_b][0][1], use_container_width=True)


# ─── Generate New Images ────────────────────────────────────────────────────────
elif action == "Generate New Images":
    st.markdown("### 🔧 Image Generation Pipeline")

    if "generate_btn" not in dir() or not generate_btn:
        st.info(
            "Configure the **max samples per class** in the sidebar and click **Generate Images**. "
            "This will:\n"
            "1. Load the processed dataset\n"
            "2. Normalize features to [0-255]\n"
            "3. Balance classes via stratified sampling\n"
            "4. Convert each flow to a 224×224 RGB image\n"
            "5. Save to train/test directories"
        )
    else:
        progress = st.progress(0, text="Loading dataset...")

        try:
            # Step 1: Load data
            df = load_and_clean()
            progress.progress(20, text="Normalizing features...")

            # Step 2: Normalize
            features, labels, scaler, feature_cols = normalize_features(df)
            progress.progress(35, text="Balancing classes...")

            # Step 3: Balance
            features_bal, labels_bal = balance_classes(features, labels, max_samples)
            progress.progress(45, text="Splitting train/test...")

            # Step 4: Split
            from sklearn.model_selection import train_test_split
            X_train, X_test, y_train, y_test = train_test_split(
                features_bal, labels_bal,
                test_size=config.TEST_SIZE,
                random_state=config.RANDOM_STATE,
                stratify=labels_bal,
            )

            # Save preprocessing artifacts
            save_preprocessing_artifacts(scaler, feature_cols)

            progress.progress(50, text="Generating training images...")

            # Step 5: Generate train images
            train_summary = save_images_batch(X_train, y_train, config.TRAIN_IMAGE_DIR, prefix="train_")
            progress.progress(80, text="Generating test images...")

            # Step 6: Generate test images
            test_summary = save_images_batch(X_test, y_test, config.TEST_IMAGE_DIR, prefix="test_")
            progress.progress(100, text="✅ Complete!")

            st.success(
                f"✅ **Image generation complete!**\n\n"
                f"- Training images: **{sum(train_summary.values()):,}**\n"
                f"- Test images: **{sum(test_summary.values()):,}**\n"
                f"- Output: `{config.IMAGE_DIR}`"
            )

            # Show summary
            summary_df = pd.DataFrame({
                "Class": list(train_summary.keys()),
                "Train": list(train_summary.values()),
                "Test": [test_summary.get(k, 0) for k in train_summary.keys()],
            })
            summary_df["Total"] = summary_df["Train"] + summary_df["Test"]
            st.dataframe(summary_df, use_container_width=True, hide_index=True)

        except Exception as e:
            st.error(f"❌ Error during image generation: {e}")
            st.exception(e)


# ─── Single Flow Preview ────────────────────────────────────────────────────────
elif action == "Single Flow Preview":
    st.markdown("### 🔬 Single Flow → Image Preview")

    st.info("Enter feature values to see how a network flow is converted to an image.")

    # Generate random sample or let user input
    col1, col2 = st.columns([1, 2])

    with col1:
        num_features = st.number_input("Number of Features", min_value=10, max_value=100, value=78)
        if st.button("🎲 Generate Random Flow", use_container_width=True):
            random_features = np.random.randint(0, 256, size=num_features).astype(np.uint8)
            st.session_state["preview_features"] = random_features

        # Also allow loading from dataset
        if os.path.exists(config.PROCESSED_CSV_PATH):
            if st.button("📂 Load from Dataset", use_container_width=True):
                df = pd.read_csv(config.PROCESSED_CSV_PATH, nrows=100)
                feature_cols = [c for c in df.columns if c != config.LABEL_COLUMN]
                random_row = df.sample(1)
                features = random_row[feature_cols].values[0]
                # Quick normalize to [0, 255]
                from sklearn.preprocessing import MinMaxScaler
                scaler = MinMaxScaler(feature_range=(0, 255))
                features_norm = scaler.fit_transform(features.reshape(1, -1))[0]
                features_norm = np.clip(features_norm, 0, 255).astype(np.uint8)
                st.session_state["preview_features"] = features_norm
                st.session_state["preview_label"] = random_row[config.LABEL_COLUMN].values[0]

    with col2:
        if "preview_features" in st.session_state:
            features = st.session_state["preview_features"]
            label = st.session_state.get("preview_label", "Unknown")

            st.markdown(f"**Label:** `{label}` | **Features:** {len(features)} values")

            # Generate images
            img_rgb = flow_to_image(features)
            cmap = colormap_options.get(selected_colormap)

            if cmap is not None:
                img_cmap = flow_to_colormap_image(features, colormap=cmap)
            else:
                img_cmap = None

            # Display
            sub_cols = st.columns(3 if img_cmap is not None else 2)

            # Show base 9×9
            base_img = np.zeros((9, 9, 3), dtype=np.uint8)
            padded = np.zeros(81, dtype=np.uint8)
            n = min(len(features), 81)
            padded[:n] = features[:n]
            for ch in range(3):
                for i in range(9):
                    for j in range(9):
                        idx = i * 9 + j
                        if idx < 27:
                            base_img[i, j, ch] = padded[ch * 27 + idx] if (ch * 27 + idx) < 81 else 0

            base_pil = Image.fromarray(base_img).resize((224, 224), Image.NEAREST)

            with sub_cols[0]:
                st.markdown("**Base 9×9 (Nearest)**")
                st.image(np.array(base_pil), use_container_width=True)

            with sub_cols[1]:
                st.markdown("**224×224 RGB (Bicubic)**")
                st.image(img_rgb, use_container_width=True)

            if img_cmap is not None:
                with sub_cols[2]:
                    st.markdown(f"**{selected_colormap} Colormap**")
                    st.image(img_cmap, use_container_width=True)

            # Show raw values
            with st.expander("📋 Raw Feature Values"):
                st.code(str(features.tolist()))
        else:
            st.markdown(
                "*Click **Generate Random Flow** or **Load from Dataset** to preview an image conversion.*"
            )
