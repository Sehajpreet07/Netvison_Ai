import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# Theme Colors
BG_COLOR = RGBColor(15, 23, 42)          # Deep Slate
CARD_BG_COLOR = RGBColor(30, 41, 59)     # Slate card
BORDER_COLOR = RGBColor(71, 85, 105)      # Slate border
TEXT_WHITE = RGBColor(241, 245, 249)     # White text
TEXT_MUTED = RGBColor(148, 163, 184)     # Gray text

ACCENT_TEAL = RGBColor(0, 212, 170)      # Teal (Success / Primary)
ACCENT_BLUE = RGBColor(96, 165, 250)      # Blue (Info / Neutral)
ACCENT_RED = RGBColor(239, 68, 68)        # Red (Threat)

def create_dark_slide(prs):
    """Creates a blank slide with a solid dark slate background shape."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    # Full screen rectangle for background
    rect = slide.shapes.add_shape(
        1,  # MSO_SHAPE.RECTANGLE = 1
        0, 0, prs.slide_width, prs.slide_height
    )
    rect.fill.solid()
    rect.fill.fore_color.rgb = BG_COLOR
    rect.line.color.rgb = BG_COLOR
    return slide

def add_slide_header(slide, title, category=None):
    """Adds a standardized slide header with category tag and title."""
    if category:
        txBox_cat = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.3))
        tf_cat = txBox_cat.text_frame
        tf_cat.word_wrap = True
        tf_cat.margin_left = tf_cat.margin_top = tf_cat.margin_right = tf_cat.margin_bottom = 0
        p_cat = tf_cat.paragraphs[0]
        p_cat.text = category.upper()
        p_cat.font.name = "Trebuchet MS"
        p_cat.font.size = Pt(11)
        p_cat.font.bold = True
        p_cat.font.color.rgb = ACCENT_TEAL
        p_cat.space_after = Pt(0)
    
    txBox_title = slide.shapes.add_textbox(Inches(0.8), Inches(0.65) if category else Inches(0.4), Inches(11.7), Inches(0.7))
    tf_title = txBox_title.text_frame
    tf_title.word_wrap = True
    tf_title.margin_left = tf_title.margin_top = tf_title.margin_right = tf_title.margin_bottom = 0
    p_title = tf_title.paragraphs[0]
    p_title.text = title
    p_title.font.name = "Trebuchet MS"
    p_title.font.size = Pt(26)
    p_title.font.bold = True
    p_title.font.color.rgb = TEXT_WHITE
    p_title.space_after = Pt(0)

def add_card(slide, left, top, width, height, title, content_lines, accent_color=None):
    """Draws a card component filled with structured lines of text."""
    card = slide.shapes.add_shape(1, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG_COLOR
    if accent_color:
        card.line.color.rgb = accent_color
        card.line.width = Pt(1.5)
    else:
        card.line.color.rgb = BORDER_COLOR
        card.line.width = Pt(1)
        
    tf = card.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.3)
    tf.margin_top = Inches(0.3)
    tf.margin_right = Inches(0.3)
    tf.margin_bottom = Inches(0.3)
    
    p_title = tf.paragraphs[0]
    p_title.text = title
    p_title.font.name = "Trebuchet MS"
    p_title.font.size = Pt(15)
    p_title.font.bold = True
    p_title.font.color.rgb = accent_color if accent_color else TEXT_WHITE
    p_title.space_after = Pt(10)
    
    for line in content_lines:
        p = tf.add_paragraph()
        p.text = line
        p.font.name = "Calibri"
        p.font.size = Pt(11.5)
        p.font.color.rgb = RGBColor(203, 213, 225)
        p.space_after = Pt(5)

def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # ─── SLIDE 1: Title Slide ──────────────────────────────────────────────
    slide1 = create_dark_slide(prs)
    
    # Large Decorative Logo Box
    logo_box = slide1.shapes.add_shape(1, Inches(0.8), Inches(1.8), Inches(11.733), Inches(4.5))
    logo_box.fill.solid()
    logo_box.fill.fore_color.rgb = CARD_BG_COLOR
    logo_box.line.color.rgb = ACCENT_TEAL
    logo_box.line.width = Pt(2.5)
    
    tf_title = logo_box.text_frame
    tf_title.word_wrap = True
    tf_title.margin_left = Inches(0.6)
    tf_title.margin_right = Inches(0.6)
    tf_title.margin_top = Inches(0.6)
    
    p_icon = tf_title.paragraphs[0]
    p_icon.text = "🛡️ NetVision AI"
    p_icon.alignment = PP_ALIGN.LEFT
    p_icon.font.name = "Trebuchet MS"
    p_icon.font.size = Pt(44)
    p_icon.font.bold = True
    p_icon.font.color.rgb = ACCENT_TEAL
    p_icon.space_after = Pt(10)
    
    p_sub = tf_title.add_paragraph()
    p_sub.text = "DenseNet-Based Network Attack Visualization & Classification Platform"
    p_sub.alignment = PP_ALIGN.LEFT
    p_sub.font.name = "Calibri"
    p_sub.font.size = Pt(18)
    p_sub.font.color.rgb = TEXT_WHITE
    p_sub.space_after = Pt(36)
    
    p_team = tf_title.add_paragraph()
    p_team.text = "Amity University Punjab • Project Presentation & Viva"
    p_team.alignment = PP_ALIGN.LEFT
    p_team.font.name = "Calibri"
    p_team.font.size = Pt(14)
    p_team.font.bold = True
    p_team.font.color.rgb = ACCENT_BLUE
    p_team.space_after = Pt(6)
    
    p_authors = tf_title.add_paragraph()
    p_authors.text = "Developed by: Sehajpreet Singh, Kunal Goyal, Akshat, Abhishek Chauhan, Gurkirit Singh"
    p_authors.alignment = PP_ALIGN.LEFT
    p_authors.font.name = "Calibri"
    p_authors.font.size = Pt(13)
    p_authors.font.color.rgb = TEXT_MUTED
    
    # ─── SLIDE 2: Motivation & Background ────────────────────────────────
    slide2 = create_dark_slide(prs)
    add_slide_header(slide2, "Why Network Intrusion Detection Needs Innovation", "Introduction")
    
    add_card(
        slide2, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "💥 The Crisis of Cybersecurity",
        [
            "• Digital Transformation: Enterprise networks handle billions of complex data streams daily.",
            "• Exploding Attack Vector: Cyber criminals deploy highly evolved, non-linear, zero-day threat protocols.",
            "• Massive Log Volumes: Looking at millions of raw packet rows in spreadsheets to find bad actors is practically impossible.",
            "• Crucial Need: Security operations centers (SOC) need visual, high-speed, and intuitive threat detection systems."
        ],
        ACCENT_RED
    )
    
    add_card(
        slide2, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "🎯 Our Vision: Image-Based Classification",
        [
            "• Cognitive Visuals: Humans process visual shapes and colors 60,000 times faster than flat lists of numeric statistics.",
            "• Computer Vision Integration: Harness state-of-the-art CNNs (DenseNet121) developed for autonomous driving to secure IT networks.",
            "• Patterns as Art: Convert statistical traffic logs into RGB image matrices to reveal complex feature interactions.",
            "• Interactive Dashboards: Combine deep learning prediction outputs with live, animated map dashboards."
        ],
        ACCENT_TEAL
    )
    
    # ─── SLIDE 3: 1. Problem Statement ────────────────────────────────────
    slide3 = create_dark_slide(prs)
    add_slide_header(slide3, "Limitations of Traditional IDS & Flat ML Models", "1. Problem Statement")
    
    add_card(
        slide3, Inches(0.8), Inches(1.8), Inches(3.6), Inches(4.5),
        "❌ Rule-Based Matching",
        [
            "• Traditional firewalls check traffic against database signatures.",
            "• Incapable of detecting zero-day vulnerabilities.",
            "• Easily bypassed by minor packet modifications."
        ],
        ACCENT_RED
    )
    
    add_card(
        slide3, Inches(4.8), Inches(1.8), Inches(3.6), Inches(4.5),
        "❌ Tabular ML Models",
        [
            "• Linear classifiers analyze features in isolated columns.",
            "• Misses the spatial and multidimensional relationships.",
            "• Susceptible to feature correlations issues."
        ],
        ACCENT_RED
    )
    
    add_card(
        slide3, Inches(8.8), Inches(1.8), Inches(3.733), Inches(4.5),
        "✅ The NetVision Breakthrough",
        [
            "• Converts feature vectors into structured 9x9 grid blocks.",
            "• Stacks channels to map color patterns.",
            "• Uses deep neural layers to classify visual patterns instantly."
        ],
        ACCENT_TEAL
    )
    
    # ─── SLIDE 4: Problem Statement (Layman's Terms) ─────────────────────
    slide4 = create_dark_slide(prs)
    add_slide_header(slide4, "The Visual Analogy: Translating Traffic to Art", "1. Problem Statement")
    
    add_card(
        slide4, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "🔍 Traditional Security (The Spreadsheet)",
        [
            "• A security guard sits in front of a giant telephone directory containing millions of phone numbers.",
            "• He must search through lines of digits to identify a secret hidden message.",
            "• It is exhausting, dry, and highly prone to human error.",
            "• The context of inter-packet timings and sizes is lost."
        ]
    )
    
    add_card(
        slide4, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "🎨 NetVision AI (The Digital Painting)",
        [
            "• We translate those numbers into a structured color painting.",
            "• A normal web-search looks like a smooth, calm blue pattern.",
            "• A brute-force attack looks like a loud, red-orange grid.",
            "• Pretrained computer vision models (DenseNet121) easily 'see' these graphical differences with high accuracy."
        ],
        ACCENT_TEAL
    )
    
    # ─── SLIDE 5: 2. Technologies Identified ─────────────────────────────
    slide5 = create_dark_slide(prs)
    add_slide_header(slide5, "The Integrated System Tech Stack", "2. Technologies Identified")
    
    add_card(
        slide5, Inches(0.8), Inches(1.8), Inches(3.6), Inches(4.5),
        "🧠 Deep Learning",
        [
            "• TensorFlow / Keras: Building, compiling, and validating DenseNet121.",
            "• OpenCV (cv2): Dynamic flow feature padding and bicubic image interpolation.",
            "• Scikit-Learn: Normalization and splits."
        ]
    )
    
    add_card(
        slide5, Inches(4.8), Inches(1.8), Inches(3.6), Inches(4.5),
        "⚙️ Backend & API",
        [
            "• FastAPI: Async endpoint for real-time predictions.",
            "• Uvicorn: High-speed ASGI server.",
            "• Streamlit: Developer dashboard for exploration and training."
        ],
        ACCENT_BLUE
    )
    
    add_card(
        slide5, Inches(8.8), Inches(1.8), Inches(3.733), Inches(4.5),
        "💻 Web Frontend",
        [
            "• React.js & Vite: Fast single-page application framework.",
            "• Tailwind CSS: Custom styled layouts.",
            "• Recharts & D3: Live metrics and pulsing map."
        ]
    )
    
    # ─── SLIDE 6: 3. End-to-End Pipeline & Workflow ──────────────────────
    slide6 = create_dark_slide(prs)
    add_slide_header(slide6, "Visual System Pipeline Workflow", "3. Methodology/Workflow")
    
    # Flow Diagram Cards (Horizontal flow)
    add_card(
        slide6, Inches(0.8), Inches(1.8), Inches(2.7), Inches(4.5),
        "1. Ingestion",
        [
            "• Raw traffic logs (PCAP) parsed into 78 numerical features.",
            "• Cleans values and removes identifiers."
        ]
    )
    
    add_card(
        slide6, Inches(3.8), Inches(1.8), Inches(2.7), Inches(4.5),
        "2. Normalization",
        [
            "• Scales values to [0, 255] using MinMaxScaler.",
            "• Pads feature list to a size of 81."
        ]
    )
    
    add_card(
        slide6, Inches(6.8), Inches(1.8), Inches(2.7), Inches(4.5),
        "3. Flow-to-Image",
        [
            "• Stacks channels to build 9x9 RGB.",
            "• Scales to 224x224 using bicubic interpolation."
        ],
        ACCENT_TEAL
    )
    
    add_card(
        slide6, Inches(9.8), Inches(1.8), Inches(2.733), Inches(4.5),
        "4. Inference & UI",
        [
            "• DenseNet121 classifies into 8 attack types.",
            "• Streams results to live maps."
        ]
    )
    
    # ─── SLIDE 7: 3. Preprocessing Workflow ──────────────────────────────
    slide7 = create_dark_slide(prs)
    add_slide_header(slide7, "Detailed Data Preprocessing Flow", "3. Methodology/Workflow")
    
    add_card(
        slide7, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "🛠️ Data Cleaning & Normalization",
        [
            "1. Feature Isolation: Dropping non-statistical columns (IP, ports, timestamp) to prevent overfitting.",
            "2. Handling NaNs: Replacing infinite values and nulls with column medians.",
            "3. Range Scaling: MinMaxScaler mapping all values into standard range of [0, 255].",
            "4. Vector Structuring: Features scaled to match raw pixel intensity parameters."
        ]
    )
    
    add_card(
        slide7, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "⚖️ Class Balancing & Splits",
        [
            "1. Capping Threshold: Stratified sampling limits major classes (e.g. Benign, DoS) to prevent model bias.",
            "2. Training Ratio: 80% split for training, 20% for testing.",
            "3. Seed Sync: Fixed random seed (42) to ensure consistent splits during training iterations."
        ]
    )
    
    # ─── SLIDE 8: 4. Image Conversion Algorithm ──────────────────────────
    slide8 = create_dark_slide(prs)
    add_slide_header(slide8, "Converting Numerical Logs to RGB Matrices", "4. Models & Architecture")
    
    add_card(
        slide8, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "📐 Dimensional Structuring",
        [
            "• Feature Padding: 78 flow features padded with 3 zeros to reach 81 (a perfect 9x9 square).",
            "• Channel Splitting: The 81-length vector is divided into three equal sub-vectors of 27 values.",
            "• Red Channel: Holds features 0 to 26.",
            "• Green Channel: Holds features 27 to 53.",
            "• Blue Channel: Holds features 54 to 80.",
            "• Channel Stacking: Combined to create a 9x9x3 RGB pixel matrix."
        ],
        ACCENT_TEAL
    )
    
    add_card(
        slide8, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "🔬 Grid Splitting Logic",
        [
            "• Position Mapping: Each statistical feature maps to a fixed coordinate inside the grid.",
            "• Multi-Channel Context: Color distributions change based on attack characteristics.",
            "• Spatial Closeness: Adjacent pixels represent related flow features (e.g., forward and backward sizes), allowing the CNN to capture correlation paths."
        ]
    )
    
    # ─── SLIDE 9: 4. The Power of Interpolation ──────────────────────────
    slide9 = create_dark_slide(prs)
    add_slide_header(slide9, "Bicubic Interpolation with OpenCV", "4. Models & Architecture")
    
    add_card(
        slide9, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "🔍 The Need for Resizing",
        [
            "• Input Requirement: Standard DenseNet121 requires a 224x224x3 image size.",
            "• Problem: Directly resizing a tiny 9x9 matrix creates sharp blocky pixel artifacts.",
            "• Solution: OpenCV's Bicubic Interpolation.",
            "• Result: Reconstructs a smooth, continuous pattern by calculating the values of pixels across a 4x4 coordinate neighborhood."
        ]
    )
    
    add_card(
        slide9, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "💎 Visual Features for CNNs",
        [
            "• Soft Gradient Generation: Converts simple numbers into visual flow paths and patterns.",
            "• Feature Amplification: Highlights interactions between metrics like packet lengths and headers.",
            "• Contrast Preservation: Maintains clear separation of background normal traffic patterns from attack structures."
        ],
        ACCENT_TEAL
    )
    
    # ─── SLIDE 10: 4. Deep Learning Model Selection ──────────────────────
    slide10 = create_dark_slide(prs)
    add_slide_header(slide10, "DenseNet121: Core Visual Network", "4. Models & Architecture")
    
    add_card(
        slide10, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "🔗 Dense Connectivity Architecture",
        [
            "• Cross-Layer Links: Each layer receives inputs from all preceding layers and passes its own features to subsequent layers.",
            "• Mathematical Flow: x_l = H_l([x_0, x_1, ..., x_{l-1}]).",
            "• Parameter Efficiency: Fewer parameters required than ResNet because feature maps are reused, avoiding duplicate calculations."
        ],
        ACCENT_BLUE
    )
    
    add_card(
        slide10, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "🛡️ Benefits for Cybersecurity",
        [
            "• Vanishing Gradient Fix: Solved via direct pathways from front to back layers.",
            "• Deep Feature Propagation: Preserves abstract flow structures even in late neural stages.",
            "• Transfer Learning: Uses ImageNet pre-trained weights to capture edge and contrast representations instantly."
        ],
        ACCENT_TEAL
    )
    
    # ─── SLIDE 11: 4. Model Architecture & Custom Head ───────────────────
    slide11 = create_dark_slide(prs)
    add_slide_header(slide11, "Custom Network Topology Design", "4. Models & Architecture")
    
    add_card(
        slide11, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "🏗️ Custom Classification Head",
        [
            "1. Base Model: Pre-trained DenseNet121 (ImageNet weights, top classification layer removed).",
            "2. Global Average Pooling (GAP): Flattening spatial dimensions to a 1D vector.",
            "3. Batch Normalization: Regularizes layer activations to speed up learning.",
            "4. Dense Layer 1: 256 units with ReLU activation.",
            "5. Dropout Layer 1 (0.5): Prevents overfitting during training.",
            "6. Dense Layer 2: 128 units with ReLU activation.",
            "7. Dropout Layer 2 (0.3): Secondary regularizer.",
            "8. Softmax Output: 8 classes representing attack probability map."
        ]
    )
    
    add_card(
        slide11, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "🎛️ Layer Freezing Strategy",
        [
            "• Stage 1 (Warmup): Freezing all base model weights. Training only the classification head for 10 epochs.",
            "• Stage 2 (Fine-Tuning): Unfreezing the top 50 convolutional layers of DenseNet121 with a tiny learning rate (0.0001) for 20 epochs.",
            "• Result: Maximizes model specialization for flow images while retaining feature extraction patterns."
        ],
        ACCENT_TEAL
    )
    
    # ─── SLIDE 12: 4. Training Process & Parameters ──────────────────────
    slide12 = create_dark_slide(prs)
    add_slide_header(slide12, "Model Training Configuration & Hyperparameters", "4. Models & Architecture")
    
    add_card(
        slide12, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "⚙️ Hyperparameter Summary",
        [
            "• Loss Function: Categorical Crossentropy.",
            "• Base Learning Rate: 0.0001.",
            "• Batch Size: 32.",
            "• Optimizer: Adam.",
            "• Training Epochs: 30."
        ],
        ACCENT_BLUE
    )
    
    add_card(
        slide12, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "🛡️ Callbacks & Optimization",
        [
            "• ModelCheckpoint: Saves the best model checkpoint based on minimum Validation Loss.",
            "• EarlyStopping: Terminates training if validation loss does not improve for 5 consecutive epochs.",
            "• ReduceLROnPlateau: Halves learning rate if validation accuracy plateaus for 3 epochs."
        ],
        ACCENT_TEAL
    )
    
    # ─── SLIDE 13: 5. Dataset Used ────────────────────────────────────────
    slide13 = create_dark_slide(prs)
    add_slide_header(slide13, "CICIDS2017: Comprehensive Intrusion Dataset", "5. Dataset Used")
    
    add_card(
        slide13, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "🌐 Capture Details & Structure",
        [
            "• Provider: Canadian Institute for Cybersecurity (UNB).",
            "• Scope: 5 days of captured network traffic protocols.",
            "• Normal Background Traffic: Legitimate user behavior (HTTP, HTTPS, FTP, SSH).",
            "• Combined Attacks: Emulates real threat scenarios."
        ]
    )
    
    add_card(
        slide13, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "🎯 Dataset Selection Rationale",
        [
            "• Real-world Relevance: Modern protocols compared to older benchmark datasets (like KDD99).",
            "• Complete Traffic Captures: Includes full packet details (PCAPs) and feature extractions.",
            "• Standardized Benchmarking: Widely used in modern machine learning academic evaluations."
        ],
        ACCENT_TEAL
    )
    
    # ─── SLIDE 14: 6. Dimensions and Source ──────────────────────────────
    slide14 = create_dark_slide(prs)
    add_slide_header(slide14, "Dataset Dimensions & Imbalance Management", "6. Source & Dimensions")
    
    add_card(
        slide14, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "📊 Raw Scale & Features",
        [
            "• Dataset Size: Over 2.8 million flow records.",
            "• CSV Count: 8 traffic capture days.",
            "• Original Features: 78 statistical dimensions.",
            "• High Imbalance: Benign traffic represents ~80% of raw data."
        ]
    )
    
    add_card(
        slide14, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "⚖️ Class Balancing Strategy",
        [
            "• Stratified Capping: Caps majority classes (e.g. Benign, DoS Hulk) to a maximum of 6,000 samples.",
            "• Minority Representation: Keeps minority classes (e.g. Web Attack, Botnet) to maximize diversity.",
            "• Dataset Split: 80% Train (48,000 images), 20% Test (12,000 images)."
        ],
        ACCENT_TEAL
    )
    
    # ─── SLIDE 15: 6. Attack Class Consolidation ──────────────────────────
    slide15 = create_dark_slide(prs)
    add_slide_header(slide15, "Attack Class Consolidation Mapping", "6. Source & Dimensions")
    
    add_card(
        slide15, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "🔀 Label Mapping (15 to 8 Classes)",
        [
            "• Normal Traffic ➔ Benign",
            "• DDoS ➔ DDoS",
            "• PortScan ➔ PortScan",
            "• Hulk, GoldenEye, Slowloris, Slowhttptest, Heartbleed ➔ DoS",
            "• FTP-Patator, SSH-Patator ➔ Brute Force",
            "• Web Brute Force, XSS, SQL Injection ➔ Web Attack",
            "• Bot ➔ Botnet",
            "• Infiltration ➔ Infiltration"
        ],
        ACCENT_BLUE
    )
    
    add_card(
        slide15, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "📈 Impact of Consolidation",
        [
            "• Model Stability: Improves convergence.",
            "• Relevancy: Groups attacks by functional categories.",
            "• Visual Separation: Helps keep different types of attacks separated in visual analysis."
        ],
        ACCENT_TEAL
    )
    
    # ─── SLIDE 16: 7. Streamlit Admin Console ──────────────────────────────
    slide16 = create_dark_slide(prs)
    add_slide_header(slide16, "Streamlit Developer Console Functions", "7. Working & Features")
    
    add_card(
        slide16, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "🛠️ Pipeline Control Panel",
        [
            "• Data Explorer: Browse the raw datasets, check features, and view statistics.",
            "• Image Prep Tool: Automates features scaling and outputs PNG images.",
            "• Model Training Panel: Allows developers to start training and configure parameters directly."
        ]
    )
    
    add_card(
        slide16, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "📈 Interactive Evaluation Visuals",
        [
            "• Live Training Curves: Plotly line graphs updated after each epoch.",
            "• Interactive Matrices: Hoverable confusion matrix with counts and percentages.",
            "• ROC Curves: Interactive One-vs-Rest visualizer."
        ],
        ACCENT_TEAL
    )
    
    # ─── SLIDE 17: 7. React Live Dashboard ────────────────────────────────
    slide17 = create_dark_slide(prs)
    add_slide_header(slide17, "React & FastAPI Operation Interface", "7. Working & Features")
    
    add_card(
        slide17, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "🛡️ Real-Time Monitoring",
        [
            "• Active Connections: Displays threat alerts dynamically.",
            "• Live Request Rates: Interactive area charts.",
            "• Threat Distribution Chart: Categorized pie chart."
        ]
    )
    
    add_card(
        slide17, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "🔮 Prediction Interface",
        [
            "• Upload CSV: Supports batch predictions of network logs.",
            "• Preset Templates: Test attack types instantly.",
            "• Gauge UI: Displays model confidence score."
        ],
        ACCENT_TEAL
    )
    
    # ─── SLIDE 18: 7. Model Explainability via Grad-CAM ──────────────────
    slide18 = create_dark_slide(prs)
    add_slide_header(slide18, "Inside the AI Mind: Explainability (Grad-CAM)", "7. Working & Features")
    
    add_card(
        slide18, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "💡 Explainable AI (XAI) in Cyber",
        [
            "• The Black Box Problem: Deep neural networks classify threats, but do not explain *why*.",
            "• Grad-CAM: Gradient-weighted Class Activation Mapping.",
            "• Method: Tracks back gradients of the output class to the final convolutional layer of DenseNet121."
        ]
    )
    
    add_card(
        slide18, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "🗺️ Heatmap Interpretations",
        [
            "• Red Hotspots: Highlights features that triggered classification.",
            "• Timing Features: Highlights inter-arrival time grids for DoS attacks.",
            "• Size Features: Highlights packet length grids for DDoS attacks."
        ],
        ACCENT_TEAL
    )
    
    # ─── SLIDE 19: 7. Adversarial Evasion Simulator ──────────────────────
    slide19 = create_dark_slide(prs)
    add_slide_header(slide19, "Adversarial Evasion Simulation & Robustness", "7. Working & Features")
    
    add_card(
        slide19, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "🥷 Attacker Evasion Tactics",
        [
            "• Packet Mutation: Attackers modify parameters to evade traditional firewalls.",
            "• Adversarial Attack Simulation: We simulate evasion by introducing controlled noise.",
            "• Evasion Intensity: Adjustable intensity slider (0% to 100% noise) in the dashboard."
        ]
    )
    
    add_card(
        slide19, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "🛡️ Defense Analysis",
        [
            "• Robustness: The model detects mutations at low noise thresholds.",
            "• Visual Pattern Integrity: Bicubic interpolation smooths out noise, maintaining core visual characteristics."
        ],
        ACCENT_TEAL
    )
    
    # ─── SLIDE 20: 8. Individual Team Contributions ──────────────────────
    slide20 = create_dark_slide(prs)
    add_slide_header(slide20, "Team Roles & Key Work Segments", "8. Team Contributions")
    
    # Five Columns (Cards) for 5 members
    add_card(
        slide20, Inches(0.8), Inches(1.8), Inches(2.2), Inches(4.5),
        "Sehajpreet Singh",
        [
            "Role: Project Lead",
            "• Designed the system architecture.",
            "• Integrated backend, UI, and ML pipelines."
        ],
        ACCENT_TEAL
    )
    
    add_card(
        slide20, Inches(3.2), Inches(1.8), Inches(2.2), Inches(4.5),
        "Kunal Goyal",
        [
            "Role: Frontend Dev",
            "• Developed React interface.",
            "• Programmed live traffic charts and animated maps."
        ]
    )
    
    add_card(
        slide20, Inches(5.6), Inches(1.8), Inches(2.2), Inches(4.5),
        "Akshat",
        [
            "Role: ML Engineer",
            "• Handled data preprocessing.",
            "• Managed model training and fine-tuning."
        ]
    )
    
    add_card(
        slide20, Inches(8.0), Inches(1.8), Inches(2.2), Inches(4.5),
        "Abhishek Chauhan",
        [
            "Role: Backend Dev",
            "• Programmed FastAPI.",
            "• Built real-time prediction endpoints."
        ]
    )
    
    add_card(
        slide20, Inches(10.4), Inches(1.8), Inches(2.133), Inches(4.5),
        "Gurkirit Singh",
        [
            "Role: QA Tester",
            "• Designed validation test scenarios.",
            "• Audited model outputs."
        ]
    )
    
    # ─── SLIDE 21: 9. Future Scope ────────────────────────────────────────
    slide21 = create_dark_slide(prs)
    add_slide_header(slide21, "Future Scope & Technical Enhancements", "9. Future Scope")
    
    add_card(
        slide21, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "🔥 Kernel-Level Mitigation (eBPF)",
        [
            "• Zero-Copy Packet Drop: Integrates Python inference engine with eBPF/XDP inside the Linux kernel.",
            "• Instant Defense: Drops malicious packets at the network card level, before they reach user space."
        ],
        ACCENT_BLUE
    )
    
    add_card(
        slide21, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "🤖 Online Learning & LLM Alerts",
        [
            "• Incremental Updates: Fine-tunes weights in real-time as new network signatures appear.",
            "• GenAI Explainers: Uses LLM with RAG to output human-readable mitigation steps when threats are detected."
        ],
        ACCENT_TEAL
    )
    
    # ─── SLIDE 22: 10. Conclusion ────────────────────────────────────────
    slide22 = create_dark_slide(prs)
    add_slide_header(slide22, "Project Summary & Viva Q&A Session", "10. Conclusion")
    
    add_card(
        slide22, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.5),
        "📝 Key Accomplishments",
        [
            "• Visual Innovation: Converted tabular network logs into images.",
            "• Deep Learning Performance: DenseNet121 handles complex network traffic features with high accuracy.",
            "• Full-Stack Platform: Unified administrative dashboard and live network map."
        ]
    )
    
    add_card(
        slide22, Inches(6.933), Inches(1.8), Inches(5.6), Inches(4.5),
        "❓ Open Floor for Q&A",
        [
            "• Thank you for your time!",
            "• Ready to discuss:",
            "  - Network flow image mapping",
            "  - DenseNet architecture choices",
            "  - Real-time packet prediction capabilities"
        ],
        ACCENT_TEAL
    )
    
    # Save the presentation
    output_filename = "NetVision_AI_Presentation.pptx"
    prs.save(output_filename)
    print(f"Presentation saved successfully as '{output_filename}'!")

if __name__ == "__main__":
    main()
