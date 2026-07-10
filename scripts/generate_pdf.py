import os
from markdown_pdf import MarkdownPdf, Section

def create_pdf():
    # Read the markdown file we created in the artifacts folder
    # Note: We'll generate it directly from the string since it's easier to format here
    
    markdown_content = """# NetVision AI: Comprehensive Project Documentation

This document provides a complete, easy-to-understand breakdown of what this project does, how the Machine Learning works, how the Frontend/Backend architecture operates, and how to use it with real data.

---

## 1. What does this project actually do? 

**NetVision AI** is an advanced Intrusion Detection System (IDS). It monitors network traffic (like computers talking to each other over the internet) and determines if the traffic is normal ("Benign") or a cyberattack (like a "DoS", "PortScan", or "Brute Force" attack).

**The Magic Trick:** Instead of analyzing numbers like a standard Excel sheet, this project takes the network data (78 different numbers representing packet size, speed, flags, etc.), **converts those numbers into a colorful RGB image**, and then uses a state-of-the-art Computer Vision AI model (usually used for recognizing faces or cars) to "look" at the network traffic and identify the attack.

### How to use it right now:
For your presentation, we have built a simulated environment:
1. **The Modern Web App (http://localhost:5173)**: This is the presentation dashboard. It uses a mock data generator so you can show professors/clients exactly how the system *would* look live without needing to download massive datasets. It has animated charts and a prediction simulator.
2. **The Streamlit ML Dashboard (http://localhost:8501)**: This is the backend data-science tool. Once you download real data, you use this to train the model, evaluate its accuracy (Confusion Matrix, ROC curves), and explore the data.

---

## 2. The Machine Learning (Data & Model)

### How is the data collected and analyzed?
The project is designed to use the **CICIDS2017** dataset, a massive 1GB+ collection of real-world network traffic captured by a cybersecurity institute.

1. **Raw Data:** The data comes as `.csv` files containing 78 features per network connection (e.g., `Flow Duration`, `Total Fwd Packets`, `FIN Flag Count`).
2. **Preprocessing (`src/preprocessor.py`):** We clean the data, remove infinite values/NaNs, and normalize all the numbers so they fall between 0 and 1.
3. **Image Conversion (`src/image_converter.py`):** 
   - We pad the 78 features to 81 features.
   - We reshape those 81 numbers into a 3D grid: **9 x 9 x 3**.
   - These 3 channels represent **Red, Green, and Blue**. We multiply by 255 to create actual pixels.
   - We then use OpenCV to scale this tiny 9x9 image up to **224x224 pixels** so the AI can see it clearly.

### Which model are we using?
We are using **DenseNet121**. 
- It is a powerful Deep Learning Convolutional Neural Network (CNN) created by researchers at Cornell University.
- We use **Transfer Learning**: The model was pre-trained by Google on millions of everyday images (ImageNet). We take that pre-trained "brain", freeze its core understanding of shapes and patterns, and just swap out the final layer to predict our 8 specific network attack classes instead of cats/dogs.
- This allows us to get incredible accuracy much faster than training from scratch.

### What to do when you have the REAL data?
When you are ready to train the real model on the actual 1GB dataset, do the following:
1. Download the CICIDS2017 CSV files from Kaggle.
2. Put the `.csv` files into the `Network_Attack/data/raw/` folder.
3. Open your terminal and run: `python scripts/prepare_images.py`
   *This script will read the CSVs, clean the data, convert the rows into actual images, and save them in `data/images/train/` and `data/images/test/` categorized by attack type.*
4. Open the Streamlit app (`streamlit run app.py`).
5. Go to the **Model Training** page and click "Start Training". The AI will now learn from the real images you just generated!

---

## 3. How the Backend Works (`backend/`)

Because we wanted a beautiful, lag-free frontend for your presentation, we separated the logic using **FastAPI** (a modern, lightning-fast Python web framework).

*   `main.py`: This is the server. It listens on port 8000 and waits for the frontend to ask for data.
*   `api_routes.py`: This defines the "endpoints" (URLs). For example, when the frontend asks `/api/traffic-live`, this file intercepts the request.
*   `mock_data.py`: **This is crucial for your presentation.** Since we don't have real live servers feeding us data right now, this file uses math (`math.sin` waves) and randomness to generate highly realistic-looking fake network traffic. It guarantees you will have beautiful moving graphs to show your audience.

---

## 4. How the Frontend Works (`frontend/`)

The frontend is built using **React** and **Vite** (for speed). 

*   **Tailwind CSS:** We use this to style everything quickly. We built a custom "Glassmorphism" theme (dark blue backgrounds, semi-transparent cards with blurs).
*   **Framer Motion:** This handles all the UI/UX animations. When you change tabs or load the page, Framer Motion makes the cards slide in smoothly and the bars animate their width.
*   **Recharts:** This handles the dynamic graphs.
    *   The *Live Traffic Graph* constantly pulls new data from the FastAPI backend every 2 seconds, creating a flowing animation.
    *   The *Pie Chart* subtly shifts as the backend simulates changing attack distributions.
*   **The Predictor Tab:** When you click "DoS", the frontend sends a request to the FastAPI backend. The backend replies with a fake "Confidence Score" of 95%. The frontend then uses Framer Motion to beautifully animate a progress bar filling up to 95% in red.

---

## Summary for your Presentation ("Presentation me kya bolna hai")
"This platform represents a novel approach to cybersecurity. Instead of traditional machine learning on tabular data, we engineered a pipeline that converts raw network packets into visual RGB images. We then apply Computer Vision, specifically a DenseNet121 model utilizing transfer learning, to visually recognize the 'fingerprint' of a cyberattack. To visualize this in real-time, we built a decoupled architecture with a FastAPI backend streaming live telemetry to a React-based glassmorphic dashboard."
"""

    pdf = MarkdownPdf(toc_level=2)
    pdf.add_section(Section(markdown_content))
    pdf.meta["title"] = "NetVision AI Documentation"
    pdf.meta["author"] = "NetVision AI Team"
    
    # Save the PDF in the project directory
    pdf.save("d:/sem 4 all/Network_Attack/NetVision_AI_Documentation.pdf")
    print("PDF generated successfully at d:/sem 4 all/Network_Attack/NetVision_AI_Documentation.pdf")

if __name__ == "__main__":
    create_pdf()
