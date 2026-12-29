#!/usr/bin/env python3
"""
Create interactive HTML dashboard with Plotly
Synthetic unemployment and housing data for eight Nigerian cities
"""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

HERE = Path(__file__).resolve().parent

def create_dashboard():
    """Create the interactive charts"""
    
    print("=" * 80)
    print("CREATING INTERACTIVE HTML DASHBOARD")
    print("=" * 80)
    
    # Load data
    print("\nLoading data...")
    main_data = pd.read_csv(HERE / 'nigeria_unemployment_housing_data.csv')
    yearly_data = pd.read_csv(HERE / 'yearly_summary_by_city.csv')
    correlation_data = pd.read_csv(HERE / 'correlation_analysis.csv')
    
    # Prepare data
    main_data['Date'] = pd.to_datetime(main_data['Date'])
    
    # Create figure with subplots
    fig = make_subplots(
        rows=4, cols=2,
        subplot_titles=(
            'Unemployment Rate Trend (2015-2024)',
            'Housing Price Trend (2015-2024)',
            'Unemployment vs Price, All Cities Together',
            'Unemployment by City (2024)',
            'Average Price by Region (2024)',
            'Property Type Analysis (2024)',
            'Five Highest Unemployment Rates (2024)',
            'Five Highest Prices (2024)'
        ),
        specs=[
            [{"type": "scatter"}, {"type": "scatter"}],
            [{"type": "scatter"}, {"type": "bar"}],
            [{"type": "bar"}, {"type": "bar"}],
            [{"type": "bar"}, {"type": "bar"}]
        ],
        vertical_spacing=0.08,
        horizontal_spacing=0.15,
        row_heights=[0.25, 0.25, 0.25, 0.25]
    )
    
    # 1. Unemployment Rate Trend
    yearly_agg = main_data.groupby('Year').agg({
        'Unemployment_Rate': 'mean',
        'Average_Housing_Price_Naira': 'mean'
    }).reset_index()
    
    fig.add_trace(
        go.Scatter(
            x=yearly_agg['Year'],
            y=yearly_agg['Unemployment_Rate'],
            mode='lines+markers',
            name='Unemployment Rate',
            line=dict(color='#E74C3C', width=3),
            marker=dict(size=8),
            hovertemplate='Year: %{x}<br>Unemployment: %{y:.2f}%<extra></extra>'
        ),
        row=1, col=1
    )
    
    # 2. Housing Price Trend
    fig.add_trace(
        go.Scatter(
            x=yearly_agg['Year'],
            y=yearly_agg['Average_Housing_Price_Naira'] / 1_000_000,
            mode='lines+markers',
            name='Avg Housing Price',
            line=dict(color='#3498DB', width=3),
            marker=dict(size=8),
            hovertemplate='Year: %{x}<br>Price: ₦%{y:.1f}M<extra></extra>'
        ),
        row=1, col=2
    )
    
    # 3. Correlation Scatter Plot
    fig.add_trace(
        go.Scatter(
            x=correlation_data['Unemployment_Rate'],
            y=correlation_data['Average_Housing_Price_Naira'] / 1_000_000,
            mode='markers',
            name='Correlation',
            marker=dict(
                size=8,
                color=correlation_data['Year'],
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title="Year", x=0.44, y=0.64, len=0.17)
            ),
            text=correlation_data['City'],
            hovertemplate='<b>%{text}</b><br>Unemployment: %{x:.2f}%<br>Price: ₦%{y:.1f}M<extra></extra>'
        ),
        row=2, col=1
    )
    
    # 4. City Comparison (2024)
    city_2024 = main_data[main_data['Year'] == 2024].groupby('City').agg({
        'Unemployment_Rate': 'mean',
        'Average_Housing_Price_Naira': 'mean'
    }).reset_index().sort_values('Unemployment_Rate', ascending=True)
    
    fig.add_trace(
        go.Bar(
            x=city_2024['Unemployment_Rate'],
            y=city_2024['City'],
            orientation='h',
            name='Unemployment by City',
            marker=dict(
                color=city_2024['Unemployment_Rate'],
                colorscale='RdYlGn_r',
                showscale=False
            ),
            hovertemplate='<b>%{y}</b><br>Unemployment: %{x:.2f}%<extra></extra>'
        ),
        row=2, col=2
    )
    
    # 5. Average price by region
    regional_2024 = main_data[main_data['Year'] == 2024].groupby('Region').agg({
        'Average_Housing_Price_Naira': 'mean'
    }).reset_index().sort_values('Average_Housing_Price_Naira', ascending=False)
    
    fig.add_trace(
        go.Bar(
            x=regional_2024['Region'],
            y=regional_2024['Average_Housing_Price_Naira'] / 1_000_000,
            name='Regional Prices',
            marker=dict(color='#3498DB'),
            hovertemplate='<b>%{x}</b><br>Avg Price: ₦%{y:.1f}M<extra></extra>'
        ),
        row=3, col=1
    )
    
    # 6. Property Type Analysis
    prop_2024 = main_data[main_data['Year'] == 2024].groupby('Property_Type').agg({
        'Average_Housing_Price_Naira': 'mean'
    }).reset_index().sort_values('Average_Housing_Price_Naira', ascending=False)
    
    fig.add_trace(
        go.Bar(
            x=prop_2024['Property_Type'],
            y=prop_2024['Average_Housing_Price_Naira'] / 1_000_000,
            name='Property Prices',
            marker=dict(color='#9B59B6'),
            hovertemplate='<b>%{x}</b><br>Avg Price: ₦%{y:.1f}M<extra></extra>'
        ),
        row=3, col=2
    )
    
    # 7. Top 5 Cities - Unemployment
    top5_unemp = city_2024.nlargest(5, 'Unemployment_Rate')
    
    fig.add_trace(
        go.Bar(
            x=top5_unemp['City'],
            y=top5_unemp['Unemployment_Rate'],
            name='Top 5 Unemployment',
            marker=dict(color='#E74C3C'),
            hovertemplate='<b>%{x}</b><br>Unemployment: %{y:.2f}%<extra></extra>'
        ),
        row=4, col=1
    )
    
    # 8. Top 5 Cities - Housing Prices
    top5_price = city_2024.nlargest(5, 'Average_Housing_Price_Naira')
    
    fig.add_trace(
        go.Bar(
            x=top5_price['City'],
            y=top5_price['Average_Housing_Price_Naira'] / 1_000_000,
            name='Top 5 Prices',
            marker=dict(color='#3498DB'),
            hovertemplate='<b>%{x}</b><br>Price: ₦%{y:.1f}M<extra></extra>'
        ),
        row=4, col=2
    )
    
    # Update axes labels
    fig.update_xaxes(title_text="Year", row=1, col=1)
    fig.update_yaxes(title_text="Unemployment Rate (%)", row=1, col=1)
    
    fig.update_xaxes(title_text="Year", row=1, col=2)
    fig.update_yaxes(title_text="Price (₦ Millions)", row=1, col=2)
    
    fig.update_xaxes(title_text="Unemployment Rate (%)", row=2, col=1)
    fig.update_yaxes(title_text="Price (₦ Millions)", row=2, col=1)
    
    fig.update_xaxes(title_text="Unemployment Rate (%)", row=2, col=2)
    fig.update_yaxes(title_text="City", row=2, col=2)
    
    fig.update_xaxes(title_text="Region", row=3, col=1)
    fig.update_yaxes(title_text="Price (₦ Millions)", row=3, col=1)
    
    fig.update_xaxes(title_text="Property Type", row=3, col=2)
    fig.update_yaxes(title_text="Price (₦ Millions)", row=3, col=2)
    
    fig.update_xaxes(title_text="City", row=4, col=1)
    fig.update_yaxes(title_text="Unemployment Rate (%)", row=4, col=1)
    
    fig.update_xaxes(title_text="City", row=4, col=2)
    fig.update_yaxes(title_text="Price (₦ Millions)", row=4, col=2)
    
    # Update layout
    fig.update_layout(
        title={
            'text': '<b>Nigeria Unemployment vs Housing Prices (2015-2024), Synthetic Data</b>',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 24, 'color': '#1F4E78'}
        },
        showlegend=False,
        height=1800,
        width=1400,
        template='plotly_white',
        font=dict(size=11),
        hovermode='closest'
    )
    
    # Save as HTML
    output_file = 'Nigeria_Unemployment_Housing_Dashboard.html'
    fig.write_html(HERE / output_file, include_plotlyjs='cdn', div_id='chart')
    
    print(f"\n✓ Dashboard created: {output_file}")
    
    # Create individual detailed charts
    print("\nCreating detailed individual charts...")
    
    # Detailed Chart 1: two panels that share the years
    fig2 = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08)
    
    fig2.add_trace(
        go.Scatter(
            x=yearly_agg['Year'],
            y=yearly_agg['Unemployment_Rate'],
            name='Unemployment Rate',
            line=dict(color='#E74C3C', width=3),
            marker=dict(size=10)
        ),
        row=1, col=1
    )
    
    fig2.add_trace(
        go.Scatter(
            x=yearly_agg['Year'],
            y=yearly_agg['Average_Housing_Price_Naira'] / 1_000_000,
            name='Housing Price',
            line=dict(color='#3498DB', width=3),
            marker=dict(size=10)
        ),
        row=2, col=1
    )
    
    fig2.update_layout(
        title='<b>Unemployment Rate vs Housing Price Trend (2015-2024), Synthetic Data</b>',
        title_x=0.5,
        height=700,
        width=1200,
        showlegend=False,
        template='plotly_white',
        hovermode='x unified',
        font=dict(size=12)
    )
    
    fig2.update_xaxes(title_text="Year", row=2, col=1)
    fig2.update_yaxes(title_text="Unemployment Rate (%)", row=1, col=1)
    fig2.update_yaxes(title_text="Housing Price (₦ Millions)", row=2, col=1)
    
    fig2.write_html(HERE / 'Detailed_Trend_Analysis.html', include_plotlyjs='cdn', div_id='chart')
    print("  ✓ Detailed_Trend_Analysis.html")
    
    # Detailed Chart 2: City Deep Dive
    city_all_years = yearly_data.copy()
    
    fig3 = px.line(
        city_all_years,
        x='Year',
        y='Average_Housing_Price_Naira',
        color='City',
        title='<b>Housing Price Evolution by City (2015-2024), Synthetic Data</b>',
        labels={'Average_Housing_Price_Naira': 'Housing Price (₦)', 'Year': 'Year'},
        height=600,
        width=1200,
        template='plotly_white'
    )
    
    fig3.update_traces(mode='lines+markers', marker=dict(size=8), line=dict(width=2.5))
    fig3.update_layout(
        title_x=0.5,
        hovermode='x unified',
        font=dict(size=12),
        legend=dict(orientation="v", yanchor="top", y=1, xanchor="left", x=1.02)
    )
    
    fig3.write_html(HERE / 'City_Evolution_Analysis.html', include_plotlyjs='cdn', div_id='chart')
    print("  ✓ City_Evolution_Analysis.html")
    
    # Detailed Chart 3: Interactive Scatter with Trendline
    fig4 = px.scatter(
        correlation_data,
        x='Unemployment_Rate',
        y='Average_Housing_Price_Naira',
        color='City',
        size='Number_of_Transactions',
        hover_data=['Year'],
        title='<b>Prices fall across all cities, but rise inside each city (Synthetic Data)</b>',
        labels={
            'Unemployment_Rate': 'Unemployment Rate (%)',
            'Average_Housing_Price_Naira': 'Housing Price (₦)',
            'Number_of_Transactions': 'Transactions'
        },
        height=700,
        width=1200,
        template='plotly_white'
    )
    
    # One fitted line per city, then one line for every point together
    colors = {trace.name: trace.marker.color for trace in fig4.data}
    groups = [(city, group, colors[city], 'solid') for city, group in correlation_data.groupby('City')]
    groups.append(('All cities together', correlation_data, '#1F2933', 'dash'))
    for name, group, color, dash in groups:
        x = group['Unemployment_Rate']
        slope, start = np.polyfit(x, group['Average_Housing_Price_Naira'], 1)
        ends = np.array([x.min(), x.max()])
        fig4.add_trace(go.Scatter(
            x=ends, y=start + slope * ends, mode='lines', name=name, legendgroup=name,
            showlegend=name == 'All cities together', hoverinfo='skip',
            line=dict(color=color, width=3, dash=dash)
        ))
    
    fig4.update_layout(
        title_x=0.5,
        font=dict(size=12),
        legend=dict(orientation="v", yanchor="top", y=1, xanchor="left", x=1.02)
    )
    
    fig4.write_html(HERE / 'Correlation_Scatter_Analysis.html', include_plotlyjs='cdn', div_id='chart')
    print("  ✓ Correlation_Scatter_Analysis.html")
    
    print("\n" + "=" * 80)
    print("✓ INTERACTIVE DASHBOARDS CREATED SUCCESSFULLY!")
    print("=" * 80)
    print("\nFiles created:")
    print("  1. Nigeria_Unemployment_Housing_Dashboard.html (Main dashboard - 8 charts)")
    print("  2. Detailed_Trend_Analysis.html (Two time series, one above the other)")
    print("  3. City_Evolution_Analysis.html (City comparison over time)")
    print("  4. Correlation_Scatter_Analysis.html (Scatter with a line per city and one overall)")
    print("\nHow to use:")
    print("  • Open any HTML file in your web browser")
    print("  • Hover over charts for details")
    print("  • Click legend items to show/hide data")
    print("  • Zoom, pan, and interact with all charts")
    print("  • The charts need an internet connection to load Plotly")

if __name__ == "__main__":
    create_dashboard()
