#!/usr/bin/env python3
"""
Debug script to help troubleshoot recommendation issues
"""

import sys
import os
sys.path.append('src')

from src.recommendation_engine import InternshipRecommendationEngine

def debug_recommendations():
    """Debug recommendation issues"""
    print("🔍 Debugging Recommendation Issues")
    print("=" * 50)
    
    # Initialize engine
    engine = InternshipRecommendationEngine()
    
    # Load data and models
    print("Loading data and models...")
    if not engine.load_data_and_models():
        print("❌ Failed to load data and models!")
        print("Make sure you have run:")
        print("  python src/internshala_webscraper.py")
        print("  python src/data_processor.py")
        return
    
    print("✅ Data loaded successfully!")
    
    # Get dataset statistics
    stats = engine.get_insights_and_stats()
    print(f"\n📊 Dataset Statistics:")
    print(f"  Total internships: {stats['total_internships']:,}")
    print(f"  Total companies: {stats['total_companies']:,}")
    print(f"  Total locations: {stats['total_locations']:,}")
    print(f"  Average stipend: ₹{stats['avg_stipend']:.0f}")
    print(f"  Unpaid internships: {stats['stipend_distribution']['unpaid_percentage']:.1f}%")
    
    # Test with different scenarios
    test_scenarios = [
        {
            "name": "Basic Test (No Filters)",
            "skills": ["Python", "Machine Learning"],
            "location": "",
            "sector": "",
            "min_stipend": 0,
            "prefer_remote": False,
            "location_importance": 0.3
        },
        {
            "name": "High Stipend Test",
            "skills": ["Python", "Machine Learning"],
            "location": "",
            "sector": "",
            "min_stipend": 50000,  # Very high stipend
            "prefer_remote": False,
            "location_importance": 0.3
        },
        {
            "name": "Specific Location Test",
            "skills": ["Python", "Machine Learning"],
            "location": "Bangalore",
            "sector": "",
            "min_stipend": 0,
            "prefer_remote": False,
            "location_importance": 0.8
        },
        {
            "name": "Remote Work Test",
            "skills": ["Python", "Machine Learning"],
            "location": "",
            "sector": "",
            "min_stipend": 0,
            "prefer_remote": True,
            "location_importance": 0.3
        }
    ]
    
    print(f"\n🧪 Testing Different Scenarios:")
    print("=" * 50)
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n{i}. {scenario['name']}")
        print(f"   Skills: {scenario['skills']}")
        print(f"   Location: {scenario['location'] or 'Any'}")
        print(f"   Sector: {scenario['sector'] or 'Any'}")
        print(f"   Min Stipend: ₹{scenario['min_stipend']:,}")
        print(f"   Prefer Remote: {scenario['prefer_remote']}")
        print(f"   Location Importance: {scenario['location_importance']}")
        
        try:
            recommendations = engine.get_recommendations(
                user_skills=scenario['skills'],
                preferred_location=scenario['location'],
                preferred_sector=scenario['sector'],
                min_stipend=scenario['min_stipend'],
                prefer_remote=scenario['prefer_remote'],
                location_importance=scenario['location_importance'],
                top_n=5
            )
            
                if recommendations:
                    print(f"   ✅ Found {len(recommendations)} recommendations")
                    if len(recommendations) > 0:
                        stipend_display = f"₹{recommendations[0]['stipend_amount']:,}" if recommendations[0]['stipend_amount'] > 0 else "Unpaid"
                        print(f"   Top match: {recommendations[0]['title']} at {recommendations[0]['company']}")
                        print(f"   Match score: {recommendations[0]['match_percentage']}%")
                        print(f"   Stipend: {stipend_display}")
            else:
                print(f"   ❌ No recommendations found")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print(f"\n💡 Troubleshooting Tips:")
    print("=" * 50)
    print("1. If 'Basic Test' fails, there might be a data loading issue")
    print("2. If 'High Stipend Test' fails but others work, your stipend filter is too high")
    print("3. If 'Specific Location Test' fails, try 'Any Location' or 'Work from Home'")
    print("4. If 'Remote Work Test' fails, there might be no remote opportunities")
    print("5. Try lowering location importance to 0.1 or 0.0")
    print("6. Try adding more general skills like 'Communication', 'Teamwork'")

if __name__ == "__main__":
    debug_recommendations()
