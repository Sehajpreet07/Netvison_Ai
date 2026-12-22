# NetVision

A network intrusion detection system that turns network flows into small images and classifies them with DenseNet121.

Live: https://sehajpreet07.github.io/Netvison_Ai/

## How it works

1. Take the 77 numeric features of one CIC-IDS2017 flow.
2. Scale each feature to 0-255 and lay the values out as a 9 x 9 x 3 image.
3. Resize the image to 224 x 224.
4. Classify it with DenseNet121 (ImageNet weights, frozen) and a small trained head.

The model predicts one of 8 classes: Benign, DoS, DDoS, PortScan, Brute Force, Web Attack, Botnet or Infiltration.

## Results

Measured on 4,831 test flows that were not used in training (`models/evaluation.json`):

| Metric      | Score  |
| ----------- | ------ |
| Accuracy    | 96.15% |
| Macro F1    | 94.75% |
| Weighted F1 | 96.09% |

The model is trained on 24,153 flows sampled from the full dataset of 2.8 million, with up to 4,000 flows per class.
Infiltration has only 36 flows in the whole dataset, so its score is not reliable.

## Pages

- Demo: follow one real flow from raw numbers to the decision
- Predict: classify one flow, or upload a CSV
- Dashboard: real test flows classified live. The traffic counters, countries and IP addresses are simulated.
- Analytics: confusion matrix, scores per class, training history and model layers

## Run it

Needs Python 3.13 and Node.js.

```
pip install -r requirements.txt
cd frontend
npm install
npm run build
cd ..
python -m uvicorn backend.main:app --port 8000
```

Then open http://localhost:8000. On Windows, `start.bat` builds the site and starts the server.

The live site has no server. The model is exported to ONNX and runs in the visitor's browser
(`frontend/src/browserApi.js`), so nothing you upload leaves your device.

## Train it

Download the CIC-IDS2017 CSV files, combine them into `data/raw/combinenew.csv`, then run:

```
python scripts/make_training_sample.py
python scripts/train_real.py
```

## Folders

- `backend/` - FastAPI server and model code
- `frontend/` - React website
- `models/` - trained model, test results and sample flows
- `scripts/` - training and export
- `src/` - flow to image conversion

## Team

Quantam Coders, Amity University Punjab: Sehajpreet Singh (lead), Kunal Goyal, Akshat, Abhishek Chauhan, Gurkirit Singh.

## Reference

Sharafaldin, I., Lashkari, A. H. and Ghorbani, A. A. (2018). Toward Generating a New Intrusion Detection Dataset
and Intrusion Traffic Characterization. ICISSP.
