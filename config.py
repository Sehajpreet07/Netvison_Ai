"""
Global Configuration for DenseNet-Based Network Attack Classification Platform
"""
import os

# ─── Project Paths ──────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
RAW_DATA_DIR = os.path.join(DATA_DIR, "raw")
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, "processed")
IMAGE_DIR = os.path.join(DATA_DIR, "images")
TRAIN_IMAGE_DIR = os.path.join(IMAGE_DIR, "train")
TEST_IMAGE_DIR = os.path.join(IMAGE_DIR, "test")
MODEL_DIR = os.path.join(BASE_DIR, "models")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# Create directories if they don't exist
for d in [RAW_DATA_DIR, PROCESSED_DATA_DIR, TRAIN_IMAGE_DIR, TEST_IMAGE_DIR, MODEL_DIR, ASSETS_DIR]:
    os.makedirs(d, exist_ok=True)

# ─── Dataset Configuration ──────────────────────────────────────────────────────
# CSV files in the CICIDS2017 dataset
CSV_FILES = [
    "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv",
    "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv",
    "Friday-WorkingHours-Morning.pcap_ISCX.csv",
    "Monday-WorkingHours.pcap_ISCX.csv",
    "Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv",
    "Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv",
    "Tuesday-WorkingHours.pcap_ISCX.csv",
    "Wednesday-workingHours.pcap_ISCX.csv",
]

# Columns to drop (identifiers, not features)
DROP_COLUMNS = [
    "Flow ID",
    "Source IP",
    "Src IP",
    "Destination IP",
    "Dst IP",
    "Source Port",
    "Src Port",
    "Destination Port",
    "Dst Port",
    "Timestamp",
    "Protocol",
]

# ─── Label Mapping (15 fine-grained → 8 consolidated categories) ────────────────
LABEL_COLUMN = "Label"

LABEL_MAP = {
    "BENIGN": "Benign",
    "DoS Hulk": "DoS",
    "DoS GoldenEye": "DoS",
    "DoS slowloris": "DoS",
    "DoS Slowhttptest": "DoS",
    "Heartbleed": "DoS",
    "DDoS": "DoS",
    "PortScan": "PortScan",
    "FTP-Patator": "Brute Force",
    "SSH-Patator": "Brute Force",
    "Web Attack \x96 Brute Force": "Web Attack",
    "Web Attack \x96 XSS": "Web Attack",
    "Web Attack \x96 Sql Injection": "Web Attack",
    "Web Attack – Brute Force": "Web Attack",
    "Web Attack – XSS": "Web Attack",
    "Web Attack – Sql Injection": "Web Attack",
    "Bot": "Botnet",
    # Names used in the 56k-row public sample
    "DoS": "DoS",
    "BruteForce": "Brute Force",
    "WebAttack": "Web Attack",
    "Infiltration": "Infiltration",
}

# Ordered class names for consistent indexing
CLASS_NAMES = [
    "Benign",
    "DoS",
    "PortScan",
    "Brute Force",
    "Web Attack",
    "Botnet",
    "Infiltration",
]

NUM_CLASSES = len(CLASS_NAMES)

# Class colors for visualization (vibrant, distinguishable palette)
CLASS_COLORS = {
    "Benign": "#00D4AA",
    "DoS": "#FF6B6B",
    "DDoS": "#FF8E53",
    "PortScan": "#A78BFA",
    "Brute Force": "#F472B6",
    "Web Attack": "#FBBF24",
    "Botnet": "#60A5FA",
    "Infiltration": "#34D399",
}

# ─── Image Generation Configuration ─────────────────────────────────────────────
NUM_FEATURES = 78            # Number of numeric features after cleaning
IMAGE_BASE_SIZE = 9          # 9×9 base image (81 pixels ≥ 78 features)
IMAGE_CHANNELS = 3           # RGB channels
IMAGE_TARGET_SIZE = (224, 224)  # DenseNet121 input size
IMAGE_TOTAL_PIXELS = IMAGE_BASE_SIZE * IMAGE_BASE_SIZE  # 81

# ─── Sampling Configuration ─────────────────────────────────────────────────────
MAX_SAMPLES_PER_CLASS = 1500
TEST_SIZE = 0.2
RANDOM_STATE = 42

# ─── Model Hyperparameters ───────────────────────────────────────────────────────
BATCH_SIZE = 32
EPOCHS = 30
LEARNING_RATE = 0.0001
DROPOUT_RATE_1 = 0.5
DROPOUT_RATE_2 = 0.3
DENSE_UNITS_1 = 256
DENSE_UNITS_2 = 128
FINE_TUNE_LAYERS = 50  # Number of layers to unfreeze for fine-tuning

# ─── Model Paths ─────────────────────────────────────────────────────────────────
MODEL_SAVE_PATH = os.path.join(MODEL_DIR, "densenet121_cicids.h5")
SCALER_SAVE_PATH = os.path.join(PROCESSED_DATA_DIR, "scaler.pkl")
FEATURE_LIST_PATH = os.path.join(PROCESSED_DATA_DIR, "feature_list.pkl")
HISTORY_SAVE_PATH = os.path.join(MODEL_DIR, "training_history.pkl")
SAMPLE_FLOWS_PATH = os.path.join(PROCESSED_DATA_DIR, "sample_flows.csv")
PROCESSED_CSV_PATH = os.path.join(PROCESSED_DATA_DIR, "cicids2017_processed.csv")

# ─── Streamlit Theme ─────────────────────────────────────────────────────────────
STREAMLIT_PAGE_TITLE = "NetVision AI — Network Attack Classification"
STREAMLIT_PAGE_ICON = "🛡️"
STREAMLIT_LAYOUT = "wide"
