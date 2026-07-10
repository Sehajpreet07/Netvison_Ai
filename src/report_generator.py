import os
import datetime
from fpdf import FPDF
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

import config

class SecurityReportPDF(FPDF):
    def header(self):
        # Logo placeholder (could add actual logo if we had one)
        self.set_font("helvetica", "B", 20)
        self.set_text_color(0, 51, 102)
        self.cell(0, 15, "NetVision AI - Security Evaluation Report", ln=True, align="C")
        
        self.set_font("helvetica", "I", 10)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Generated on: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align="C")
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Page {self.page_no()} | DenseNet121 Flow-to-Image Classifier", align="C")

    def chapter_title(self, title):
        self.set_font("helvetica", "B", 14)
        self.set_text_color(0, 51, 102)
        self.cell(0, 10, title, ln=True, border="B")
        self.ln(4)

    def chapter_body(self, text):
        self.set_font("helvetica", "", 11)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 6, text)
        self.ln(4)

def generate_pdf_report(results, report, cm, output_path):
    """Generates a comprehensive PDF report of the model's evaluation metrics."""
    pdf = SecurityReportPDF()
    pdf.add_page()
    
    # 1. Executive Summary
    pdf.chapter_title("1. Executive Summary")
    pdf.chapter_body(
        "This document presents the evaluation results of the NetVision AI intrusion detection model. "
        "The model uses a DenseNet121 Convolutional Neural Network trained on network flows converted "
        "into 224x224 RGB images using transfer learning."
    )
    
    pdf.set_font("helvetica", "B", 12)
    pdf.cell(0, 8, "Overall Model Performance:", ln=True)
    pdf.set_font("helvetica", "", 11)
    
    # Format accuracy nicely
    pdf.cell(50, 8, "Test Accuracy:", border=1)
    pdf.cell(50, 8, f"{results['accuracy']*100:.2f}%", border=1, ln=True)
    
    pdf.cell(50, 8, "Test Loss:", border=1)
    pdf.cell(50, 8, f"{results['loss']:.4f}", border=1, ln=True)
    
    pdf.cell(50, 8, "Macro F1-Score:", border=1)
    pdf.cell(50, 8, f"{report['macro avg']['f1-score']:.4f}", border=1, ln=True)
    
    pdf.cell(50, 8, "Weighted F1-Score:", border=1)
    pdf.cell(50, 8, f"{report['weighted avg']['f1-score']:.4f}", border=1, ln=True)
    pdf.ln(10)

    # 2. Confusion Matrix
    pdf.chapter_title("2. Confusion Matrix")
    pdf.chapter_body(
        "The confusion matrix illustrates the model's ability to distinguish between benign traffic "
        "and various cyber attack categories. Strong diagonal values indicate accurate predictions."
    )
    
    # Generate and save CM plot temporarily using matplotlib
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=config.CLASS_NAMES, 
                yticklabels=config.CLASS_NAMES)
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.title('Confusion Matrix')
    plt.tight_layout()
    
    cm_img_path = os.path.join(config.PROCESSED_DATA_DIR, "temp_cm.png")
    plt.savefig(cm_img_path, dpi=150)
    plt.close()
    
    # Embed image
    pdf.image(cm_img_path, x=15, w=180)
    pdf.ln(5)
    
    # 3. Detailed Classification Report
    pdf.add_page()
    pdf.chapter_title("3. Detailed Classification Report")
    pdf.chapter_body(
        "The following table breaks down the model's performance for each specific attack class. "
        "Precision measures how many of the predicted attacks were actual attacks, while Recall measures "
        "how many actual attacks were successfully detected."
    )
    
    # Table Header
    pdf.set_fill_color(0, 51, 102)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("helvetica", "B", 10)
    col_width = 38
    
    pdf.cell(col_width, 10, "Class Name", border=1, fill=True, align="C")
    pdf.cell(col_width, 10, "Precision", border=1, fill=True, align="C")
    pdf.cell(col_width, 10, "Recall", border=1, fill=True, align="C")
    pdf.cell(col_width, 10, "F1-Score", border=1, fill=True, align="C")
    pdf.cell(col_width, 10, "Samples (Support)", border=1, fill=True, align="C", ln=True)
    
    # Table Data
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("helvetica", "", 10)
    
    for cls in config.CLASS_NAMES:
        if cls in report:
            pdf.cell(col_width, 8, cls, border=1)
            pdf.cell(col_width, 8, f"{report[cls]['precision']:.4f}", border=1, align="C")
            pdf.cell(col_width, 8, f"{report[cls]['recall']:.4f}", border=1, align="C")
            pdf.cell(col_width, 8, f"{report[cls]['f1-score']:.4f}", border=1, align="C")
            pdf.cell(col_width, 8, str(int(report[cls]['support'])), border=1, align="C", ln=True)
            
    # Clean up temp image
    if os.path.exists(cm_img_path):
        os.remove(cm_img_path)
        
    # Output PDF
    pdf.output(output_path)
    return output_path
