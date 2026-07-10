"""
Page 1: Data Explorer — Interactive exploration of the CICIDS2017 dataset.

Features:
  - Dataset loading with progress indicators
  - Attack class distribution visualization
  - Feature distribution plots
  - Correlation heatmap
  - Statistical summary table
  - Data sample browser
"""
import streamlit as st
import os
import sys
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from src.data_loader import load_and_clean

# ─── Page Config ─────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Data Explorer | NetVision",
    page_icon="📊",
    layout="wide",
)

# ─── Custom CSS ──────────────────────────────────────────────────────────────────
# ─── Custom CSS ──────────────────────────────────────────────────────────────────
from src.ui_theme import load_custom_css
load_custom_css()


# ─── Header ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="page-header">
    <h2>📊 Data Explorer</h2>
    <p>Interactive exploration of the CICIDS2017 network traffic dataset</p>
</div>
""", unsafe_allow_html=True)


# ─── Load Dataset ────────────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_dataset():
    """Load and cache the processed dataset."""
    return load_and_clean()


# Check if dataset exists
csv_exists = os.path.exists(config.RAW_DATA_DIR) and any(
    f.endswith(".csv") for f in os.listdir(config.RAW_DATA_DIR)
) if os.path.exists(config.RAW_DATA_DIR) else False

if not csv_exists and not os.path.exists(config.PROCESSED_CSV_PATH):
    st.warning("Dataset not found! Please upload the CICIDS2017 CSV files or download them manually.")
    
    uploaded_files = st.file_uploader(
        "Upload CSV files here", 
        type="csv", 
        accept_multiple_files=True
    )
    
    if uploaded_files:
        os.makedirs(config.RAW_DATA_DIR, exist_ok=True)
        for f in uploaded_files:
            file_path = os.path.join(config.RAW_DATA_DIR, f.name)
            with open(file_path, "wb") as out_f:
                out_f.write(f.getbuffer())
        st.success(f"Successfully uploaded {len(uploaded_files)} file(s)! Reloading...")
        st.rerun()
        
    st.info(f"Alternatively, place CSV files in: `{config.RAW_DATA_DIR}` or run: `python scripts/download_dataset.py`")
    st.stop()

# Load data
with st.spinner("🔄 Loading CICIDS2017 dataset..."):
    try:
        df = load_dataset()
    except Exception as e:
        st.error(f"Error loading dataset: {e}")
        st.stop()

# ─── Overview Metrics ────────────────────────────────────────────────────────────
st.markdown("### 📋 Dataset Overview")

feature_cols = [c for c in df.columns if c != config.LABEL_COLUMN]
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Total Rows", f"{len(df):,}")
with col2:
    st.metric("Features", len(feature_cols))
with col3:
    st.metric("Attack Classes", df[config.LABEL_COLUMN].nunique())
with col4:
    benign_pct = (df[config.LABEL_COLUMN] == "Benign").sum() / len(df) * 100
    st.metric("Benign Traffic", f"{benign_pct:.1f}%")
with col5:
    st.metric("Attack Traffic", f"{100 - benign_pct:.1f}%")

st.markdown("---")

# ─── Attack Distribution ────────────────────────────────────────────────────────
st.markdown("### 🎯 Attack Class Distribution")

label_counts = df[config.LABEL_COLUMN].value_counts().reset_index()
label_counts.columns = ["Attack Type", "Count"]
label_counts["Percentage"] = (label_counts["Count"] / label_counts["Count"].sum() * 100).round(2)

col1, col2 = st.columns([1, 1])

with col1:
    # Bar chart
    colors = [config.CLASS_COLORS.get(c, "#60A5FA") for c in label_counts["Attack Type"]]
    fig_bar = go.Figure(
        data=[
            go.Bar(
                x=label_counts["Attack Type"],
                y=label_counts["Count"],
                marker_color=colors,
                text=label_counts["Count"].apply(lambda x: f"{x:,}"),
                textposition="auto",
                textfont=dict(color="white", size=11),
            )
        ]
    )
    fig_bar.update_layout(
        title="Samples per Attack Category",
        xaxis_title="Attack Type",
        yaxis_title="Number of Samples",
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
        height=400,
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with col2:
    # Pie chart
    fig_pie = go.Figure(
        data=[
            go.Pie(
                labels=label_counts["Attack Type"],
                values=label_counts["Count"],
                hole=0.45,
                marker=dict(colors=colors),
                textinfo="label+percent",
                textfont=dict(size=11),
            )
        ]
    )
    fig_pie.update_layout(
        title="Attack Distribution (%)",
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
        height=400,
        showlegend=False,
    )
    st.plotly_chart(fig_pie, use_container_width=True)

# Distribution table
st.dataframe(
    label_counts.style.format({"Count": "{:,}", "Percentage": "{:.2f}%"}),
    use_container_width=True,
    hide_index=True,
)

st.markdown("---")

# ─── Feature Distribution ───────────────────────────────────────────────────────
st.markdown("### 📈 Feature Distributions")

col1, col2 = st.columns([1, 3])

with col1:
    selected_feature = st.selectbox(
        "Select Feature",
        feature_cols,
        index=0,
    )
    chart_type = st.radio("Chart Type", ["Histogram", "Box Plot", "Violin"], index=0)
    log_scale = st.checkbox("Log Scale", value=False)
    per_class = st.checkbox("Split by Attack Type", value=True)

with col2:
    if chart_type == "Histogram":
        if per_class:
            fig = px.histogram(
                df,
                x=selected_feature,
                color=config.LABEL_COLUMN,
                nbins=50,
                color_discrete_map=config.CLASS_COLORS,
                barmode="overlay",
                opacity=0.7,
            )
        else:
            fig = px.histogram(df, x=selected_feature, nbins=50, color_discrete_sequence=["#00D4AA"])

    elif chart_type == "Box Plot":
        if per_class:
            fig = px.box(
                df,
                x=config.LABEL_COLUMN,
                y=selected_feature,
                color=config.LABEL_COLUMN,
                color_discrete_map=config.CLASS_COLORS,
            )
        else:
            fig = px.box(df, y=selected_feature, color_discrete_sequence=["#00D4AA"])

    else:  # Violin
        if per_class:
            fig = px.violin(
                df,
                x=config.LABEL_COLUMN,
                y=selected_feature,
                color=config.LABEL_COLUMN,
                color_discrete_map=config.CLASS_COLORS,
                box=True,
            )
        else:
            fig = px.violin(df, y=selected_feature, color_discrete_sequence=["#00D4AA"], box=True)

    if log_scale:
        fig.update_yaxes(type="log")

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
        height=450,
        showlegend=per_class,
    )
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# ─── Correlation Heatmap ────────────────────────────────────────────────────────
st.markdown("### 🔥 Feature Correlation Heatmap")

top_n = st.slider("Number of Top Features", min_value=5, max_value=30, value=15)

# Compute correlations for top features (by variance)
top_features = df[feature_cols].var().nlargest(top_n).index.tolist()
corr_matrix = df[top_features].corr()

fig_corr = go.Figure(
    data=go.Heatmap(
        z=corr_matrix.values,
        x=corr_matrix.columns,
        y=corr_matrix.columns,
        colorscale="RdBu_r",
        zmid=0,
        text=np.round(corr_matrix.values, 2),
        texttemplate="%{text}",
        textfont=dict(size=9),
    )
)

fig_corr.update_layout(
    title=f"Correlation Matrix (Top {top_n} Features by Variance)",
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#e0e0e0"),
    height=600,
    width=800,
)
st.plotly_chart(fig_corr, use_container_width=True)

st.markdown("---")

# ─── Statistical Summary ────────────────────────────────────────────────────────
st.markdown("### 📐 Statistical Summary")

stats = df[feature_cols].describe().T
stats["variance"] = df[feature_cols].var()
stats = stats.round(4)

st.dataframe(stats, use_container_width=True, height=400)

st.markdown("---")

# ─── Data Browser ────────────────────────────────────────────────────────────────
st.markdown("### 🔎 Data Sample Browser")

col1, col2 = st.columns([1, 3])

with col1:
    filter_class = st.selectbox(
        "Filter by Attack Type",
        ["All"] + config.CLASS_NAMES,
    )
    sample_size = st.number_input("Rows to Display", min_value=5, max_value=500, value=20)

with col2:
    if filter_class == "All":
        display_df = df.head(sample_size)
    else:
        display_df = df[df[config.LABEL_COLUMN] == filter_class].head(sample_size)

    st.dataframe(display_df, use_container_width=True, height=400)
    st.caption(f"Showing {len(display_df)} of {len(df):,} rows")
