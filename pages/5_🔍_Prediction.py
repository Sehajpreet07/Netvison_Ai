"""
Page 5: Prediction — Real-time network attack classification.

Features:
  - Manual feature input form
  - CSV file upload for batch prediction
  - Prediction results with confidence gauge
  - Flow image preview
  - Prediction history
"""
import streamlit as st
import os
import sys
import numpy as np
import pandas as pd
import plotly.graph_objects as go

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config

# ─── Page Config ─────────────────────────────────────────────────────────────────
st.set_page_config(page_title="Prediction | NetVision", page_icon="🔍", layout="wide")

from src.ui_theme import load_custom_css
load_custom_css()

st.markdown("""
<div class="page-header">
    <h2>🔍 Live Attack Prediction</h2>
    <p>Classify network flows in real-time using the trained DenseNet121 model</p>
</div>
""", unsafe_allow_html=True)


# ─── Check Prerequisites ────────────────────────────────────────────────────────
model_exists = os.path.exists(config.MODEL_SAVE_PATH)
scaler_exists = os.path.exists(config.SCALER_SAVE_PATH)

if not model_exists:
    st.warning(
        "⚠️ **No trained model found!** Train the model first in **🧠 Model Training**."
    )
    st.stop()

if not scaler_exists:
    st.warning(
        "⚠️ **Preprocessing artifacts missing!** Generate images first in **🖼️ Visualization**."
    )
    st.stop()


# ─── Load Predictor ─────────────────────────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def get_predictor():
    from src.predictor import AttackPredictor
    return AttackPredictor()


with st.spinner("🔄 Loading model and preprocessing artifacts..."):
    predictor = get_predictor()

if not predictor.is_ready():
    st.error("❌ Predictor not ready. Some artifacts may be missing.")
    st.stop()

st.success(f"✅ Model loaded — {len(predictor.feature_cols)} features | {config.NUM_CLASSES} classes")

# ─── Initialize prediction history ──────────────────────────────────────────────
if "prediction_history" not in st.session_state:
    st.session_state["prediction_history"] = []


# ─── Prediction Mode ────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["📝 Manual Input", "📁 CSV Upload", "📜 History"])


# ─── Tab 1: Manual Input ────────────────────────────────────────────────────────
with tab1:
    st.markdown("### Enter Network Flow Features")
    st.info(
        "Enter values for key network flow features below. "
        "Missing features will use default values (0)."
    )

    # Key features for manual input (most important ones)
    key_features = [
        ("Flow Duration", 0.0, "Duration of the flow in microseconds"),
        ("Total Fwd Packets", 0.0, "Total packets in forward direction"),
        ("Total Backward Packets", 0.0, "Total packets in backward direction"),
        ("Total Length of Fwd Packets", 0.0, "Total size of forward packets"),
        ("Total Length of Bwd Packets", 0.0, "Total size of backward packets"),
        ("Flow Bytes/s", 0.0, "Bytes per second in the flow"),
        ("Flow Packets/s", 0.0, "Packets per second in the flow"),
        ("Flow IAT Mean", 0.0, "Mean inter-arrival time"),
        ("Fwd Packet Length Mean", 0.0, "Mean forward packet length"),
        ("Bwd Packet Length Mean", 0.0, "Mean backward packet length"),
        ("Fwd Header Length", 0.0, "Total forward header length"),
        ("Bwd Header Length", 0.0, "Total backward header length"),
        ("Packet Length Mean", 0.0, "Mean packet length"),
        ("Packet Length Std", 0.0, "Std dev of packet length"),
        ("FIN Flag Count", 0.0, "Number of FIN flags"),
        ("SYN Flag Count", 0.0, "Number of SYN flags"),
        ("PSH Flag Count", 0.0, "Number of PSH flags"),
        ("ACK Flag Count", 0.0, "Number of ACK flags"),
    ]

    # Create input form
    col1, col2, col3 = st.columns(3)
    input_values = {}

    for i, (name, default, help_text) in enumerate(key_features):
        col = [col1, col2, col3][i % 3]
        with col:
            input_values[name] = st.number_input(
                name,
                value=default,
                help=help_text,
                format="%.2f",
                key=f"input_{name}",
            )

    # Quick presets
    st.markdown("#### ⚡ Quick Presets")
    st.caption("Each preset loads a real CICIDS2017 flow that the model did not see in training.")
    preset_col1, preset_col2, preset_col3, preset_col4 = st.columns(4)

    with preset_col1:
        if st.button("🟢 Normal Traffic", use_container_width=True):
            st.session_state["preset"] = "Benign"
    with preset_col2:
        if st.button("🔴 DoS Attack", use_container_width=True):
            st.session_state["preset"] = "DoS"
    with preset_col3:
        if st.button("🟣 Port Scan", use_container_width=True):
            st.session_state["preset"] = "PortScan"
    with preset_col4:
        if st.button("🩷 Brute Force", use_container_width=True):
            st.session_state["preset"] = "Brute Force"

    preset = st.session_state.get("preset")
    if preset:
        st.info(f"Using a sample flow labelled **{preset}**. The form values above are ignored.")
        if st.button("Use my own values instead"):
            st.session_state.pop("preset")
            st.rerun()

    # Adversarial Evasion Simulator
    st.markdown("#### 🥷 Adversarial Evasion Simulator")
    st.info("Simulate an attacker mutating their network packets to evade detection.")
    evasion_intensity = st.slider("Evasion Intensity (Noise %)", min_value=0, max_value=100, value=0, step=5)

    st.markdown("---")

    if st.button("🔮 Predict Attack Type", type="primary", use_container_width=True):
        with st.spinner("🔄 Processing..."):
            try:
                # Build original feature vector from inputs
                feature_vector = np.zeros(len(predictor.feature_cols))
                for name, value in input_values.items():
                    for idx, col_name in enumerate(predictor.feature_cols):
                        if name.lower().strip() == col_name.lower().strip():
                            feature_vector[idx] = value
                            break

                if preset:
                    flows = pd.read_csv(config.SAMPLE_FLOWS_PATH)
                    row = flows[flows[config.LABEL_COLUMN] == preset].sample(1).iloc[0]
                    feature_vector = row[predictor.feature_cols].to_numpy(dtype=float)

                # Predict original
                result = predictor.predict_single(feature_vector)
                
                # Predict evasive if intensity > 0
                if evasion_intensity > 0:
                    noise_factor = evasion_intensity / 100.0
                    # Apply random uniform noise proportional to the value
                    noise = np.random.uniform(-noise_factor, noise_factor, size=feature_vector.shape)
                    evasive_vector = feature_vector * (1 + noise)
                    # Clip to realistic non-negative values
                    evasive_vector = np.clip(evasive_vector, 0, None)
                    evasive_result = predictor.predict_single(evasive_vector)

                # Display result
                st.markdown("---")
                
                if evasion_intensity == 0:
                    col1, col2 = st.columns([1, 1])
                    with col1:
                        color = config.CLASS_COLORS.get(result["predicted_class"], "#60A5FA")
                        st.markdown(f"""
                        <div class="prediction-result">
                            <div class="pred-class" style="color: {color};">
                                {result['predicted_class']}
                            </div>
                            <div class="pred-confidence">
                                Confidence: {result['confidence']:.1%}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

                        fig = go.Figure(go.Indicator(
                            mode="gauge+number",
                            value=result["confidence"] * 100,
                            title={"text": "Confidence"},
                            number={"suffix": "%"},
                            gauge={
                                "axis": {"range": [0, 100]},
                                "bar": {"color": color},
                                "bgcolor": "rgba(0,0,0,0)",
                            },
                        ))
                        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#e0e0e0"), height=250)
                        st.plotly_chart(fig, use_container_width=True)
                        
                    with col2:
                        # Probability distribution
                        st.markdown("**Class Probabilities:**")
                        proba_df = pd.DataFrame(
                            list(result["probabilities"].items()),
                            columns=["Class", "Probability"],
                        ).sort_values("Probability", ascending=True)

                        colors = [config.CLASS_COLORS.get(c, "#60A5FA") for c in proba_df["Class"]]

                        fig_bar = go.Figure(go.Bar(
                            x=proba_df["Probability"],
                            y=proba_df["Class"],
                            orientation="h",
                            marker_color=colors,
                            text=proba_df["Probability"].apply(lambda x: f"{x:.3f}"),
                            textposition="auto",
                        ))
                        fig_bar.update_layout(
                            template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(color="#e0e0e0"), height=350, xaxis_title="Probability", margin=dict(l=0, r=0),
                        )
                        st.plotly_chart(fig_bar, use_container_width=True)
                        st.markdown("**Generated Flow Image:**")
                        st.image(result["image"], caption="224×224 RGB Flow Image", width=200)
                        
                else:
                    # Side by Side Comparison
                    col_orig, col_evade = st.columns(2)
                    
                    with col_orig:
                        st.markdown("##### 🛡️ Original Traffic")
                        color = config.CLASS_COLORS.get(result["predicted_class"], "#60A5FA")
                        st.markdown(f"""
                        <div class="prediction-result">
                            <div class="pred-class" style="color: {color};">
                                {result['predicted_class']}
                            </div>
                            <div class="pred-confidence">
                                Confidence: {result['confidence']:.1%}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        st.image(result["image"], caption="Original Image", width=150)
                        
                    with col_evade:
                        st.markdown(f"##### 🥷 Mutated Traffic ({evasion_intensity}% Noise)")
                        e_color = config.CLASS_COLORS.get(evasive_result["predicted_class"], "#FF6B6B")
                        st.markdown(f"""
                        <div class="prediction-result" style="border-color: {e_color};">
                            <div class="pred-class" style="color: {e_color};">
                                {evasive_result['predicted_class']}
                            </div>
                            <div class="pred-confidence">
                                Confidence: {evasive_result['confidence']:.1%}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        st.image(evasive_result["image"], caption="Evasive Image", width=150)
                        
                        if evasive_result['predicted_class'] == result['predicted_class']:
                            st.success("✅ **Prediction unchanged.** The added noise did not fool the model.")
                        else:
                            st.error(f"❌ **Evasion Successful!** Attack misclassified as {evasive_result['predicted_class']}.")

                # Save to history
                st.session_state["prediction_history"].append({
                    "Class": result["predicted_class"],
                    "Confidence": f"{result['confidence']:.1%}",
                    "Input": f"{preset} sample" if preset else "Manual values",
                })

            except Exception as e:
                st.error(f"❌ Prediction failed: {e}")
                st.exception(e)


# ─── Tab 2: CSV Upload ──────────────────────────────────────────────────────────
with tab2:
    st.markdown("### 📁 Batch Prediction from CSV")
    st.info(
        "Upload a CSV file with network flow features. "
        "The file should contain the same features as the CICIDS2017 dataset."
    )

    uploaded_file = st.file_uploader(
        "Upload CSV File",
        type=["csv"],
        help="Upload a CSV with network flow features",
    )

    if uploaded_file is not None:
        try:
            upload_df = pd.read_csv(uploaded_file)
            upload_df.columns = upload_df.columns.str.strip()

            st.markdown(f"**Uploaded:** {len(upload_df):,} rows, {len(upload_df.columns)} columns")
            st.dataframe(upload_df.head(10), use_container_width=True)

            if st.button("🔮 Run Batch Prediction", type="primary"):
                with st.spinner(f"🔄 Predicting {len(upload_df):,} flows..."):
                    try:
                        result_df = predictor.predict_batch(upload_df)

                        st.success(f"✅ Batch prediction complete for {len(result_df):,} flows!")

                        # Summary
                        pred_counts = result_df["Predicted_Class"].value_counts()

                        col1, col2 = st.columns([1, 1])

                        with col1:
                            st.markdown("#### Prediction Distribution")
                            colors = [config.CLASS_COLORS.get(c, "#60A5FA") for c in pred_counts.index]
                            fig = go.Figure(go.Pie(
                                labels=pred_counts.index,
                                values=pred_counts.values,
                                marker=dict(colors=colors),
                                hole=0.4,
                            ))
                            fig.update_layout(
                                template="plotly_dark",
                                paper_bgcolor="rgba(0,0,0,0)",
                                font=dict(color="#e0e0e0"),
                                height=350,
                            )
                            st.plotly_chart(fig, use_container_width=True)

                        with col2:
                            st.markdown("#### Prediction Summary")
                            summary = pred_counts.reset_index()
                            summary.columns = ["Attack Type", "Count"]
                            summary["Percentage"] = (summary["Count"] / summary["Count"].sum() * 100).round(1)
                            st.dataframe(summary, use_container_width=True, hide_index=True)

                        # Full results
                        st.markdown("#### Full Results")
                        st.dataframe(
                            result_df[["Predicted_Class", "Confidence"] + list(upload_df.columns[:5])],
                            use_container_width=True,
                            height=400,
                        )

                        # Download button
                        csv = result_df.to_csv(index=False)
                        st.download_button(
                            "📥 Download Results CSV",
                            csv,
                            "predictions.csv",
                            "text/csv",
                            use_container_width=True,
                        )

                    except Exception as e:
                        st.error(f"❌ Batch prediction failed: {e}")
                        st.exception(e)

        except Exception as e:
            st.error(f"❌ Failed to read CSV: {e}")


# ─── Tab 3: Prediction History ──────────────────────────────────────────────────
with tab3:
    st.markdown("### 📜 Prediction History")

    if st.session_state["prediction_history"]:
        history_df = pd.DataFrame(st.session_state["prediction_history"])
        st.dataframe(history_df, use_container_width=True, hide_index=True)

        if st.button("🗑️ Clear History"):
            st.session_state["prediction_history"] = []
            st.rerun()
    else:
        st.info("No predictions made yet. Use the **Manual Input** or **CSV Upload** tab to make predictions.")
