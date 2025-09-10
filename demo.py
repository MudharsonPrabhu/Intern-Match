
#!/usr/bin/env python3
"""
Smart Internship Recommendation Platform - Quick Demo
Tests the system with sample data without requiring web scraping
"""

import os
import sys
import pandas as pd

def setup_demo_environment():
    """Set up demo environment with sample data"""
    print("🎬 Setting up demo environment...")

    # Create directories
    os.makedirs('data', exist_ok=True)
    os.makedirs('models', exist_ok=True)
    os.makedirs('src', exist_ok=True)

    # Check if sample data exists
    if not os.path.exists('data/sample_internships_dataset.csv'):
        print("❌ Sample data not found!")
        print("Please run the main script first: python run.py")
        return False

    # Copy sample data as main dataset for demo
    sample_df = pd.read_csv('data/sample_internships_dataset.csv')
    sample_df.to_csv('data/internshala_internships_dataset.csv', index=False)

    print(f"✅ Demo environment ready with {len(sample_df)} sample internships")
    return True

def run_demo_processing():
    """Run data processing with sample data"""
    print("\n🔄 Processing sample data...")

    try:
        sys.path.append('src')
        from src.data_processor import main as processor_main

        result = processor_main()
        print("✅ Data processing completed!")
        return result is not None

    except Exception as e:
        print(f"❌ Processing failed: {e}")
        return False

def run_demo_recommendations():
    """Test recommendation engine with sample queries"""
    print("\n🧪 Testing recommendation engine...")

    try:
        sys.path.append('src')
        from src.recommendation_engine import InternshipRecommendationEngine

        # Initialize engine
        engine = InternshipRecommendationEngine()

        if not engine.load_data_and_models():
            print("❌ Failed to load models")
            return False

        # Test different user profiles
        test_profiles = [
            {
                'name': 'Tech Enthusiast',
                'skills': ['Python', 'Machine Learning', 'SQL'],
                'location': 'Bangalore',
                'sector': 'Technology'
            },
            {
                'name': 'Creative Designer',
                'skills': ['Figma', 'UI/UX Design', 'Photoshop'],
                'location': 'Mumbai',
                'sector': 'Design'
            },
            {
                'name': 'Business Student',
                'skills': ['Excel', 'Analytics', 'Communication'],
                'location': 'Delhi',
                'sector': 'Business Development'
            }
        ]

        print("\n📊 Demo Recommendation Results:")
        print("=" * 60)

        for profile in test_profiles:
            print(f"\n👤 Profile: {profile['name']}")
            print(f"   Skills: {', '.join(profile['skills'])}")
            print(f"   Preferred Location: {profile['location']}")
            print(f"   Preferred Sector: {profile['sector']}")

            recommendations = engine.get_recommendations(
                user_skills=profile['skills'],
                preferred_location=profile['location'],
                preferred_sector=profile['sector'],
                top_n=3
            )

            if recommendations:
                print(f"\n   🎯 Top 3 Recommendations:")
                for i, rec in enumerate(recommendations, 1):
                    print(f"   {i}. {rec['title']} at {rec['company']}")
                    print(f"      Match: {rec['match_percentage']}% | Location: {rec['location']}")
            else:
                print("   ⚠️ No recommendations found")

        # Get and display statistics
        stats = engine.get_insights_and_stats()
        print(f"\n📈 Dataset Statistics:")
        print(f"   Total Internships: {stats['total_internships']}")
        print(f"   Total Companies: {stats['total_companies']}")
        print(f"   Total Locations: {stats['total_locations']}")
        print(f"   Average Stipend: ₹{stats['avg_stipend']:.0f}")

        print("\n✅ Recommendation engine test completed!")
        return True

    except Exception as e:
        print(f"❌ Recommendation test failed: {e}")
        return False

def launch_demo_app():
    """Launch Streamlit demo app"""
    print("\n🚀 Launching Demo Web Application...")
    print("📱 Opening in your default web browser at http://localhost:8501")
    print("\n💡 Demo Features:")
    print("   • Test with pre-loaded sample internships")
    print("   • Try different skill combinations")
    print("   • Explore the government portal-style UI")
    print("   • View analytics and insights")
    print("\n⚠️  Press Ctrl+C to stop the demo")

    try:
        import subprocess
        subprocess.run([sys.executable, '-m', 'streamlit', 'run', 'app.py'])
    except KeyboardInterrupt:
        print("\n👋 Demo stopped by user")
    except Exception as e:
        print(f"❌ Failed to launch demo app: {e}")

def main():
    """Main demo function"""
    print("=" * 70)
    print("🎬 SMART INTERNSHIP RECOMMENDATION PLATFORM - QUICK DEMO")
    print("   Test the AI system with sample Internshala data")
    print("=" * 70)

    # Setup demo environment
    if not setup_demo_environment():
        return

    # Run processing
    if not run_demo_processing():
        return

    # Test recommendations
    if not run_demo_recommendations():
        return

    # Ask user if they want to launch web app
    print("\n" + "=" * 60)
    choice = input("Launch demo web application? (Y/n): ")

    if choice.lower() != 'n':
        launch_demo_app()
    else:
        print("\n✅ Demo completed successfully!")
        print("\n🚀 To launch the web app later, run:")
        print("   streamlit run app.py")

if __name__ == "__main__":
    main()
