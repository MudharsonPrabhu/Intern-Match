
import pandas as pd
import numpy as np
import pickle
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
import re
import os

class InternshipRecommendationEngine:
    """
    AI-powered internship recommendation system using TF-IDF and cosine similarity
    """

    def __init__(self):
        self.processed_df = None
        self.tfidf_matrix = None
        self.tfidf_vectorizer = None
        self.location_encoder = None
        self.sector_encoder = None
        self.similarity_matrix = None

    def load_data_and_models(self):
        """Load processed data and trained models"""
        try:
            # Load processed data
            self.processed_df = pd.read_csv('data/processed_internships.csv')
            print(f"Loaded {len(self.processed_df)} processed internships")

            # Normalize stipend_amount in case older processed data used unscaled values
            if 'stipend_amount' in self.processed_df.columns:
                try:
                    self.processed_df['stipend_amount'] = self.processed_df['stipend_amount'].apply(
                        lambda x: x * 1000 if pd.notna(x) and 0 < float(x) < 100 else x
                    )
                except Exception:
                    pass

            # Load TF-IDF matrix
            self.tfidf_matrix = np.load('data/tfidf_features.npy')
            print(f"Loaded TF-IDF matrix: {self.tfidf_matrix.shape}")

            # Load models
            with open('models/tfidf_vectorizer.pkl', 'rb') as f:
                self.tfidf_vectorizer = pickle.load(f)

            with open('models/location_encoder.pkl', 'rb') as f:
                self.location_encoder = pickle.load(f)

            with open('models/sector_encoder.pkl', 'rb') as f:
                self.sector_encoder = pickle.load(f)

            # Pre-compute similarity matrix for efficiency
            print("Computing similarity matrix...")
            self.similarity_matrix = cosine_similarity(self.tfidf_matrix)
            print("Models and data loaded successfully!")

            return True

        except Exception as e:
            print(f"Error loading data and models: {e}")
            return False

    def preprocess_user_input(self, user_skills, user_interests=''):
        """Preprocess user input to match training data format"""
        # Combine skills and interests
        user_text = f"{' '.join(user_skills)} {user_interests}".lower()

        # Clean text similar to training data
        user_text = re.sub(r'[^a-zA-Z\s]', ' ', user_text)
        user_text = re.sub(r'\s+', ' ', user_text).strip()

        return user_text

    def calculate_skill_match_score(self, user_skills, internship_skills):
        """Calculate Jaccard similarity for skill matching"""
        if not user_skills or not internship_skills:
            return 0.0

        user_skills_set = set([skill.lower().strip() for skill in user_skills])

        # Parse internship skills
        if pd.isna(internship_skills) or internship_skills == 'Not specified':
            return 0.0

        internship_skills_list = [skill.lower().strip() for skill in str(internship_skills).split(',')]
        internship_skills_set = set(internship_skills_list)

        # Calculate Jaccard similarity
        intersection = user_skills_set.intersection(internship_skills_set)
        union = user_skills_set.union(internship_skills_set)

        if len(union) == 0:
            return 0.0

        return len(intersection) / len(union)

    def calculate_location_preference(self, user_location, internship_location, prefer_remote=False):
        """
        Calculate enhanced location preference score with better matching
        """
        if not user_location:
            return 1.0  # No preference, no penalty
        
        user_location = user_location.lower()
        internship_location = internship_location.lower()
        
        # Remote work preference
        if prefer_remote and ('work from home' in internship_location or 'remote' in internship_location):
            return 1.0
        
        # Exact match
        if user_location in internship_location or internship_location in user_location:
            return 1.0
        
        # Enhanced city mappings with more variations
        city_mappings = {
            'bangalore': ['bengaluru', 'bangalore'],
            'mumbai': ['mumbai', 'bombay'],
            'delhi': ['delhi', 'new delhi', 'ncr', 'delhi ncr'],
            'pune': ['pune'],
            'hyderabad': ['hyderabad'],
            'chennai': ['chennai', 'madras'],
            'kolkata': ['kolkata', 'calcutta'],
            'gurgaon': ['gurgaon', 'gurugram'],
            'noida': ['noida'],
            'ahmedabad': ['ahmedabad'],
            'jaipur': ['jaipur'],
            'kochi': ['kochi', 'cochin'],
            'indore': ['indore'],
            'bhopal': ['bhopal'],
            'chandigarh': ['chandigarh'],
            'coimbatore': ['coimbatore'],
            'lucknow': ['lucknow'],
            'nagpur': ['nagpur']
        }
        
        # Check for city variations with higher scores
        for city, variations in city_mappings.items():
            if user_location in [city] + variations:
                if any(var in internship_location for var in [city] + variations):
                    return 1.0
                # Partial match gets higher score
                if any(var in internship_location or internship_location in var for var in [city] + variations):
                    return 0.8
        
        # Check for state-level matching
        state_mappings = {
            'karnataka': ['bangalore', 'bengaluru', 'mysore', 'mangalore'],
            'maharashtra': ['mumbai', 'pune', 'nagpur', 'nashik'],
            'delhi': ['delhi', 'new delhi', 'ncr'],
            'tamil nadu': ['chennai', 'madras', 'coimbatore'],
            'west bengal': ['kolkata', 'calcutta'],
            'gujarat': ['ahmedabad', 'surat', 'vadodara'],
            'rajasthan': ['jaipur', 'udaipur', 'jodhpur'],
            'kerala': ['kochi', 'cochin', 'trivandrum'],
            'madhya pradesh': ['indore', 'bhopal', 'gwalior'],
            'punjab': ['chandigarh', 'ludhiana'],
            'uttar pradesh': ['lucknow', 'kanpur', 'agra']
        }
        
        for state, cities in state_mappings.items():
            if user_location in [state] + cities:
                if any(city in internship_location for city in cities):
                    return 0.7
        
        # Work from home gets good score if no specific location preference
        if 'work from home' in internship_location:
            return 0.8
        
        return 0.2  # Lower penalty for different locations

    def get_recommendations(self, user_skills, preferred_location='', preferred_sector='', 
                          min_stipend=0, prefer_remote=False, location_importance=0.3, top_n=10):
        """
        Generate personalized internship recommendations
        """
        if self.processed_df is None:
            print("Error: Data not loaded. Call load_data_and_models() first.")
            return []

        print(f"Generating recommendations for user with {len(user_skills)} skills...")

        # Preprocess user input
        user_text = self.preprocess_user_input(user_skills)

        # Transform user input using trained TF-IDF vectorizer
        user_tfidf = self.tfidf_vectorizer.transform([user_text])

        # Calculate content similarity (cosine similarity with all internships)
        content_similarities = cosine_similarity(user_tfidf, self.tfidf_matrix)[0]

        # Calculate recommendations
        recommendations = []
        filtered_count = 0
        stipend_filtered = 0
        location_filtered = 0
        sector_filtered = 0

        for idx, row in self.processed_df.iterrows():
            try:
                # Content similarity score (60% weight)
                content_score = content_similarities[idx]

                # Skill matching score (40% weight)
                skill_score = self.calculate_skill_match_score(user_skills, row['skills_required'])

                # Combined similarity score
                combined_score = 0.6 * content_score + 0.4 * skill_score

                # Location preference
                location_score = self.calculate_location_preference(
                    preferred_location, row['location'], prefer_remote
                )

                # Sector preference
                sector_score = 1.0 if preferred_sector == '' or preferred_sector.lower() == row['sector'].lower() else 0.7

                # Stipend filter
                if row['stipend_amount'] < min_stipend:
                    stipend_filtered += 1
                    continue

                # Final weighted score with location importance
                if location_importance > 0:
                    # Weighted combination of content similarity and location preference
                    final_score = (1 - location_importance) * combined_score + location_importance * location_score
                    final_score *= sector_score
                else:
                    # Original scoring when location importance is 0
                    final_score = combined_score * sector_score

                # Create recommendation object
                recommendation = {
                    'internship_id': idx,
                    'title': row['title'],
                    'company': row['company'],
                    'location': row['location'],
                    'sector': row['sector'],
                    'stipend': row['stipend'],
                    'stipend_amount': row['stipend_amount'],
                    'duration': row['duration'],
                    'skills_required': row['skills_required'],
                    'description': row['description'],
                    'application_link': row['application_link'],
                    'content_similarity': content_score,
                    'skill_match': skill_score,
                    'location_match': location_score,
                    'sector_match': sector_score,
                    'final_score': final_score,
                    'match_percentage': min(int(final_score * 100), 100)
                }

                recommendations.append(recommendation)

            except Exception as e:
                print(f"Error processing recommendation for index {idx}: {e}")
                continue

        # Sort by final score and return top N
        recommendations.sort(key=lambda x: x['final_score'], reverse=True)

        # Debug information
        print(f"Generated {len(recommendations)} recommendations")
        print(f"Debug info - Total internships: {len(self.processed_df)}")
        print(f"Debug info - Stipend filtered out: {stipend_filtered}")
        print(f"Debug info - Min stipend filter: {min_stipend}")
        print(f"Debug info - Preferred location: {preferred_location}")
        print(f"Debug info - Preferred sector: {preferred_sector}")
        
        if len(recommendations) == 0:
            print("⚠️ No recommendations found. Possible causes:")
            print(f"   - Stipend filter too high (filtered out {stipend_filtered} internships)")
            print(f"   - Location mismatch (preferred: {preferred_location})")
            print(f"   - Sector mismatch (preferred: {preferred_sector})")
            print(f"   - Skills mismatch (provided: {user_skills})")
        
        return recommendations[:top_n]

    def get_location_statistics(self):
        """
        Get location-based statistics for analytics
        """
        if self.processed_df is None:
            return {}
        
        stats = {
            'total_internships': len(self.processed_df),
            'locations': self.processed_df['location'].value_counts().to_dict(),
            'work_types': self.processed_df.get('work_type', pd.Series(['Not specified'] * len(self.processed_df))).value_counts().to_dict(),
            'top_cities': self.processed_df['location'].value_counts().head(10).to_dict(),
            'remote_percentage': (self.processed_df['location'].str.contains('work from home', case=False, na=False).sum() / len(self.processed_df)) * 100,
            'location_distribution': self.processed_df['location'].value_counts().head(15).to_dict()
        }
        
        return stats

    def get_similar_internships(self, internship_id, top_n=5):
        """Get similar internships based on content similarity"""
        if self.similarity_matrix is None:
            print("Error: Similarity matrix not computed")
            return []

        if internship_id >= len(self.processed_df):
            print("Error: Invalid internship ID")
            return []

        # Get similarity scores for the given internship
        sim_scores = list(enumerate(self.similarity_matrix[internship_id]))

        # Sort by similarity score (excluding self)
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[1:top_n+1]

        similar_internships = []
        for idx, score in sim_scores:
            row = self.processed_df.iloc[idx]
            similar_internships.append({
                'internship_id': idx,
                'title': row['title'],
                'company': row['company'],
                'location': row['location'],
                'sector': row['sector'],
                'similarity_score': score,
                'match_percentage': int(score * 100)
            })

        return similar_internships

    def get_insights_and_stats(self):
        """Get dataset insights and statistics"""
        if self.processed_df is None:
            return {}

        stats = {
            'total_internships': len(self.processed_df),
            'total_companies': self.processed_df['company'].nunique(),
            'total_locations': self.processed_df['location'].nunique(),
            'total_sectors': self.processed_df['sector'].nunique(),
            'avg_stipend': self.processed_df['stipend_amount'].mean(),
            'top_companies': self.processed_df['company'].value_counts().head(10).to_dict(),
            'top_locations': self.processed_df['location'].value_counts().head(10).to_dict(),
            'top_sectors': self.processed_df['sector'].value_counts().head(10).to_dict(),
            'stipend_distribution': {
                'min': self.processed_df['stipend_amount'].min(),
                'max': self.processed_df['stipend_amount'].max(),
                'median': self.processed_df['stipend_amount'].median(),
                'unpaid_percentage': (self.processed_df['stipend_amount'] == 0).mean() * 100
            }
        }

        return stats

    def search_internships(self, query, filters=None):
        """Search internships based on query and filters"""
        if self.processed_df is None:
            return []

        # Convert query to lowercase for matching
        query = query.lower()

        # Filter based on query
        mask = (
            self.processed_df['title'].str.lower().str.contains(query, na=False) |
            self.processed_df['company'].str.lower().str.contains(query, na=False) |
            self.processed_df['sector'].str.lower().str.contains(query, na=False) |
            self.processed_df['skills_required'].str.lower().str.contains(query, na=False)
        )

        filtered_df = self.processed_df[mask]

        # Apply additional filters if provided
        if filters:
            if 'location' in filters and filters['location']:
                filtered_df = filtered_df[filtered_df['location'].str.lower() == filters['location'].lower()]

            if 'sector' in filters and filters['sector']:
                filtered_df = filtered_df[filtered_df['sector'].str.lower() == filters['sector'].lower()]

            if 'min_stipend' in filters and filters['min_stipend']:
                filtered_df = filtered_df[filtered_df['stipend_amount'] >= filters['min_stipend']]

        # Convert to list of dictionaries
        results = []
        for idx, row in filtered_df.head(20).iterrows():  # Limit to top 20 results
            results.append({
                'internship_id': idx,
                'title': row['title'],
                'company': row['company'],
                'location': row['location'],
                'sector': row['sector'],
                'stipend': row['stipend'],
                'stipend_amount': row['stipend_amount'],
                'duration': row['duration'],
                'skills_required': row['skills_required'],
                'description': row['description'][:200] + '...',  # Truncate description
                'application_link': row['application_link']
            })

        return results

# Example usage and testing
def main():
    """Test the recommendation engine"""
    print("🤖 Testing Internship Recommendation Engine")
    print("=" * 50)

    # Initialize engine
    engine = InternshipRecommendationEngine()

    # Load data and models
    if not engine.load_data_and_models():
        print("Failed to load data and models!")
        return

    # Test recommendations
    user_skills = ['Python', 'Machine Learning', 'Data Science', 'SQL']
    preferred_location = 'Bangalore'
    preferred_sector = 'Technology'

    print(f"\nGetting recommendations for user with skills: {user_skills}")
    recommendations = engine.get_recommendations(
        user_skills=user_skills,
        preferred_location=preferred_location,
        preferred_sector=preferred_sector,
        top_n=5
    )

    # Display results
    print("\n=== TOP RECOMMENDATIONS ===")
    for i, rec in enumerate(recommendations, 1):
        print(f"\n{i}. {rec['title']} at {rec['company']}")
        print(f"   Location: {rec['location']}")
        print(f"   Sector: {rec['sector']}")
        print(f"   Stipend: {rec['stipend']}")
        print(f"   Match Score: {rec['match_percentage']}%")
        print(f"   Skills: {rec['skills_required'][:100]}...")

    # Get insights
    stats = engine.get_insights_and_stats()
    print(f"\n=== DATASET INSIGHTS ===")
    print(f"Total Internships: {stats['total_internships']}")
    print(f"Total Companies: {stats['total_companies']}")
    print(f"Average Stipend: ₹{stats['avg_stipend']:.0f}")

    return engine

if __name__ == "__main__":
    main()
