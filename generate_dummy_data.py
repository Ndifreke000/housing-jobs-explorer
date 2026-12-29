#!/usr/bin/env python3
"""
Make the synthetic data for this project. None of it is real.

The starting prices, starting unemployment and growth rates are invented numbers
for eight Nigerian cities, 2015-2024. In the script one more point of unemployment
lowers the price by about 1 percent, on top of steady yearly growth.

Dates move in steps of 90 days, so 2015 holds five of them and every other year
holds four. That makes 2015 transaction totals too high. It is kept because the
published files and charts use this data.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent

def generate_nigeria_data():
    """Generate the synthetic data and its summary tables"""
    
    print("=" * 80)
    print("GENERATING SYNTHETIC UNEMPLOYMENT AND HOUSING DATA")
    print("=" * 80)
    
    # Nigerian cities and their characteristics
    cities = {
        'Lagos': {'base_price': 45_000_000, 'base_unemployment': 8.5, 'growth_rate': 1.08},
        'Abuja': {'base_price': 38_000_000, 'base_unemployment': 7.2, 'growth_rate': 1.07},
        'Port Harcourt': {'base_price': 28_000_000, 'base_unemployment': 9.8, 'growth_rate': 1.05},
        'Kano': {'base_price': 15_000_000, 'base_unemployment': 12.5, 'growth_rate': 1.04},
        'Ibadan': {'base_price': 22_000_000, 'base_unemployment': 10.2, 'growth_rate': 1.05},
        'Enugu': {'base_price': 20_000_000, 'base_unemployment': 11.0, 'growth_rate': 1.04},
        'Kaduna': {'base_price': 18_000_000, 'base_unemployment': 13.2, 'growth_rate': 1.03},
        'Benin City': {'base_price': 19_000_000, 'base_unemployment': 10.8, 'growth_rate': 1.04},
    }
    
    # Regions
    regions = {
        'Lagos': 'South West',
        'Abuja': 'North Central',
        'Port Harcourt': 'South South',
        'Kano': 'North West',
        'Ibadan': 'South West',
        'Enugu': 'South East',
        'Kaduna': 'North West',
        'Benin City': 'South South',
    }
    
    # Property types
    property_types = ['Detached House', 'Semi-Detached', 'Apartment', 'Duplex', 'Bungalow']
    
    # Generate quarterly data from 2015 to 2024
    start_date = datetime(2015, 1, 1)
    end_date = datetime(2024, 12, 31)
    
    data = []
    
    for city, stats in cities.items():
        current_date = start_date
        year_counter = 0
        
        while current_date <= end_date:
            year = current_date.year
            quarter = (current_date.month - 1) // 3 + 1
            
            # Calculate unemployment rate with realistic fluctuations
            # Unemployment generally increased 2015-2020, then fluctuated
            if year <= 2020:
                unemployment_trend = stats['base_unemployment'] * (1 + (year - 2015) * 0.08)
            else:
                unemployment_trend = stats['base_unemployment'] * 1.4 * (1 - (year - 2020) * 0.02)
            
            # Add seasonal and random variation
            seasonal_factor = 1 + 0.05 * np.sin(2 * np.pi * quarter / 4)
            unemployment_rate = unemployment_trend * seasonal_factor * random.uniform(0.95, 1.05)
            
            # Calculate housing prices (inverse relationship with unemployment)
            # Higher unemployment = lower housing demand = lower prices
            years_elapsed = year - 2015
            base_growth = stats['base_price'] * (stats['growth_rate'] ** years_elapsed)
            
            # Unemployment impact (negative correlation)
            unemployment_impact = 1 - ((unemployment_rate - stats['base_unemployment']) / 100)
            
            # Economic events impact
            if year == 2016:  # Recession
                economic_factor = 0.85
            elif year == 2020:  # COVID-19
                economic_factor = 0.80
            elif year >= 2023:  # Recent inflation
                economic_factor = 1.15
            else:
                economic_factor = 1.0
            
            avg_price = base_growth * unemployment_impact * economic_factor * random.uniform(0.95, 1.05)
            
            # Generate data for different property types
            for prop_type in property_types:
                # Property type multipliers
                type_multipliers = {
                    'Detached House': 1.3,
                    'Semi-Detached': 1.1,
                    'Apartment': 0.7,
                    'Duplex': 1.2,
                    'Bungalow': 0.9
                }
                
                property_price = avg_price * type_multipliers[prop_type]
                
                # Number of transactions (inversely related to unemployment)
                base_transactions = 150
                transactions = int(base_transactions * (1 - unemployment_rate / 100) * random.uniform(0.8, 1.2))
                
                # Average income (inversely related to unemployment)
                base_income = 3_500_000 if city in ['Lagos', 'Abuja'] else 2_000_000
                avg_income = base_income * (1 - unemployment_rate / 200) * (1.05 ** years_elapsed)
                
                # Affordability index (income to price ratio)
                affordability_index = (avg_income / property_price) * 100
                
                data.append({
                    'Date': current_date.strftime('%Y-%m-%d'),
                    'Year': year,
                    'Quarter': f'Q{quarter}',
                    'City': city,
                    'Region': regions[city],
                    'Property_Type': prop_type,
                    'Unemployment_Rate': round(unemployment_rate, 2),
                    'Average_Housing_Price_Naira': round(property_price, 2),
                    'Number_of_Transactions': transactions,
                    'Average_Income_Naira': round(avg_income, 2),
                    'Affordability_Index': round(affordability_index, 2),
                    'Price_per_SqM': round(property_price / random.uniform(80, 200), 2),
                })
            
            # Move to next quarter
            current_date += timedelta(days=90)
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Save to CSV
    csv_file = 'nigeria_unemployment_housing_data.csv'
    df.to_csv(HERE / csv_file, index=False)
    print(f"\n✓ Generated {len(df)} records")
    print(f"✓ Saved to: {csv_file}")
    
    # Generate summary statistics
    print("\n" + "=" * 80)
    print("DATA SUMMARY")
    print("=" * 80)
    
    print(f"\nTime Period: {df['Year'].min()} - {df['Year'].max()}")
    print(f"Cities: {len(cities)}")
    print(f"Property Types: {len(property_types)}")
    print(f"Total Records: {len(df)}")
    
    print("\n--- Unemployment Rate Statistics ---")
    print(f"Overall Range: {df['Unemployment_Rate'].min():.2f}% - {df['Unemployment_Rate'].max():.2f}%")
    print(f"Average: {df['Unemployment_Rate'].mean():.2f}%")
    
    print("\n--- Housing Price Statistics ---")
    print(f"Price Range: ₦{df['Average_Housing_Price_Naira'].min():,.0f} - ₦{df['Average_Housing_Price_Naira'].max():,.0f}")
    print(f"Average Price: ₦{df['Average_Housing_Price_Naira'].mean():,.0f}")
    
    print("\n--- By City (Latest Year) ---")
    latest_year = df['Year'].max()
    latest_data = df[df['Year'] == latest_year].groupby('City').agg({
        'Unemployment_Rate': 'mean',
        'Average_Housing_Price_Naira': 'mean'
    }).round(2)
    
    for city in latest_data.index:
        print(f"{city:15s}: Unemployment {latest_data.loc[city, 'Unemployment_Rate']:5.2f}% | "
              f"Avg Price ₦{latest_data.loc[city, 'Average_Housing_Price_Naira']:,.0f}")
    
    # Generate additional aggregated datasets for Tableau
    
    # 1. Yearly summary by city
    yearly_summary = df.groupby(['Year', 'City', 'Region']).agg({
        'Unemployment_Rate': 'mean',
        'Average_Housing_Price_Naira': 'mean',
        'Number_of_Transactions': 'sum',
        'Average_Income_Naira': 'mean',
        'Affordability_Index': 'mean'
    }).reset_index()
    
    yearly_summary.to_csv(HERE / 'yearly_summary_by_city.csv', index=False)
    print(f"\n✓ Created: yearly_summary_by_city.csv ({len(yearly_summary)} records)")
    
    # 2. Regional summary
    regional_summary = df.groupby(['Year', 'Quarter', 'Region']).agg({
        'Unemployment_Rate': 'mean',
        'Average_Housing_Price_Naira': 'mean',
        'Number_of_Transactions': 'sum',
        'Affordability_Index': 'mean'
    }).reset_index()
    
    regional_summary.to_csv(HERE / 'regional_summary.csv', index=False)
    print(f"✓ Created: regional_summary.csv ({len(regional_summary)} records)")
    
    # 3. Property type analysis
    property_analysis = df.groupby(['Year', 'Property_Type']).agg({
        'Unemployment_Rate': 'mean',
        'Average_Housing_Price_Naira': 'mean',
        'Number_of_Transactions': 'sum',
        'Price_per_SqM': 'mean'
    }).reset_index()
    
    property_analysis.to_csv(HERE / 'property_type_analysis.csv', index=False)
    print(f"✓ Created: property_type_analysis.csv ({len(property_analysis)} records)")
    
    # 4. Correlation data for scatter plots
    correlation_data = df.groupby(['City', 'Year']).agg({
        'Unemployment_Rate': 'mean',
        'Average_Housing_Price_Naira': 'mean',
        'Affordability_Index': 'mean',
        'Number_of_Transactions': 'sum'
    }).reset_index()
    
    correlation_data.to_csv(HERE / 'correlation_analysis.csv', index=False)
    print(f"✓ Created: correlation_analysis.csv ({len(correlation_data)} records)")
    
    print("\n" + "=" * 80)
    print("✓ ALL DATA FILES GENERATED SUCCESSFULLY!")
    print("=" * 80)
    print("\nFiles ready for Tableau:")
    print("  1. nigeria_unemployment_housing_data.csv (Main dataset)")
    print("  2. yearly_summary_by_city.csv (Yearly trends)")
    print("  3. regional_summary.csv (Regional analysis)")
    print("  4. property_type_analysis.csv (Property type breakdown)")
    print("  5. correlation_analysis.csv (Correlation analysis)")

def main():
    # Set random seed for reproducibility
    random.seed(42)
    generate_nigeria_data()


if __name__ == "__main__":
    main()
