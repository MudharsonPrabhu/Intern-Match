#!/usr/bin/env python3
"""
Fix stipend data by correcting the stipend_amount values
"""

import pandas as pd
import re
import sys
import os

def fix_stipend_amount(stipend_text):
    """Fix stipend amount by multiplying by 1000 for small values"""
    if pd.isna(stipend_text) or stipend_text == '':
        return 0
    
    stipend_text = str(stipend_text).lower()
    
    # Handle unpaid internships
    if 'unpaid' in stipend_text or 'not disclosed' in stipend_text:
        return 0
    
    # Handle performance based
    if 'performance' in stipend_text:
        return 0
    
    # Handle competitive stipend
    if 'competitive' in stipend_text:
        return 0
    
    # Extract number using regex
    numbers = re.findall(r'\d+(?:,\d+)*', stipend_text)
    
    if numbers:
        # Take the first number and remove commas
        amount = int(numbers[0].replace(',', ''))
        
        # If the amount is very small (likely missing thousands), multiply by 1000
        if amount < 100 and amount > 0:
            amount = amount * 1000
        
        # Handle per month vs total stipend
        if 'month' in stipend_text or '/month' in stipend_text:
            return amount
        elif 'total' in stipend_text:
            return amount // 6  # Assume 6-month internship for monthly equivalent
        else:
            return amount
    
    return 0

def main():
    """Fix the stipend data"""
    print("🔧 Fixing Stipend Data")
    print("=" * 40)
    
    # Load processed data
    try:
        df = pd.read_csv('data/processed_internships.csv')
        print(f"Loaded {len(df)} internships")
    except Exception as e:
        print(f"Error loading data: {e}")
        return
    
    # Show before stats
    print(f"\nBefore fix:")
    print(f"Average stipend: ₹{df['stipend_amount'].mean():.0f}")
    print(f"Max stipend: ₹{df['stipend_amount'].max():.0f}")
    print(f"Min stipend: ₹{df['stipend_amount'].min():.0f}")
    
    # Fix stipend amounts
    print(f"\nFixing stipend amounts...")
    df['stipend_amount'] = df['stipend'].apply(fix_stipend_amount)
    
    # Show after stats
    print(f"\nAfter fix:")
    print(f"Average stipend: ₹{df['stipend_amount'].mean():.0f}")
    print(f"Max stipend: ₹{df['stipend_amount'].max():.0f}")
    print(f"Min stipend: ₹{df['stipend_amount'].min():.0f}")
    
    # Show some examples
    print(f"\nSample fixes:")
    sample_data = df[['stipend', 'stipend_amount']].head(10)
    for _, row in sample_data.iterrows():
        print(f"  {row['stipend']} -> ₹{row['stipend_amount']:,}")
    
    # Save the fixed data
    df.to_csv('data/processed_internships.csv', index=False)
    print(f"\n✅ Fixed data saved to data/processed_internships.csv")
    
    # Also update the raw data
    try:
        raw_df = pd.read_csv('data/internshala_internships_dataset.csv')
        raw_df['stipend_amount'] = raw_df['stipend'].apply(fix_stipend_amount)
        raw_df.to_csv('data/internshala_internships_dataset.csv', index=False)
        print(f"✅ Fixed raw data saved to data/internshala_internships_dataset.csv")
    except Exception as e:
        print(f"Warning: Could not update raw data: {e}")

if __name__ == "__main__":
    main()

