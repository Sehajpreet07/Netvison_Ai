# NetVision AI

DenseNet-Based Network Attack Visualization and Classification Platform

NetVision AI is a deep learning based network intrusion detection project that uses the CICIDS2017 dataset. The project converts network flow features into images and uses DenseNet121 transfer learning to classify network traffic into 7 different categories.

The project also includes a Streamlit dashboard for dataset exploration, image visualization, model training, evaluation and prediction.

## Project Overview

The main steps of the project are:

1. Load the CICIDS2017 dataset
2. Clean and preprocess the network flow data
3. Scale each numerical feature to 0-255
4. Convert the features into image representations
5. Resize the images to 224 x 224
6. Train a DenseNet121 model
7. Evaluate the trained model
8. Predict the category of network traffic
9. Visualize the model results using Grad-CAM

## Dataset

The project uses the CICIDS2017 dataset from the Canadian Institute for Cybersecurity.

The dataset contains more than 2.8 million network flow records and 78 numerical features generated using CICFlowMeter.

The included model is trained on a public 56,661-flow sample of CICIDS2017 from the
[Western OC2 Lab](https://github.com/Western-OC2-Lab/Intrusion-Detection-System-Using-Machine-Learning).
That sample does not separate DDoS from DoS, so the labels are grouped into 7 categories.

| Category     | Attacks                                              |
| ------------ | ---------------------------------------------------- |
| Benign       | Normal traffic                                       |
| DoS          | DoS and DDoS attacks                                 |
| PortScan     | Network port scanning                                |
| Brute Force  | FTP-Patator, SSH-Patator                             |
| Web Attack   | SQL Injection, XSS, Web Brute Force                  |
| Botnet       | Bot-controlled traffic                               |
| Infiltration | Network infiltration                                 |

## Flow to Image Conversion

The flow features are first cleaned, and columns that never change are dropped. The sample leaves 69 features. Each is scaled by its rank in the training data.

The vector is padded with zeros to 81 values so that it fits a 9 x 9 grid.

The conversion process is:

```text
69 Features
     ↓
Padding
     ↓
81 Features
     ↓
9 x 9 x 1
     ↓
Convert to 3 Channels
     ↓
9 x 9 x 3
     ↓
Resize using OpenCV
     ↓
224 x 224 x 3
```

The resulting image is used as the input for DenseNet121.

## DenseNet121 Model

The project uses DenseNet121 with ImageNet pretrained weights.

The model architecture is:

```text
Input: 224 x 224 x 3
        ↓
DenseNet121
        ↓
Global Average Pooling
        ↓
Batch Normalization
        ↓
Dense Layer (256)
        ↓
Dropout (0.5)
        ↓
Dense Layer (128)
        ↓
Dropout (0.3)
        ↓
Dense Layer (7)
        ↓
Softmax
```

The final layer contains 7 output classes corresponding to the 7 traffic categories.

## Technologies Used

| Area             | Technology                  |
| ---------------- | --------------------------- |
| Language         | Python                      |
| Deep Learning    | TensorFlow / Keras          |
| Model            | DenseNet121                 |
| Image Processing | OpenCV                      |
| Data Processing  | Pandas, NumPy               |
| Machine Learning | Scikit-learn                |
| Dashboard        | Streamlit                   |
| Visualization    | Plotly, Matplotlib, Seaborn |
| Dataset          | CICIDS2017                  |

## Project Structure

```text
Netvison_Ai/
│
├── app.py
├── config.py
├── requirements.txt
├── README.md
│
├── src/
│   ├── data_loader.py
│   ├── preprocessor.py
│   ├── image_converter.py
│   ├── model.py
│   ├── trainer.py
│   ├── evaluator.py
│   └── predictor.py
│
├── pages/
│   ├── 1_📊_Data_Explorer.py
│   ├── 2_🖼️_Visualization.py
│   ├── 3_🧠_Model_Training.py
│   ├── 4_📈_Evaluation.py
│   └── 5_🔍_Prediction.py
│
├── scripts/
│   ├── download_dataset.py
│   ├── train_model.py
│   └── prepare_images.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── images/
│
└── models/
```

## Installation

Clone the repository:

```bash
git clone https://github.com/Sehajpreet07/Netvison_Ai.git
cd Netvison_Ai
```

Create a virtual environment:

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

Install the required packages:

```bash
pip install -r requirements.txt
```

## Dataset Setup

Download the CICIDS2017 dataset and place the CSV files inside:

```text
data/raw/
```

If you are using the Kaggle API, install it using:

```bash
pip install kaggle
```

Then run:

```bash
python scripts/download_dataset.py
```

## Generate Images

After adding the dataset, run:

```bash
python scripts/prepare_images.py
```

This will clean the dataset, process the features and generate the network flow images.

The generated images will be stored in:

```text
data/images/
```

## Run the Project

Start the Streamlit application using:

```bash
streamlit run app.py
```

The dashboard contains the following pages:

* Data Explorer
* Visualization
* Model Training
* Evaluation
* Prediction

## Train From the Command Line

```bash
python scripts/train_model.py path/to/CICIDS2017_sample.csv
```

## REST API and React Dashboard

```bash
pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --port 8000
cd frontend && npm install && npm run dev
```

Live: https://sehajpreet07.github.io/Netvison_Ai/

The React dashboard runs the model in the browser, so it does not need the API.
Run `python scripts/export_web_model.py` once (needs `tf2onnx` and `onnx`) before starting it locally.

`/api/predict` and `/api/predict/upload` use the trained model. The live traffic
charts and the attack map show simulated data.

## Results

Scores on flows kept out of training are saved in `models/test_metrics.json` each time
the model is trained. Infiltration has only 36 flows in the sample, so its score is not
reliable. The Evaluation page uses a smaller set of test images, so its numbers differ slightly.

## Model Evaluation

The project can be used to evaluate the trained model using:

* Accuracy
* Precision
* Recall
* F1 Score
* Confusion Matrix
* Classification Report

Grad-CAM is also used to visualize the parts of the generated image that contribute to the model prediction.

## Prediction

The prediction page can be used to classify network traffic into one of the following categories:

```text
Benign
DoS
PortScan
Brute Force
Web Attack
Botnet
Infiltration
```

## Limitations

This project is mainly intended for academic and research purposes.

CICIDS2017 is a benchmark dataset, so its traffic may not represent all types of modern real-world network traffic. The image conversion approach also adds an extra representation step before classification.

## Future Improvements

Some possible improvements are:

* Real-time network traffic detection
* Real-time alerts
* Docker deployment
* Cloud deployment
* Support for additional IDS datasets
* Model comparison with ResNet and Vision Transformers
* Hyperparameter optimization
* GPU based training

## Reference

Sharafaldin, I., Lashkari, A. H., & Ghorbani, A. A. (2018).

"Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization."

4th International Conference on Information Systems Security and Privacy (ICISSP).

## Author

Sehajpreet Singh

B.Tech Computer Science and Engineering

 
