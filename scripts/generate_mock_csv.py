import os
import pandas as pd
import numpy as np
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config

def generate_mock_dataset(num_samples=1000):
    print(f"Generating mock dataset with {num_samples} rows...")
    
    # We need 78 features + ' Label'
    columns = [
        ' Destination Port', ' Flow Duration', ' Total Fwd Packets', ' Total Backward Packets',
        'Total Length of Fwd Packets', ' Total Length of Bwd Packets', ' Fwd Packet Length Max',
        ' Fwd Packet Length Min', ' Fwd Packet Length Mean', ' Fwd Packet Length Std',
        'Bwd Packet Length Max', ' Bwd Packet Length Min', ' Bwd Packet Length Mean',
        ' Bwd Packet Length Std', 'Flow Bytes/s', ' Flow Packets/s', ' Flow IAT Mean',
        ' Flow IAT Std', ' Flow IAT Max', ' Flow IAT Min', 'Fwd IAT Total', ' Fwd IAT Mean',
        ' Fwd IAT Std', ' Fwd IAT Max', ' Fwd IAT Min', 'Bwd IAT Total', ' Bwd IAT Mean',
        ' Bwd IAT Std', ' Bwd IAT Max', ' Bwd IAT Min', 'Fwd PSH Flags', ' Bwd PSH Flags',
        ' Fwd URG Flags', ' Bwd URG Flags', ' Fwd Header Length', ' Bwd Header Length',
        'Fwd Packets/s', ' Bwd Packets/s', ' Min Packet Length', ' Max Packet Length',
        ' Packet Length Mean', ' Packet Length Std', ' Packet Length Variance',
        'FIN Flag Count', ' SYN Flag Count', ' RST Flag Count', ' PSH Flag Count',
        ' ACK Flag Count', ' URG Flag Count', ' CWE Flag Count', ' ECE Flag Count',
        ' Down/Up Ratio', ' Average Packet Size', ' Avg Fwd Segment Size',
        ' Avg Bwd Segment Size', ' Fwd Header Length.1', 'Fwd Avg Bytes/Bulk',
        ' Fwd Avg Packets/Bulk', ' Fwd Avg Bulk Rate', ' Bwd Avg Bytes/Bulk',
        ' Bwd Avg Packets/Bulk', 'Bwd Avg Bulk Rate', 'Subflow Fwd Packets',
        ' Subflow Fwd Bytes', ' Subflow Bwd Packets', ' Subflow Bwd Bytes',
        'Init_Win_bytes_forward', ' Init_Win_bytes_backward', ' act_data_pkt_fwd',
        ' min_seg_size_forward', 'Active Mean', ' Active Std', ' Active Max',
        ' Active Min', 'Idle Mean', ' Idle Std', ' Idle Max', ' Idle Min'
    ]
    
    # Generate random data for 78 features
    data = np.random.rand(num_samples, 78) * 1000
    df = pd.DataFrame(data, columns=columns)
    
    # Add ' Label' column
    labels = [
        'BENIGN', 'DoS Hulk', 'PortScan', 'DDoS', 
        'FTP-Patator', 'SSH-Patator', 'Web Attack  Brute Force', 
        'Bot', 'Infiltration'
    ]
    df[' Label'] = np.random.choice(labels, num_samples, p=[0.7, 0.05, 0.05, 0.05, 0.03, 0.03, 0.03, 0.03, 0.03])
    
    # Save to data/raw
    os.makedirs(config.RAW_DATA_DIR, exist_ok=True)
    out_path = os.path.join(config.RAW_DATA_DIR, 'mock_cicids2017.csv')
    df.to_csv(out_path, index=False)
    
    print(f" Mock dataset saved to {out_path}")
    print("The Data Explorer will now work!")

if __name__ == "__main__":
    generate_mock_dataset()
