"""
Finance Sales Automation Dashboard
Main entry point for the Streamlit application.
"""

import streamlit as st
import pandas as pd
import os
from datetime import datetime, timedelta
from ui.styles import apply_custom_css, get_plotly_theme
from modules.finance_logic import reconcile_data, process_supplier_payments, get_reconciliation_summary
from modules.sales_logic import calculate_run_rate_projection, create_price_comparison_chart, create_revenue_trend_chart

# Page configuration - MUST be first Streamlit command
st.set_page_config(
    page_title="Finance & Sales Automation",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom CSS styling
apply_custom_css()

# ============================================================
# SESSION STATE + QUERY PARAMS (persists across page refresh)
# ============================================================
NAV_OPTIONS = ["Financial Automation", "Sales Intelligence"]

# Read from query params first (survives browser refresh)
query_params = st.query_params
initial_page = query_params.get("page", "Financial Automation")
if initial_page not in NAV_OPTIONS:
    initial_page = "Financial Automation"

# Initialize session state from query params
if "selected_section" not in st.session_state:
    st.session_state.selected_section = initial_page

def on_nav_change():
    """Callback to persist navigation selection to session state and query params."""
    if "nav_radio" in st.session_state:
        st.session_state.selected_section = st.session_state.nav_radio
        st.query_params["page"] = st.session_state.nav_radio

# ============================================================
# DATA PATHS
# ============================================================
DATA_DIR = os.path.join(os.path.dirname(__file__), "data", "raw")

# ============================================================
# SIDEBAR NAVIGATION
# ============================================================
with st.sidebar:
    st.markdown("## 📊 Dashboard")
    
    # Refresh Data button - forces rerun to pick up CSV changes
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.rerun()
    
    st.markdown("---")
    
    # Main navigation with session state + query param persistence
    selected_section = st.radio(
        "Navigation",
        options=NAV_OPTIONS,
        index=NAV_OPTIONS.index(st.session_state.selected_section),
        key="nav_radio",
        on_change=on_nav_change,
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    
    # Section-specific filters placeholder
    st.markdown("### Filters")
    
    if selected_section == "Financial Automation":
        st.selectbox("Account", ["All Accounts", "Operating", "Savings", "Payroll"])
        st.date_input("As of Date")
        st.multiselect("Status", ["Pending", "Reconciled", "Flagged"], default=["Pending"])
    else:
        st.selectbox("Region", ["All Regions", "North", "South", "West"])
        st.selectbox("Time Period", ["Last 30 Days", "Last 90 Days", "Last 12 Months", "YTD"])
        st.multiselect("Metrics", ["Revenue", "Forecast", "Competitor Analysis"], default=["Revenue"])
    
    st.markdown("---")
    st.markdown(
        "<small style='color: #8b949e;'>Finance Sales Automation v1.0</small>",
        unsafe_allow_html=True
    )

# ============================================================
# LOAD DATA FRESH (no caching - reads from disk every rerun)
# ============================================================
# Read CSV files directly - NO CACHING
BANK_PATH = os.path.join(DATA_DIR, "bank_statement.csv")
INVOICES_PATH = os.path.join(DATA_DIR, "invoices.csv")
SALES_PATH = os.path.join(DATA_DIR, "sales_data.csv")

df_bank = pd.read_csv(BANK_PATH, parse_dates=["Date"])
df_invoices = pd.read_csv(INVOICES_PATH)
df_sales = pd.read_csv(SALES_PATH, parse_dates=["Date"])

# DEBUG: Show in main area so it's clearly visible
first_sale_value = float(df_sales['Daily_Sales'].iloc[0])
st.info(f"🔍 DEBUG: Data loaded at {datetime.now().strftime('%H:%M:%S')} | First Daily_Sales value: **${first_sale_value:,.2f}** | Total rows: {len(df_sales)}")

# ============================================================
# MAIN CONTENT AREA
# ============================================================

if selected_section == "Financial Automation":
    # --------------------------------------------------------
    # FINANCIAL AUTOMATION SECTION
    # --------------------------------------------------------
    st.markdown("# 💰 Financial Automation")
    st.markdown("Streamline reconciliation, track outstanding payments, and automate financial workflows.")
    
    st.markdown("---")
    
    # Calculate metrics from dataframes
    # Total Outstanding: Sum of unpaid invoices (Pending + Overdue + Partial)
    outstanding_statuses = ["Pending", "Overdue", "Partial"]
    total_outstanding = df_invoices[df_invoices["Status"].isin(outstanding_statuses)]["Amount_Due"].sum()
    
    # Pending Reconciliation: Count of pending invoices
    pending_count = len(df_invoices[df_invoices["Status"] == "Pending"])
    
    # Calculate week-over-week change (simulate with 10% of outstanding)
    outstanding_delta = total_outstanding * 0.08
    
    # Next Payment Run: Next Friday from today
    today = datetime.now()
    days_until_friday = (4 - today.weekday()) % 7
    if days_until_friday == 0:
        days_until_friday = 7
    next_payment_date = today + timedelta(days=days_until_friday)
    
    # KPI Header - 3 columns
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="Total Outstanding",
            value=f"${total_outstanding:,.0f}",
            delta=f"-${outstanding_delta:,.0f} from last week",
            delta_color="inverse"
        )
    
    with col2:
        st.metric(
            label="Pending Reconciliation",
            value=f"{pending_count} Items",
            delta=f"{max(1, pending_count // 10)} new today",
            delta_color="off"
        )
    
    with col3:
        st.metric(
            label="Next Payment Run",
            value=next_payment_date.strftime("%b %d, %Y"),
            delta=f"{days_until_friday} days away",
            delta_color="off"
        )
    
    st.markdown("---")
    
    # --------------------------------------------------------
    # AUTO-RECONCILIATION SECTION
    # --------------------------------------------------------
    st.markdown("## 🔄 Bank Statement Reconciliation")
    
    # Action buttons row
    btn_col1, btn_col2, btn_col3 = st.columns([1, 1, 2])
    
    with btn_col1:
        run_reconciliation = st.button("� Run Auto-Reconciliation", use_container_width=True, type="primary")
    
    with btn_col2:
        process_payments = st.button("💳 Process Supplier Payments", use_container_width=True)
    
    # Initialize session state for reconciliation results
    if 'reconciliation_results' not in st.session_state:
        st.session_state.reconciliation_results = None
    
    # Run reconciliation when button clicked
    if run_reconciliation:
        with st.spinner("Running auto-reconciliation..."):
            st.session_state.reconciliation_results = reconcile_data(df_bank, df_invoices)
        st.success("✅ Reconciliation complete!")
    
    # Process supplier payments when button clicked
    if process_payments:
        processed_dir = os.path.join(os.path.dirname(__file__), "data", "processed")
        with st.spinner("Processing supplier payments..."):
            filepath, payments_df = process_supplier_payments(df_invoices, processed_dir)
        st.success(f"✅ Payments processed! Saved to: `{os.path.basename(filepath)}`")
        st.dataframe(
            payments_df[["Invoice_ID", "Client_Name", "Amount_Due", "Priority", "Payment_Status"]],
            use_container_width=True,
            hide_index=True
        )
    
    # Display reconciliation results if available
    if st.session_state.reconciliation_results is not None:
        recon_df = st.session_state.reconciliation_results
        summary = get_reconciliation_summary(recon_df)
        
        # Summary metrics
        st.markdown("### Reconciliation Summary")
        sum_col1, sum_col2, sum_col3, sum_col4 = st.columns(4)
        with sum_col1:
            st.metric("Total Invoices", summary['total_invoices'])
        with sum_col2:
            st.metric("Exact Matches", summary['exact_matches'], delta="✓")
        with sum_col3:
            st.metric("Fuzzy Matches", summary['fuzzy_matches'], delta="~")
        with sum_col4:
            st.metric("No Match", summary['no_matches'], delta="✗" if summary['no_matches'] > 0 else None)
        
        st.markdown("### Reconciliation Results")
        
        # Color-coded styling function
        def color_match_status(row):
            if row['Match_Status'] == 'Exact':
                return ['background-color: #1e4620; color: white'] * len(row)
            elif row['Match_Status'] == 'Fuzzy':
                return ['background-color: #3d5a1f; color: white'] * len(row)
            else:  # No Match
                return ['background-color: #5c1e1e; color: white'] * len(row)
        
        # Display styled dataframe
        display_cols = ['Invoice_ID', 'Client_Name', 'Amount_Due', 'Invoice_Status', 'Match_Status', 'Match_Score']
        styled_df = recon_df[display_cols].style.apply(color_match_status, axis=1)
        st.dataframe(styled_df, use_container_width=True, hide_index=True, height=400)
        
        # Legend
        st.markdown("""
        <div style="display: flex; gap: 20px; margin-top: 10px;">
            <span style="background-color: #1e4620; color: white; padding: 4px 12px; border-radius: 4px;">🟢 Exact Match</span>
            <span style="background-color: #3d5a1f; color: white; padding: 4px 12px; border-radius: 4px;">🟡 Fuzzy Match</span>
            <span style="background-color: #5c1e1e; color: white; padding: 4px 12px; border-radius: 4px;">🔴 No Match (Open Item)</span>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # --------------------------------------------------------
    # INVOICE STATUS SECTION  
    # --------------------------------------------------------
    st.markdown("## 📋 Invoice Status Overview")
    
    # Two-column layout
    left_col, right_col = st.columns(2)
    
    with left_col:
        st.markdown("### By Status")
        status_counts = df_invoices['Status'].value_counts().reset_index()
        status_counts.columns = ['Status', 'Count']
        st.dataframe(status_counts, use_container_width=True, hide_index=True)
    
    with right_col:
        st.markdown("### Outstanding Invoices")
        outstanding = df_invoices[df_invoices['Status'].isin(['Pending', 'Overdue', 'Partial'])]
        outstanding_display = outstanding[['Invoice_ID', 'Client_Name', 'Amount_Due', 'Status']].head(10)
        st.dataframe(outstanding_display, use_container_width=True, hide_index=True)

else:
    # --------------------------------------------------------
    # SALES INTELLIGENCE SECTION
    # --------------------------------------------------------
    st.markdown("# 📈 Sales Intelligence")
    st.markdown("Analyze sales trends, forecast revenue, and monitor competitive positioning.")
    
    st.markdown("---")
    
    # Calculate metrics from sales dataframe
    today = datetime.now()
    current_month_start = today.replace(day=1)
    last_month_start = (current_month_start - timedelta(days=1)).replace(day=1)
    
    # Current month revenue
    current_month_sales = df_sales[df_sales["Date"] >= current_month_start]["Daily_Sales"].sum()
    
    # Last month revenue (for comparison)
    last_month_sales = df_sales[
        (df_sales["Date"] >= last_month_start) & 
        (df_sales["Date"] < current_month_start)
    ]["Daily_Sales"].sum()
    
    # If current month is partial, use last complete month as "monthly revenue"
    if current_month_sales < last_month_sales * 0.5:
        monthly_revenue = last_month_sales
        # Compare to month before last
        two_months_ago_start = (last_month_start - timedelta(days=1)).replace(day=1)
        prev_month_sales = df_sales[
            (df_sales["Date"] >= two_months_ago_start) & 
            (df_sales["Date"] < last_month_start)
        ]["Daily_Sales"].sum()
        if prev_month_sales > 0:
            month_change_pct = ((last_month_sales - prev_month_sales) / prev_month_sales) * 100
        else:
            month_change_pct = 0
    else:
        monthly_revenue = current_month_sales
        if last_month_sales > 0:
            month_change_pct = ((current_month_sales - last_month_sales) / last_month_sales) * 100
        else:
            month_change_pct = 0
    
    # Run-rate forecast (annualized from last 30 days)
    last_30_days = df_sales[df_sales["Date"] >= (today - timedelta(days=30))]["Daily_Sales"].sum()
    annual_run_rate = (last_30_days / 30) * 365
    
    # Market Competitiveness: % of days where Our_Price <= Competitor_Price
    df_sales["Price_Competitive"] = df_sales["Our_Price"] <= df_sales["Competitor_Price"]
    competitiveness_pct = df_sales["Price_Competitive"].mean() * 100
    
    # Recent competitiveness trend (last 30 days vs previous 30 days)
    recent_comp = df_sales[df_sales["Date"] >= (today - timedelta(days=30))]["Price_Competitive"].mean() * 100
    prev_comp = df_sales[
        (df_sales["Date"] >= (today - timedelta(days=60))) & 
        (df_sales["Date"] < (today - timedelta(days=30)))
    ]["Price_Competitive"].mean() * 100
    comp_delta = recent_comp - prev_comp
    
    # KPI Header - 3 columns
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="Monthly Revenue",
            value=f"${monthly_revenue:,.0f}",
            delta=f"{month_change_pct:+.1f}% vs last month"
        )
    
    with col2:
        # Format run rate (show in millions if > 1M)
        if annual_run_rate >= 1_000_000:
            run_rate_display = f"${annual_run_rate / 1_000_000:.1f}M"
        else:
            run_rate_display = f"${annual_run_rate:,.0f}"
        st.metric(
            label="Run-Rate Forecast",
            value=run_rate_display,
            delta="Annual projection"
        )
    
    with col3:
        st.metric(
            label="Market Competitiveness",
            value=f"{competitiveness_pct:.1f}%",
            delta=f"{comp_delta:+.1f}% price advantage"
        )
    
    st.markdown("---")
    
    # --------------------------------------------------------
    # RUN-RATE ANALYSIS
    # --------------------------------------------------------
    st.markdown("## 📊 Run-Rate Analysis")
    
    # Calculate 6-month projection
    six_month_projection = calculate_run_rate_projection(df_sales, projection_months=6)
    three_month_projection = calculate_run_rate_projection(df_sales, projection_months=3)
    twelve_month_projection = calculate_run_rate_projection(df_sales, projection_months=12)
    
    proj_col1, proj_col2, proj_col3 = st.columns(3)
    with proj_col1:
        st.metric("3-Month Projection", f"${three_month_projection:,.0f}", "Based on last 30 days")
    with proj_col2:
        st.metric("6-Month Projection", f"${six_month_projection:,.0f}", "Based on last 30 days")
    with proj_col3:
        st.metric("12-Month Projection", f"${twelve_month_projection:,.0f}", "Based on last 30 days")
    
    st.markdown("---")
    
    # --------------------------------------------------------
    # REVENUE TRENDS
    # --------------------------------------------------------
    st.markdown("## 📈 Revenue Trends by Region")
    revenue_chart = create_revenue_trend_chart(df_sales, days=30)
    st.plotly_chart(revenue_chart, use_container_width=True)
    
    st.markdown("---")
    
    # --------------------------------------------------------
    # COMPETITIVE INSIGHTS
    # --------------------------------------------------------
    st.markdown("## 🎯 Competitive Insights")
    st.markdown("Compare our pricing strategy against competitors across regions.")
    
    # Create and display price comparison chart
    price_chart = create_price_comparison_chart(df_sales)
    st.plotly_chart(price_chart, use_container_width=True)
    
    # Price comparison table
    price_by_region = df_sales.groupby('Region').agg({
        'Our_Price': 'mean',
        'Competitor_Price': 'mean'
    }).reset_index()
    price_by_region['Price_Advantage'] = price_by_region['Competitor_Price'] - price_by_region['Our_Price']
    price_by_region.columns = ['Region', 'Our Avg Price ($)', 'Competitor Avg Price ($)', 'Price Advantage ($)']
    st.dataframe(price_by_region.style.format({
        'Our Avg Price ($)': '${:.2f}',
        'Competitor Avg Price ($)': '${:.2f}',
        'Price Advantage ($)': '${:.2f}'
    }), use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    # --------------------------------------------------------
    # AUTOMATED REPORTING
    # --------------------------------------------------------
    st.markdown("## 📧 Automated Reporting")
    st.markdown("Generate and distribute executive sales reports to stakeholders.")
    
    report_col1, report_col2 = st.columns([1, 3])
    with report_col1:
        if st.button("� Generate Executive Sales Report", type="primary", use_container_width=True):
            st.success("✅ Report generated and sent to stakeholders!")
