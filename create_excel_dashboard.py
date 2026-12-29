#!/usr/bin/env python3
"""
Create the Excel dashboard for the synthetic
Nigeria Unemployment vs Housing Prices Analysis
"""

from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import (
    LineChart, BarChart, ScatterChart,
    Reference, Series
)
from openpyxl.styles import Font, PatternFill, Alignment

HERE = Path(__file__).resolve().parent

def create_dashboard():
    """Create the Excel dashboard with visualizations"""
    
    print("=" * 80)
    print("CREATING EXCEL DASHBOARD WITH VISUALIZATIONS")
    print("=" * 80)
    
    # Load data
    print("\nLoading data...")
    main_data = pd.read_csv(HERE / 'nigeria_unemployment_housing_data.csv')
    correlation_data = pd.read_csv(HERE / 'correlation_analysis.csv')
    
    # Create workbook
    wb = Workbook()
    wb.remove(wb.active)  # Remove default sheet
    
    # Styles
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    title_font = Font(bold=True, size=14)
    currency_format = '"₦"#,##0'
    
    # ==================== SHEET 1: DASHBOARD ====================
    print("\nCreating Dashboard sheet...")
    ws_dash = wb.create_sheet("Dashboard", 0)
    
    # Title
    ws_dash['A1'] = "NIGERIA UNEMPLOYMENT VS HOUSING PRICES (2015-2024), SYNTHETIC DATA"
    ws_dash['A1'].font = Font(bold=True, size=16, color="FFFFFF")
    ws_dash['A1'].fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    ws_dash.merge_cells('A1:H1')
    ws_dash['A1'].alignment = Alignment(horizontal='center', vertical='center')
    ws_dash.row_dimensions[1].height = 30
    
    ws_dash['A2'] = "All figures are made up by generate_dummy_data.py. They are not real Nigerian figures."
    ws_dash['A2'].font = Font(italic=True, color="C00000")
    
    # Key Metrics
    ws_dash['A3'] = "KEY METRICS"
    ws_dash['A3'].font = title_font
    
    metrics = [
        ['Metric', 'Value'],
        ['Average Unemployment Rate', f"{main_data['Unemployment_Rate'].mean():.2f}%"],
        ['Average Housing Price', f"₦{main_data['Average_Housing_Price_Naira'].mean():,.0f}"],
        ['Total Transactions (10 years)', f"{main_data['Number_of_Transactions'].sum():,}"],
        ['Average Affordability Index', f"{main_data['Affordability_Index'].mean():.2f}%"],
        ['Cities Analyzed', '8'],
        ['Time Period', '2015-2024 (10 years)'],
    ]
    
    for i, row in enumerate(metrics, start=4):
        ws_dash[f'A{i}'] = row[0]
        ws_dash[f'B{i}'] = row[1]
        if i == 4:
            ws_dash[f'A{i}'].font = header_font
            ws_dash[f'B{i}'].font = header_font
            ws_dash[f'A{i}'].fill = header_fill
            ws_dash[f'B{i}'].fill = header_fill
        else:
            ws_dash[f'A{i}'].font = Font(bold=True)
    
    ws_dash.column_dimensions['A'].width = 35
    ws_dash.column_dimensions['B'].width = 25
    
    # Add note about charts
    ws_dash['A12'] = "CHARTS"
    ws_dash['A12'].font = title_font
    ws_dash['A13'] = "See individual sheets for detailed charts:"
    ws_dash['A14'] = "• Trends Over Time - Line charts showing 10-year trends"
    ws_dash['A15'] = "• City Comparison - Bar charts comparing cities"
    ws_dash['A16'] = "• Correlation Analysis - Scatter plot, and why the overall trend misleads"
    ws_dash['A17'] = "• Regional Analysis - Regional breakdown"
    ws_dash['A18'] = "• Property Types - Property type comparison"
    
    # ==================== SHEET 2: TRENDS OVER TIME ====================
    print("Creating Trends Over Time sheet...")
    ws_trends = wb.create_sheet("Trends Over Time", 1)
    
    # Prepare yearly aggregate data
    yearly_agg = main_data.groupby('Year').agg({
        'Unemployment_Rate': 'mean',
        'Average_Housing_Price_Naira': 'mean',
        'Number_of_Transactions': 'sum'
    }).reset_index()
    
    # Write data
    ws_trends['A1'] = "UNEMPLOYMENT & HOUSING PRICE TRENDS (2015-2024)"
    ws_trends['A1'].font = title_font
    ws_trends.merge_cells('A1:D1')
    
    headers = ['Year', 'Avg Unemployment Rate (%)', 'Avg Housing Price (₦)', 'Total Transactions']
    for col, header in enumerate(headers, start=1):
        cell = ws_trends.cell(3, col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
    
    for idx, row in yearly_agg.iterrows():
        ws_trends.cell(4 + idx, 1).value = int(row['Year'])
        ws_trends.cell(4 + idx, 2).value = round(row['Unemployment_Rate'], 2)
        ws_trends.cell(4 + idx, 3).value = round(row['Average_Housing_Price_Naira'], 0)
        ws_trends.cell(4 + idx, 4).value = int(row['Number_of_Transactions'])
        
        # Format
        ws_trends.cell(4 + idx, 3).number_format = currency_format
    
    # Chart 1: Unemployment Rate Over Time (Line)
    chart1 = LineChart()
    chart1.title = "Unemployment Rate Trend (2015-2024)"
    chart1.y_axis.title = "Unemployment Rate (%)"
    chart1.x_axis.title = "Year"
    chart1.height = 10
    chart1.width = 18
    
    data1 = Reference(ws_trends, min_col=2, min_row=3, max_row=13)
    cats1 = Reference(ws_trends, min_col=1, min_row=4, max_row=13)
    chart1.add_data(data1, titles_from_data=True)
    chart1.set_categories(cats1)
    chart1.style = 12
    
    chart1.legend = None
    chart1.x_axis.delete = False
    chart1.y_axis.delete = False
    ws_trends.add_chart(chart1, "F3")
    
    # Chart 2: Housing Price Over Time (Line)
    chart2 = LineChart()
    chart2.title = "Average Housing Price Trend (2015-2024)"
    chart2.y_axis.title = "Price (₦)"
    chart2.x_axis.title = "Year"
    chart2.height = 10
    chart2.width = 18
    
    data2 = Reference(ws_trends, min_col=3, min_row=3, max_row=13)
    cats2 = Reference(ws_trends, min_col=1, min_row=4, max_row=13)
    chart2.add_data(data2, titles_from_data=True)
    chart2.set_categories(cats2)
    chart2.style = 11
    
    chart2.legend = None
    chart2.x_axis.delete = False
    chart2.y_axis.delete = False
    ws_trends.add_chart(chart2, "F23")
    
    # Column widths
    ws_trends.column_dimensions['A'].width = 12
    ws_trends.column_dimensions['B'].width = 25
    ws_trends.column_dimensions['C'].width = 25
    ws_trends.column_dimensions['D'].width = 20
    
    # ==================== SHEET 3: CITY COMPARISON ====================
    print("Creating City Comparison sheet...")
    ws_city = wb.create_sheet("City Comparison", 2)
    
    # Get 2024 data by city
    city_2024 = main_data[main_data['Year'] == 2024].groupby('City').agg({
        'Unemployment_Rate': 'mean',
        'Average_Housing_Price_Naira': 'mean',
        'Number_of_Transactions': 'sum'
    }).reset_index().sort_values('Unemployment_Rate', ascending=False)
    
    # Write data
    ws_city['A1'] = "CITY COMPARISON (2024 DATA)"
    ws_city['A1'].font = title_font
    ws_city.merge_cells('A1:D1')
    
    headers = ['City', 'Unemployment Rate (%)', 'Avg Housing Price (₦)', 'Transactions']
    for col, header in enumerate(headers, start=1):
        cell = ws_city.cell(3, col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
    
    for idx, row in city_2024.iterrows():
        row_num = 4 + list(city_2024.index).index(idx)
        ws_city.cell(row_num, 1).value = row['City']
        ws_city.cell(row_num, 2).value = round(row['Unemployment_Rate'], 2)
        ws_city.cell(row_num, 3).value = round(row['Average_Housing_Price_Naira'], 0)
        ws_city.cell(row_num, 4).value = int(row['Number_of_Transactions'])
        
        ws_city.cell(row_num, 3).number_format = currency_format
    
    # Chart 1: Unemployment by City (Bar)
    chart3 = BarChart()
    chart3.type = "col"
    chart3.title = "Unemployment Rate by City (2024)"
    chart3.y_axis.title = "Unemployment Rate (%)"
    chart3.height = 12
    chart3.width = 18
    
    data3 = Reference(ws_city, min_col=2, min_row=3, max_row=11)
    cats3 = Reference(ws_city, min_col=1, min_row=4, max_row=11)
    chart3.add_data(data3, titles_from_data=True)
    chart3.set_categories(cats3)
    chart3.style = 26
    
    chart3.legend = None
    chart3.x_axis.delete = False
    chart3.y_axis.delete = False
    ws_city.add_chart(chart3, "F3")
    
    # Chart 2: Housing Price by City (Bar)
    chart4 = BarChart()
    chart4.type = "col"
    chart4.title = "Average Housing Price by City (2024)"
    chart4.y_axis.title = "Price (₦)"
    chart4.height = 12
    chart4.width = 18
    
    data4 = Reference(ws_city, min_col=3, min_row=3, max_row=11)
    cats4 = Reference(ws_city, min_col=1, min_row=4, max_row=11)
    chart4.add_data(data4, titles_from_data=True)
    chart4.set_categories(cats4)
    chart4.style = 11
    
    chart4.legend = None
    chart4.x_axis.delete = False
    chart4.y_axis.delete = False
    ws_city.add_chart(chart4, "F23")
    
    ws_city.column_dimensions['A'].width = 18
    ws_city.column_dimensions['B'].width = 22
    ws_city.column_dimensions['C'].width = 25
    ws_city.column_dimensions['D'].width = 18
    
    # ==================== SHEET 4: CORRELATION ANALYSIS ====================
    print("Creating Correlation Analysis sheet...")
    ws_corr = wb.create_sheet("Correlation Analysis", 3)
    
    # Prepare correlation data
    corr_data = correlation_data.copy()
    
    # Write data
    ws_corr['A1'] = "UNEMPLOYMENT VS HOUSING PRICE CORRELATION"
    ws_corr['A1'].font = title_font
    ws_corr.merge_cells('A1:D1')
    
    headers = ['City', 'Year', 'Unemployment Rate (%)', 'Avg Housing Price (₦)']
    for col, header in enumerate(headers, start=1):
        cell = ws_corr.cell(3, col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
    
    for idx, row in corr_data.iterrows():
        row_num = 4 + idx
        ws_corr.cell(row_num, 1).value = row['City']
        ws_corr.cell(row_num, 2).value = int(row['Year'])
        ws_corr.cell(row_num, 3).value = round(row['Unemployment_Rate'], 2)
        ws_corr.cell(row_num, 4).value = round(row['Average_Housing_Price_Naira'], 0)
        
        ws_corr.cell(row_num, 4).number_format = currency_format
    
    # Scatter Chart
    chart5 = ScatterChart()
    chart5.title = "Unemployment vs Housing Price (All Cities, All Years)"
    chart5.x_axis.title = "Unemployment Rate (%)"
    chart5.y_axis.title = "Housing Price (₦)"
    chart5.height = 15
    chart5.width = 20
    
    xvalues = Reference(ws_corr, min_col=3, min_row=4, max_row=83)
    yvalues = Reference(ws_corr, min_col=4, min_row=4, max_row=83)
    series = Series(yvalues, xvalues, title="Data Points")
    series.marker.symbol = "circle"
    series.marker.size = 6
    series.graphicalProperties.line.noFill = True
    chart5.legend = None
    chart5.series.append(series)
    chart5.style = 13
    
    chart5.x_axis.delete = False
    chart5.y_axis.delete = False
    ws_corr.add_chart(chart5, "F3")
    
    # Correlation overall and inside each city
    unemployment, price = 'Unemployment_Rate', 'Average_Housing_Price_Naira'
    ws_corr['F35'] = "KEY POINT:"
    ws_corr['F35'].font = Font(bold=True, size=12)
    ws_corr['F36'] = "All cities together, prices fall as unemployment rises. Inside every city, they rise together."
    ws_corr['F37'] = "Expensive cities start with lower unemployment, and that pulls the overall trend down (Simpson's paradox)."
    ws_corr['F38'] = "Inside a city, prices and unemployment both grew over the years. Neither trend shows cause."
    rows = [('Group', 'Correlation'),
            ('All cities together', corr_data[unemployment].corr(corr_data[price]))]
    rows += [(city, group[unemployment].corr(group[price]))
             for city, group in corr_data.groupby('City')]
    for row_num, (label, value) in enumerate(rows, start=40):
        ws_corr.cell(row_num, 6).value = label
        ws_corr.cell(row_num, 7).value = value
        ws_corr.cell(row_num, 7).number_format = '0.00'
        if row_num == 40:
            for col in (6, 7):
                ws_corr.cell(row_num, col).font = header_font
                ws_corr.cell(row_num, col).fill = header_fill
    ws_corr.column_dimensions['F'].width = 22
    
    ws_corr.column_dimensions['A'].width = 18
    ws_corr.column_dimensions['B'].width = 12
    ws_corr.column_dimensions['C'].width = 22
    ws_corr.column_dimensions['D'].width = 25
    
    # ==================== SHEET 5: REGIONAL ANALYSIS ====================
    print("Creating Regional Analysis sheet...")
    ws_region = wb.create_sheet("Regional Analysis", 4)
    
    # Aggregate by region for 2024
    region_2024 = main_data[main_data['Year'] == 2024].groupby('Region').agg({
        'Unemployment_Rate': 'mean',
        'Average_Housing_Price_Naira': 'mean',
        'Number_of_Transactions': 'sum'
    }).reset_index()
    
    # Write data
    ws_region['A1'] = "REGIONAL ANALYSIS (2024)"
    ws_region['A1'].font = title_font
    ws_region.merge_cells('A1:D1')
    
    headers = ['Region', 'Avg Unemployment (%)', 'Avg Housing Price (₦)', 'Transactions']
    for col, header in enumerate(headers, start=1):
        cell = ws_region.cell(3, col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
    
    for idx, row in region_2024.iterrows():
        row_num = 4 + idx
        ws_region.cell(row_num, 1).value = row['Region']
        ws_region.cell(row_num, 2).value = round(row['Unemployment_Rate'], 2)
        ws_region.cell(row_num, 3).value = round(row['Average_Housing_Price_Naira'], 0)
        ws_region.cell(row_num, 4).value = int(row['Number_of_Transactions'])
        
        ws_region.cell(row_num, 3).number_format = currency_format
    
    # Bar Chart: average price by region (averages do not add up to a whole)
    chart6 = BarChart()
    chart6.type = "col"
    chart6.title = "Average Housing Price by Region (2024)"
    chart6.y_axis.title = "Price (₦)"
    chart6.legend = None
    chart6.height = 12
    chart6.width = 18
    
    data6 = Reference(ws_region, min_col=3, min_row=3, max_row=8)
    cats6 = Reference(ws_region, min_col=1, min_row=4, max_row=8)
    chart6.add_data(data6, titles_from_data=True)
    chart6.set_categories(cats6)
    
    chart6.x_axis.delete = False
    chart6.y_axis.delete = False
    ws_region.add_chart(chart6, "F3")
    
    ws_region.column_dimensions['A'].width = 20
    ws_region.column_dimensions['B'].width = 22
    ws_region.column_dimensions['C'].width = 25
    ws_region.column_dimensions['D'].width = 18
    
    # ==================== SHEET 6: PROPERTY TYPES ====================
    print("Creating Property Types sheet...")
    ws_prop = wb.create_sheet("Property Types", 5)
    
    # Get 2024 property data
    prop_2024 = main_data[main_data['Year'] == 2024].groupby('Property_Type').agg({
        'Average_Housing_Price_Naira': 'mean',
        'Number_of_Transactions': 'sum'
    }).reset_index().sort_values('Average_Housing_Price_Naira', ascending=False)
    
    # Write data
    ws_prop['A1'] = "PROPERTY TYPE ANALYSIS (2024)"
    ws_prop['A1'].font = title_font
    ws_prop.merge_cells('A1:C1')
    
    headers = ['Property Type', 'Avg Price (₦)', 'Transactions']
    for col, header in enumerate(headers, start=1):
        cell = ws_prop.cell(3, col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
    
    for idx, row in prop_2024.iterrows():
        row_num = 4 + list(prop_2024.index).index(idx)
        ws_prop.cell(row_num, 1).value = row['Property_Type']
        ws_prop.cell(row_num, 2).value = round(row['Average_Housing_Price_Naira'], 0)
        ws_prop.cell(row_num, 3).value = int(row['Number_of_Transactions'])
        
        ws_prop.cell(row_num, 2).number_format = currency_format
    
    # Bar Chart: Property Prices
    chart7 = BarChart()
    chart7.type = "col"
    chart7.title = "Average Price by Property Type (2024)"
    chart7.y_axis.title = "Price (₦)"
    chart7.height = 12
    chart7.width = 18
    
    data7 = Reference(ws_prop, min_col=2, min_row=3, max_row=8)
    cats7 = Reference(ws_prop, min_col=1, min_row=4, max_row=8)
    chart7.add_data(data7, titles_from_data=True)
    chart7.set_categories(cats7)
    chart7.style = 10
    
    chart7.legend = None
    chart7.x_axis.delete = False
    chart7.y_axis.delete = False
    ws_prop.add_chart(chart7, "E3")
    
    ws_prop.column_dimensions['A'].width = 22
    ws_prop.column_dimensions['B'].width = 20
    ws_prop.column_dimensions['C'].width = 18
    
    # ==================== SHEET 7: RAW DATA ====================
    print("Creating Raw Data sheet...")
    ws_raw = wb.create_sheet("Raw Data", 6)
    
    # Write sample of main data (first 100 rows)
    ws_raw['A1'] = "SAMPLE RAW DATA (First 100 Records)"
    ws_raw['A1'].font = title_font
    ws_raw.merge_cells('A1:L1')
    
    # Headers
    for col, header in enumerate(main_data.columns, start=1):
        cell = ws_raw.cell(3, col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
    
    # Data (first 100 rows)
    for idx, row in main_data.head(100).iterrows():
        row_num = 4 + idx
        for col, value in enumerate(row, start=1):
            ws_raw.cell(row_num, col).value = value
    
    # Save workbook
    output_file = "Nigeria_Unemployment_Housing_Analysis.xlsx"
    wb.save(HERE / output_file)
    
    print("\n" + "=" * 80)
    print("✓ EXCEL DASHBOARD CREATED SUCCESSFULLY!")
    print("=" * 80)
    print(f"\nFile: {output_file}")
    print("\nSheets created:")
    print("  1. Dashboard - Overview with key metrics")
    print("  2. Trends Over Time - Line charts (2015-2024)")
    print("  3. City Comparison - Bar charts comparing cities")
    print("  4. Correlation Analysis - Scatter plot")
    print("  5. Regional Analysis - Bar chart by region")
    print("  6. Property Types - Bar chart by property type")
    print("  7. Raw Data - Sample data for reference")
    print("\nCharts included:")
    print("  ✓ 2 Line charts (unemployment & price trends)")
    print("  ✓ 4 Bar charts (cities, regions, property types)")
    print("  ✓ 1 Scatter plot (correlation)")
    print("\nTotal: 7 charts")

if __name__ == "__main__":
    create_dashboard()
