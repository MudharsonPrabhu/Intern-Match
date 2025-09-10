
import pandas as pd
import numpy as np
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
import pickle
import os

try:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
except:
    print("NLTK data download failed, but proceeding...")

class InternshipDataProcessor:
    """
    Process and prepare internship data for recommendation engine
    """

    def __init__(self):
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2),
            lowercase=True
        )
        self.location_encoder = LabelEncoder()
        self.sector_encoder = LabelEncoder()
        self.stemmer = PorterStemmer()

    def clean_text(self, text):
        """Clean and preprocess text data"""
        if pd.isna(text) or text == '':
            return ''

        # Convert to string and lowercase
        text = str(text).lower()

        # Remove special characters and numbers
        text = re.sub(r'[^a-zA-Z\s]', ' ', text)

        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()

        return text

    def extract_and_clean_skills(self, skills_text):
        """Clean and standardize skills data"""
        if pd.isna(skills_text) or skills_text == '' or skills_text == 'Not specified':
            return []

        # Split by comma and clean each skill
        skills = [skill.strip().title() for skill in str(skills_text).split(',')]

        # Remove empty skills
        skills = [skill for skill in skills if skill and skill != '']

        return skills

    def standardize_location(self, location):
        """Standardize location names"""
        if pd.isna(location) or location == '':
            return 'Work from Home'

        location = str(location).strip().title()

        # Handle common variations
        location_mapping = {
            'Wfh': 'Work from Home',
            'Remote': 'Work from Home',
            'Work From Home': 'Work from Home',
            'Bengaluru': 'Bangalore',
            'Mumbai / Bombay': 'Mumbai',
            'New Delhi': 'Delhi',
            'Ncr': 'Delhi NCR',
            'Gurgaon / Gurugram': 'Gurgaon',
            'Hyderabad / Secunderabad': 'Hyderabad'
        }

        return location_mapping.get(location, location)

    def extract_stipend_amount(self, stipend_text):
        """Extract numerical stipend amount from text"""
        if pd.isna(stipend_text) or stipend_text == '':
            return 0

        stipend_text = str(stipend_text).lower()

        # Handle unpaid internships
        if 'unpaid' in stipend_text or 'not disclosed' in stipend_text:
            return 0

        # Extract number using regex
        numbers = re.findall(r'\d+(?:,\d+)*', stipend_text)

        if numbers:
            # Take the first number and remove commas
            amount = int(numbers[0].replace(',', ''))

            # Handle per month vs total stipend
            if 'month' in stipend_text or '/month' in stipend_text:
                # Some scraped entries miss the thousands separator (e.g., 8 instead of 8000)
                # Normalize by scaling small positive amounts
                return amount * 1000 if 0 < amount < 100 else amount
            elif 'total' in stipend_text:
                amount = amount * 1000 if 0 < amount < 100 else amount
                return amount // 6  # Assume 6-month internship for monthly equivalent
            else:
                return amount * 1000 if 0 < amount < 100 else amount

        return 0

    def create_combined_features(self, row):
        """Create combined text features for TF-IDF"""
        features = []

        # Add title (higher weight)
        if pd.notna(row['title']):
            features.extend([row['title']] * 3)

        # Add description (medium weight)
        if pd.notna(row['description']):
            features.extend([row['description']] * 2)

        # Add skills (medium weight)
        if pd.notna(row['skills_required']) and row['skills_required'] != 'Not specified':
            features.extend([row['skills_required']] * 2)

        # Add sector (lower weight)
        if pd.notna(row['sector']):
            features.append(row['sector'])

        # Add company (lower weight)
        if pd.notna(row['company']):
            features.append(row['company'])

        return ' '.join(features)

    def process_data(self, df):
        """Main data processing pipeline"""
        print("Starting data processing...")

        # Make a copy to avoid modifying original
        processed_df = df.copy()

        # Clean text columns
        processed_df['title'] = processed_df['title'].apply(self.clean_text)
        processed_df['description'] = processed_df['description'].apply(self.clean_text)
        processed_df['company'] = processed_df['company'].apply(self.clean_text)

        # Standardize locations
        processed_df['location'] = processed_df['location'].apply(self.standardize_location)

        # Extract stipend amounts
        processed_df['stipend_amount'] = processed_df['stipend'].apply(self.extract_stipend_amount)

        # Process skills
        processed_df['skills_list'] = processed_df['skills_required'].apply(self.extract_and_clean_skills)
        processed_df['skills_count'] = processed_df['skills_list'].apply(len)

        # Create combined features for TF-IDF
        processed_df['combined_features'] = processed_df.apply(self.create_combined_features, axis=1)

        # Remove rows with empty combined features
        processed_df = processed_df[processed_df['combined_features'].str.strip() != '']

        # Encode categorical features
        processed_df['location_encoded'] = self.location_encoder.fit_transform(processed_df['location'])
        processed_df['sector_encoded'] = self.sector_encoder.fit_transform(processed_df['sector'])

        print(f"Processed {len(processed_df)} internships")

        return processed_df

    def create_tfidf_features(self, processed_df):
        """Create TF-IDF features from processed data"""
        print("Creating TF-IDF features...")

        # Fit TF-IDF vectorizer
        tfidf_matrix = self.tfidf_vectorizer.fit_transform(processed_df['combined_features'])

        print(f"TF-IDF matrix shape: {tfidf_matrix.shape}")

        return tfidf_matrix

    def save_processed_data(self, processed_df, tfidf_matrix):
        """Save processed data and models"""
        # Save processed DataFrame
        processed_df.to_csv('data/processed_internships.csv', index=False)
        print("Saved processed data to data/processed_internships.csv")

        # Save TF-IDF matrix
        np.save('data/tfidf_features.npy', tfidf_matrix.toarray())
        print("Saved TF-IDF matrix to data/tfidf_features.npy")

        # Save models
        os.makedirs('models', exist_ok=True)

        with open('models/tfidf_vectorizer.pkl', 'wb') as f:
            pickle.dump(self.tfidf_vectorizer, f)

        with open('models/location_encoder.pkl', 'wb') as f:
            pickle.dump(self.location_encoder, f)

        with open('models/sector_encoder.pkl', 'wb') as f:
            pickle.dump(self.sector_encoder, f)

        print("Saved models to models/ directory")

    def load_models(self):
        """Load saved models"""
        try:
            with open('models/tfidf_vectorizer.pkl', 'rb') as f:
                self.tfidf_vectorizer = pickle.load(f)

            with open('models/location_encoder.pkl', 'rb') as f:
                self.location_encoder = pickle.load(f)

            with open('models/sector_encoder.pkl', 'rb') as f:
                self.sector_encoder = pickle.load(f)

            print("Models loaded successfully")
            return True

        except Exception as e:
            print(f"Error loading models: {e}")
            return False

def main():
    """Main execution function"""
    print("🔄 Starting Data Processing...")
    print("=" * 40)

    # Load raw data
    try:
        df = pd.read_csv('data/internshala_internships_dataset.csv')
        print(f"Loaded {len(df)} internships from dataset")
    except Exception as e:
        print(f"Error loading data: {e}")
        return None

    # Initialize processor
    processor = InternshipDataProcessor()

    # Process data
    processed_df = processor.process_data(df)

    # Create TF-IDF features
    tfidf_matrix = processor.create_tfidf_features(processed_df)

    # Save everything
    processor.save_processed_data(processed_df, tfidf_matrix)

    print("\n✅ Data processing completed!")

    # Print summary
    print("\n=== PROCESSING SUMMARY ===")
    print(f"Total processed internships: {len(processed_df)}")
    print(f"Unique locations: {processed_df['location'].nunique()}")
    print(f"Unique sectors: {processed_df['sector'].nunique()}")
    print(f"Average stipend: ₹{processed_df['stipend_amount'].mean():.0f}")
    print(f"TF-IDF features: {tfidf_matrix.shape[1]}")

    return processed_df, tfidf_matrix

if __name__ == "__main__":
    main()
