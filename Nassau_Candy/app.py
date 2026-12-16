"""
Nassau Candy Distributor - Shipping Route Efficiency Analytics Application
Main Streamlit Application Entrypoint.

Provides a professional multi-page executive logistics dashboard:
- Page 1: Executive Overview
- Page 2: Shipping Mode Comparison
- Page 3: Geographical Route Analysis (PyDeck 3D Map & Plotly Choropleth)
- Page 4: Factory Performance & Outlier Corridor Detection
- Page 5: Order-Level Drill-Down & Fulfillment Timelines
- Page 6: Research Support & Government Executive Summary
"""

import os
import streamlit as st
import pandas as pd
import numpy as np

# Set Streamlit Page Configuration
st.set_page_config(
    page_title="Nassau Candy Logistics Analytics",
    page_icon="🍬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import internal modules
from src.config import COLORS, FACTORIES
from src.data_engine import clean_and_enrich_data
from src.ui_components import apply_custom_css, render_dashboard_header, render_sidebar_filters
from src.views.executive_overview import render_executive_overview
from src.views.shipping_modes import render_shipping_mode_comparison
from src.views.geographical_analysis import render_geographical_analysis
from src.views.factory_performance import render_factory_performance
from src.views.order_drilldown import render_order_drilldown
from src.views.research_summary import render_research_summary


@st.cache_data(show_spinner=False)
def load_and_prepare_data(csv_path: str, lead_time_mode: str = "Operational (Normalized)"):
    """Loads and enriches the order dataset with caching."""
    if not os.path.exists(csv_path):
        # Fallback to Downloads path
        downloads_path = os.path.expanduser("~/Downloads/Nassau Candy Distributor.csv")
        if os.path.exists(downloads_path):
            csv_path = downloads_path
            
    df_raw = pd.read_csv(csv_path)
    df_clean, metrics = clean_and_enrich_data(df_raw, lead_time_mode=lead_time_mode)
    return df_clean, metrics


def main():
    # 1. Apply Custom Dark-Navy Theme Styling
    apply_custom_css()

    # 2. Locate Dataset
    base_dir = os.path.dirname(os.path.abspath(__file__))
    primary_data_path = os.path.join(base_dir, "data", "Nassau Candy Distributor.csv")
    if not os.path.exists(primary_data_path):
        primary_data_path = os.path.expanduser("~/Downloads/Nassau Candy Distributor.csv")

    # Sidebar Navigation Header
    st.sidebar.markdown("""
    <div style="text-align: center; padding: 12px 0 16px 0; border-bottom: 1px solid #1E3D5F;">
        <span style="font-size: 1.8rem;">🍬</span>
        <h2 style="color: #FFFFFF; font-size: 1.25rem; margin: 4px 0 0 0; font-weight: 800; letter-spacing: -0.01em;">NASSAU CANDY</h2>
        <p style="color: #00D4B2; font-size: 0.76rem; margin: 2px 0 0 0; font-weight: 600; text-transform: uppercase;">Logistics Analytics System</p>
    </div>
    """, unsafe_allow_html=True)

    # Navigation Menu
    views = [
        "Page 1: Executive Overview",
        "Page 2: Shipping Mode Comparison",
        "Page 3: Geographical Route Analysis",
        "Page 4: Factory Performance",
        "Page 5: Order-Level Drill-Down",
        "Page 6: Research Support & Executive Summary"
    ]
    
    # Check for programmatic navigation request (e.g. from Review At-Risk Orders button)
    if "target_page" in st.session_state:
        st.session_state["nav_view"] = st.session_state.pop("target_page")
    elif "nav_view" not in st.session_state:
        st.session_state["nav_view"] = views[0]
        
    selected_view = st.sidebar.radio(
        "Navigation",
        options=views,
        key="nav_view",
        label_visibility="collapsed"
    )

    st.sidebar.markdown("<hr style='border-color: #1E3D5F; margin: 12px 0;'>", unsafe_allow_html=True)

    # 3. Load Ingestion Data
    try:
        # Load raw first to check lead_time_mode setting from session state if any
        df_clean, metrics_summary = load_and_prepare_data(primary_data_path, lead_time_mode="Operational (Normalized)")
    except Exception as e:
        st.error(f"❌ Error loading dataset from `{primary_data_path}`: {e}")
        return

    # 4. Render Synchronized Sidebar Filters
    filtered_df, filter_state = render_sidebar_filters(df_clean)

    # Reload data if user toggled Lead Time Mode setting in sidebar
    if filter_state.get('lead_time_mode') == "Raw (Literal Delta)":
        filtered_df['Shipping_Lead_Time'] = filtered_df['Raw_Lead_Time']
        if 'Is_Delayed_Slider' in filtered_df.columns:
            filtered_df['Is_Delayed_Slider'] = filtered_df['Shipping_Lead_Time'] > filter_state['lead_time_threshold']

    # 5. Render Executive Header Banner
    render_dashboard_header(selected_view)

    # 6. Route to Target Page View
    if selected_view == "Page 1: Executive Overview":
        render_executive_overview(filtered_df, filter_state)
    elif selected_view == "Page 2: Shipping Mode Comparison":
        render_shipping_mode_comparison(filtered_df, filter_state)
    elif selected_view == "Page 3: Geographical Route Analysis":
        render_geographical_analysis(filtered_df, filter_state)
    elif selected_view == "Page 4: Factory Performance":
        render_factory_performance(filtered_df, filter_state)
    elif selected_view == "Page 5: Order-Level Drill-Down":
        render_order_drilldown(filtered_df, filter_state)
    elif selected_view == "Page 6: Research Support & Executive Summary":
        render_research_summary(filtered_df, filter_state)

    # Footer
    st.markdown("""
    <div style="border-top: 1px solid #1E3D5F; margin-top: 40px; padding: 16px 0; text-align: center; color: #8EA6C1; font-size: 0.80rem;">
        <b>Nassau Candy Distributor Logistics Analytics Platform</b> &bull; Data-Driven Logistics &bull; Better Decisions &bull; A Sweeter Tomorrow
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
