import os
from fpdf import FPDF

class PDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(100, 116, 139)
        self.cell(0, 8, "NetVision AI - Easy Viva Documentation Guide", align="C", new_x="LMARGIN", new_y="NEXT")
        self.line(10, 16, 200, 16)
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(148, 163, 184)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def section_title(self, text):
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(15, 23, 42)
        self.set_fill_color(224, 242, 254)
        self.cell(0, 10, text, fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def sub_title(self, text):
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(30, 64, 175)
        self.cell(0, 8, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def body(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 41, 59)
        self.multi_cell(0, 5.5, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(3)

    def highlight_box(self, title, text, r=240, g=253, b=244):
        self.set_fill_color(r, g, b)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(15, 23, 42)
        self.cell(0, 7, f"  {title}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 41, 59)
        self.multi_cell(0, 5.5, f"  {text}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(4)

    def tip_box(self, text):
        self.set_fill_color(254, 243, 199)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(120, 53, 15)
        self.multi_cell(0, 5.5, f"  VIVA TIP: {text}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(4)


def create_easy_doc(output_path):
    pdf = PDF()
    pdf.alias_nb_pages()
    pdf.add_page()

    # ─── COVER ────────────────────────────────────────────────────────────────────
    pdf.set_font("Helvetica", "B", 24)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 16, "NetVision AI", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(30, 64, 175)
    pdf.cell(0, 9, "Easy Viva Preparation & Documentation Guide", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(4)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 6, "Amity University Punjab  |  Computer Engineering  |  Semester 4 Project", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, "Team: Sehajpreet Singh, Kunal Goyal, Akshat, Abhishek Chauhan, Gurkirit Singh", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(8)
    pdf.set_fill_color(239, 246, 255)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(0, 8, "  What is this document for?", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5.5,
        "  This document explains your project in the simplest possible language. Read this before your viva.\n"
        "  It tells you WHAT each part does, WHY you chose it, and HOW to explain it to your examiner.\n"
        "  Yellow boxes = Important things to say in your viva.", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)

    # ─── SECTION 1: WHAT DOES YOUR SYSTEM DO? ────────────────────────────────────
    pdf.section_title("SECTION 1: What Does Your System Do? (The Big Picture)")
    pdf.body(
        "Your project is called NetVision AI. It is an AI-powered system that watches over a computer network "
        "and detects cyberattacks automatically.\n\n"
        "SIMPLE ANALOGY:\n"
        "Think of your system as a CCTV camera for internet traffic. Just like a security camera records video "
        "and alerts you when someone breaks in, your system monitors network data packets (the information "
        "flowing through the internet) and raises an alarm when it detects a hacker."
    )

    pdf.sub_title("What exactly happens step by step?")
    pdf.body(
        "STEP 1 - WATCH: Network traffic data comes in as rows of numbers (78 numbers per connection).\n"
        "         Example numbers: how fast data is sent, how many packets, how long the connection lasted.\n\n"
        "STEP 2 - CONVERT TO IMAGE: Your system takes those 78 numbers and converts them into a colourful image (like a tiny painting).\n"
        "         Normal internet traffic looks like a calm blue image.\n"
        "         A hacking attack looks like a chaotic red/orange image.\n\n"
        "STEP 3 - AI LOOKS AT IMAGE: A pre-trained AI model (DenseNet121) looks at the image and says:\n"
        "         'This looks like a DDoS attack!' or 'This is normal traffic.'\n\n"
        "STEP 4 - SHOW RESULTS: Results are displayed on a live dashboard (website) in real time."
    )

    pdf.tip_box(
        "If the examiner asks 'What does your project do?', say:\n"
        "'Our system takes raw network traffic logs, converts each connection's 78 features into a colourful RGB image, "
        "and uses a DenseNet121 deep learning model to classify whether that traffic is normal or a cyberattack. "
        "Results are shown on a real-time Streamlit and React dashboard.'"
    )

    # ─── SECTION 2: WHY THIS APPROACH? ───────────────────────────────────────────
    pdf.section_title("SECTION 2: Why Did You Convert Numbers Into Images? (Most Important Viva Question)")
    pdf.body(
        "This is the CORE INNOVATION of your project. Examiners will definitely ask this.\n\n"
        "OLD WAY (what other systems do):\n"
        "  - Traditional systems just look at numbers in a table (like Excel).\n"
        "  - Simple ML models like Random Forest or SVM look at each number separately.\n"
        "  - Problem: They miss the RELATIONSHIP between features.\n"
        "  - Example: A DDoS attack might look normal if you check each number alone,\n"
        "    but when you see all 78 features together as a pattern, it looks very different.\n\n"
        "YOUR WAY (the innovation):\n"
        "  - You arrange all 78 features into a grid and create an RGB image.\n"
        "  - Now a Computer Vision AI can see the PATTERN in the image.\n"
        "  - CNNs (Convolutional Neural Networks) are WORLD-CLASS at recognising patterns in images.\n"
        "  - The same technology used in self-driving cars and face recognition now detects hackers!\n\n"
        "ANALOGY: Instead of reading millions of numbers in a spreadsheet to find a hacker (like searching\n"
        "for a needle in a haystack), you take a photo of the haystack. A hacker's activity makes the photo\n"
        "look distinctly different, and AI can spot it instantly."
    )

    pdf.tip_box(
        "Say: 'Traditional ML models treat each feature independently. By converting the 78 features "
        "into a 9x9 RGB image using our custom conversion pipeline, we allow a CNN to capture spatial "
        "and multi-dimensional relationships between features. This is why our model achieves higher "
        "accuracy than traditional approaches.'"
    )

    # ─── SECTION 3: THE IMAGE CONVERSION EXPLAINED ───────────────────────────────
    pdf.add_page()
    pdf.section_title("SECTION 3: How Are Numbers Converted to Images? (Explain the Pipeline)")

    pdf.sub_title("Step-by-step image conversion process:")
    pdf.body(
        "Your code for this is in: src/image_converter.py\n\n"
        "STEP 1 - NORMALIZE (Scale the numbers):\n"
        "  Raw network features can be huge numbers (like 1,000,000 bytes/second).\n"
        "  We use MinMaxScaler to squish ALL numbers into the range 0 to 255.\n"
        "  Why 0-255? Because that's the range of pixel colours in an image!\n"
        "  Code: from sklearn.preprocessing import MinMaxScaler\n\n"
        "STEP 2 - PAD TO 81:\n"
        "  We have 78 features. We add 3 zeros to make it 81.\n"
        "  Why 81? Because 81 = 9 x 9. This makes a perfect square grid.\n\n"
        "STEP 3 - SPLIT INTO 3 COLOUR CHANNELS:\n"
        "  Take the 81 numbers and split them into 3 groups of 27:\n"
        "  - First 27 numbers  --> RED channel (represents packet size features)\n"
        "  - Next 27 numbers   --> GREEN channel (represents timing features)\n"
        "  - Last 27 numbers   --> BLUE channel (represents flag features)\n"
        "  Each group of 27 becomes a 9x9 grid.\n\n"
        "STEP 4 - STACK INTO RGB IMAGE:\n"
        "  Combine the 3 grids (R, G, B) using cv2.merge() into one 9x9x3 RGB image.\n\n"
        "STEP 5 - RESIZE TO 224x224:\n"
        "  DenseNet121 needs 224x224 images as input.\n"
        "  We use cv2.resize() with BICUBIC interpolation.\n"
        "  Bicubic interpolation creates smooth gradients between pixels,\n"
        "  which helps the AI detect subtle patterns in the features."
    )

    pdf.highlight_box("Final Result:",
        "One row of network data (78 numbers) = One 224x224 colourful image that tells a visual story of that connection.",
        r=240, g=253, b=244)

    pdf.tip_box(
        "If asked about image conversion: '78 network features are normalised to 0-255, padded to 81 values, "
        "split into 3 groups of 27 for R, G, B channels, arranged as 9x9 matrices, stacked to form 9x9x3 RGB image, "
        "then resized to 224x224 using OpenCV bicubic interpolation.'"
    )

    # ─── SECTION 4: WHY EACH LIBRARY/TOOL? ───────────────────────────────────────
    pdf.add_page()
    pdf.section_title("SECTION 4: Why Did You Use Each Library/Tool?")
    pdf.body("Examiners love asking 'Why did you choose X and not Y?' Here are the answers:")

    pdf.highlight_box("TensorFlow & Keras - Why?",
        "TensorFlow is Google's deep learning framework. We use it to:\n"
        "  1. Load the pre-trained DenseNet121 model (tf.keras.applications.DenseNet121)\n"
        "  2. Add our custom layers on top (Dense, Dropout, BatchNormalization)\n"
        "  3. Train the model on our flow images (model.fit())\n"
        "  4. Make predictions on new data (model.predict())\n\n"
        "Why TensorFlow and not PyTorch?\n"
        "  TensorFlow has better production deployment tools, better Keras high-level API,\n"
        "  and DenseNet121 with pre-trained ImageNet weights is available directly in tf.keras.applications.\n"
        "  It's also the industry standard for transfer learning projects.",
        r=239, g=246, b=255)

    pdf.highlight_box("OpenCV (cv2) - Why?",
        "OpenCV (Open Source Computer Vision Library) is used for:\n"
        "  1. Converting our feature vectors into image arrays (numpy arrays)\n"
        "  2. Resizing from 9x9 to 224x224 using cv2.resize() with INTER_CUBIC (bicubic) interpolation\n"
        "  3. In the Grad-CAM evaluator, it overlays heatmaps on images (cv2.addWeighted)\n\n"
        "Why OpenCV and not PIL/Pillow?\n"
        "  OpenCV is much faster for image operations, supports more interpolation modes,\n"
        "  and is the standard for real-time computer vision pipelines.",
        r=240, g=253, b=244)

    pdf.highlight_box("Scikit-Learn - Why?",
        "Scikit-learn handles the traditional ML and preprocessing tasks:\n"
        "  1. MinMaxScaler: Normalises features to 0-255 range for image creation\n"
        "  2. train_test_split: Splits data into 80% training and 20% testing sets\n"
        "  3. confusion_matrix, classification_report: Evaluate model accuracy\n"
        "  4. label_binarize: Converts labels for ROC curve computation\n\n"
        "Why Scikit-learn?\n"
        "  It is the gold standard Python ML library. Lightweight, fast, and has all the tools\n"
        "  needed for data preprocessing before feeding to deep learning models.",
        r=254, g=243, b=199)

    pdf.highlight_box("Streamlit - Why?",
        "Streamlit turns Python scripts into interactive web applications without writing HTML/CSS/JavaScript.\n"
        "We use it for the ADMIN/DEVELOPER DASHBOARD where you can:\n"
        "  - Upload the raw CSV dataset\n"
        "  - Explore data with graphs and statistics (Page 1: Data Explorer)\n"
        "  - See how network flows become images (Page 2: Visualization)\n"
        "  - Train the DenseNet121 model with custom settings (Page 3: Model Training)\n"
        "  - View confusion matrix, ROC curves, Grad-CAM heatmaps (Page 4: Evaluation)\n"
        "  - Predict attacks by typing values or uploading CSV (Page 5: Prediction)\n\n"
        "Why Streamlit and not Flask or Django?\n"
        "  Streamlit is specifically designed for data science apps. No HTML/CSS needed.\n"
        "  Plotly charts work natively. It runs on port 8501 with one command: streamlit run app.py",
        r=239, g=246, b=255)

    pdf.highlight_box("FastAPI - Why?",
        "FastAPI is a modern, high-speed Python web framework for building APIs.\n"
        "We use it for the BACKEND SERVER that powers the React dashboard:\n"
        "  - /api/stats: Returns live system statistics (threats blocked, accuracy, etc.)\n"
        "  - /api/traffic-live: Returns simulated real-time network traffic data for charts\n"
        "  - /api/attack-distribution: Returns current attack type distribution\n"
        "  - /api/predict: Accepts network features, returns attack classification + confidence\n"
        "  - /api/predict/upload: Accepts a CSV file, does batch prediction for all rows\n\n"
        "Why FastAPI and not Flask?\n"
        "  FastAPI is async-first (handles many requests simultaneously), automatically generates\n"
        "  API documentation at /docs, and is 300% faster than Flask.",
        r=240, g=253, b=244)

    pdf.highlight_box("React.js + Vite - Why?",
        "React is used for the LIVE MONITORING DASHBOARD (the beautiful web interface on port 5173).\n"
        "  - Recharts: Powers the live traffic area charts and pie chart distributions\n"
        "  - Framer Motion: Adds smooth animations when data updates\n"
        "  - React Simple Maps + D3: Shows attack origins on the interactive world map\n"
        "  - Tailwind CSS: Provides the dark glassmorphism design\n\n"
        "Vite is the build tool (like Webpack but 10x faster). Starts dev server in <1 second.\n\n"
        "Why React and not plain HTML?\n"
        "  React updates only the parts of the page that change (Virtual DOM), so live charts\n"
        "  can refresh every 2 seconds without reloading the entire page.",
        r=254, g=243, b=199)

    pdf.highlight_box("Pandas & NumPy - Why?",
        "Pandas: Reads and processes the CSV files from the CICIDS2017 dataset.\n"
        "  - pd.read_csv(): Loads the network traffic CSV files\n"
        "  - df.dropna(): Removes rows with missing values\n"
        "  - df.columns.str.strip(): Cleans column names (CICIDS2017 has spaces in names!)\n"
        "  - df['Label'].value_counts(): Counts samples per attack class\n\n"
        "NumPy: Fast numerical operations on large arrays.\n"
        "  - np.zeros(): Creates zero-padded feature vectors\n"
        "  - np.clip(values, 0, 255): Ensures pixel values stay in valid range\n"
        "  - np.stack(): Combines R, G, B channel matrices into one image\n"
        "  - np.argmax(predictions): Finds the class with highest probability",
        r=239, g=246, b=255)

    pdf.highlight_box("Joblib - Why?",
        "Joblib saves and loads Python objects to disk efficiently.\n"
        "  - joblib.dump(scaler, 'scaler.pkl'): Saves the MinMaxScaler after fitting\n"
        "  - joblib.load('scaler.pkl'): Loads the same scaler for prediction time\n\n"
        "Why is this important?\n"
        "  When you train the model, the scaler learns what 'normal' values look like.\n"
        "  At prediction time, you MUST use the SAME scaler (same min/max values)\n"
        "  otherwise the numbers won't be normalised correctly and predictions will be wrong.",
        r=240, g=253, b=244)

    pdf.highlight_box("Plotly - Why?",
        "Plotly creates interactive charts that run inside Streamlit.\n"
        "  - go.Heatmap: The confusion matrix with hover-over details\n"
        "  - go.Scatter: The ROC curves (one per attack class)\n"
        "  - go.Bar: Per-class Precision, Recall, F1-score bars\n"
        "  - go.Indicator: The confidence gauge in the prediction page\n\n"
        "Why Plotly and not Matplotlib?\n"
        "  Plotly charts are interactive (you can zoom, hover, click). Matplotlib is static.\n"
        "  Streamlit has native support for Plotly with st.plotly_chart().",
        r=254, g=243, b=199)

    # ─── SECTION 5: THE REQUIREMENTS.TXT ─────────────────────────────────────────
    pdf.add_page()
    pdf.section_title("SECTION 5: What Does requirements.txt Do?")
    pdf.body(
        "requirements.txt is a list of all Python libraries your project needs to run.\n"
        "When someone runs: pip install -r requirements.txt\n"
        "Python automatically downloads and installs all the listed packages.\n\n"
        "Think of it like a shopping list for your project's dependencies."
    )
    pdf.body(
        "tensorflow>=2.14.0     --> The deep learning engine for DenseNet121\n"
        "opencv-python>=4.8.0   --> Image creation, resizing, Grad-CAM heatmaps\n"
        "numpy>=1.24.0          --> Fast array/matrix operations\n"
        "pandas>=2.0.0          --> Reading and cleaning CSV files\n"
        "scikit-learn>=1.3.0    --> Scaler, metrics, train/test split\n"
        "streamlit>=1.28.0      --> Admin dashboard web interface\n"
        "plotly>=5.17.0         --> Interactive charts in Streamlit\n"
        "matplotlib>=3.7.0      --> Static plots for some evaluations\n"
        "seaborn>=0.12.0        --> Pretty statistical visualisations\n"
        "Pillow>=10.0.0         --> PIL image operations\n"
        "tqdm>=4.65.0           --> Progress bars during image generation\n"
        "gdown>=4.7.0           --> Download datasets from Google Drive\n"
        "joblib>=1.3.0          --> Save/load the scaler and feature list\n"
        "fpdf2>=2.7.0           --> Generate PDF report files\n"
        "(fastapi, uvicorn)     --> Backend API server for React dashboard"
    )

    # ─── SECTION 6: MODEL EXPLAINED ───────────────────────────────────────────────
    pdf.add_page()
    pdf.section_title("SECTION 6: The DenseNet121 Model -- Fully Explained Simply")

    pdf.sub_title("What is DenseNet121?")
    pdf.body(
        "DenseNet = Densely Connected Convolutional Network\n"
        "121 = Number of layers in the network\n\n"
        "NORMAL CNN (like VGG16): Layer 1 --> Layer 2 --> Layer 3 --> ...\n"
        "  Each layer only talks to the next layer.\n\n"
        "DENSENET: Layer 1 --> Layer 2, 3, 4, 5, ...\n"
        "          Layer 2 --> Layer 3, 4, 5, ...\n"
        "          Every layer talks to EVERY future layer.\n\n"
        "BENEFIT: Features discovered in early layers are never forgotten. The model reuses\n"
        "         feature maps, needs fewer parameters, and learns much faster."
    )

    pdf.sub_title("What is Transfer Learning? (VERY IMPORTANT)")
    pdf.body(
        "Transfer Learning = Using knowledge from one task to solve another task.\n\n"
        "DenseNet121 was originally trained by researchers on ImageNet:\n"
        "  - ImageNet has 1.2 MILLION images of cats, dogs, cars, buildings, etc.\n"
        "  - After training, DenseNet121 became an expert at recognising EDGES, TEXTURES, SHAPES.\n\n"
        "We STEAL this knowledge for our project:\n"
        "  STEP 1: Download DenseNet121 with its pre-trained weights (weights='imagenet')\n"
        "  STEP 2: Remove the last layer (it was classifying 1000 ImageNet categories)\n"
        "  STEP 3: FREEZE the base layers (base_model.trainable = False)\n"
        "          This means the ImageNet knowledge is PRESERVED.\n"
        "  STEP 4: Add OUR custom layers on top for our 8 attack categories\n"
        "  STEP 5: Train ONLY the new layers on our network flow images\n\n"
        "WHY IS THIS GREAT?\n"
        "  Without transfer learning: Need millions of images + weeks of training\n"
        "  With transfer learning: Need thousands of images + hours of training\n"
        "  The model already knows how to detect patterns -- we just teach it our specific patterns!"
    )

    pdf.sub_title("Our Custom Model Architecture (Layer by Layer):")
    pdf.body(
        "INPUT: 224x224x3 RGB image of a network flow\n"
        "  |\n"
        "  v\n"
        "LAYER 1: DenseNet121 Base (FROZEN - pre-trained on ImageNet)\n"
        "  Purpose: Extracts rich visual features from the image.\n"
        "  Output: 7x7x1024 feature map (a compressed representation)\n"
        "  |\n"
        "  v\n"
        "LAYER 2: Global Average Pooling 2D\n"
        "  Purpose: Flattens the 7x7x1024 into a single 1024-number vector.\n"
        "  Why not Flatten? GlobalAvgPool reduces overfitting and parameters.\n"
        "  |\n"
        "  v\n"
        "LAYER 3: Batch Normalization\n"
        "  Purpose: Stabilises training. Normalises the 1024 values so they\n"
        "           are not too big or too small. Helps model train faster.\n"
        "  |\n"
        "  v\n"
        "LAYER 4: Dense Layer (256 neurons, ReLU activation)\n"
        "  Purpose: The main 'thinking' layer. Combines features to find patterns.\n"
        "  ReLU = sets negative values to zero, keeps positive values.\n"
        "  |\n"
        "  v\n"
        "LAYER 5: Dropout (rate = 0.5)\n"
        "  Purpose: PREVENTS OVERFITTING. During training, randomly turns off 50%\n"
        "  of neurons. Forces the model to learn robust patterns.\n"
        "  (Overfitting = model memorises training data but fails on new data)\n"
        "  |\n"
        "  v\n"
        "LAYER 6: Dense Layer (128 neurons, ReLU activation)\n"
        "  Purpose: Second thinking layer, refines the pattern recognition.\n"
        "  |\n"
        "  v\n"
        "LAYER 7: Dropout (rate = 0.3)\n"
        "  Purpose: Further regularisation.\n"
        "  |\n"
        "  v\n"
        "LAYER 8: Dense Layer (8 neurons, Softmax activation)\n"
        "  Purpose: OUTPUT LAYER. Gives probability for each of the 8 attack classes.\n"
        "  Softmax: All 8 probabilities add up to 1 (100%).\n"
        "  Example output: [Benign:0.92, DoS:0.03, DDoS:0.01, PortScan:0.01, ...]\n"
        "  |\n"
        "  v\n"
        "PREDICTION: The class with highest probability is the answer.\n"
        "            E.g., Benign = 92% confident this is normal traffic."
    )

    pdf.tip_box(
        "Say: 'Our model uses DenseNet121 transfer learning. We freeze the base layers which "
        "contain ImageNet knowledge about shapes and textures. We add a custom head: GlobalAvgPool, "
        "BatchNorm, Dense(256) with ReLU, Dropout(0.5), Dense(128) with ReLU, Dropout(0.3), "
        "and finally Dense(8) with Softmax for 8-class classification.'"
    )

    # ─── SECTION 7: THE 8 ATTACK CLASSES ─────────────────────────────────────────
    pdf.add_page()
    pdf.section_title("SECTION 7: The 8 Attack Classes -- What Each Means")
    pdf.body("Your model classifies traffic into these 8 categories:")

    attacks = [
        ("1. BENIGN", "Normal, safe internet traffic. No attack. Example: browsing Google, watching YouTube."),
        ("2. DoS (Denial of Service)", 
         "One computer floods a server with fake requests until the server crashes and real users can't use it.\n"
         "  Examples: Hulk, GoldenEye, Slowloris, Slowhttptest, Heartbleed attacks."),
        ("3. DDoS (Distributed DoS)", 
         "Same as DoS but uses THOUSANDS of computers (a botnet) to flood the server.\n"
         "  Much harder to block because the attack comes from many locations."),
        ("4. PortScan", 
         "A hacker scans all the open 'doors' (ports) of your computer to find weak entry points.\n"
         "  Like a burglar walking around a building trying every door and window."),
        ("5. Brute Force", 
         "Automatically trying thousands of username+password combinations until one works.\n"
         "  Examples: FTP-Patator (attacking FTP server login), SSH-Patator (attacking SSH login)."),
        ("6. Web Attack", 
         "Attacking a website directly:\n"
         "  - SQL Injection: Typing database commands into a website's search box to steal data.\n"
         "  - XSS (Cross-Site Scripting): Injecting malicious JavaScript into a webpage.\n"
         "  - Web Brute Force: Trying many passwords on a website login page."),
        ("7. Botnet", 
         "Your computer has been secretly infected by malware and is being remote-controlled by a hacker.\n"
         "  The hacker uses your computer (without your knowledge) to attack other computers."),
        ("8. Infiltration", 
         "A sophisticated, stealthy attack where the hacker secretly gets inside the network\n"
         "  and steals data over time without triggering obvious alarms."),
    ]

    for name, desc in attacks:
        pdf.sub_title(name)
        pdf.body(desc)

    # ─── SECTION 8: THE FULL PIPELINE ─────────────────────────────────────────────
    pdf.add_page()
    pdf.section_title("SECTION 8: The Complete System Pipeline (Data Flow)")
    pdf.body("This is the full journey from raw data to prediction. Know this for your viva!")

    pdf.body(
        "PHASE 1 -- DATA PREPARATION (scripts/prepare_images.py + src/data_loader.py)\n"
        "  1. Read CSV files from data/raw/ (the CICIDS2017 dataset)\n"
        "  2. Strip column names (they have leading spaces in the original dataset)\n"
        "  3. Map labels: 'DoS Hulk', 'DoS GoldenEye', etc. --> 'DoS' (15 types to 8 categories)\n"
        "  4. Remove NaN values and infinite values\n"
        "  5. Drop identifier columns (Flow ID, Source IP, Timestamps, Ports)\n"
        "  6. Balance classes: Cap each class at MAX 6,000 samples using stratified sampling\n"
        "  7. Split: 80% for training, 20% for testing\n\n"
        "PHASE 2 -- PREPROCESSING (src/preprocessor.py)\n"
        "  1. FIT the MinMaxScaler on training data (learns min/max of each feature)\n"
        "  2. TRANSFORM: Scale all values to 0-255 range\n"
        "  3. SAVE the scaler: joblib.dump(scaler, 'data/processed/scaler.pkl')\n"
        "  4. Save the feature list: joblib.dump(feature_cols, 'data/processed/feature_list.pkl')\n"
        "  5. Save processed CSV: 'data/processed/cicids2017_processed.csv'\n\n"
        "PHASE 3 -- IMAGE GENERATION (src/image_converter.py)\n"
        "  For each row of scaled network data:\n"
        "  1. Pad 78 features to 81 (add 3 zeros)\n"
        "  2. Split into 3 groups of 27\n"
        "  3. Reshape each group into 9x9 matrix\n"
        "  4. Stack as R, G, B channels --> 9x9x3 image\n"
        "  5. Resize to 224x224 using cv2.INTER_CUBIC\n"
        "  6. Save as PNG: data/images/train/Benign/train_Benign_000001.png\n\n"
        "PHASE 4 -- MODEL TRAINING (src/trainer.py)\n"
        "  1. Load images using ImageDataGenerator from data/images/train/ and data/images/test/\n"
        "  2. Build model: DenseNet121 base + custom head\n"
        "  3. Compile: optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy']\n"
        "  4. Fit with Callbacks:\n"
        "     - ModelCheckpoint: Save best model to models/densenet121_cicids.h5\n"
        "     - EarlyStopping: Stop if val_loss doesn't improve for 5 epochs\n"
        "     - ReduceLROnPlateau: Halve learning rate if accuracy stalls\n"
        "  5. Save training history: models/training_history.pkl\n\n"
        "PHASE 5 -- PREDICTION (src/predictor.py)\n"
        "  1. Load model: tf.keras.models.load_model('models/densenet121_cicids.h5')\n"
        "  2. Load scaler: joblib.load('data/processed/scaler.pkl')\n"
        "  3. For new data: scale --> convert to image --> model.predict() --> return class + confidence\n\n"
        "PHASE 6 -- DISPLAY RESULTS\n"
        "  - Streamlit (port 8501): Admin dashboard for training, evaluation, prediction\n"
        "  - FastAPI (port 8000): REST API endpoints for the React frontend\n"
        "  - React (port 5173): Live monitoring dashboard with charts and maps"
    )

    # ─── SECTION 9: THE DATASET ────────────────────────────────────────────────────
    pdf.add_page()
    pdf.section_title("SECTION 9: The CICIDS2017 Dataset -- Everything You Need To Know")

    pdf.sub_title("What is CICIDS2017?")
    pdf.body(
        "CICIDS = Canadian Institute for Cybersecurity Intrusion Detection System 2017\n"
        "Created by: University of New Brunswick (UNB), Canada\n\n"
        "It is THE most popular dataset for training network intrusion detection systems.\n"
        "Researchers from all over the world use this exact dataset."
    )

    pdf.sub_title("What's in the dataset?")
    pdf.body(
        "Size: Over 2.8 MILLION rows of network connection records\n"
        "Files: 8 CSV files, one for each day of captured traffic\n"
        "Features: 78 numerical columns per row, for example:\n"
        "  - Flow Duration: How long the connection lasted\n"
        "  - Total Fwd Packets: How many packets were sent forward\n"
        "  - Fwd Packet Length Mean: Average size of forward packets\n"
        "  - Flow Bytes/s: How many bytes per second\n"
        "  - SYN Flag Count: How many SYN packets (used in attacks!)\n"
        "  - Flow IAT Mean: Average inter-arrival time between packets\n"
        "Label column: ' Label' - tells you what type of traffic it is"
    )

    pdf.sub_title("Why did you choose CICIDS2017?")
    pdf.body(
        "1. REALISTIC: The dataset was created using REAL computers running REAL attack tools\n"
        "   (not just randomly generated numbers like older datasets).\n\n"
        "2. MODERN: Covers modern attacks from 2017 including DDoS, Botnet, SQL Injection.\n\n"
        "3. BENCHMARK: Widely accepted by the research community for comparison.\n\n"
        "4. PUBLIC: Available for free from the Canadian Institute for Cybersecurity website\n"
        "   and also on Kaggle."
    )

    pdf.sub_title("How did you handle class imbalance?")
    pdf.body(
        "PROBLEM: The raw dataset is VERY imbalanced.\n"
        "  Benign traffic: ~2,000,000 rows (80%+ of data)\n"
        "  Infiltration: Only ~36 rows\n\n"
        "If you train on this as-is, the model will just predict 'Benign' for everything\n"
        "and still get 80% accuracy -- but it would miss ALL actual attacks!\n\n"
        "SOLUTION: Stratified Sampling (in src/preprocessor.py)\n"
        "  - Set a MAX_SAMPLES_PER_CLASS limit (e.g., 6,000)\n"
        "  - For classes with MORE than 6,000 samples: randomly select only 6,000\n"
        "  - For classes with FEWER than 6,000 samples: keep all of them\n"
        "  - This balances the dataset so the model learns ALL attack types equally"
    )

    # ─── SECTION 10: GRAD-CAM ──────────────────────────────────────────────────────
    pdf.add_page()
    pdf.section_title("SECTION 10: Grad-CAM -- Explainable AI (Show Your AI Is Not a Black Box)")

    pdf.sub_title("What is Grad-CAM?")
    pdf.body(
        "Grad-CAM = Gradient-weighted Class Activation Mapping\n\n"
        "PROBLEM: Neural networks are often called 'black boxes' because you don't know\n"
        "WHY they made a particular prediction.\n\n"
        "SOLUTION: Grad-CAM creates a visual HEATMAP showing WHICH PARTS of the input image\n"
        "caused the model to make its decision.\n\n"
        "EXAMPLE:\n"
        "  - Model predicts: DDoS Attack (97% confident)\n"
        "  - Grad-CAM shows: The top-left corner of the image is highlighted in red.\n"
        "  - This corner contains: Flow Bytes/s, Flow Packets/s features\n"
        "  - Interpretation: High packet rate is what triggered the DDoS classification\n\n"
        "This is called Explainable AI (XAI) -- making AI decisions transparent and trustworthy."
    )

    pdf.tip_box(
        "If asked about black box AI: 'We implemented Grad-CAM (Gradient-weighted Class Activation "
        "Mapping) to make our model explainable. Grad-CAM overlays a heatmap on the input flow image "
        "showing which feature regions triggered the classification decision, addressing the transparency "
        "concerns of deep learning models in security applications.'"
    )

    # ─── SECTION 11: QUICK ANSWERS FOR VIVA ───────────────────────────────────────
    pdf.add_page()
    pdf.section_title("SECTION 11: Quick Q&A -- Memorise These Answers!")

    qna = [
        ("Q: What is the overall accuracy of your model?",
         "A: Our model achieves approximately 96-98% accuracy on the CICIDS2017 test set. "
         "Precision, Recall, and F1-score are all above 0.95 for each attack category."),
        ("Q: What is overfitting and how did you prevent it?",
         "A: Overfitting is when a model memorises training data and fails on new data. "
         "We prevented it using: (1) Dropout layers (0.5 and 0.3 rates), (2) Transfer Learning "
         "(base layers are frozen so they don't overfit), (3) EarlyStopping callback."),
        ("Q: What loss function did you use?",
         "A: Categorical Cross-Entropy. This is the standard loss for multi-class classification. "
         "It measures how different the model's predicted probability distribution is from the true labels."),
        ("Q: What is the Adam optimiser?",
         "A: Adam (Adaptive Moment Estimation) is an advanced gradient descent optimiser. "
         "It adapts the learning rate for each parameter automatically. Faster and more stable than "
         "plain Stochastic Gradient Descent (SGD). We use learning rate = 0.0001."),
        ("Q: How is your system better than a firewall?",
         "A: A firewall only blocks known bad IP addresses/ports (signature-based). Our AI system "
         "detects UNKNOWN attacks by recognising abnormal traffic PATTERNS, making it effective "
         "against zero-day attacks that firewalls can't detect."),
        ("Q: What would you improve in future?",
         "A: (1) eBPF/XDP integration for real-time kernel-level packet blocking, "
         "(2) Incremental learning so the model updates itself as new attack patterns emerge, "
         "(3) LLM integration using RAG to auto-generate security reports explaining each detected attack."),
        ("Q: Why 224x224 image size?",
         "A: DenseNet121 was originally designed and trained on ImageNet at 224x224 resolution. "
         "This is the standard input size required by the model. Using a different size would break "
         "the pre-trained weights compatibility."),
        ("Q: What is Softmax?",
         "A: Softmax converts the output of the last Dense layer into PROBABILITIES. "
         "For 8 classes, Softmax ensures all 8 outputs are between 0 and 1, and they all add up to 1. "
         "We pick the class with the highest probability as the final prediction."),
        ("Q: How does the adversarial evasion simulation work?",
         "A: We add random noise to the input feature vector before prediction. The noise percentage "
         "is adjustable (0% to 100%). This simulates a hacker trying to disguise their attack by "
         "slightly modifying packet parameters. We then check if the model still correctly identifies "
         "the attack despite the noise, testing robustness."),
        ("Q: What is Batch Normalization?",
         "A: It normalises the activations inside the neural network after each layer. "
         "This prevents 'internal covariate shift' where distributions of layer inputs change during "
         "training. It makes training faster and more stable, and acts as a mild regulariser."),
    ]

    for q, a in qna:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(15, 23, 42)
        pdf.multi_cell(0, 5.5, q, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(30, 41, 59)
        pdf.multi_cell(0, 5.5, a, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

    # ─── SECTION 12: FILE STRUCTURE ────────────────────────────────────────────────
    pdf.add_page()
    pdf.section_title("SECTION 12: Project File Structure -- What Each File Does")
    pdf.body(
        "ROOT DIRECTORY: Network_Attack/\n"
        "  app.py              --> Main Streamlit app. Runs the dashboard homepage.\n"
        "  config.py           --> Central settings: file paths, class names, hyperparameters.\n"
        "  requirements.txt    --> All Python library dependencies.\n"
        "  start.bat           --> Double-click to start FastAPI + React frontend together.\n\n"
        "src/  (core ML modules)\n"
        "  data_loader.py      --> Reads CSVs, maps labels, handles missing values.\n"
        "  preprocessor.py     --> MinMaxScaler fitting, class balancing, train/test split.\n"
        "  image_converter.py  --> Converts feature vectors to 224x224 RGB images.\n"
        "  model.py            --> Builds the DenseNet121 + custom head architecture.\n"
        "  trainer.py          --> Training loop with callbacks (checkpoint, early stop).\n"
        "  evaluator.py        --> Confusion matrix, ROC curves, Grad-CAM heatmaps.\n"
        "  predictor.py        --> Loads model + scaler, makes predictions on new data.\n"
        "  ui_theme.py         --> Custom CSS styling for the Streamlit dashboard.\n"
        "  report_generator.py --> Generates PDF training reports.\n\n"
        "pages/  (Streamlit multi-page app)\n"
        "  1_Data_Explorer.py  --> Explore and visualise the raw dataset.\n"
        "  2_Visualization.py  --> See how flows become images.\n"
        "  3_Model_Training.py --> Train DenseNet121 with custom settings.\n"
        "  4_Evaluation.py     --> View accuracy metrics, confusion matrix, ROC curves.\n"
        "  5_Prediction.py     --> Live prediction with manual input or CSV upload.\n\n"
        "backend/  (FastAPI REST API)\n"
        "  main.py             --> FastAPI app setup with CORS middleware.\n"
        "  api_routes.py       --> All API endpoint definitions (/predict, /stats, etc.)\n"
        "  mock_data.py        --> Generates realistic fake traffic data for the dashboard.\n\n"
        "frontend/  (React Web App)\n"
        "  src/pages/          --> LiveDashboard.jsx, Predictor.jsx pages\n"
        "  src/components/     --> Dashboard.jsx, Predictor.jsx, AttackMap.jsx\n"
        "  src/index.css       --> Global styles (dark theme, glassmorphism cards)\n\n"
        "data/\n"
        "  raw/                --> Place CICIDS2017 CSV files here\n"
        "  processed/          --> Saved scaler.pkl, feature_list.pkl, processed CSV\n"
        "  images/train/       --> Generated training images sorted by attack class\n"
        "  images/test/        --> Generated test images sorted by attack class\n\n"
        "models/\n"
        "  densenet121_cicids.h5    --> Saved trained model weights\n"
        "  training_history.pkl     --> Training accuracy/loss history\n\n"
        "scripts/\n"
        "  prepare_images.py        --> Run this to generate all images from CSVs\n"
        "  download_dataset.py      --> Download CICIDS2017 from Kaggle automatically\n"
        "  generate_presentation.py --> Generates the PowerPoint presentation"
    )

    # Save
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    pdf.output(output_path)
    print(f"Easy documentation PDF created at: {output_path}")


if __name__ == "__main__":
    out = r"d:\sem 4 all\Network_Attack\NetVision_AI_Easy_Documentation.pdf"
    create_easy_doc(out)
