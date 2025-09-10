# 🇮🇳 Smart Internship Recommendation Platform

An AI-powered internship recommendation system that uses machine learning to match students with relevant internship opportunities from Internshala. Built with a government portal-style interface inspired by the PM Internship Scheme.

![Platform Demo](https://img.shields.io/badge/Status-Ready%20to%20Deploy-brightgreen)
![Python Version](https://img.shields.io/badge/Python-3.8%2B-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🌟 Key Features

- **🤖 AI-Powered Matching**: Uses TF-IDF vectorization and cosine similarity for accurate recommendations
- **🎯 Smart Filtering**: Location, sector, and stipend-based filtering
- **🏛️ Government Portal UI**: Clean, accessible design inspired by PM Internship portal
- **📊 Real-time Analytics**: Interactive dashboards and insights
- **🔍 Advanced Search**: Comprehensive search with multiple filters
- **📱 Responsive Design**: Works on desktop, tablet, and mobile

## 🛠️ Technology Stack

### Backend & ML
- **Python 3.8+**: Core programming language
- **Scikit-learn**: Machine learning algorithms (TF-IDF, Cosine Similarity)
- **Pandas & NumPy**: Data manipulation and analysis
- **NLTK**: Natural language processing
- **BeautifulSoup**: Web scraping from Internshala

### Frontend & Visualization
- **Streamlit**: Web application framework
- **Plotly**: Interactive visualizations
- **Custom CSS**: Government portal-style design

### Data Processing
- **TF-IDF Vectorization**: Content similarity analysis
- **Jaccard Similarity**: Skill matching algorithm
- **Label Encoding**: Categorical feature processing

## 🏗️ Project Structure

```
internship-recommender/
├── src/
│   ├── internshala_webscraper.py    # Web scraping module
│   ├── data_processor.py            # Data preprocessing
│   └── recommendation_engine.py     # ML recommendation logic
├── data/
│   ├── internshala_internships_dataset.csv    # Raw scraped data
│   ├── processed_internships.csv              # Processed data
│   └── tfidf_features.npy                     # TF-IDF matrix
├── models/
│   ├── tfidf_vectorizer.pkl         # Trained TF-IDF vectorizer
│   ├── location_encoder.pkl         # Location label encoder
│   └── sector_encoder.pkl           # Sector label encoder
├── app.py                           # Streamlit web application
├── run.py                           # Main execution script
├── requirements.txt                 # Python dependencies
└── README.md                        # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Internet connection (for web scraping)
- 2GB+ free disk space

### Installation & Setup

1. **Clone or download the project**:
```bash
# If using git
git clone <repository-url>
cd internship-recommender

# Or download and extract the project files
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Run the complete setup**:
```bash
python run.py
```

4. **Follow the interactive menu**:
   - Choose option 5 for "Run Complete Pipeline"
   - Wait for data scraping and processing (5-10 minutes)
   - Launch the web application

### Alternative Manual Setup

```bash
# Step 1: Scrape Internshala data
python src/internshala_webscraper.py

# Step 2: Process data and train models
python src/data_processor.py

# Step 3: Test recommendation engine
python src/recommendation_engine.py

# Step 4: Launch web application
streamlit run app.py
```

## 💻 Usage Guide

### 1. Getting Personalized Recommendations

1. **Open the web application** (usually at `http://localhost:8501`)
2. **Go to "Get Recommendations" tab**
3. **Enter your profile**:
   - Add your skills (comma-separated)
   - Select preferred location
   - Choose preferred sector
   - Set minimum stipend expectation
4. **Click "Get My Recommendations"**
5. **Browse your personalized matches** with match scores

### 2. Searching Internships

1. **Go to "Search Internships" tab**
2. **Enter search keywords** (job title, company, skills)
3. **Apply advanced filters** (location, sector, stipend)
4. **Browse search results**

### 3. Analytics Dashboard

- **View sector distribution** across all internships
- **Analyze location-wise opportunities**
- **Check top companies and statistics**
- **Monitor platform metrics**

## 🤖 How the AI Works

### Recommendation Algorithm

1. **Content Similarity (60% weight)**:
   - Uses TF-IDF vectorization on job descriptions
   - Calculates cosine similarity with user profile
   - Considers title, description, skills, and sector

2. **Skill Matching (40% weight)**:
   - Uses Jaccard similarity for exact skill matching
   - Matches user skills with required skills

3. **Preference Filtering**:
   - Location preference scoring
   - Sector preference weighting  
   - Stipend threshold filtering

4. **Final Scoring**:
   ```python
   final_score = (0.6 * content_similarity + 0.4 * skill_match) 
                 * location_score * sector_score
   ```

## 📊 Data Pipeline

### 1. Data Collection
- **Source**: Internshala.com (20+ categories)
- **Method**: Web scraping with BeautifulSoup
- **Rate Limiting**: 2-5 second delays between requests
- **Data Points**: Title, company, location, skills, stipend, description

### 2. Data Processing
- **Text Cleaning**: Remove special characters, normalize case
- **Skill Extraction**: Keyword-based skill identification
- **Sector Classification**: Automatic categorization
- **Location Standardization**: Consistent location names

### 3. Feature Engineering
- **TF-IDF Vectorization**: 1000 features, 1-2 n-grams
- **Label Encoding**: Location and sector encoding
- **Combined Features**: Weighted text features

### 4. Model Training
- **TF-IDF Vectorizer**: Trained on combined features
- **Similarity Matrix**: Pre-computed for efficiency
- **Model Persistence**: Pickle serialization

## 🎨 UI Design Features

### Government Portal Style
- **Color Scheme**: PM Internship portal inspired
  - Primary Blue: `#1D0A69`
  - Deep Blue: `#0D6EFD` 
  - Government Green: `#198754`
  - Clean White: `#FFFFFF`

### Key UI Elements
- **Header**: Statistics dashboard with key metrics
- **Cards**: Clean internship recommendation cards
- **Navigation**: Tab-based navigation system
- **Forms**: Government-style form elements
- **Charts**: Interactive Plotly visualizations

### Accessibility Features
- **Responsive Design**: Mobile and desktop optimized
- **Color Contrast**: WCAG compliant colors
- **Clear Typography**: Readable fonts and sizes
- **Intuitive Navigation**: Clear information hierarchy

## 📈 Performance Metrics

### Expected Results
- **Recommendation Accuracy**: 70-85% based on skill matching
- **Processing Speed**: <2 seconds for 10 recommendations
- **Data Coverage**: 1000+ internships across 20+ sectors
- **Update Frequency**: Manual refresh (can be automated)

### System Requirements
- **Memory**: 512MB+ RAM for processing
- **Storage**: 100MB+ for data and models
- **Network**: Internet required for initial scraping

## 🔧 Configuration Options

### Scraper Configuration (`internshala_webscraper.py`)
```python
# Modify these parameters in the scraper
categories = ['data-science', 'web-development', ...]  # Add/remove categories
locations = ['bangalore', 'mumbai', ...]               # Target locations
max_pages_per_category = 2                             # Pages to scrape per category
```

### Recommendation Engine (`recommendation_engine.py`)
```python
# Adjust recommendation weights
content_weight = 0.6      # Content similarity importance
skill_weight = 0.4        # Skill matching importance
```

### Web App Configuration (`app.py`)
```python
# Customize UI parameters
DEFAULT_TOP_N = 10        # Default number of recommendations
MAX_RECOMMENDATIONS = 20  # Maximum recommendations
```

## 🚨 Important Notes

### Legal Compliance
- **Web Scraping**: Respects robots.txt and rate limits
- **Data Usage**: For educational/research purposes
- **Attribution**: Proper credit to Internshala as data source

### Limitations
- **Data Freshness**: Manual refresh required
- **Scope**: Limited to Internshala data only
- **Language**: English language internships only
- **Geography**: Primarily Indian internships

### Troubleshooting

**Common Issues**:

1. **"Module not found" errors**:
   ```bash
   pip install -r requirements.txt
   ```

2. **NLTK data missing**:
   ```python
   import nltk
   nltk.download('punkt')
   nltk.download('stopwords')
   ```

3. **Web scraping blocked**:
   - Increase delays in scraper
   - Check internet connection
   - Verify Internshala site accessibility

4. **Memory issues**:
   - Reduce `max_features` in TF-IDF
   - Use smaller dataset for testing
   - Clear browser cache

## 🤝 Contributing

We welcome contributions! Areas for improvement:

- **Additional Data Sources**: LinkedIn, Indeed integration
- **Advanced ML Models**: Deep learning embeddings
- **Real-time Updates**: Automated data refresh
- **Mobile App**: React Native/Flutter version
- **API Development**: REST API for external access

### Development Setup
```bash
# Clone repository
git clone <repo-url>
cd internship-recommender

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or venv\Scripts\activate  # Windows

# Install dev dependencies
pip install -r requirements.txt
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **PM Internship Scheme**: UI design inspiration
- **Internshala**: Primary data source
- **Streamlit Team**: Excellent web framework
- **Scikit-learn**: Powerful ML algorithms
- **BeautifulSoup**: Web scraping capabilities

## 📞 Support

For technical support or questions:

- **Issues**: Create a GitHub issue
- **Documentation**: Refer to this README
- **Community**: Join our development community

---

**Built with ❤️ for Indian students seeking quality internship opportunities**

*This project is not officially affiliated with the Government of India or Internshala*
