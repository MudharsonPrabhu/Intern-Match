
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
import os

# Add src directory to path for imports
sys.path.append('src')

try:
    from src.recommendation_engine import InternshipRecommendationEngine
    from src.data_processor import InternshipDataProcessor
    from src.resume_parser import ResumeParser
except ImportError:
    st.error("Required modules not found. Please run the data processing pipeline first.")
    st.stop()

# Page configuration - Modern Design
st.set_page_config(
    page_title="InternMatch AI - Smart Internship Recommendations",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Modern CSS Design
def load_css():
    st.markdown("""
    <style>
    /* Modern Light Theme Color Palette */
    :root {
        --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        --secondary-gradient: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        --success-gradient: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        --warning-gradient: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
        --dark-gradient: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
        --light-bg: #ffffff;
        --white: #ffffff;
        --text-primary: #000000;
        --text-secondary: #000000;
        --text-muted: #333333;
        --border-light: #e2e8f0;
        --shadow-sm: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);
        --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        --shadow-xl: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
    }

    /* Global Styles */
    .main .block-container {
        padding-top: 1rem;
        padding-left: 1rem;
        padding-right: 1rem;
        max-width: 1400px;
        background-color: #f8fafc;
    }

    /* Main background */
    .stApp {
        background-color: #f8fafc;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {display: none;}

    /* Hero Section */
    .hero-container {
        background: var(--primary-gradient);
        color: white;
        padding: 3rem 2rem;
        border-radius: 20px;
        margin-bottom: 2rem;
        box-shadow: var(--shadow-xl);
        position: relative;
        overflow: hidden;
    }

    .hero-container::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grain" width="100" height="100" patternUnits="userSpaceOnUse"><circle cx="25" cy="25" r="1" fill="white" opacity="0.1"/><circle cx="75" cy="75" r="1" fill="white" opacity="0.1"/><circle cx="50" cy="10" r="0.5" fill="white" opacity="0.1"/><circle cx="10" cy="60" r="0.5" fill="white" opacity="0.1"/><circle cx="90" cy="40" r="0.5" fill="white" opacity="0.1"/></pattern></defs><rect width="100" height="100" fill="url(%23grain)"/></svg>');
        opacity: 0.3;
    }

    .hero-content {
        position: relative;
        z-index: 1;
    }

    .hero-title {
        font-size: 3.5rem;
        font-weight: 800;
        margin-bottom: 1rem;
        text-align: center;
        background: linear-gradient(45deg, #fff, #f0f9ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }

    .hero-subtitle {
        font-size: 1.3rem;
        opacity: 0.95;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 300;
    }

    .hero-stats {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
        gap: 1.5rem;
        margin-top: 2rem;
    }

    .stat-card {
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 16px;
        padding: 1.5rem;
        text-align: center;
        transition: all 0.3s ease;
    }

    .stat-card:hover {
        transform: translateY(-5px);
        background: rgba(255, 255, 255, 0.25);
    }

    .stat-number {
        font-size: 2.5rem;
        font-weight: 700;
        display: block;
        margin-bottom: 0.5rem;
    }

    .stat-label {
        font-size: 0.9rem;
        opacity: 0.9;
        font-weight: 500;
    }

    /* Modern Cards */
    .modern-card {
        background: var(--white);
        border-radius: 20px;
        padding: 2rem;
        margin: 1.5rem 0;
        box-shadow: var(--shadow-lg);
        border: 1px solid var(--border-light);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }

    .modern-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: var(--primary-gradient);
    }

    .modern-card:hover {
        transform: translateY(-8px);
        box-shadow: var(--shadow-xl);
    }

    .recommendation-card {
        background: var(--white);
        border-radius: 20px;
        padding: 2rem;
        margin: 1.5rem 0;
        box-shadow: var(--shadow-md);
        border: 1px solid var(--border-light);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }

    .recommendation-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: var(--success-gradient);
    }

    .recommendation-card:hover {
        transform: translateY(-5px);
        box-shadow: var(--shadow-xl);
    }

    .card-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        margin-bottom: 1.5rem;
    }

    .job-title {
        color: var(--text-primary);
        font-size: 1.6rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        line-height: 1.3;
    }

    .company-name {
        color: var(--text-secondary);
        font-size: 1.1rem;
        font-weight: 600;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .match-score {
        background: var(--success-gradient);
        color: white;
        padding: 0.7rem 1.2rem;
        border-radius: 25px;
        font-weight: 700;
        font-size: 0.9rem;
        box-shadow: var(--shadow-sm);
    }

    .card-details {
        margin: 1.5rem 0;
    }

    .detail-row {
        display: flex;
        margin: 1rem 0;
        align-items: center;
        padding: 0.5rem 0;
    }

    .detail-label {
        font-weight: 600;
        color: var(--text-secondary);
        width: 120px;
        font-size: 0.9rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .detail-value {
        color: var(--text-primary);
        font-size: 0.95rem;
        font-weight: 500;
    }

    /* Modern Buttons */
    .stButton > button {
        background: var(--primary-gradient);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.8rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: var(--shadow-md);
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-lg);
    }

    .apply-button {
        background: var(--success-gradient);
        color: white;
        text-decoration: none;
        padding: 0.8rem 2rem;
        border-radius: 12px;
        font-weight: 600;
        display: inline-block;
        transition: all 0.3s ease;
        box-shadow: var(--shadow-md);
    }

    .apply-button:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-lg);
        text-decoration: none;
        color: white;
    }

    /* Form Styling */
    .form-container {
        background: var(--white);
        border-radius: 20px;
        padding: 2rem;
        box-shadow: var(--shadow-lg);
        border: 1px solid var(--border-light);
    }

    .form-title {
        color: var(--text-primary);
        font-size: 1.5rem;
        font-weight: 700;
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* Input Styling */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > select {
        border-radius: 12px;
        border: 2px solid var(--border-light);
        transition: all 0.3s ease;
    }

    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus,
    .stSelectbox > div > div > select:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }

    /* Sidebar Styling */
    .css-1d391kg {
        background: #ffffff;
    }

    /* Sidebar background */
    .css-1lcbmhc {
        background-color: #ffffff;
    }

    /* Sidebar text */
    .css-1lcbmhc .css-1v0mbdj {
        color: var(--text-primary);
    }

    /* Filter Section */
    .filter-section {
        background: var(--white);
        padding: 2rem;
        border-radius: 20px;
        box-shadow: var(--shadow-md);
        border: 1px solid var(--border-light);
        margin-bottom: 1.5rem;
    }

    .filter-title {
        color: var(--text-primary);
        font-size: 1.3rem;
        font-weight: 700;
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* Metrics Styling */
    .metric-container {
        background: var(--white);
        padding: 1.5rem;
        border-radius: 16px;
        border-left: 4px solid #667eea;
        margin: 1rem 0;
        box-shadow: var(--shadow-sm);
    }

    /* Progress Bar */
    .stProgress .st-bo {
        background: var(--success-gradient);
        border-radius: 10px;
    }

    /* Messages */
    .success-message {
        background: linear-gradient(135deg, rgba(79, 172, 254, 0.1) 0%, rgba(0, 242, 254, 0.1) 100%);
        border-left: 4px solid #4facfe;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
    }

    .warning-message {
        background: linear-gradient(135deg, rgba(67, 233, 123, 0.1) 0%, rgba(56, 249, 215, 0.1) 100%);
        border-left: 4px solid #43e97b;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
    }

    .error-message {
        background: linear-gradient(135deg, rgba(240, 147, 251, 0.1) 0%, rgba(245, 87, 108, 0.1) 100%);
        border-left: 4px solid #f093fb;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
        background: #ffffff;
        padding: 0.5rem;
        border-radius: 16px;
        border: 1px solid var(--border-light);
    }

    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 12px;
        padding: 1rem 1.5rem;
        border: none;
        font-weight: 600;
        transition: all 0.3s ease;
        color: var(--text-primary);
    }

    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(102, 126, 234, 0.1);
        color: var(--text-primary);
    }

    .stTabs [aria-selected="true"] {
        background: var(--primary-gradient);
        color: white;
        box-shadow: var(--shadow-md);
    }

    /* Animations */
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    .fade-in-up {
        animation: fadeInUp 0.6s ease-out;
    }

    @keyframes pulse {
        0%, 100% {
            transform: scale(1);
        }
        50% {
            transform: scale(1.05);
        }
    }

    .pulse {
        animation: pulse 2s infinite;
    }

    /* Comprehensive Light Theme Fix */
    
    /* Force all text to black except specific exceptions */
    * {
        color: #000000 !important;
    }

    /* Streamlit App Background */
    .stApp {
        background-color: #f8fafc !important;
    }

    /* Main Container */
    .main .block-container {
        background-color: #f8fafc !important;
    }

    /* All Streamlit Components */
    .stMarkdown,
    .stText,
    .stMarkdown p,
    .stMarkdown h1,
    .stMarkdown h2,
    .stMarkdown h3,
    .stMarkdown h4,
    .stMarkdown h5,
    .stMarkdown h6,
    .stMarkdown li,
    .stMarkdown span,
    .stMarkdown div,
    .stMarkdown strong,
    .stMarkdown em {
        color: #000000 !important;
        background-color: transparent !important;
    }

    /* Form Labels */
    .stSelectbox label,
    .stTextInput label,
    .stTextArea label,
    .stNumberInput label,
    .stSlider label,
    .stCheckbox label,
    .stRadio label,
    .stMultiSelect label {
        color: #000000 !important;
        font-weight: 600 !important;
        background-color: transparent !important;
    }

    /* Input Fields - All Types */
    .stSelectbox > div > div > div,
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stNumberInput > div > div > input,
    .stSlider > div > div > div,
    input[type="number"],
    input[type="text"],
    input[type="email"],
    input[type="password"],
    textarea,
    select {
        background-color: #ffffff !important;
        color: #000000 !important;
        border: 1px solid #e2e8f0 !important;
    }

    /* Placeholder Text - Make it dark */
    input::placeholder,
    textarea::placeholder {
        color: #666666 !important;
        opacity: 1 !important;
    }

    /* Webkit placeholder styling */
    input::-webkit-input-placeholder,
    textarea::-webkit-input-placeholder {
        color: #666666 !important;
        opacity: 1 !important;
    }

    /* Firefox placeholder styling */
    input::-moz-placeholder,
    textarea::-moz-placeholder {
        color: #666666 !important;
        opacity: 1 !important;
    }

    /* IE placeholder styling */
    input:-ms-input-placeholder,
    textarea:-ms-input-placeholder {
        color: #666666 !important;
        opacity: 1 !important;
    }

    /* Selectbox Dropdown */
    .stSelectbox > div > div > div[data-baseweb="select"] {
        background-color: #ffffff !important;
        color: #000000 !important;
    }

    /* Selectbox Options */
    .stSelectbox ul,
    .stSelectbox li {
        background-color: #ffffff !important;
        color: #000000 !important;
    }

    /* Checkbox Styling */
    .stCheckbox > div > div {
        background-color: #ffffff !important;
        color: #000000 !important;
    }

    /* Slider Styling */
    .stSlider > div > div > div {
        background-color: #ffffff !important;
        color: #000000 !important;
    }

    /* Metrics */
    .stMetric,
    .stMetric > div,
    .stMetric > div > div,
    .stMetric > div > div > div {
        color: #000000 !important;
        background-color: transparent !important;
    }

    /* DataFrames and Tables */
    .stDataFrame,
    .stDataFrame table,
    .stDataFrame th,
    .stDataFrame td,
    .stTable,
    .stTable table,
    .stTable th,
    .stTable td {
        color: #000000 !important;
        background-color: #ffffff !important;
    }

    /* Expander */
    .streamlit-expanderHeader {
        background-color: #ffffff !important;
        color: #000000 !important;
    }

    .streamlit-expanderContent {
        background-color: #ffffff !important;
        color: #000000 !important;
    }

    /* Success/Error/Warning Messages */
    .stSuccess,
    .stError,
    .stWarning,
    .stInfo {
        background-color: #ffffff !important;
        color: #000000 !important;
        border: 1px solid #e2e8f0 !important;
    }

    /* Progress Bar */
    .stProgress > div > div > div {
        background-color: #667eea !important;
    }

    /* Recommendation Button with Hover Effects */
    .stButton > button {
        color: #000000 !important;
        background-color: #ffffff !important;
        background: #ffffff !important;
        border: 2px solid #667eea !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1) !important;
        position: relative !important;
        overflow: hidden !important;
        cursor: pointer !important;
    }

    /* Hover effect for the button */
    .stButton > button:hover {
        background-color: #667eea !important;
        background: #667eea !important;
        color: #ffffff !important;
        border-color: #667eea !important;
        transform: translateY(-3px) !important;
        box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4) !important;
    }

    /* Active state */
    .stButton > button:active {
        transform: translateY(-1px) !important;
        box-shadow: 0 5px 10px rgba(102, 126, 234, 0.3) !important;
    }

    /* Focus state */
    .stButton > button:focus {
        outline: none !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.2) !important;
    }

    /* Force button styling */
    button[data-testid="baseButton-secondary"] {
        background-color: #ffffff !important;
        background: #ffffff !important;
        color: #000000 !important;
        border: 2px solid #667eea !important;
    }

    /* All button elements */
    button {
        background-color: #ffffff !important;
        background: #ffffff !important;
        color: #000000 !important;
    }

    /* Additional button hover effects */
    div[data-testid="stButton"] > button,
    div[data-testid="stButton"] button,
    .stButton > div > div > button,
    .stButton > div > button,
    .stButton button {
        background-color: #ffffff !important;
        background: #ffffff !important;
        color: #000000 !important;
        border: 2px solid #667eea !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1) !important;
        cursor: pointer !important;
    }

    div[data-testid="stButton"] > button:hover,
    div[data-testid="stButton"] button:hover,
    .stButton > div > div > button:hover,
    .stButton > div > button:hover,
    .stButton button:hover {
        background-color: #667eea !important;
        background: #667eea !important;
        color: #ffffff !important;
        border-color: #667eea !important;
        transform: translateY(-3px) !important;
        box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4) !important;
    }

    /* Form submit button specific styling */
    form button[type="submit"],
    .stForm button[type="submit"] {
        background-color: #ffffff !important;
        background: #ffffff !important;
        color: #000000 !important;
        border: 2px solid #667eea !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1) !important;
        cursor: pointer !important;
    }

    form button[type="submit"]:hover,
    .stForm button[type="submit"]:hover {
        background-color: #667eea !important;
        background: #667eea !important;
        color: #ffffff !important;
        border-color: #667eea !important;
        transform: translateY(-3px) !important;
        box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4) !important;
    }

    /* Override any gradient backgrounds */
    .stButton > button[style*="background"],
    .stButton > div > button[style*="background"] {
        background: #ffffff !important;
        background-color: #ffffff !important;
    }

    /* Tabs - keep active tab text white */
    .stTabs [aria-selected="true"] {
        color: white !important;
    }

    /* Hero section - keep text white */
    .hero-container,
    .hero-container * {
        color: white !important;
    }

    /* Apply button - keep text white */
    .apply-button {
        color: white !important;
    }

    /* Match score - keep text white */
    .match-score {
        color: white !important;
    }

    /* Chart and Graph Text Colors */
    .js-plotly-plot .plotly .xtick text,
    .js-plotly-plot .plotly .ytick text,
    .js-plotly-plot .plotly .legend text,
    .js-plotly-plot .plotly .gtitle text,
    .js-plotly-plot .plotly .g-xtitle text,
    .js-plotly-plot .plotly .g-ytitle text,
    .plotly .xtick text,
    .plotly .ytick text,
    .plotly .legend text,
    .plotly .gtitle text,
    .plotly .g-xtitle text,
    .plotly .g-ytitle text {
        fill: #000000 !important;
        color: #000000 !important;
    }

    /* Sidebar Complete Fix */
    .css-1d391kg,
    .css-1lcbmhc,
    .css-1v0mbdj,
    .css-1y4p8pa {
        background-color: #ffffff !important;
        color: #000000 !important;
    }

    /* Sidebar text elements */
    .css-1d391kg *,
    .css-1lcbmhc *,
    .css-1v0mbdj *,
    .css-1y4p8pa * {
        color: #000000 !important;
    }

    /* Additional Dark Theme Fixes */
    
    /* BaseWeb Components (Streamlit's UI library) */
    [data-baseweb="select"] {
        background-color: #ffffff !important;
        color: #000000 !important;
    }

    [data-baseweb="select"] > div {
        background-color: #ffffff !important;
        color: #000000 !important;
    }

    /* Dropdown menus */
    [role="listbox"],
    [role="option"] {
        background-color: #ffffff !important;
        color: #000000 !important;
    }

    /* Input focus states */
    input:focus,
    textarea:focus,
    select:focus {
        background-color: #ffffff !important;
        color: #000000 !important;
        border-color: #667eea !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1) !important;
    }

    /* Remove any dark backgrounds */
    .stApp > div,
    .stApp > div > div,
    .main .block-container > div {
        background-color: #f8fafc !important;
    }

    /* Ensure all text in custom components is black */
    .modern-card,
    .form-container,
    .filter-section {
        background-color: #ffffff !important;
        color: #000000 !important;
    }

    .modern-card *,
    .form-container *,
    .filter-section * {
        color: #000000 !important;
    }

    /* Fix any remaining dark elements */
    .stSelectbox [data-baseweb="select"] > div {
        background-color: #ffffff !important;
        color: #000000 !important;
    }

    /* Number input spinner buttons */
    .stNumberInput input[type="number"]::-webkit-outer-spin-button,
    .stNumberInput input[type="number"]::-webkit-inner-spin-button {
        background-color: #ffffff !important;
        color: #000000 !important;
        border: 1px solid #e2e8f0 !important;
    }

    /* Number input spinner styling */
    input[type="number"]::-webkit-outer-spin-button,
    input[type="number"]::-webkit-inner-spin-button {
        background-color: #ffffff !important;
        color: #000000 !important;
        border: 1px solid #e2e8f0 !important;
        opacity: 1 !important;
    }

    /* Number input container */
    .stNumberInput > div > div {
        background-color: #ffffff !important;
    }

    /* Number input buttons */
    .stNumberInput button {
        background-color: #ffffff !important;
        color: #000000 !important;
        border: 1px solid #e2e8f0 !important;
    }

    /* File Uploader Styling */
    .stFileUploader > div > div {
        background-color: #ffffff !important;
        border: 2px solid #e2e8f0 !important;
        border-radius: 12px !important;
    }

    .stFileUploader > div > div > div {
        background-color: #ffffff !important;
        color: #000000 !important;
    }

    .stFileUploader label {
        color: #000000 !important;
        background-color: #ffffff !important;
    }

    /* File uploader drag and drop area */
    .stFileUploader > div {
        background-color: #ffffff !important;
        border: 2px dashed #667eea !important;
        border-radius: 12px !important;
        min-height: 200px !important;
        padding: 2rem !important;
    }

    .stFileUploader > div:hover {
        border-color: #764ba2 !important;
        background-color: #f8fafc !important;
    }

    /* File uploader text */
    .stFileUploader p,
    .stFileUploader div,
    .stFileUploader span {
        color: #000000 !important;
    }

    /* Upload button */
    .stFileUploader button {
        background-color: #667eea !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.8rem 1.5rem !important;
        font-size: 1rem !important;
    }

    .stFileUploader button:hover {
        background-color: #764ba2 !important;
    }

    /* Drag and drop area content */
    .stFileUploader > div > div[data-testid="stFileUploaderDropzone"] {
        background-color: #ffffff !important;
        color: #000000 !important;
        min-height: 150px !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
        align-items: center !important;
        padding: 2rem !important;
    }

    /* File uploader icon and text */
    .stFileUploader > div > div > div > div {
        background-color: #ffffff !important;
        color: #000000 !important;
    }

    /* Override any dark backgrounds */
    .stFileUploader * {
        background-color: #ffffff !important;
        color: #000000 !important;
    }

    /* Specific drag and drop styling */
    [data-testid="stFileUploaderDropzone"] {
        background-color: #ffffff !important;
        border: 2px dashed #667eea !important;
        border-radius: 12px !important;
        min-height: 200px !important;
        padding: 2rem !important;
    }

    [data-testid="stFileUploaderDropzone"]:hover {
        background-color: #f8fafc !important;
        border-color: #764ba2 !important;
    }

    /* Responsive Design */
    @media (max-width: 768px) {
        .hero-title {
            font-size: 2.5rem;
        }
        
        .hero-stats {
            grid-template-columns: repeat(2, 1fr);
        }
        
        .card-header {
            flex-direction: column;
            gap: 1rem;
        }
    }

    </style>
    """, unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    if 'engine' not in st.session_state:
        st.session_state.engine = None
    if 'recommendations' not in st.session_state:
        st.session_state.recommendations = []
    if 'user_profile' not in st.session_state:
        st.session_state.user_profile = {}

@st.cache_resource
def load_recommendation_engine():
    """Load and cache the recommendation engine"""
    engine = InternshipRecommendationEngine()
    if engine.load_data_and_models():
        return engine
    return None

@st.cache_resource
def load_resume_parser():
    """Load and cache the resume parser"""
    return ResumeParser()

def get_resume_recommendations(engine, resume_data, stats, location_preference_override='', location_importance=0.4):
    """Get internship recommendations based on resume data with location preferences"""
    try:
        # Extract skills from resume
        skills = resume_data.get('skills', [])
        if not skills:
            return []
        
        # Use override location preference if provided, otherwise use resume location
        if location_preference_override:
            location_preference = location_preference_override
        else:
            location_preference = resume_data.get('location_preference', '')
        
        # Determine sector based on skills
        sector_preference = determine_sector_from_skills(skills)
        
        # Get recommendations with location importance
        recommendations = engine.get_recommendations(
            user_skills=skills,
            preferred_location=location_preference,
            preferred_sector=sector_preference,
            location_importance=location_importance,
            top_n=10
        )
        
        return recommendations
    except Exception as e:
        st.error(f"Error getting resume recommendations: {e}")
        return []

def determine_sector_from_skills(skills):
    """Determine preferred sector based on skills"""
    tech_skills = ['python', 'java', 'javascript', 'react', 'node.js', 'machine learning', 'data science']
    design_skills = ['ui/ux', 'figma', 'photoshop', 'illustrator', 'design']
    business_skills = ['marketing', 'sales', 'business', 'finance', 'management']
    
    skills_lower = [skill.lower() for skill in skills]
    
    if any(skill in skills_lower for skill in tech_skills):
        return 'Technology'
    elif any(skill in skills_lower for skill in design_skills):
        return 'Design'
    elif any(skill in skills_lower for skill in business_skills):
        return 'Business Development'
    else:
        return 'Technology'  # Default

def format_stipend(stipend_amount):
    """Format stipend amount for display"""
    if stipend_amount == 0:
        return "Unpaid"
    else:
        return f"₹{stipend_amount:,}"

def display_header(stats=None):
    """Display modern hero section"""
    st.markdown("""
    <div class="hero-container fade-in-up">
        <div class="hero-content">
            <div class="hero-title">🚀 InternMatch AI</div>
            <div class="hero-subtitle">Discover Your Perfect Internship with AI-Powered Recommendations</div>
            <div class="hero-stats">
                <div class="stat-card">
                <span class="stat-number">{}</span>
                    <span class="stat-label">📊 Total Internships</span>
            </div>
                <div class="stat-card">
                <span class="stat-number">{}</span>
                    <span class="stat-label">🏢 Companies</span>
            </div>
                <div class="stat-card">
                <span class="stat-number">{}</span>
                    <span class="stat-label">📍 Locations</span>
            </div>
                <div class="stat-card">
                <span class="stat-number">₹{:.0f}</span>
                    <span class="stat-label">💰 Avg Stipend</span>
                </div>
            </div>
        </div>
    </div>
    """.format(
        stats['total_internships'] if stats else "...",
        stats['total_companies'] if stats else "...",
        stats['total_locations'] if stats else "...",
        stats['avg_stipend'] if stats else 0
    ), unsafe_allow_html=True)

def display_recommendation_card(rec, rank):
    """Display a single recommendation in modern card style"""
    st.markdown(f"""
    <div class="recommendation-card fade-in-up">
        <div class="card-header">
            <div>
                <div class="job-title">{rec['title']}</div>
                <div class="company-name">🏢 {rec['company']}</div>
            </div>
            <div class="match-score">{rec['match_percentage']}% Match</div>
        </div>
        <div class="card-details">
            <div class="detail-row">
                <span class="detail-label">📍 Location</span>
                <span class="detail-value">{rec['location']}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">🏭 Sector</span>
                <span class="detail-value">{rec['sector']}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">💰 Stipend</span>
                <span class="detail-value">{format_stipend(rec['stipend_amount'])}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">⏱️ Duration</span>
                <span class="detail-value">{rec['duration']}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">🛠️ Skills</span>
                <span class="detail-value">{rec['skills_required'][:80]}...</span>
            </div>
        </div>
        <div style="margin-top: 1.5rem; text-align: center;">
            <a href="{rec['application_link']}" target="_blank" class="apply-button">
                Apply Now 🚀
            </a>
        </div>
    </div>
    """, unsafe_allow_html=True)

def create_charts(stats):
    """Create modern visualization charts"""

    # Modern color palette
    modern_colors = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe', '#43e97b', '#38f9d7']

    # Sector distribution chart
    sector_data = pd.DataFrame(list(stats['top_sectors'].items()), 
                             columns=['Sector', 'Count'])
    fig_sector = px.bar(sector_data, x='Count', y='Sector', 
                       orientation='h', 
                       title="Top Internship Sectors",
                       color='Count',
                       color_continuous_scale=['#667eea', '#764ba2'])
    fig_sector.update_layout(
        height=400,
        showlegend=False,
        title_font_size=18,
        title_font_color='#000000',
        font=dict(family="Arial, sans-serif", size=12, color='#000000'),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=0, r=0, t=40, b=0),
        xaxis=dict(tickfont=dict(color='#000000')),
        yaxis=dict(tickfont=dict(color='#000000'))
    )
    fig_sector.update_traces(marker_line_width=0)

    # Location distribution chart  
    location_data = pd.DataFrame(list(stats['top_locations'].items()), 
                               columns=['Location', 'Count'])
    fig_location = px.pie(location_data, values='Count', names='Location',
                         title="Internships by Location",
                         color_discrete_sequence=modern_colors)
    fig_location.update_traces(
        textinfo='percent+label',
        textfont_size=12,
        marker_line_width=2,
        marker_line_color='white'
    )
    fig_location.update_layout(
        height=400,
        title_font_size=18,
        title_font_color='#000000',
        font=dict(family="Arial, sans-serif", size=12, color='#000000'),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=0, r=0, t=40, b=0),
        showlegend=True,
        legend=dict(
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.01,
            font=dict(color='#000000')
        )
    )

    return fig_sector, fig_location

def main():
    """Main application function"""

    # Load CSS and initialize
    load_css()
    init_session_state()

    # Load recommendation engine
    with st.spinner("Loading AI Recommendation Engine..."):
        engine = load_recommendation_engine()

    if engine is None:
        st.error("❌ Failed to load recommendation engine. Please run data processing first.")
        st.info("Run the following commands to set up the system:")
        st.code("""
        python src/internshala_webscraper.py
        python src/data_processor.py
        """)
        return

    # Get dataset statistics including location data
    stats = engine.get_insights_and_stats()
    location_stats = engine.get_location_statistics()
    
    # Merge location stats into main stats
    stats.update(location_stats)

    # Display header
    display_header(stats)

    # Main application layout
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🎯 Get Recommendations", "📄 Resume Parser", "🔍 Search Internships", "📊 Analytics", "ℹ️ About"])

    with tab1:
        st.markdown('<div class="form-container">', unsafe_allow_html=True)
        st.markdown('<div class="form-title">🎯 Get Your Perfect Internship Match</div>', unsafe_allow_html=True)

        col1, col2 = st.columns([2, 1])

        with col1:
            # User input form - modern style
            with st.form("recommendation_form"):
                st.markdown("### 📝 Tell us about yourself")
                st.markdown("Share your skills and preferences to get personalized recommendations")

                # Skills input with auto-suggestions
                skills_input = st.text_area(
                    "🛠️ Your Skills (comma-separated)", 
                    placeholder="e.g., Python, Machine Learning, Data Science, Web Development, React, SQL",
                    height=120,
                    help="Enter your skills separated by commas for better matching"
                )

                col1_form, col2_form = st.columns(2)

                with col1_form:
                    # Enhanced location options
                    location_options = [
                        "", "Work from Home", "Any Location",
                        "Bangalore", "Mumbai", "Delhi", "Pune", "Hyderabad", "Chennai",
                        "Kolkata", "Gurgaon", "Noida", "Ahmedabad", "Jaipur", "Kochi",
                        "Indore", "Bhopal", "Chandigarh", "Coimbatore", "Lucknow", "Nagpur"
                    ]
                    
                    preferred_location = st.selectbox(
                        "📍 Preferred Location",
                        location_options,
                        help="Select your preferred work location. Choose 'Work from Home' for remote opportunities or 'Any Location' for flexibility."
                    )

                    preferred_sector = st.selectbox(
                        "🏭 Preferred Sector",
                        [""] + list(stats['top_sectors'].keys()),
                        help="Select your preferred industry sector"
                    )

                with col2_form:
                    min_stipend = st.number_input(
                        "💰 Minimum Stipend (₹/month)",
                        min_value=0,
                        max_value=100000,
                        value=0,
                        step=1000,
                        help="Minimum stipend expectation per month"
                    )

                    prefer_remote = st.checkbox(
                        "🏠 Prefer Work from Home",
                        help="Check if you prefer remote internships"
                    )
                    
                    # Location importance slider
                    location_importance = st.slider(
                        "📍 Location Importance",
                        min_value=0.0,
                        max_value=1.0,
                        value=0.3,
                        step=0.1,
                        help="How important is location matching? Higher values prioritize location preferences."
                    )

                    top_n = st.slider(
                        "📊 Number of Recommendations",
                        min_value=5,
                        max_value=20,
                        value=10,
                        help="How many recommendations do you want?"
                    )

                submitted = st.form_submit_button("🚀 Get My Recommendations", use_container_width=True)

                if submitted:
                    if skills_input.strip():
                        user_skills = [skill.strip() for skill in skills_input.split(',') if skill.strip()]

                        with st.spinner("🤖 AI is analyzing your profile and finding best matches..."):
                            recommendations = engine.get_recommendations(
                                user_skills=user_skills,
                                preferred_location=preferred_location,
                                preferred_sector=preferred_sector,
                                min_stipend=min_stipend,
                                prefer_remote=prefer_remote,
                                location_importance=location_importance,
                                top_n=top_n
                            )

                        st.session_state.recommendations = recommendations
                        st.session_state.user_profile = {
                            'skills': user_skills,
                            'location': preferred_location,
                            'sector': preferred_sector,
                            'min_stipend': min_stipend
                        }

                        if recommendations and len(recommendations) > 0:
                            st.success(f"✅ Found {len(recommendations)} personalized recommendations!")
                        else:
                            st.warning("⚠️ No recommendations found. Try adjusting your preferences or skills.")
                            
                            # Show troubleshooting tips
                            with st.expander("🔧 Troubleshooting Tips"):
                                st.markdown("""
                                **Common reasons for no recommendations:**
                                
                                1. **💰 Stipend too high**: Try lowering your minimum stipend requirement
                                2. **📍 Location too specific**: Try selecting "Any Location" or "Work from Home"
                                3. **🏭 Sector mismatch**: Try selecting a different sector or leave blank
                                4. **🛠️ Skills too specific**: Try adding more general skills like "Python", "Marketing", "Design"
                                5. **📊 Location importance**: Try lowering the location importance slider
                                
                                **Quick fixes to try:**
                                - Set minimum stipend to ₹0
                                - Select "Any Location" 
                                - Add common skills like "Communication", "Teamwork", "Problem Solving"
                                - Lower location importance to 0.1
                                """)
                    else:
                        st.error("❌ Please enter at least one skill to get recommendations.")

        with col2:
            # Quick stats and tips
            st.markdown('<div class="modern-card">', unsafe_allow_html=True)
            st.markdown('<div class="filter-title">📊 Dataset Stats</div>', unsafe_allow_html=True)
            
            # Show key statistics to help users
            if stats:
                col_stat1, col_stat2 = st.columns(2)
                
                with col_stat1:
                    st.metric("Total Internships", f"{stats.get('total_internships', 0):,}")
                    st.metric("Avg Stipend", f"₹{stats.get('avg_stipend', 0):.0f}")
                
                with col_stat2:
                    st.metric("Total Locations", f"{stats.get('total_locations', 0)}")
                    st.metric("Unpaid %", f"{stats.get('stipend_distribution', {}).get('unpaid_percentage', 0):.1f}%")
            
            st.markdown('<div class="filter-title">💡 Pro Tips</div>', unsafe_allow_html=True)
            st.markdown("""
            <div style="font-size: 0.95rem; line-height: 1.7; color: var(--text-secondary);">
            <div style="margin-bottom: 1rem; padding: 1rem; background: rgba(102, 126, 234, 0.1); border-radius: 12px; border-left: 4px solid #667eea;">
            <strong>🎯 Be Specific:</strong> Add specific technical skills for better matches
            </div>
            <div style="margin-bottom: 1rem; padding: 1rem; background: rgba(79, 172, 254, 0.1); border-radius: 12px; border-left: 4px solid #4facfe;">
            <strong>🌍 Location Flexible?</strong> Consider remote internships for more options
            </div>
            <div style="margin-bottom: 1rem; padding: 1rem; background: rgba(67, 233, 123, 0.1); border-radius: 12px; border-left: 4px solid #43e97b;">
            <strong>🔄 Try Different Sectors:</strong> Explore various industry combinations
            </div>
            <div style="padding: 1rem; background: rgba(240, 147, 251, 0.1); border-radius: 12px; border-left: 4px solid #f093fb;">
            <strong>📚 Skill Development:</strong> Look for internships that teach new skills
            </div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

            # Quick stats
            if stats:
                st.markdown('<div class="modern-card">', unsafe_allow_html=True)
                st.markdown('<div class="filter-title">📈 Platform Insights</div>', unsafe_allow_html=True)
                st.metric("Total Internships", f"{stats['total_internships']:,}")
                st.metric("Average Stipend", f"₹{stats['avg_stipend']:,.0f}")
                st.metric("Unpaid Internships", f"{stats['stipend_distribution']['unpaid_percentage']:.1f}%")
                st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        # Display recommendations
        if st.session_state.recommendations:
            st.markdown("---")
            st.markdown("## 🎯 Your Personalized Recommendations")

            for i, rec in enumerate(st.session_state.recommendations, 1):
                display_recommendation_card(rec, i)

    with tab2:
        st.markdown('<div class="form-container">', unsafe_allow_html=True)
        st.markdown('<div class="form-title">📄 Resume Parser & AI Recommendations</div>', unsafe_allow_html=True)
        st.markdown("Upload your resume and get personalized internship recommendations based on your skills and experience")

        # Load resume parser
        resume_parser = load_resume_parser()

        col1, col2 = st.columns([1, 1])

        with col1:
            st.markdown("### 📤 Upload Your Resume")
            uploaded_file = st.file_uploader(
                "Choose a resume file",
                type=['pdf', 'docx', 'txt'],
                help="Supported formats: PDF, DOCX, TXT"
            )

            if uploaded_file is not None:
                # Save uploaded file temporarily
                with st.spinner("Processing your resume..."):
                    try:
                        # Create temporary file
                        temp_path = f"temp_resume_{uploaded_file.name}"
                        with open(temp_path, "wb") as f:
                            f.write(uploaded_file.getbuffer())
                        
                        # Parse resume
                        resume_data = resume_parser.parse_resume(temp_path)
                        
                        # Clean up temporary file
                        os.remove(temp_path)
                        
                        if 'error' in resume_data:
                            st.error(f"Error parsing resume: {resume_data['error']}")
                        else:
                            st.success("✅ Resume parsed successfully!")
                            
                            # Store in session state
                            st.session_state.resume_data = resume_data
                            
                    except Exception as e:
                        st.error(f"Error processing file: {e}")

        with col2:
            st.markdown("### 📋 Resume Analysis")
            if 'resume_data' in st.session_state and st.session_state.resume_data:
                resume_data = st.session_state.resume_data
                
                # Display extracted information
                st.markdown("**🎯 Extracted Skills:**")
                if resume_data.get('skills'):
                    skills_text = ", ".join(resume_data['skills'][:10])  # Show first 10 skills
                    st.markdown(f"*{skills_text}*")
                else:
                    st.markdown("*No skills detected*")
                
                st.markdown("**🎓 Education Level:**")
                education_level = resume_data.get('experience_level', 'Unknown')
                st.markdown(f"*{education_level}*")
                
                st.markdown("**📍 Location Preference:**")
                location = resume_data.get('location_preference', 'Not specified')
                st.markdown(f"*{location}*")
                
                st.markdown("**📧 Contact Info:**")
                contact = resume_data.get('contact', {})
                if contact.get('email'):
                    st.markdown(f"*Email: {contact['email']}*")
                if contact.get('phone'):
                    st.markdown(f"*Phone: {contact['phone']}*")

        # Get recommendations based on resume
        if 'resume_data' in st.session_state and st.session_state.resume_data:
            st.markdown("---")
            st.markdown("### 🚀 Get Recommendations Based on Your Resume")
            
            # Location preference override
            st.markdown("#### 📍 Location Preferences")
            col_pref1, col_pref2 = st.columns(2)
            
            with col_pref1:
                # Enhanced location options for resume-based recommendations
                resume_location_options = [
                    "", "Work from Home", "Any Location",
                    "Bangalore", "Mumbai", "Delhi", "Pune", "Hyderabad", "Chennai",
                    "Kolkata", "Gurgaon", "Noida", "Ahmedabad", "Jaipur", "Kochi",
                    "Indore", "Bhopal", "Chandigarh", "Coimbatore", "Lucknow", "Nagpur"
                ]
                
                resume_location_preference = st.selectbox(
                    "📍 Override Location Preference",
                    resume_location_options,
                    help="Override the location preference detected from your resume"
                )
            
            with col_pref2:
                resume_location_importance = st.slider(
                    "📍 Location Importance",
                    min_value=0.0,
                    max_value=1.0,
                    value=0.4,
                    step=0.1,
                    help="How important is location matching for your recommendations?"
                )
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("🎯 Get Resume-Based Recommendations", use_container_width=True):
                    with st.spinner("🤖 Analyzing your resume and finding perfect matches..."):
                        recommendations = get_resume_recommendations(
                            engine, 
                            st.session_state.resume_data, 
                            stats,
                            resume_location_preference,
                            resume_location_importance
                        )
                        st.session_state.resume_recommendations = recommendations
                        
                        if recommendations and len(recommendations) > 0:
                            st.success(f"✅ Found {len(recommendations)} personalized recommendations based on your resume!")
                        else:
                            st.warning("⚠️ No recommendations found. Try uploading a resume with more detailed skills.")
            
            with col2:
                if st.button("🔄 Clear Resume Data", use_container_width=True):
                    if 'resume_data' in st.session_state:
                        del st.session_state.resume_data
                    if 'resume_recommendations' in st.session_state:
                        del st.session_state.resume_recommendations
                    st.success("✅ Resume data cleared!")
                    st.rerun()
            
            with col3:
                if st.button("📊 View Resume Details", use_container_width=True):
                    st.session_state.show_resume_details = True

        # Display resume-based recommendations
        if 'resume_recommendations' in st.session_state and st.session_state.resume_recommendations:
            st.markdown("---")
            st.markdown("## 🎯 Your Resume-Based Recommendations")
            
            for i, rec in enumerate(st.session_state.resume_recommendations, 1):
                display_recommendation_card(rec, i)

        # Show detailed resume analysis
        if 'show_resume_details' in st.session_state and st.session_state.show_resume_details:
            st.markdown("---")
            st.markdown("### 📊 Detailed Resume Analysis")
            
            if 'resume_data' in st.session_state:
                resume_data = st.session_state.resume_data
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**🎯 All Skills Detected:**")
                    if resume_data.get('skills'):
                        for skill in resume_data['skills']:
                            st.markdown(f"• {skill}")
                    else:
                        st.markdown("*No skills detected*")
                    
                    st.markdown("**🎓 Education Information:**")
                    education = resume_data.get('education', [])
                    if education:
                        for edu in education:
                            st.markdown(f"• {edu.get('degree', 'N/A')}")
                    else:
                        st.markdown("*No education information detected*")
                
                with col2:
                    st.markdown("**💼 Work Experience:**")
                    experience = resume_data.get('experience', [])
                    if experience:
                        for exp in experience:
                            company = exp.get('company', 'Unknown Company')
                            position = exp.get('position', 'Unknown Position')
                            st.markdown(f"• {position} at {company}")
                    else:
                        st.markdown("*No work experience detected*")
                    
                    st.markdown("**📞 Contact Information:**")
                    contact = resume_data.get('contact', {})
                    for key, value in contact.items():
                        st.markdown(f"• {key.title()}: {value}")
                
                if st.button("❌ Close Details"):
                    del st.session_state.show_resume_details
                    st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    with tab3:
        st.markdown('<div class="form-container">', unsafe_allow_html=True)
        st.markdown('<div class="form-title">🔍 Search Internships</div>', unsafe_allow_html=True)
        st.markdown("Find internships by keywords, company, or specific criteria")

        col1, col2 = st.columns([3, 1])

        with col1:
            search_query = st.text_input(
                "Search for internships",
                placeholder="e.g., Python Developer, Data Science, Marketing, React, Machine Learning",
                help="Search by job title, company, skills, or sector"
            )

        with col2:
            search_button = st.button("🔍 Search", use_container_width=True)

        # Filters
        with st.expander("🔧 Advanced Filters"):
            col1_filter, col2_filter, col3_filter = st.columns(3)

            with col1_filter:
                # Enhanced location filter
                location_filter_options = [
                    "", "Work from Home", "Any Location",
                    "Bangalore", "Mumbai", "Delhi", "Pune", "Hyderabad", "Chennai",
                    "Kolkata", "Gurgaon", "Noida", "Ahmedabad", "Jaipur", "Kochi",
                    "Indore", "Bhopal", "Chandigarh", "Coimbatore", "Lucknow", "Nagpur"
                ]
                filter_location = st.selectbox("📍 Location", location_filter_options)

            with col2_filter:
                filter_sector = st.selectbox("🏭 Sector", [""] + list(stats['top_sectors'].keys()))

            with col3_filter:
                filter_min_stipend = st.number_input("💰 Min Stipend (₹)", min_value=0, value=0, step=1000)
                
            # Additional filters
            col4_filter, col5_filter = st.columns(2)
            
            with col4_filter:
                filter_work_type = st.selectbox(
                    "💼 Work Type", 
                    ["", "Work from Home", "On-site", "Hybrid"],
                    help="Filter by work arrangement type"
                )
                
            with col5_filter:
                filter_experience = st.selectbox(
                    "🎯 Experience Level",
                    ["", "Fresher", "1-2 years", "3+ years"],
                    help="Filter by required experience level"
                )
        
        st.markdown('</div>', unsafe_allow_html=True)

        if search_button and search_query:
            filters = {
                'location': filter_location,
                'sector': filter_sector,
                'min_stipend': filter_min_stipend,
                'work_type': filter_work_type,
                'experience_level': filter_experience
            }

            with st.spinner("Searching internships..."):
                search_results = engine.search_internships(search_query, filters)

            if search_results and len(search_results) > 0:
                st.success(f"🎉 Found {len(search_results)} internships matching your search!")

                for result in search_results:
                    with st.container():
                        st.markdown(f"""
                        <div class="recommendation-card fade-in-up">
                            <div class="card-header">
                                <div>
                            <div class="job-title">{result['title']}</div>
                            <div class="company-name">🏢 {result['company']}</div>
                                </div>
                            </div>
                            <div class="card-details">
                                <div class="detail-row">
                                    <span class="detail-label">📍 Location</span>
                                    <span class="detail-value">{result['location']}</span>
                                </div>
                                <div class="detail-row">
                                    <span class="detail-label">🏭 Sector</span>
                                    <span class="detail-value">{result['sector']}</span>
                                </div>
                                <div class="detail-row">
                                    <span class="detail-label">💰 Stipend</span>
                                    <span class="detail-value">{format_stipend(result['stipend_amount'])}</span>
                                </div>
                            </div>
                            <div style="margin-top: 1.5rem; text-align: center;">
                                <a href="{result['application_link']}" target="_blank" class="apply-button">
                                    Apply Now 🚀
                                </a>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
            else:
                st.warning("🔍 No internships found matching your search criteria. Try different keywords or filters.")

    with tab4:
        st.markdown('<div class="form-container">', unsafe_allow_html=True)
        st.markdown('<div class="form-title">📊 Platform Analytics</div>', unsafe_allow_html=True)
        st.markdown("Comprehensive insights and statistics about available internships")

        if stats:
            # Create and display charts
            fig_sector, fig_location = create_charts(stats)

            col1, col2 = st.columns(2)

            with col1:
                st.markdown('<div class="modern-card">', unsafe_allow_html=True)
                st.plotly_chart(fig_sector, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)

            with col2:
                st.markdown('<div class="modern-card">', unsafe_allow_html=True)
                st.plotly_chart(fig_location, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)

            # Location-based insights
            st.markdown("### 📍 Location Insights")
            
            col1_loc, col2_loc, col3_loc = st.columns(3)
            
            with col1_loc:
                st.markdown('<div class="stat-card">', unsafe_allow_html=True)
                st.metric(
                    label="🏠 Remote Opportunities",
                    value=f"{stats.get('remote_percentage', 0):.1f}%",
                    help="Percentage of internships offering work from home"
                )
                st.markdown('</div>', unsafe_allow_html=True)
            
            with col2_loc:
                st.markdown('<div class="stat-card">', unsafe_allow_html=True)
                top_city = list(stats.get('top_cities', {}).keys())[0] if stats.get('top_cities') else "N/A"
                top_city_count = list(stats.get('top_cities', {}).values())[0] if stats.get('top_cities') else 0
                st.metric(
                    label="🏆 Top City",
                    value=f"{top_city}",
                    delta=f"{top_city_count} internships",
                    help="City with the most internship opportunities"
                )
                st.markdown('</div>', unsafe_allow_html=True)
            
            with col3_loc:
                st.markdown('<div class="stat-card">', unsafe_allow_html=True)
                total_locations = len(stats.get('locations', {}))
                st.metric(
                    label="🌍 Total Locations",
                    value=f"{total_locations}",
                    help="Number of different cities/locations with internships"
                )
                st.markdown('</div>', unsafe_allow_html=True)
            
            # Work type distribution
            if stats.get('work_types'):
                st.markdown("### 💼 Work Type Distribution")
                work_type_data = stats['work_types']
                
                col1_wt, col2_wt = st.columns(2)
                
                with col1_wt:
                    fig_work_type = px.pie(
                        values=list(work_type_data.values()),
                        names=list(work_type_data.keys()),
                        title="Work Arrangement Types",
                        color_discrete_sequence=px.colors.qualitative.Set3
                    )
                    fig_work_type.update_layout(
                        title_font_color='#000000',
                        font_color='#000000',
                        showlegend=True,
                        legend=dict(font_color='#000000')
                    )
                    st.plotly_chart(fig_work_type, use_container_width=True)
                
                with col2_wt:
                    # Top locations bar chart
                    if stats.get('location_distribution'):
                        fig_top_locations = px.bar(
                            x=list(stats['location_distribution'].keys()),
                            y=list(stats['location_distribution'].values()),
                            title="Top 15 Locations by Internship Count",
                            color=list(stats['location_distribution'].values()),
                            color_continuous_scale='viridis'
                        )
                        fig_top_locations.update_layout(
                            title_font_color='#000000',
                            font_color='#000000',
                            xaxis_title="Location",
                            yaxis_title="Number of Internships",
                            xaxis=dict(tickangle=45),
                            showlegend=False
                        )
                        st.plotly_chart(fig_top_locations, use_container_width=True)

            # Detailed statistics
            st.markdown("### 📈 Key Statistics")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.markdown('<div class="modern-card">', unsafe_allow_html=True)
                st.metric("📊 Total Internships", f"{stats['total_internships']:,}")
                st.metric("🏢 Total Companies", f"{stats['total_companies']:,}")
                st.markdown('</div>', unsafe_allow_html=True)

            with col2:
                st.markdown('<div class="modern-card">', unsafe_allow_html=True)
                st.metric("💰 Average Stipend", f"₹{stats['avg_stipend']:,.0f}")
                st.metric("📊 Median Stipend", f"₹{stats['stipend_distribution']['median']:,.0f}")
                st.markdown('</div>', unsafe_allow_html=True)

            with col3:
                st.markdown('<div class="modern-card">', unsafe_allow_html=True)
                st.metric("💎 Max Stipend", f"₹{stats['stipend_distribution']['max']:,.0f}")
                st.metric("🆓 Unpaid %", f"{stats['stipend_distribution']['unpaid_percentage']:.1f}%")
                st.markdown('</div>', unsafe_allow_html=True)

            # Top companies table
            st.markdown("### 🏢 Top Companies by Internship Count")
            top_companies_df = pd.DataFrame(list(stats['top_companies'].items()), 
                                          columns=['Company', 'Number of Internships'])
            st.markdown('<div class="modern-card">', unsafe_allow_html=True)
            st.dataframe(top_companies_df, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)

    with tab5:
        st.markdown('<div class="form-container">', unsafe_allow_html=True)
        st.markdown('<div class="form-title">ℹ️ About InternMatch AI</div>', unsafe_allow_html=True)
        st.markdown("Your intelligent internship discovery platform powered by advanced AI")

        st.markdown("""
        <div class="modern-card">
        <div class="filter-title">🚀 AI-Powered Internship Matching</div>
        <p style="font-size: 1.1rem; line-height: 1.7; color: var(--text-secondary); margin-bottom: 2rem;">
        InternMatch AI revolutionizes how students discover internships by leveraging cutting-edge machine learning 
        to provide personalized recommendations that match your skills, preferences, and career goals.
        </p>

        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 2rem; margin: 2rem 0;">
        <div style="padding: 1.5rem; background: rgba(102, 126, 234, 0.1); border-radius: 16px; border-left: 4px solid #667eea;">
        <h4 style="color: var(--text-primary); margin-bottom: 1rem;">🤖 How It Works</h4>
        <ul style="color: var(--text-secondary); line-height: 1.6;">
        <li><strong>Data Collection:</strong> Scrapes internship data from Internshala</li>
        <li><strong>AI Processing:</strong> Uses TF-IDF vectorization and cosine similarity</li>
        <li><strong>Smart Matching:</strong> Combines content similarity (60%) and skill matching (40%)</li>
        <li><strong>Personalization:</strong> Considers location, sector, and stipend preferences</li>
        </ul>
        </div>

        <div style="padding: 1.5rem; background: rgba(79, 172, 254, 0.1); border-radius: 16px; border-left: 4px solid #4facfe;">
        <h4 style="color: var(--text-primary); margin-bottom: 1rem;">🛠️ Technology Stack</h4>
        <ul style="color: var(--text-secondary); line-height: 1.6;">
        <li><strong>Backend:</strong> Python, Scikit-learn, Pandas, NLTK</li>
        <li><strong>Frontend:</strong> Streamlit with Modern UI Design</li>
        <li><strong>Data Source:</strong> Internshala (Web Scraping with BeautifulSoup)</li>
        <li><strong>ML Models:</strong> TF-IDF Vectorization, Cosine Similarity, Jaccard Similarity</li>
        <li><strong>Resume Parsing:</strong> PyPDF2, python-docx, pdfplumber for multi-format support</li>
        <li><strong>Text Processing:</strong> Regex patterns, NLP techniques for skill extraction</li>
        </ul>
        </div>
        </div>

        <div style="padding: 1.5rem; background: rgba(67, 233, 123, 0.1); border-radius: 16px; border-left: 4px solid #43e97b;">
        <h4 style="color: var(--text-primary); margin-bottom: 1rem;">🎯 Key Features</h4>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1rem;">
        <div>✨ AI-powered personalized recommendations</div>
        <div>📄 Resume parser with automatic skill extraction</div>
        <div>🔍 Real-time internship search and filtering</div>
        <div>🎨 Modern, intuitive user interface</div>
        <div>📊 Comprehensive analytics and insights</div>
        <div>🔗 Direct application links to Internshala</div>
        <div>📱 Responsive design for all devices</div>
        <div>🤖 Smart sector detection from resume skills</div>
        </div>
        </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### 📞 Support & Contact")
        st.markdown('<div class="modern-card">', unsafe_allow_html=True)
        st.info("💬 For technical support, feature requests, or general queries, please contact our development team. We're here to help you find your perfect internship!")
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()
