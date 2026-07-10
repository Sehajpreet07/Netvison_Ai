"""
NetVision — DenseNet-Based Network Attack Visualization & Classification Platform

Main Streamlit application entry point.
Provides project overview, dataset status, and navigation to sub-pages.
"""
import streamlit as st
import os
import sys
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config

# ─── Page Configuration ─────────────────────────────────────────────────────────
st.set_page_config(
    page_title=config.STREAMLIT_PAGE_TITLE,
    page_icon=config.STREAMLIT_PAGE_ICON,
    layout=config.STREAMLIT_LAYOUT,
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ──────────────────────────────────────────────────────────────────
from src.ui_theme import load_custom_css
load_custom_css()


# ─── Sidebar ─────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🛡️ NetVision")
    st.markdown("---")

    # Dataset status
    csv_exists = os.path.exists(config.RAW_DATA_DIR) and any(
        f.endswith(".csv") for f in os.listdir(config.RAW_DATA_DIR)
    ) if os.path.exists(config.RAW_DATA_DIR) else False

    processed_exists = os.path.exists(config.PROCESSED_CSV_PATH)
    images_exist = os.path.exists(config.TRAIN_IMAGE_DIR) and any(
        os.listdir(os.path.join(config.TRAIN_IMAGE_DIR, d))
        for d in os.listdir(config.TRAIN_IMAGE_DIR)
        if os.path.isdir(os.path.join(config.TRAIN_IMAGE_DIR, d))
    ) if os.path.exists(config.TRAIN_IMAGE_DIR) and os.listdir(config.TRAIN_IMAGE_DIR) else False

    model_exists = os.path.exists(config.MODEL_SAVE_PATH)

    st.markdown("#### System Status")
    st.markdown(
        f"{'✅' if csv_exists else '❌'} Raw Dataset {'Loaded' if csv_exists else 'Missing'}"
    )
    st.markdown(
        f"{'✅' if processed_exists else '❌'} Processed Data {'Ready' if processed_exists else 'Pending'}"
    )
    st.markdown(
        f"{'✅' if images_exist else '❌'} Flow Images {'Generated' if images_exist else 'Pending'}"
    )
    st.markdown(
        f"{'✅' if model_exists else '❌'} Trained Model {'Available' if model_exists else 'Pending'}"
    )

    st.markdown("---")
    st.markdown("#### Quick Links")
    st.page_link("pages/1_📊_Data_Explorer.py", label="📊 Data Explorer", icon="📊")
    st.page_link("pages/2_🖼️_Visualization.py", label="🖼️ Flow Visualization", icon="🖼️")
    st.page_link("pages/3_🧠_Model_Training.py", label="🧠 Model Training", icon="🧠")
    st.page_link("pages/4_📈_Evaluation.py", label="📈 Model Evaluation", icon="📈")
    st.page_link("pages/5_🔍_Prediction.py", label="🔍 Live Prediction", icon="🔍")

    st.markdown("---")
    st.caption("Built with DenseNet121 + TensorFlow")
    st.caption("Dataset: CICIDS2017")


# ─── Main Content ────────────────────────────────────────────────────────────────

# Header
st.markdown("""
<div class="main-header">
    <h1>🛡️ NetVision</h1>
    <p>DenseNet-Based Network Attack Visualization & Classification Platform</p>
</div>
""", unsafe_allow_html=True)

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# ─── Stats Row ───────────────────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)

# Count dataset info
num_csv = len([f for f in os.listdir(config.RAW_DATA_DIR) if f.endswith(".csv")]) if csv_exists else 0
num_classes = config.NUM_CLASSES

# Count images
total_train_images = 0
total_test_images = 0
if images_exist:
    for cls in os.listdir(config.TRAIN_IMAGE_DIR):
        cls_dir = os.path.join(config.TRAIN_IMAGE_DIR, cls)
        if os.path.isdir(cls_dir):
            total_train_images += len(os.listdir(cls_dir))
    for cls in os.listdir(config.TEST_IMAGE_DIR):
        cls_dir = os.path.join(config.TEST_IMAGE_DIR, cls)
        if os.path.isdir(cls_dir):
            total_test_images += len(os.listdir(cls_dir))

with col1:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-value">{num_csv}</div>
        <div class="stat-label">CSV Files Loaded</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-value">{num_classes}</div>
        <div class="stat-label">Attack Categories</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-value">{total_train_images + total_test_images:,}</div>
        <div class="stat-label">Flow Images Generated</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    model_status = "Trained" if model_exists else "Pending"
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-value">{'✅' if model_exists else '⏳'}</div>
        <div class="stat-label">Model Status: {model_status}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# ─── Architecture Pipeline ──────────────────────────────────────────────────────
st.markdown("""
<div class="arch-section">
    <div class="arch-title">🔄 End-to-End Pipeline Architecture</div>
    <div class="pipeline-step" style="border-color: #00D4AA;">
        <span class="step-number" style="color: #00D4AA;">01</span>
        <span class="step-text"><strong>Data Ingestion</strong> — Load CICIDS2017 CSV files (2.8M+ network flows across 8 traffic capture days)</span>
    </div>
    <div class="pipeline-step" style="border-color: #60A5FA;">
        <span class="step-number" style="color: #60A5FA;">02</span>
        <span class="step-text"><strong>Preprocessing</strong> — Clean, normalize 78 features to [0-255], balance 8 attack classes via stratified sampling</span>
    </div>
    <div class="pipeline-step" style="border-color: #A78BFA;">
        <span class="step-number" style="color: #A78BFA;">03</span>
        <span class="step-text"><strong>Flow-to-Image Conversion</strong> — Transform feature vectors into 9×9 RGB images, resize to 224×224 using OpenCV</span>
    </div>
    <div class="pipeline-step" style="border-color: #F472B6;">
        <span class="step-number" style="color: #F472B6;">04</span>
        <span class="step-text"><strong>DenseNet121 Classification</strong> — Transfer learning from ImageNet with custom classification head (256→128→8)</span>
    </div>
    <div class="pipeline-step" style="border-color: #FBBF24;">
        <span class="step-number" style="color: #FBBF24;">05</span>
        <span class="step-text"><strong>Evaluation & Prediction</strong> — Confusion matrix, ROC curves, Grad-CAM attention maps, live attack prediction</span>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# ─── Feature Cards ───────────────────────────────────────────────────────────────
st.markdown("### 🚀 Platform Features")
st.markdown("")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">📊</div>
        <div class="feature-title">Interactive Data Explorer</div>
        <div class="feature-desc">
            Browse the CICIDS2017 dataset with interactive filtering, feature distribution plots,
            correlation heatmaps, and comprehensive attack class statistics.
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">🖼️</div>
        <div class="feature-title">Flow-to-Image Visualization</div>
        <div class="feature-desc">
            Visualize how network flows are converted into RGB images using OpenCV.
            Compare image patterns across different attack categories with galleries.
        </div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">🧠</div>
        <div class="feature-title">DenseNet121 Training</div>
        <div class="feature-desc">
            Train the DenseNet121 model with transfer learning, data augmentation,
            and real-time loss/accuracy monitoring with customizable hyperparameters.
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("")
col4, col5, col6 = st.columns(3)

with col4:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">📈</div>
        <div class="feature-title">Comprehensive Evaluation</div>
        <div class="feature-desc">
            Interactive confusion matrices, ROC curves with AUC scores,
            per-class precision/recall/F1 metrics, and Grad-CAM attention visualizations.
        </div>
    </div>
    """, unsafe_allow_html=True)

with col5:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">🔍</div>
        <div class="feature-title">Live Attack Prediction</div>
        <div class="feature-desc">
            Upload network flow data or enter features manually for real-time
            attack classification with confidence gauges and image previews.
        </div>
    </div>
    """, unsafe_allow_html=True)

with col6:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">🎯</div>
        <div class="feature-title">8-Class Classification</div>
        <div class="feature-desc">
            Classifies traffic into Benign, DoS, DDoS, PortScan, Brute Force,
            Web Attack, Botnet, and Infiltration categories with high accuracy.
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# ─── Attack Categories ──────────────────────────────────────────────────────────
st.markdown("### 🎯 Attack Categories")
st.markdown("")

categories = {
    "Benign": ("Normal, legitimate network traffic", "🟢"),
    "DoS": ("Denial of Service — Hulk, GoldenEye, Slowloris, Slowhttptest, Heartbleed", "🔴"),
    "DDoS": ("Distributed Denial of Service attacks from multiple sources", "🟠"),
    "PortScan": ("Network reconnaissance scanning for open ports and services", "🟣"),
    "Brute Force": ("FTP and SSH password brute force attacks", "🩷"),
    "Web Attack": ("SQL Injection, XSS, and web-based brute force attacks", "🟡"),
    "Botnet": ("Bot-controlled malicious network traffic", "🔵"),
    "Infiltration": ("Stealthy network infiltration and data exfiltration", "🟢"),
}

cols = st.columns(4)
for i, (name, (desc, icon)) in enumerate(categories.items()):
    with cols[i % 4]:
        color = config.CLASS_COLORS.get(name, "#60A5FA")
        st.markdown(f"""
        <div style="
            background: linear-gradient(145deg, rgba(30, 41, 59, 0.6), rgba(15, 23, 42, 0.8));
            border: 1px solid {color}33;
            border-left: 4px solid {color};
            border-radius: 12px;
            padding: 1rem;
            margin-bottom: 0.8rem;
            min-height: 120px;
        ">
            <div style="font-size: 1.5rem; margin-bottom: 0.3rem;">{icon}</div>
            <div style="color: {color}; font-weight: 700; font-size: 0.95rem;">{name}</div>
            <div style="color: #94a3b8; font-size: 0.78rem; margin-top: 0.3rem; line-height: 1.4;">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# ─── Quickstart Pipeline ─────────────────────────────────────────────────────────────
st.markdown("### ⚡ Quickstart: End-to-End Pipeline")
st.markdown("")

# 1. Upload Data
st.markdown("#### 1️⃣ Upload Dataset")
if not csv_exists:
    st.info("Upload your CSV dataset to begin.")

uploaded_files = st.file_uploader(
    "Upload CICIDS2017 or custom CSV files here", 
    type="csv", 
    accept_multiple_files=True
)

if uploaded_files:
    os.makedirs(config.RAW_DATA_DIR, exist_ok=True)
    for f in uploaded_files:
        with open(os.path.join(config.RAW_DATA_DIR, f.name), "wb") as out_f:
            out_f.write(f.getbuffer())
    st.success(f"Successfully uploaded {len(uploaded_files)} file(s)! Reloading...")
    st.rerun()

if csv_exists:
    num_csv = len([f for f in os.listdir(config.RAW_DATA_DIR) if f.endswith(".csv")])
    st.success(f"✅ **Dataset Ready:** {num_csv} CSV files loaded in `data/raw/`")

st.markdown("<br>", unsafe_allow_html=True)

# 2. Visualize and Train
col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 2️⃣ Generate Flow Images")
    st.markdown("Convert tabular network flows into 224x224 RGB images.")
    if csv_exists:
        if st.button("🖼️ Go to Image Generation", use_container_width=True, type="primary"):
            st.switch_page("pages/2_🖼️_Visualization.py")
    else:
        st.warning("Upload a dataset first to generate images.")

with col2:
    st.markdown("#### 3️⃣ Train DenseNet121")
    st.markdown("Train the deep learning model on your generated flow images.")
    if images_exist:
        if st.button("🧠 Go to Model Training", use_container_width=True, type="primary"):
            st.switch_page("pages/3_🧠_Model_Training.py")
    else:
        st.warning("Generate flow images first to begin training.")

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# Footer
st.markdown("""
<div style="text-align: center; padding: 1rem; color: #64748b; font-size: 0.8rem;">
    <p>NetVision AI • DenseNet121 Network Attack Classification Platform</p>
    <p>CICIDS2017 Dataset • TensorFlow • OpenCV • Streamlit</p>
    <p style="margin-top: 0.5rem;">© 2025 — Academic Research Project</p>
</div>
""", unsafe_allow_html=True)
