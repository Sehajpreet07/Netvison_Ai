import React, { useState } from 'react';
import { UploadCloud, FileSpreadsheet, Activity, ShieldAlert, CheckCircle, ShieldCheck } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend } from 'recharts';

const FEATURE_NAMES = [
  "Fwd Packet Length Max", "Avg Fwd Segment Size", "Subflow Fwd Bytes",
  "Total Length of Fwd Packets", "Flow IAT Max", "Average Packet Size",
  "Bwd Packet Length Std", "Flow Duration", "Avg Bwd Segment Size",
  "Bwd Packets/s", "Packet Length Mean", "Init_Win_bytes_forward",
  "Init_Win_bytes_backward", "Packet Length Std", "Fwd IAT Max"
];

const COLORS = ['#007bff', '#dc3545', '#ffc107', '#17a2b8', '#6610f2', '#e83e8c', '#28a745'];

export default function Predictor() {
  const [activeTab, setActiveTab] = useState('manual');
  
  // Manual Tab State
  const [formData, setFormData] = useState({});
  const [manualPrediction, setManualPrediction] = useState(null);

  // Batch Upload Tab State
  const [file, setFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [batchResults, setBatchResults] = useState(null);

  const handleInputChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleManualSubmit = async (e) => {
    e.preventDefault();
    try {
      const response = await fetch(`http://${window.location.hostname}:8000/api/predict`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ features: formData }),
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      setManualPrediction((await response.json()).predicted_class);
    } catch (error) {
      console.error('Prediction error:', error);
      alert('Could not reach the prediction server.');
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setBatchResults(null);
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
      setBatchResults(null);
    }
  };

  const handleUploadSubmit = async () => {
    if (!file) return;
    setIsUploading(true);
    setBatchResults(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch(`http://${window.location.hostname}:8000/api/predict/upload`, {
        method: 'POST',
        body: formData,
      });
      const data = await response.json();
      if (data.status === 'success') {
        setBatchResults(data);
      } else {
        alert('Error processing file: ' + (data.detail || data.message));
      }
    } catch (error) {
      console.error("Upload error:", error);
      alert('Error uploading file to server.');
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-12 w-full">
      
      <div className="text-center mb-10">
        <h1 className="text-3xl font-bold text-slate-800 mb-2">Network Threat <span className="text-blue-600">Predictor</span></h1>
        <p className="text-slate-500">Analyze network flows manually or run batch predictions on entire datasets.</p>
      </div>

      <div className="flex justify-center mb-8">
        <div className="bg-slate-100 p-1 rounded-lg inline-flex">
          <button 
            onClick={() => setActiveTab('manual')}
            className={`px-6 py-2 rounded-md font-semibold text-sm transition-all duration-200 flex items-center gap-2 ${
              activeTab === 'manual' ? 'bg-white text-blue-600 shadow-sm' : 'text-slate-500 hover:text-slate-700'
            }`}
          >
            <Activity className="w-4 h-4" />
            Manual Entry
          </button>
          <button 
            onClick={() => setActiveTab('batch')}
            className={`px-6 py-2 rounded-md font-semibold text-sm transition-all duration-200 flex items-center gap-2 ${
              activeTab === 'batch' ? 'bg-white text-blue-600 shadow-sm' : 'text-slate-500 hover:text-slate-700'
            }`}
          >
            <FileSpreadsheet className="w-4 h-4" />
            Batch Upload (.csv)
          </button>
        </div>
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
        
        {/* MANUAL TAB */}
        {activeTab === 'manual' && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="p-10">
            <div className="mb-8 border-b border-slate-100 pb-4">
              <h2 className="text-xl font-semibold text-slate-700">Packet Details</h2>
              <p className="text-slate-500 text-sm">Please fill the below information for a single network flow.</p>
            </div>

            <form onSubmit={handleManualSubmit}>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-x-8 gap-y-6">
                {FEATURE_NAMES.map((feature, idx) => (
                  <div key={idx} className="flex flex-col space-y-2">
                    <label className="text-sm font-semibold text-slate-600">{feature}</label>
                    <input
                      type="number"
                      step="any"
                      name={feature}
                      onChange={handleInputChange}
                      placeholder={`Enter value`}
                      className="w-full bg-[#f8fafc] border border-slate-200 rounded px-4 py-2.5 text-sm focus:outline-none focus:border-blue-400 focus:bg-white transition-colors"
                    />
                  </div>
                ))}
              </div>

              <div className="mt-10 flex justify-center">
                 <button type="submit" className="bg-[#007bff] hover:bg-blue-600 text-white px-10 py-3 rounded-full font-semibold transition-colors shadow-lg shadow-blue-500/30">
                   Predict Attack
                 </button>
              </div>
            </form>

            <AnimatePresence>
              {manualPrediction && (
                <motion.div 
                  initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}
                  className={`mt-8 p-6 rounded-lg text-center border ${
                    manualPrediction === 'Benign' ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'
                  }`}
                >
                   <h3 className="text-sm font-bold text-slate-500 uppercase tracking-wider mb-2">Prediction Result</h3>
                   <div className="flex items-center justify-center space-x-3">
                     {manualPrediction === 'Benign' ? <ShieldCheck className="w-8 h-8 text-green-500" /> : <ShieldAlert className="w-8 h-8 text-red-500" />}
                     <p className={`text-3xl font-black ${manualPrediction === 'Benign' ? 'text-green-600' : 'text-red-600'}`}>
                        {manualPrediction}
                     </p>
                   </div>
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>
        )}

        {/* BATCH UPLOAD TAB */}
        {activeTab === 'batch' && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="p-10">
            
            {!batchResults && (
              <div 
                className="border-2 border-dashed border-slate-300 rounded-xl p-16 text-center hover:bg-slate-50 hover:border-blue-400 transition-colors cursor-pointer group"
                onDragOver={handleDragOver}
                onDrop={handleDrop}
                onClick={() => document.getElementById('csv-upload').click()}
              >
                <input 
                  type="file" 
                  id="csv-upload" 
                  accept=".csv" 
                  className="hidden" 
                  onChange={handleFileChange} 
                />
                
                <div className="flex justify-center mb-4">
                  <div className="p-4 bg-blue-50 rounded-full group-hover:bg-blue-100 transition-colors">
                    <UploadCloud className="w-12 h-12 text-blue-500" />
                  </div>
                </div>
                
                {file ? (
                  <div>
                    <h3 className="text-xl font-bold text-slate-700 mb-2">{file.name}</h3>
                    <p className="text-slate-500">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
                    <button 
                      onClick={(e) => { e.stopPropagation(); handleUploadSubmit(); }}
                      disabled={isUploading}
                      className="mt-6 bg-blue-600 hover:bg-blue-700 text-white px-8 py-2.5 rounded-full font-semibold transition-colors disabled:opacity-50"
                    >
                      {isUploading ? 'Analyzing Dataset...' : 'Start Batch Analysis'}
                    </button>
                  </div>
                ) : (
                  <div>
                    <h3 className="text-xl font-bold text-slate-700 mb-2">Upload Dataset</h3>
                    <p className="text-slate-500">Drag and drop your network traffic <span className="font-semibold text-slate-700">.csv</span> file here, or click to browse.</p>
                  </div>
                )}
              </div>
            )}

            {isUploading && (
              <div className="mt-8">
                <div className="h-2 w-full bg-slate-100 rounded-full overflow-hidden">
                  <motion.div 
                    initial={{ width: "0%" }}
                    animate={{ width: "100%" }}
                    transition={{ duration: 3, ease: "linear" }}
                    className="h-full bg-blue-500"
                  />
                </div>
                <p className="text-center text-sm text-slate-500 mt-2 font-medium animate-pulse">Running DenseNet121 Inference...</p>
              </div>
            )}

            {/* BATCH RESULTS DASHBOARD */}
            {batchResults && (
              <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
                <div className="flex items-center justify-between mb-8 border-b border-slate-100 pb-4">
                  <div>
                    <h2 className="text-2xl font-bold text-slate-800">Batch Analysis Report</h2>
                    <p className="text-slate-500 text-sm">File: <span className="font-medium">{batchResults.filename}</span></p>
                  </div>
                  <button 
                    onClick={() => { setBatchResults(null); setFile(null); }}
                    className="text-sm font-semibold text-blue-600 hover:text-blue-800"
                  >
                    Upload New Dataset
                  </button>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                  <div className="bg-slate-50 p-6 rounded-lg border border-slate-200">
                    <p className="text-sm font-semibold text-slate-500 mb-1">Total Flows Analyzed</p>
                    <h3 className="text-3xl font-bold text-slate-800">{batchResults.total_flows.toLocaleString()}</h3>
                  </div>
                  <div className="bg-green-50 p-6 rounded-lg border border-green-200">
                    <p className="text-sm font-semibold text-green-600 mb-1">Benign Traffic (Safe)</p>
                    <h3 className="text-3xl font-bold text-green-700">{batchResults.benign_flows.toLocaleString()}</h3>
                  </div>
                  <div className="bg-red-50 p-6 rounded-lg border border-red-200">
                    <p className="text-sm font-semibold text-red-600 mb-1">Threats Detected</p>
                    <h3 className="text-3xl font-bold text-red-700">{batchResults.malicious_flows.toLocaleString()}</h3>
                  </div>
                </div>

                {batchResults.malicious_flows > 0 && (
                  <div className="bg-white p-6 rounded-lg border border-slate-200 shadow-sm flex flex-col md:flex-row items-center">
                    <div className="w-full md:w-1/2">
                      <h3 className="text-lg font-bold text-slate-700 mb-2">Threat Breakdown</h3>
                      <p className="text-sm text-slate-500 mb-6">Distribution of detected attack vectors across the dataset.</p>
                      
                      <div className="space-y-3">
                        {Object.entries(batchResults.threat_distribution).map(([type, count], index) => (
                          <div key={type} className="flex justify-between items-center">
                            <div className="flex items-center">
                              <span className="w-3 h-3 rounded-full mr-3" style={{ backgroundColor: COLORS[index % COLORS.length] }}></span>
                              <span className="font-medium text-slate-700">{type}</span>
                            </div>
                            <span className="font-bold text-slate-800">{count.toLocaleString()}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                    <div className="w-full md:w-1/2 h-[300px] mt-6 md:mt-0">
                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                          <Pie
                            data={Object.entries(batchResults.threat_distribution).map(([name, value]) => ({ name, value }))}
                            cx="50%" cy="50%"
                            innerRadius={60} outerRadius={100}
                            paddingAngle={5}
                            dataKey="value"
                            stroke="none"
                          >
                            {Object.entries(batchResults.threat_distribution).map((entry, index) => (
                              <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                            ))}
                          </Pie>
                          <Tooltip contentStyle={{ borderRadius: '8px' }} />
                        </PieChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                )}
              </motion.div>
            )}

          </motion.div>
        )}

      </div>
    </div>
  );
}
