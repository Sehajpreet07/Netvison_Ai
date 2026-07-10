import os
import sys

from fpdf import FPDF

class PDF(FPDF):
    def header(self):
        # Header layout
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(100, 116, 139) # slate gray
        self.cell(0, 10, "Intrusion Detection System - Viva Q&A & Project Defense Guide", align="C", new_x="LMARGIN", new_y="NEXT")
        self.line(10, 18, 200, 18)
        self.ln(8)

    def footer(self):
        # Position at 1.5 cm from bottom
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(148, 163, 184) # light slate gray
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

def create_viva_pdf(output_path):
    pdf = PDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Document Title
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(30, 41, 59) # dark blue-slate
    pdf.cell(0, 12, "Viva & Project Defense Guide", align="C", new_x="LMARGIN", new_y="NEXT")
    
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(79, 70, 229) # Indigo
    pdf.cell(0, 8, "Network Attack Visualization & Classification Platform (DenseNet121)", align="C", new_x="LMARGIN", new_y="NEXT")
    
    pdf.ln(5)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 6, "Prepared for Second-Year Project Defense | Amity University Punjab", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)
    
    qna_list = [
        (
            "Q1. What is the core concept of this project? (Explain it to a layman.)",
            "Answer: Our project is an AI-powered Network Intrusion Detection System (NIDS). Instead of treating network logs as dry tables of numbers, we convert the numeric features of a connection (like packet length, speed, and time) into a colorful 2D RGB image (a 9x9 grid scaled to 224x224). We then use a powerful computer vision model, DenseNet121, to recognize visual patterns in these images to classify the traffic as Benign (safe) or one of 7 attack categories."
        ),
        (
            "Q2. Why convert tabular data into images? Why not just use XGBoost or Random Forest directly on the table?",
            "Answer: Conventional machine learning models treat features independently and struggle to model spatial, non-linear relationships. By structuring the 78 features into an RGB grid, we capture complex, multi-dimensional feature interactions. Using computer vision allows us to leverage deep neural networks (like DenseNet121) pre-trained on millions of images (Transfer Learning), which excel at identifying subtle, abstract, spatial patterns that trees or linear models would miss."
        ),
        (
            "Q3. How exactly is a row of numbers converted into a 3D RGB image?",
            "Answer:\n"
            "1. Feature Normalization: We select 78 numeric features and scale them between 0 and 255 using MinMaxScaler.\n"
            "2. Padding: We pad the 78 values to 81 values to create a perfect 9x9 grid.\n"
            "3. Channel Distribution: We split the 81 values into 3 groups of 27. The first 27 represent Red, the next 27 Green, and the last 27 Blue.\n"
            "4. Construction: Each channel is reshaped into a 9x9 matrix and stacked to form a 9x9x3 RGB image.\n"
            "5. Resizing: We use OpenCV's bicubic interpolation to scale the 9x9 image up to 224x224 pixels. This introduces rich gradients and smooth textures that represent feature correlations."
        ),
        (
            "Q4. What is DenseNet121 and why did you choose it over a basic CNN?",
            "Answer: DenseNet121 (Densely Connected Convolutional Network) is a deep learning architecture where each layer receives direct inputs from all preceding layers. This dense connectivity facilitates feature reuse, mitigates the vanishing-gradient problem, and requires significantly fewer parameters than standard deep CNNs. A custom CNN would require massive datasets to train from scratch, whereas DenseNet121 lets us use transfer learning."
        ),
        (
            "Q5. What is Transfer Learning and how is it used in your model?",
            "Answer: Transfer Learning involves taking a model trained on a massive dataset (DenseNet121 trained on ImageNet with 1.2M+ images) and adapting it to a new task. We freeze the base layers of DenseNet121 to preserve general feature extraction (like edges, textures, and lines). We then attach a custom classification head (GlobalAveragePooling -> Dense 256 -> Dropout -> Dense 128 -> Dropout -> Softmax) and train only the head on our network traffic images."
        ),
        (
            "Q6. Which dataset was used, and what are its dimensions?",
            "Answer: We used the CICIDS2017 dataset created by the Canadian Institute for Cybersecurity. The raw dataset contains over 2.8 million records of network packet flows with 78 numeric features. It covers realistic network background traffic alongside 15 fine-grained attack categories which we consolidated into 8 balanced classes (Benign, DoS, DDoS, PortScan, Brute Force, Web Attack, Botnet, Infiltration)."
        ),
        (
            "Q7. How did you handle data imbalance in the dataset? (Crucial ML question)",
            "Answer: The raw dataset is heavily imbalanced (e.g., millions of Benign rows but only a few hundred Infiltration rows). To handle this, we performed stratified sampling, capping the maximum samples per class to a balanced limit (e.g., 5,000 to 10,000 samples) during preprocessing. This prevents the deep learning model from over-optimizing for Benign traffic and ensures high recall for rare attacks."
        ),
        (
            "Q8. Why did you drop columns like Source IP, Destination IP, Timestamp, and Port?",
            "Answer: Keeping identifiers like specific IP addresses, ports, or timestamps causes 'data leakage' and 'overfitting'. The model would simply memorize that traffic from 'IP X' is malicious, rather than learning the mathematical behavior of the packets. Dropping these ensures that the model learns the structural features of the attack (like packet size distribution) rather than specific network environment details."
        ),
        (
            "Q9. What is the difference between DoS and DDoS in your classifications?",
            "Answer: Denial of Service (DoS) involves a single source system attacking a target server to exhaust its resources (e.g., slowloris, GoldenEye). Distributed Denial of Service (DDoS) involves multiple compromised systems (botnets) flooded with traffic targeting the same server. Our model classifies both based on connection statistics, but maps them to their respective categories."
        ),
        (
            "Q10. How does the live dashboard show real-time attacks?",
            "Answer: The React frontend connects to a FastAPI backend. The backend simulates live network traffic flows from our dataset. Each incoming flow is processed through our preprocessor, normalized, converted into an RGB image, and fed to the DenseNet121 model. The prediction results, along with simulated GeoIP coordinates (to pinpoint the attacking country), are pushed to the frontend, which updates the statistics and pulses the world map."
        ),
        (
            "Q11. What metrics did you use to evaluate the model?",
            "Answer: We evaluate using a combination of metrics:\n"
            "- Accuracy: Overall correct predictions.\n"
            "- Precision: Out of all predicted attacks, how many were actually attacks (crucial to minimize false alarms).\n"
            "- Recall: Out of all actual attacks, how many did the model detect (most critical in security, to avoid missed attacks).\n"
            "- F1-Score: The harmonic mean of precision and recall."
        ),
        (
            "Q12. What are the limitations of your system?",
            "Answer:\n"
            "1. Real-time Latency: Converting tabular rows into images and running them through a heavy 2D CNN (DenseNet121) introduces computational latency compared to lightweight tree models.\n"
            "2. Hardware Dependency: Deep neural networks require high GPU/CPU resources during training and inference."
        ),
        (
            "Q13. Who worked on what in this project? (Team roles)",
            "Answer:\n"
            "- Sehajpreet Singh (Project Lead): Managed the overall pipeline integration and backend-frontend sync.\n"
            "- Kunal Goyal (Frontend): Built the React dashboard, pulsing map, and metrics UI.\n"
            "- Akshat (Machine Learning): Preprocessed the dataset, engineered image conversion, and trained DenseNet121.\n"
            "- Abhishek Chauhan (Backend): Created FastAPI endpoints, prediction handlers, and traffic simulator.\n"
            "- Gurkirit Singh (QA & Testing): Rigorously tested endpoints, simulated workloads, and verified prediction accuracy."
        )
    ]
    
    for q, a in qna_list:
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(30, 41, 59) # Slate 800
        
        # Write Question (multi-line cell to support wrapping)
        pdf.multi_cell(0, 6, q, border=0, align="L", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)
        
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(51, 65, 85) # Slate 700
        
        # Write Answer
        pdf.multi_cell(0, 5, a, border=0, align="L", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(6)
        
    # Ensure directory exists and save PDF
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    pdf.output(output_path)
    print(f"PDF Successfully created at: {output_path}")

if __name__ == "__main__":
    out = os.path.join("d:\\sem 4 all\\Network_Attack", "Viva_Questions_Answers.pdf")
    create_viva_pdf(out)
