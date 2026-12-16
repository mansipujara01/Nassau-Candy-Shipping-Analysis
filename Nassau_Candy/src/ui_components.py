"""
Reusable UI Components and Styling for Nassau Candy Logistics Dashboard.
Provides high-fidelity CSS, executive header, metric cards, and synchronized sidebar filters.
"""

import streamlit as st
import pandas as pd
from typing import Dict, Any, Tuple
from .config import COLORS, FACTORIES


def apply_custom_css():
    """Injects modern, executive dark-navy logistics theme CSS."""
    st.markdown(f"""
    <style>
        /* Base typography & container */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        
        html, body, [class*="css"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }}
        
        .stApp {{
            background-color: {COLORS['background']};
            color: {COLORS['text']};
        }}
        
        /* Sidebar styling */
        section[data-testid="stSidebar"] {{
            background-color: #0B1D30 !important;
            border-right: 1px solid #1E3D5F;
        }}
        
        section[data-testid="stSidebar"] .stSelectbox, 
        section[data-testid="stSidebar"] .stMultiSelect {{
            color: white;
        }}

        /* Sidebar Inactive Radio Label High-Contrast Refinement */
        section[data-testid="stSidebar"] div[data-testid="stRadio"] label p,
        section[data-testid="stSidebar"] div[data-testid="stRadio"] label span,
        section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label {{
            color: #E0E6ED !important;
            font-weight: 500 !important;
            font-size: 0.93rem !important;
            transition: color 0.15s ease;
        }}

        section[data-testid="stSidebar"] div[data-testid="stRadio"] label:hover p {{
            color: #00D4B2 !important;
        }}

        section[data-testid="stSidebar"] div[data-testid="stRadio"] label[data-checked="true"] p,
        section[data-testid="stSidebar"] div[data-testid="stRadio"] label:has(input:checked) p {{
            color: #00D4B2 !important;
            font-weight: 700 !important;
        }}
        
        /* Metric card styling */
        .metric-card {{
            background: linear-gradient(135deg, #102A45 0%, #0D2137 100%);
            border: 1px solid #1E3D5F;
            border-radius: 10px;
            padding: 16px 20px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.25);
            transition: transform 0.2s ease, border-color 0.2s ease;
            height: 100%;
        }}
        
        .metric-card:hover {{
            border-color: #00D4B2;
            transform: translateY(-2px);
        }}
        
        .metric-title {{
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #8EA6C1;
            font-weight: 600;
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        
        .metric-value {{
            font-size: 2rem;
            font-weight: 700;
            color: #FFFFFF;
            line-height: 1.1;
            margin-bottom: 6px;
        }}
        
        .metric-delta-positive {{
            font-size: 0.8rem;
            font-weight: 600;
            color: #00E676;
            display: flex;
            align-items: center;
            gap: 4px;
        }}
        
        .metric-delta-negative {{
            font-size: 0.8rem;
            font-weight: 600;
            color: #FF5252;
            display: flex;
            align-items: center;
            gap: 4px;
        }}
        
        .metric-delta-neutral {{
            font-size: 0.8rem;
            font-weight: 500;
            color: #FFB300;
            display: flex;
            align-items: center;
            gap: 4px;
        }}
        
        /* Section Header Box - Streamlined Horizontal Layout */
        .header-box {{
            background: linear-gradient(90deg, #0A2239 0%, #0C2C4D 100%);
            border: 1px solid #1E3D5F;
            border-radius: 10px;
            padding: 12px 20px;
            margin-bottom: 16px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 12px;
        }}
        
        .header-title {{
            font-size: 1.25rem;
            font-weight: 700;
            color: #FFFFFF;
            margin: 0;
            letter-spacing: -0.01em;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        
        .header-subtitle {{
            font-size: 0.78rem;
            color: #00D4B2;
            margin: 0;
            font-weight: 500;
        }}
        
        .brand-badge {{
            background: #FF5252;
            color: white;
            font-weight: 800;
            font-size: 0.78rem;
            padding: 4px 12px;
            border-radius: 20px;
            display: inline-flex;
            align-items: center;
            gap: 5px;
            letter-spacing: 0.04em;
            text-transform: uppercase;
        }}

        /* Subtle Pulse for Live Record Counter */
        @keyframes pulse-filter {{
            0% {{ border-color: #1E3D5F; box-shadow: 0 0 0 rgba(0, 212, 178, 0); }}
            50% {{ border-color: #00D4B2; box-shadow: 0 0 8px rgba(0, 212, 178, 0.25); }}
            100% {{ border-color: #1E3D5F; box-shadow: 0 0 0 rgba(0, 212, 178, 0); }}
        }}

        .filter-counter-box {{
            background: #0D2137;
            border: 1px solid #1E3D5F;
            border-radius: 8px;
            padding: 10px 14px;
            margin-top: 12px;
            animation: pulse-filter 3s infinite ease-in-out;
        }}
        
        /* Table enhancements */
        div[data-testid="stDataFrame"] {{
            border-radius: 8px;
            border: 1px solid #1E3D5F;
            background-color: #0D2137;
        }}
        
        /* Tab styling */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
            background-color: #0B1D30;
            padding: 8px 12px;
            border-radius: 8px;
            border: 1px solid #1E3D5F;
        }}
        
        .stTabs [data-baseweb="tab"] {{
            color: #8EA6C1;
            border-radius: 6px;
            padding: 8px 18px;
            font-weight: 600;
            font-size: 0.9rem;
        }}
        
        .stTabs [aria-selected="true"] {{
            background-color: #102A45 !important;
            color: #00D4B2 !important;
            border-bottom: 2px solid #00D4B2 !important;
        }}
        
        /* Alert box */
        .info-card {{
            background: rgba(0, 212, 178, 0.08);
            border-left: 4px solid #00D4B2;
            padding: 12px 18px;
            border-radius: 4px;
            color: #E8F0F8;
            font-size: 0.88rem;
            margin-bottom: 16px;
        }}
        
        .warning-card {{
            background: rgba(255, 140, 66, 0.10);
            border-left: 4px solid #FF8C42;
            padding: 12px 18px;
            border-radius: 4px;
            color: #E8F0F8;
            font-size: 0.88rem;
            margin-bottom: 16px;
        }}
    </style>
    """, unsafe_allow_html=True)


def render_dashboard_header(current_page: str):
    """Renders a sleek, single-row executive dashboard header."""
    st.markdown(f"""
    <div class="header-box">
        <div style="display: flex; align-items: center; gap: 14px; flex-wrap: wrap;">
            <span class="brand-badge">🍬 Nassau Candy</span>
            <span class="header-title">Factory-to-Customer Shipping Route Efficiency</span>
            <div style="background: rgba(0, 212, 178, 0.12); border: 1px solid #00D4B2; border-radius: 6px; padding: 4px 10px; display: inline-flex; align-items: center; gap: 6px;">
                <span style="color: #00D4B2; font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;">ACTIVE VIEW</span>
                <span style="color: #FFFFFF; font-size: 0.82rem; font-weight: 600;">{current_page}</span>
            </div>
        </div>
        <div style="text-align: right;">
            <div class="header-subtitle">
                ⚡ Real-Time SLA Monitoring &bull; Multi-Factory Optimization
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_kpi_card(title: str, value: str, subtext: str, delta_type: str = "positive", icon: str = "📦"):
    """
    Renders an executive KPI metric card with consistent styling.
    delta_type: 'positive' (green), 'negative' (red), or 'neutral' (amber)
    """
    delta_class = f"metric-delta-{delta_type}"
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">{icon} {title}</div>
        <div class="metric-value">{value}</div>
        <div class="{delta_class}">{subtext}</div>
    </div>
    """, unsafe_allow_html=True)


def render_sidebar_filters(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Renders four synchronized filters in the Streamlit sidebar:
    1. Date Range
    2. Region / State
    3. Shipping Mode
    4. Lead-Time Threshold Slider
    Returns filtered DataFrame and dictionary of filter states.
    """
    st.sidebar.markdown("""
    <div style="padding: 10px 0 16px 0; border-bottom: 1px solid #1E3D5F; margin-bottom: 16px;">
        <h3 style="color: #FFFFFF; font-size: 1.15rem; margin: 0; font-weight: 700;">⚙️ Analytics Filters</h3>
        <p style="color: #8EA6C1; font-size: 0.78rem; margin: 4px 0 0 0;">Synchronized Across All Views</p>
    </div>
    """, unsafe_allow_html=True)

    # 1. Date Range Filter
    st.sidebar.markdown("<p style='color: #00D4B2; font-weight: 600; font-size: 0.85rem; margin-bottom: 4px;'>1. Order Date Range</p>", unsafe_allow_html=True)
    if 'Order Date' in df.columns and not df['Order Date'].isna().all():
        min_date = df['Order Date'].min().date()
        max_date = df['Order Date'].max().date()
        date_selection = st.sidebar.date_input(
            "Select Order Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            label_visibility="collapsed"
        )
        if isinstance(date_selection, tuple) and len(date_selection) == 2:
            start_date, end_date = date_selection
        elif isinstance(date_selection, tuple) and len(date_selection) == 1:
            start_date = date_selection[0]
            end_date = max_date
        else:
            start_date, end_date = min_date, max_date
    else:
        start_date, end_date = None, None

    st.sidebar.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # 2. Region / State Geographical Filter
    st.sidebar.markdown("<p style='color: #00D4B2; font-weight: 600; font-size: 0.85rem; margin-bottom: 4px;'>2. Destination Region & State</p>", unsafe_allow_html=True)
    all_regions = sorted([str(r) for r in df['Region'].dropna().unique() if str(r).strip() != ''])
    selected_regions = st.sidebar.multiselect(
        "Commercial Region",
        options=all_regions,
        default=all_regions,
        placeholder="Filter by Region..."
    )
    
    # Filter states based on chosen regions
    if selected_regions:
        available_states = sorted([str(s) for s in df[df['Region'].isin(selected_regions)]['Dest_State'].dropna().unique() if str(s).strip() != ''])
    else:
        available_states = sorted([str(s) for s in df['Dest_State'].dropna().unique() if str(s).strip() != ''])
        
    selected_states = st.sidebar.multiselect(
        "Destination State",
        options=available_states,
        default=[],
        placeholder="All States (or select specific)"
    )

    st.sidebar.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # 3. Shipping Mode Filter
    st.sidebar.markdown("<p style='color: #00D4B2; font-weight: 600; font-size: 0.85rem; margin-bottom: 4px;'>3. Shipping Mode</p>", unsafe_allow_html=True)
    all_modes = ["Standard Class", "Second Class", "First Class", "Same Day"]
    available_modes = [m for m in all_modes if m in df['Ship Mode'].unique()]
    selected_modes = st.sidebar.multiselect(
        "Select Shipping Modes",
        options=available_modes,
        default=available_modes,
        placeholder="Select shipping modes..."
    )

    st.sidebar.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # 4. Lead-Time Threshold Slider (Days)
    st.sidebar.markdown("<p style='color: #00D4B2; font-weight: 600; font-size: 0.85rem; margin-bottom: 4px;'>4. Custom Lead-Time Delay Threshold</p>", unsafe_allow_html=True)
    max_slider_val = 14
    lead_time_threshold = st.sidebar.slider(
        "Threshold (Days)",
        min_value=1,
        max_value=max_slider_val,
        value=5,
        help="Shipments with fulfillment lead time exceeding this threshold are flagged as delayed."
    )

    st.sidebar.markdown("<hr style='border-color: #1E3D5F; margin: 18px 0;'>", unsafe_allow_html=True)

    # Optional Advanced Setting: Lead Time Calculation Mode
    st.sidebar.markdown("<p style='color: #8EA6C1; font-weight: 600; font-size: 0.80rem; margin-bottom: 4px;'>METHODOLOGY SETTING</p>", unsafe_allow_html=True)
    lead_time_mode = st.sidebar.radio(
        "Lead Time Measurement Mode",
        options=["Operational (Normalized)", "Raw (Literal Delta)"],
        index=0,
        help="Operational de-trends the multi-year epoch shift artifact (aligning with the 4.8d benchmark). Raw calculates literal (Ship Date - Order Date)."
    )

    # Apply Filters to DataFrame
    filtered_df = df.copy()

    # Apply date filter
    if start_date and end_date and 'Order Date' in filtered_df.columns:
        filtered_df = filtered_df[
            (filtered_df['Order Date'].dt.date >= start_date) & 
            (filtered_df['Order Date'].dt.date <= end_date)
        ]

    # Apply region filter
    if selected_regions:
        filtered_df = filtered_df[filtered_df['Region'].isin(selected_regions)]

    # Apply state filter (if explicitly chosen)
    if selected_states:
        filtered_df = filtered_df[filtered_df['Dest_State'].isin(selected_states)]

    # Apply ship mode filter
    if selected_modes:
        filtered_df = filtered_df[filtered_df['Ship Mode'].isin(selected_modes)]

    # Update dynamic delay flag based on slider
    if 'Shipping_Lead_Time' in filtered_df.columns:
        filtered_df['Is_Delayed_Slider'] = filtered_df['Shipping_Lead_Time'] > lead_time_threshold

    filter_state = {
        "start_date": start_date,
        "end_date": end_date,
        "selected_regions": selected_regions,
        "selected_states": selected_states,
        "selected_modes": selected_modes,
        "lead_time_threshold": lead_time_threshold,
        "lead_time_mode": lead_time_mode,
        "filtered_count": len(filtered_df),
        "total_count": len(df)
    }

    st.sidebar.markdown(f"""
    <div class="filter-counter-box">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <span style="color: #8EA6C1; font-size: 0.78rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em;">Records In Scope</span>
            <span style="background: rgba(0, 212, 178, 0.15); color: #00D4B2; padding: 2px 8px; border-radius: 10px; font-size: 0.72rem; font-weight: 700;">LIVE</span>
        </div>
        <div style="margin-top: 4px;">
            <span style="color: #00D4B2; font-size: 1.25rem; font-weight: 800;">{len(filtered_df):,}</span> 
            <span style="color: #8EA6C1; font-size: 0.82rem;">/ {len(df):,} ({len(filtered_df)/len(df)*100:.1f}%)</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    return filtered_df, filter_state
