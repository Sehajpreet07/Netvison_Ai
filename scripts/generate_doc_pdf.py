import os
from fpdf import FPDF

class PDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(100, 116, 139) # slate gray
        self.cell(0, 10, "DenseNet-Based Network Attack Visualization & Classification Platform", align="C", new_x="LMARGIN", new_y="NEXT")
        self.line(10, 18, 200, 18)
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(148, 163, 184)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

def create_doc_pdf(output_path):
    pdf = PDF()
    pdf.alias_nb_pages()
    pdf.add_page()

    # Cover Header
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(0, 15, "Project Documentation Report", align="C", new_x="LMARGIN", new_y="NEXT")
    
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(79, 70, 229)
    pdf.cell(0, 8, "DenseNet-Based Network Attack Classification Platform", align="C", new_x="LMARGIN", new_y="NEXT")
    
    pdf.ln(5)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 6, "Amity University Punjab | Department of Computer Engineering", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.line(10, 52, 200, 52)
    pdf.ln(12)

    sections = [
        (
            "1. Problem Statement",
            "In the modern digital era, computer networks face sophisticated, evolving cyber threats. Traditional Intrusion Detection Systems (IDS) rely heavily on signature-based matching (checking against a database of known threats) or simple statistical machine learning algorithms. While fast, these systems struggle to detect:\n"
            "- Zero-day attacks: Newly discovered vulnerabilities that do not have existing signatures.\n"
            "- Complex, non-linear patterns: Smart attackers spread their activities across multiple packets and connections, disguising their footprints.\n"
            "- Feature relationship correlation: Traditional ML models process network traffic feature values independently as flat rows of numbers, missing spatial and multi-dimensional interactions.\n\n"
            "In Layman's Terms:\n"
            "Imagine you are a security guard at a high-security facility. Traditional firewalls only check IDs and blacklists; if a hacker shows a new, unrecognized ID, they easily walk right in. Traditional ML systems look at dry spreadsheets containing millions of log values - packet speed, connection duration, byte sizes - which is like searching for a hidden message in a thick telephone book. It is exhausting and easy to miss subtle anomalies.\n\n"
            "Our Visual Approach translates these numerical tables into structured 2D RGB images (a graphical representation of the network connection). Since computers have become exceptionally good at recognizing patterns in images (thanks to self-driving car vision and facial recognition models), we feed these 'traffic pictures' into a pre-trained DenseNet121 model. The model 'sees' the structural pattern of the connection, detecting malicious activity with visual intuition."
        ),
        (
            "2. Technologies Identified",
            "- Backend & API Layer:\n"
            "  * Python 3.10+: Core programming language.\n"
            "  * FastAPI / Uvicorn: High-performance backend API serving real-time predictions.\n"
            "  * Streamlit: Administrative dashboard for data exploration, model training, and evaluations.\n\n"
            "- Deep Learning & Computer Vision:\n"
            "  * TensorFlow & Keras: Building, training, and compiling the DenseNet121 architecture.\n"
            "  * OpenCV (cv2): Converting raw numerical vectors into 2D RGB image structures and applying bicubic interpolation.\n"
            "  * Scikit-Learn: MinMaxScaler scaling, data balancing, and stratified splits.\n"
            "  * Joblib: Serializing and saving preprocessing scalers.\n\n"
            "- Frontend Dashboard:\n"
            "  * React.js & Vite: Ultra-fast frontend development stack.\n"
            "  * Tailwind CSS v4: Modern, premium styling framework.\n"
            "  * Recharts: Responsive interactive graphs and classification metrics.\n"
            "  * React Simple Maps / D3-Geo: Visualizing simulated real-time attacks on a pulsing world map based on GeoIP."
        ),
        (
            "3. Methodology/Workflow",
            "1. Data Ingestion: Raw network packet streams (PCAP) are processed into 78 numerical features (packet length, flow duration, flags, inter-arrival time, etc.).\n"
            "2. Preprocessing: Drop specific identifiers (IP addresses and port numbers) to prevent data leakage and overfitting. Feature values are then normalized to [0, 255] using MinMaxScaler.\n"
            "3. Image Conversion:\n"
            "   * Pad the 78 features to 81 values to create a perfect 9x9 grid.\n"
            "   * Split the 81 values into 3 groups of 27 representing the Red, Green, and Blue (RGB) color channels.\n"
            "   * Stack these channels to construct a 9x9x3 pixel image.\n"
            "   * Use OpenCV's bicubic interpolation to resize the image to 224x224 pixels. This introduces rich gradients and textures representing multi-dimensional feature correlations.\n"
            "4. Model Inference: The 224x224 RGB image is passed into the pre-trained DenseNet121 model, returning the classification output."
        ),
        (
            "4. Models Used & Architecture",
            "The core classification model is a Densely Connected Convolutional Network (DenseNet121) utilizing Transfer Learning.\n\n"
            "Why DenseNet121?\n"
            "In DenseNet121, each layer receives direct inputs from all preceding layers. This dense connectivity strengthens feature propagation, encourages feature reuse, mitigates the vanishing-gradient problem, and substantially reduces parameter count, making it highly efficient for training on converted network images.\n\n"
            "Model Layout:\n"
            "- Base Model: DenseNet121 (pre-trained on ImageNet, base weights frozen).\n"
            "- Global Average Pooling 2D: Reduces 2D feature maps to a flat 1D vector.\n"
            "- Batch Normalization: Stabilizes optimization and speeds up training.\n"
            "- Dense Layer 1: 256 units, ReLU activation.\n"
            "- Dropout 1 (Rate: 0.3): Regularization to prevent overfitting.\n"
            "- Dense Layer 2: 128 units, ReLU activation.\n"
            "- Dropout 2 (Rate: 0.3): Regularization.\n"
            "- Output Layer: Dense layer with 8 units and Softmax activation (returns prediction probabilities)."
        ),
        (
            "5. & 6. Dataset Used & Selection Source",
            "We utilized the CICIDS2017 dataset developed by the Canadian Institute for Cybersecurity (University of New Brunswick). It contains realistic background traffic and common, modern attacks captured over 5 days of simulated network activity.\n\n"
            "Dimensions & Selection:\n"
            "- Size: Over 2.8 million flow records.\n"
            "- Columns: 78 numerical packet features.\n"
            "- Mapping: 15 raw attacks are consolidated into 8 classes (Benign, DoS, DDoS, PortScan, Brute Force, Web Attack, Botnet, Infiltration).\n"
            "- Sampling: Due to data imbalance (mostly Benign traffic), stratified sampling is used, capping the maximum samples per class to a balanced limit (e.g. 5,000 to 10,000 per class) to avoid class bias and optimize training accuracy."
        ),
        (
            "7. Overall Project Overview (Working & Features)",
            "- The Live Dashboard: Displays real-time incoming network packet traffic volumes and classification charts. A pulsed interactive world map maps active threat flows to their originating countries based on simulated GeoIP coordinates.\n"
            "- The Predictor Platform: Offers manual entry fields for typing network metrics directly, or a bulk CSV uploader to scan multiple network records simultaneously.\n"
            "- Streamlit Administrator Dashboard: A localized developer panel for reloading the raw CICIDS2017 dataset, balancing classes, preparing images, training the model, and plotting confusion matrices."
        ),
        (
            "8. Individual Contribution of Each Team Member",
            "We are a team of 5 second-year computer engineering students at Amity University Punjab, driven by a passion to innovate:\n"
            "- Sehajpreet Singh (Project Lead): Managed the overall pipeline integration and backend-frontend sync.\n"
            "- Kunal Goyal (Frontend Developer): Built the React dashboard, pulsing map, and metrics UI.\n"
            "- Akshat (Machine Learning Engineer): Preprocessed the dataset, engineered image conversion, and trained DenseNet121.\n"
            "- Abhishek Chauhan (Backend Developer): Created FastAPI endpoints, prediction handlers, and traffic simulator.\n"
            "- Gurkirit Singh (QA & Systems Tester): Rigorously tested endpoints, simulated workloads, and verified prediction accuracy."
        ),
        (
            "9. Future Scope and Technological Advancements",
            "- Kernel-Level Packet Filtering (DPDK/XDP): Directly checking network flows inside the operating system kernel and dropping attack packets instantly.\n"
            "- Incremental Learning: Updating the weights of the DenseNet model online as new threat images are encountered, without retraining from scratch.\n"
            "- LLM Explainer Integration (RAG): Attaching a Large Language Model to auto-generate security reports and mitigation advice when an attack is flagged."
        ),
        (
            "10. Conclusion",
            "This project successfully bridges the gap between deep learning computer vision and network security. By transforming raw statistical logs into multidimensional RGB images, we allow CNN architectures like DenseNet121 to visually spot hidden threat signatures. The resulting platform delivers a high-accuracy, visual-first approach to intrusion detection, representing a major step toward next-generation AI-driven cybersecurity infrastructure."
        )
    ]

    for title, content in sections:
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(30, 41, 59) # Slate 800
        pdf.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)
        
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(51, 65, 85) # Slate 700
        
        pdf.multi_cell(0, 5, content, border=0, align="L", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(8)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    pdf.output(output_path)
    print(f"PDF Successfully created at: {output_path}")

if __name__ == "__main__":
    out = os.path.join("d:\\sem 4 all\\Network_Attack", "Project_Documentation.pdf")
    create_doc_pdf(out)
