
#!/usr/bin/env python3
"""
Smart Internship Recommendation Platform - Main Execution Script
Builds an AI-powered internship recommendation system using only Internshala data
"""

import os
import sys
import subprocess
import time

def print_banner():
    """Print application banner"""
    print("=" * 70)
    print("🇮🇳  SMART INTERNSHIP RECOMMENDATION PLATFORM")
    print("    AI-Powered • Internshala Data • Government Portal Style")
    print("=" * 70)

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = [
        'requests', 'beautifulsoup4', 'pandas', 'numpy', 
        'scikit-learn', 'nltk', 'streamlit', 'plotly'
    ]

    print("📦 Checking dependencies...")
    missing_packages = []

    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - Missing")
            missing_packages.append(package)

    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        print("Installing missing packages...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing_packages)
        print("✅ All packages installed successfully!")

    return True

def run_data_collection():
    """Run data collection from Internshala"""
    print("\n🔄 STEP 1: Data Collection from Internshala")
    print("-" * 50)

    if os.path.exists('data/internshala_internships_dataset.csv'):
        print("📁 Dataset already exists!")
        choice = input("Do you want to re-scrape data? This may take time. (y/N): ")
        if choice.lower() != 'y':
            print("✅ Using existing dataset")
            return True

    print("🕷️  Starting web scraping (this may take 5-10 minutes)...")
    try:
        # Import and run scraper
        sys.path.append('src')
        from src.internshala_webscraper import main as scraper_main

        scraper_main()
        print("✅ Data collection completed!")
        return True

    except Exception as e:
        print(f"❌ Data collection failed: {e}")
        return False

def run_data_processing():
    """Run data processing and model training"""
    print("\n🔄 STEP 2: Data Processing & Model Training")
    print("-" * 50)

    if not os.path.exists('data/internshala_internships_dataset.csv'):
        print("❌ Dataset not found! Please run data collection first.")
        return False

    print("🤖 Processing data and training ML models...")
    try:
        sys.path.append('src')
        from src.data_processor import main as processor_main

        processor_main()
        print("✅ Data processing completed!")
        return True

    except Exception as e:
        print(f"❌ Data processing failed: {e}")
        return False

def test_recommendation_engine():
    """Test the recommendation engine"""
    print("\n🔄 STEP 3: Testing Recommendation Engine")
    print("-" * 50)

    if not os.path.exists('data/processed_internships.csv'):
        print("❌ Processed data not found! Please run data processing first.")
        return False

    print("🧪 Testing recommendation engine...")
    try:
        sys.path.append('src')
        from src.recommendation_engine import main as engine_main

        engine_main()
        print("✅ Recommendation engine test completed!")
        return True

    except Exception as e:
        print(f"❌ Recommendation engine test failed: {e}")
        return False

def launch_web_app():
    """Launch Streamlit web application"""
    print("\n🚀 STEP 4: Launching Web Application")
    print("-" * 50)

    print("🌐 Starting Streamlit application...")
    print("📱 The app will open in your default web browser")
    print("🔗 URL: http://localhost:8501")
    print("\n⚠️  Press Ctrl+C to stop the application")

    try:
        subprocess.run([sys.executable, '-m', 'streamlit', 'run', 'app.py'])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Failed to launch web app: {e}")

def show_menu():
    """Show interactive menu"""
    while True:
        print("\n📋 MENU OPTIONS")
        print("1. 🕷️  Scrape Internshala Data")
        print("2. 🤖 Process Data & Train Models") 
        print("3. 🧪 Test Recommendation Engine")
        print("4. 🚀 Launch Web Application")
        print("5. 🔄 Run Complete Pipeline")
        print("6. ❌ Exit")

        choice = input("\nSelect an option (1-6): ").strip()

        if choice == '1':
            run_data_collection()
        elif choice == '2':
            run_data_processing()
        elif choice == '3':
            test_recommendation_engine()
        elif choice == '4':
            launch_web_app()
        elif choice == '5':
            run_complete_pipeline()
        elif choice == '6':
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please select 1-6.")

def run_complete_pipeline():
    """Run the complete pipeline"""
    print("\n🔄 Running Complete Pipeline...")
    print("=" * 50)

    steps = [
        ("Data Collection", run_data_collection),
        ("Data Processing", run_data_processing),
        ("Engine Testing", test_recommendation_engine)
    ]

    for step_name, step_function in steps:
        print(f"\n🔄 Running {step_name}...")
        if not step_function():
            print(f"❌ Pipeline failed at {step_name}")
            return False
        time.sleep(1)

    print("\n✅ Complete pipeline executed successfully!")
    print("🚀 Ready to launch web application!")

    launch_choice = input("\nLaunch web application now? (Y/n): ")
    if launch_choice.lower() != 'n':
        launch_web_app()

    return True

def main():
    """Main execution function"""
    print_banner()

    # Check dependencies
    if not check_dependencies():
        print("❌ Failed to install dependencies")
        return

    # Create directory structure if needed
    os.makedirs('data', exist_ok=True)
    os.makedirs('models', exist_ok=True)
    os.makedirs('src', exist_ok=True)

    print("\n✅ Environment setup complete!")

    # Show menu
    show_menu()

if __name__ == "__main__":
    main()
