import streamlit as st

def load_custom_css():
    """Injects premium global CSS styling into the Streamlit app (Light Theme)."""
    st.markdown("""
    <style>
        /* Import Premium Font */
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

        /* Global Theme */
        html, body, [class*="css"] { 
            font-family: 'Plus Jakarta Sans', sans-serif !important; 
            color: #0f172a;
        }
        
        /* App Background */
        .stApp { 
            background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%) !important; 
        }
        
        /* Hide Default Elements */
        #MainMenu, footer, header { visibility: hidden; }

        /* Premium Headers with Gradient Text */
        .page-header {
            background: rgba(255, 255, 255, 0.7);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(0, 0, 0, 0.05);
            border-radius: 16px;
            padding: 2rem 2.5rem;
            margin-bottom: 2rem;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.05), inset 0 1px 0 rgba(255, 255, 255, 0.5);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }
        
        .page-header:hover {
            transform: translateY(-2px);
            box-shadow: 0 15px 40px rgba(79, 70, 229, 0.1), inset 0 1px 0 rgba(255, 255, 255, 0.8);
        }

        .page-header h2 {
            background: linear-gradient(135deg, #4f46e5, #ec4899);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 2.2rem;
            font-weight: 800;
            margin-bottom: 0.5rem;
            letter-spacing: -0.02em;
        }

        .page-header p { 
            color: #64748b; 
            font-size: 1.05rem; 
            font-weight: 400;
        }

        /* Glassmorphism Metric Cards */
        div[data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.8);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            border: 1px solid rgba(0, 0, 0, 0.05);
            border-radius: 16px;
            padding: 1.5rem;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
            transition: all 0.3s ease;
        }
        
        div[data-testid="stMetric"]:hover {
            border: 1px solid rgba(79, 70, 229, 0.3);
            transform: translateY(-3px);
            box-shadow: 0 8px 30px rgba(79, 70, 229, 0.15);
        }

        div[data-testid="stMetric"] label { 
            color: #64748b !important; 
            font-weight: 600 !important;
            font-size: 0.9rem !important;
            letter-spacing: 0.05em;
            text-transform: uppercase;
        }

        div[data-testid="stMetric"] [data-testid="stMetricValue"] { 
            color: #0f172a !important; 
            font-weight: 800 !important;
            font-size: 2rem !important;
        }

        /* Sidebar Styling */
        [data-testid="stSidebar"] {
            background: rgba(248, 250, 252, 0.95) !important;
            border-right: 1px solid rgba(0, 0, 0, 0.05);
        }
        
        [data-testid="stSidebar"] .stMarkdown h1, [data-testid="stSidebar"] .stMarkdown h2, [data-testid="stSidebar"] .stMarkdown h3 {
            color: #0f172a !important;
        }

        /* Button Styling */
        .stButton>button {
            background: linear-gradient(135deg, #4f46e5, #7c3aed);
            color: white;
            border: none;
            border-radius: 8px;
            padding: 0.5rem 1rem;
            font-weight: 600;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(79, 70, 229, 0.3);
        }
        
        .stButton>button:hover {
            background: linear-gradient(135deg, #4338ca, #6d28d9);
            box-shadow: 0 6px 20px rgba(79, 70, 229, 0.5);
            transform: translateY(-2px);
            color: white !important;
        }

        /* Warning/Success/Info Boxes */
        .stAlert {
            border-radius: 12px;
            border: 1px solid rgba(0, 0, 0, 0.05);
            background: rgba(255, 255, 255, 0.8);
            backdrop-filter: blur(8px);
        }

        /* DataFrames / Tables */
        .stDataFrame {
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid rgba(0, 0, 0, 0.05);
            background: rgba(255, 255, 255, 0.9);
        }

        /* Horizontal Dividers */
        hr {
            border-color: rgba(0, 0, 0, 0.1) !important;
            margin: 2rem 0 !important;
        }
        
        /* Prediction Result Box (For Page 5) */
        .prediction-result {
            background: rgba(255, 255, 255, 0.8);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(0, 0, 0, 0.05);
            border-radius: 16px;
            padding: 2.5rem;
            text-align: center;
            transition: all 0.3s ease;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.05);
        }
        
        .prediction-result:hover {
            border-color: rgba(79, 70, 229, 0.4);
            box-shadow: 0 15px 40px rgba(79, 70, 229, 0.15);
        }

        .pred-class {
            font-size: 2.5rem;
            font-weight: 800;
            margin-bottom: 0.5rem;
            letter-spacing: -0.02em;
            color: #0f172a;
        }

        .pred-confidence {
            font-size: 1.2rem;
            color: #64748b;
            font-weight: 600;
        }
        
        /* Ensure normal markdown text is dark */
        .stMarkdown p {
            color: #334155;
        }
    </style>
    """, unsafe_allow_html=True)
