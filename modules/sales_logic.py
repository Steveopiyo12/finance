"""
Sales Logic Module
Contains functions for run-rate analysis, competitive insights, and sales reporting.
"""

import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta


def calculate_run_rate_projection(sales_df: pd.DataFrame, projection_months: int = 6, lookback_days: int = 30) -> float:
    """
    Calculate projected revenue for the next N months based on recent sales run-rate.
    
    Args:
        sales_df: DataFrame with sales data (must have 'Date' and 'Daily_Sales' columns)
        projection_months: Number of months to project forward (default: 6)
        lookback_days: Number of days to use for calculating the run rate (default: 30)
        
    Returns:
        Projected total revenue for the specified period
    """
    today = datetime.now()
    lookback_start = today - timedelta(days=lookback_days)
    
    # Filter to recent data
    recent_sales = sales_df[sales_df['Date'] >= lookback_start]['Daily_Sales'].sum()
    
    # Calculate daily run rate
    daily_run_rate = recent_sales / lookback_days
    
    # Project forward (assuming ~30 days per month)
    days_to_project = projection_months * 30
    projected_revenue = daily_run_rate * days_to_project
    
    return projected_revenue


def get_run_rate_breakdown(sales_df: pd.DataFrame, lookback_days: int = 30) -> dict:
    """
    Get detailed breakdown of run-rate analysis.
    
    Args:
        sales_df: DataFrame with sales data
        lookback_days: Number of days for lookback period
        
    Returns:
        Dictionary with run-rate metrics
    """
    today = datetime.now()
    lookback_start = today - timedelta(days=lookback_days)
    
    recent_data = sales_df[sales_df['Date'] >= lookback_start]
    recent_sales = recent_data['Daily_Sales'].sum()
    
    daily_rate = recent_sales / lookback_days
    weekly_rate = daily_rate * 7
    monthly_rate = daily_rate * 30
    annual_rate = daily_rate * 365
    
    # By region breakdown
    region_breakdown = recent_data.groupby('Region')['Daily_Sales'].sum().to_dict()
    
    return {
        'daily_rate': daily_rate,
        'weekly_rate': weekly_rate,
        'monthly_rate': monthly_rate,
        'annual_rate': annual_rate,
        'lookback_total': recent_sales,
        'lookback_days': lookback_days,
        'region_breakdown': region_breakdown
    }


def create_price_comparison_chart(sales_df: pd.DataFrame) -> go.Figure:
    """
    Create a Plotly bar chart comparing Our Price vs Competitor Price by region.
    
    Args:
        sales_df: DataFrame with sales data (must have 'Region', 'Our_Price', 'Competitor_Price')
        
    Returns:
        Plotly Figure object
    """
    # Aggregate average prices by region
    price_comparison = sales_df.groupby('Region').agg({
        'Our_Price': 'mean',
        'Competitor_Price': 'mean'
    }).reset_index()
    
    # Create grouped bar chart
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Our Price',
        x=price_comparison['Region'],
        y=price_comparison['Our_Price'],
        marker_color='#4CAF50',
        text=price_comparison['Our_Price'].round(2),
        textposition='outside'
    ))
    
    fig.add_trace(go.Bar(
        name='Competitor Price',
        x=price_comparison['Region'],
        y=price_comparison['Competitor_Price'],
        marker_color='#FF5722',
        text=price_comparison['Competitor_Price'].round(2),
        textposition='outside'
    ))
    
    fig.update_layout(
        title='Average Price Comparison by Region',
        xaxis_title='Region',
        yaxis_title='Average Price ($)',
        barmode='group',
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white'),
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1
        ),
        margin=dict(t=80, b=40, l=40, r=40)
    )
    
    # Add price advantage annotations
    for i, row in price_comparison.iterrows():
        diff = row['Competitor_Price'] - row['Our_Price']
        if diff > 0:
            annotation_text = f"${diff:.2f} advantage"
            annotation_color = '#4CAF50'
        else:
            annotation_text = f"${abs(diff):.2f} higher"
            annotation_color = '#FF5722'
    
    return fig


def create_revenue_trend_chart(sales_df: pd.DataFrame, days: int = 30) -> go.Figure:
    """
    Create a line chart showing revenue trends by region over time.
    
    Args:
        sales_df: DataFrame with sales data
        days: Number of days to show
        
    Returns:
        Plotly Figure object
    """
    today = datetime.now()
    start_date = today - timedelta(days=days)
    
    # Filter and aggregate
    recent_data = sales_df[sales_df['Date'] >= start_date].copy()
    daily_by_region = recent_data.groupby(['Date', 'Region'])['Daily_Sales'].sum().reset_index()
    
    fig = go.Figure()
    
    colors = {'North': '#2196F3', 'South': '#4CAF50', 'West': '#FF9800'}
    
    for region in daily_by_region['Region'].unique():
        region_data = daily_by_region[daily_by_region['Region'] == region]
        fig.add_trace(go.Scatter(
            x=region_data['Date'],
            y=region_data['Daily_Sales'],
            mode='lines+markers',
            name=region,
            line=dict(color=colors.get(region, '#9E9E9E'), width=2),
            marker=dict(size=4)
        ))
    
    fig.update_layout(
        title=f'Daily Revenue by Region (Last {days} Days)',
        xaxis_title='Date',
        yaxis_title='Revenue ($)',
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white'),
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1
        ),
        hovermode='x unified'
    )
    
    return fig


def get_competitive_summary(sales_df: pd.DataFrame) -> dict:
    """
    Get summary of competitive positioning.
    
    Args:
        sales_df: DataFrame with sales data
        
    Returns:
        Dictionary with competitive metrics
    """
    # Overall price comparison
    avg_our_price = sales_df['Our_Price'].mean()
    avg_competitor_price = sales_df['Competitor_Price'].mean()
    price_difference = avg_competitor_price - avg_our_price
    
    # Days where we're cheaper
    days_cheaper = (sales_df['Our_Price'] < sales_df['Competitor_Price']).sum()
    days_total = len(sales_df)
    competitive_rate = (days_cheaper / days_total) * 100 if days_total > 0 else 0
    
    # By region
    region_comparison = sales_df.groupby('Region').apply(
        lambda x: (x['Our_Price'] < x['Competitor_Price']).mean() * 100
    ).to_dict()
    
    return {
        'avg_our_price': avg_our_price,
        'avg_competitor_price': avg_competitor_price,
        'price_advantage': price_difference,
        'competitive_rate': competitive_rate,
        'days_cheaper': days_cheaper,
        'days_total': days_total,
        'region_competitive_rate': region_comparison
    }
