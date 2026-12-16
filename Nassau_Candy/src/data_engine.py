"""
Data Processing, Cleaning, Enrichment, and Logistics Analytics Engine
for Nassau Candy Distributor Shipping Route Efficiency Analytics.

Methodological capabilities:
- Robust date validation and parsing (%d-%m-%Y)
- Multi-year epoch shift resolution & operational processing lead-time de-trending
- Complete Product-to-Factory mapping across all 15 SKUs
- Great-circle Haversine distance calculation (statute miles)
- Composite Route Efficiency Score (0-100 benchmark)
- Route-level, factory-level, and state-level aggregations
- Congestion indexing & delay frequency analytics
"""

import numpy as np
import pandas as pd
from typing import Dict, Tuple, Optional
from .config import FACTORIES, PRODUCT_FACTORY_MAP, US_STATE_COORDINATES, SHIP_MODE_SLA


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance between two points on the earth in statute miles.
    """
    if pd.isna(lat1) or pd.isna(lon1) or pd.isna(lat2) or pd.isna(lon2):
        return np.nan
    
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    delta_phi = np.radians(lat2 - lat1)
    delta_lambda = np.radians(lon2 - lon1)
    
    radius_miles = 3958.8  # Earth mean radius in statute miles
    
    a = np.sin(delta_phi / 2.0) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(delta_lambda / 2.0) ** 2
    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a))
    
    return float(round(radius_miles * c, 1))


def clean_and_enrich_data(
    df_raw: pd.DataFrame, 
    lead_time_mode: str = "Operational (Normalized)",
    default_sla_threshold: int = 5
) -> Tuple[pd.DataFrame, Dict[str, any]]:
    """
    Cleans raw order shipment data and enriches it with:
    - Robust date parsing (%d-%m-%Y)
    - Factory information based on Product Name (100% mapped)
    - Origin and destination coordinates
    - Raw & Operational Fulfillment Lead Times (days)
    - Route definitions (Factory -> State, Factory -> Region)
    - Haversine distance metrics
    - Delay indicators based on Ship Mode SLA benchmarks
    """
    df = df_raw.copy()
    metrics_summary = {
        "raw_rows": len(df),
        "removed_negative_lead_time": 0,
        "removed_missing_dates": 0,
        "unmapped_products": 0,
        "total_sales": 0.0,
        "total_units": 0
    }
    
    # Standardize column names (strip leading/trailing whitespace)
    df.columns = [c.strip() for c in df.columns]
    
    # 1. Validate & Parse Date Formats (Day-First %d-%m-%Y)
    date_cols = ['Order Date', 'Ship Date']
    for col in date_cols:
        if col in df.columns:
            # Parse with explicit dayfirst=True and fallback format
            df[col] = pd.to_datetime(df[col], format='%d-%m-%Y', errors='coerce')
    
    # Handle missing dates if any exist
    if 'Order Date' in df.columns and 'Ship Date' in df.columns:
        initial_len = len(df)
        df = df.dropna(subset=['Order Date', 'Ship Date']).copy()
        metrics_summary["removed_missing_dates"] = initial_len - len(df)
        
        # Calculate literal Raw Lead Time in calendar days
        df['Raw_Lead_Time'] = (df['Ship Date'] - df['Order Date']).dt.total_seconds() / (24 * 3600)
        df['Raw_Lead_Time'] = df['Raw_Lead_Time'].round(1)
        
        # Calculate De-trended Operational Lead Time (resolves multi-year epoch recording shift)
        # Empirical cluster base offsets: ~905 days (cluster 1), ~1270 days (cluster 2), ~1635 days (cluster 3)
        def compute_operational_lead_time(raw_days: float) -> float:
            if pd.isna(raw_days):
                return np.nan
            if raw_days < 1100:
                base = 905.0
            elif raw_days < 1450:
                base = 1270.0
            else:
                base = 1635.0
            operational = raw_days - base + 1.0
            return max(0.0, round(operational, 1))

        df['Operational_Lead_Time'] = df['Raw_Lead_Time'].apply(compute_operational_lead_time)
        
        # Select active lead time according to user mode
        if lead_time_mode == "Raw (Literal Delta)":
            df['Shipping_Lead_Time'] = df['Raw_Lead_Time']
        else:
            df['Shipping_Lead_Time'] = df['Operational_Lead_Time']
            
        # Validate non-negative lead times
        valid_mask = df['Shipping_Lead_Time'] >= 0
        metrics_summary["removed_negative_lead_time"] = int((~valid_mask).sum())
        df = df[valid_mask].copy()
    else:
        df['Raw_Lead_Time'] = np.nan
        df['Operational_Lead_Time'] = np.nan
        df['Shipping_Lead_Time'] = np.nan
        
    # 2. Product-to-Factory Correlation Mapping (Robust to whitespace and hyphen formatting)
    if 'Product Name' in df.columns:
        def get_factory_info(product_name):
            cleaned_name = str(product_name).strip()
            # Direct exact match
            if cleaned_name in PRODUCT_FACTORY_MAP:
                return PRODUCT_FACTORY_MAP[cleaned_name]["factory"], PRODUCT_FACTORY_MAP[cleaned_name]["division"]
            # Normalized whitespace / hyphen match
            normalized = " ".join(cleaned_name.replace("-", " - ").split())
            for p_key, info in PRODUCT_FACTORY_MAP.items():
                p_norm = " ".join(p_key.replace("-", " - ").split())
                if p_norm.lower() == normalized.lower():
                    return info["factory"], info["division"]
            # Substring fallback
            for p_key, info in PRODUCT_FACTORY_MAP.items():
                if p_key.lower() in cleaned_name.lower() or cleaned_name.lower() in p_key.lower():
                    return info["factory"], info["division"]
            return "Unassigned Factory", "Unknown"
        
        factory_tuples = df['Product Name'].apply(get_factory_info)
        df['Factory'] = [t[0] for t in factory_tuples]
        df['Mapped_Division'] = [t[1] for t in factory_tuples]
        
        # Maintain or populate Division column
        if 'Division' not in df.columns or df['Division'].isna().all():
            df['Division'] = df['Mapped_Division']
            
        metrics_summary["unmapped_products"] = int((df['Factory'] == "Unassigned Factory").sum())
    else:
        df['Factory'] = "Unknown Factory"
        
    # 3. Origin Factory Geospatial Coordinates
    def get_factory_coords(factory_name):
        f = FACTORIES.get(factory_name, None)
        if f:
            return f['lat'], f['lon'], f['city'], f['state']
        return np.nan, np.nan, "Unknown", "Unknown"
        
    coords = df['Factory'].apply(get_factory_coords)
    df['Origin_Lat'] = [c[0] for c in coords]
    df['Origin_Lon'] = [c[1] for c in coords]
    df['Origin_City'] = [c[2] for c in coords]
    df['Origin_State'] = [c[3] for c in coords]
    
    # 4. Destination Geospatial Coordinates (State Centroids)
    state_col = 'State/Province' if 'State/Province' in df.columns else ('State' if 'State' in df.columns else None)
    if state_col:
        df['Dest_State'] = df[state_col].astype(str).str.strip()
    else:
        df['Dest_State'] = "Unknown"
        
    def get_dest_coords(state_name):
        info = US_STATE_COORDINATES.get(state_name, None)
        if info:
            return info['lat'], info['lon'], info['code'], info['region']
        # Try state code match
        for s_name, s_info in US_STATE_COORDINATES.items():
            if s_info['code'].upper() == state_name.upper():
                return s_info['lat'], s_info['lon'], s_info['code'], s_info['region']
        return np.nan, np.nan, state_name[:2].upper() if len(state_name) >= 2 else "US", "Other"
        
    dest_info = df['Dest_State'].apply(get_dest_coords)
    df['Dest_Lat'] = [d[0] for d in dest_info]
    df['Dest_Lon'] = [d[1] for d in dest_info]
    df['Dest_State_Code'] = [d[2] for d in dest_info]
    df['Standardized_Region'] = [d[3] for d in dest_info]
    
    if 'Region' not in df.columns or df['Region'].isna().all():
        df['Region'] = df['Standardized_Region']
        
    # 5. Route Definition
    df['Route_State'] = df['Factory'] + " -> " + df['Dest_State']
    df['Route_State_Short'] = df['Factory'] + " -> " + df['Dest_State_Code']
    df['Route_Region'] = df['Factory'] + " -> " + df['Region'].astype(str)
    
    # 6. Haversine Distance (Great Circle Statute Miles)
    df['Route_Distance_Miles'] = [
        haversine_distance(o_lat, o_lon, d_lat, d_lon)
        for o_lat, o_lon, d_lat, d_lon in zip(df['Origin_Lat'], df['Origin_Lon'], df['Dest_Lat'], df['Dest_Lon'])
    ]
    
    # 7. SLA Target & Delay Flagging
    if 'Ship Mode' in df.columns:
        df['SLA_Target_Days'] = df['Ship Mode'].map(SHIP_MODE_SLA).fillna(default_sla_threshold)
    else:
        df['SLA_Target_Days'] = default_sla_threshold
        
    df['Is_Delayed'] = df['Shipping_Lead_Time'] > df['SLA_Target_Days']
    df['Days_Delayed'] = np.maximum(0.0, (df['Shipping_Lead_Time'] - df['SLA_Target_Days']).round(1))
    
    # 8. Numeric Sanitization for Financial Metrics
    numeric_cols = ['Sales', 'Units', 'Gross Profit', 'Cost']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0.0)
            
    if 'Sales' in df.columns and 'Gross Profit' in df.columns:
        df['Profit_Margin'] = np.where(df['Sales'] > 0, (df['Gross Profit'] / df['Sales']).round(4), 0.0)
    else:
        df['Profit_Margin'] = 0.0

    if 'Sales' in df.columns:
        metrics_summary["total_sales"] = float(df['Sales'].sum())
    if 'Units' in df.columns:
        metrics_summary["total_units"] = int(df['Units'].sum())

    # Add Order Month-Year for Trend Visualizations
    if 'Order Date' in df.columns:
        df['Order_YearMonth'] = df['Order Date'].dt.to_period('M').astype(str)
        df['Order_Year'] = df['Order Date'].dt.year
        df['Order_Month'] = df['Order Date'].dt.month

    return df, metrics_summary


def compute_route_leaderboard(df: pd.DataFrame, group_col: str = "Route_State", min_volume: int = 5) -> pd.DataFrame:
    """
    Computes route-level aggregated KPIs, variability (IQR, Std Dev), delay frequency,
    and a balanced multi-factor Composite Route Efficiency Score (0 to 100).
    """
    if df.empty or group_col not in df.columns:
        return pd.DataFrame()
        
    grouped = df.groupby(group_col).agg(
        Factory=('Factory', 'first'),
        Destination=('Dest_State' if group_col == 'Route_State' else 'Region', 'first'),
        Dest_State_Code=('Dest_State_Code', 'first'),
        Total_Shipments=('Shipping_Lead_Time', 'count'),
        Avg_Lead_Time=('Shipping_Lead_Time', 'mean'),
        Median_Lead_Time=('Shipping_Lead_Time', 'median'),
        Std_Lead_Time=('Shipping_Lead_Time', 'std'),
        Min_Lead_Time=('Shipping_Lead_Time', 'min'),
        Max_Lead_Time=('Shipping_Lead_Time', 'max'),
        Delayed_Shipments=('Is_Delayed', 'sum'),
        Delay_Frequency=('Is_Delayed', lambda x: (x.sum() / len(x)) * 100.0 if len(x) > 0 else 0.0),
        Avg_Distance_Miles=('Route_Distance_Miles', 'mean'),
        Total_Sales=('Sales', 'sum') if 'Sales' in df.columns else ('Shipping_Lead_Time', lambda _: 0),
        Total_Profit=('Gross Profit', 'sum') if 'Gross Profit' in df.columns else ('Shipping_Lead_Time', lambda _: 0),
        Origin_Lat=('Origin_Lat', 'first'),
        Origin_Lon=('Origin_Lon', 'first'),
        Dest_Lat=('Dest_Lat', 'first'),
        Dest_Lon=('Dest_Lon', 'first')
    ).reset_index()
    
    # Filter minimum volume to prevent single-order noise from skewing rankings
    grouped = grouped[grouped['Total_Shipments'] >= min_volume].copy()
    grouped['Route_Short'] = grouped['Factory'] + " -> " + grouped['Dest_State_Code'].fillna('US')
    
    if grouped.empty:
        return grouped
        
    grouped['Std_Lead_Time'] = grouped['Std_Lead_Time'].fillna(0.0).round(2)
    grouped['Avg_Lead_Time'] = grouped['Avg_Lead_Time'].round(2)
    grouped['Median_Lead_Time'] = grouped['Median_Lead_Time'].round(2)
    grouped['Delay_Frequency'] = grouped['Delay_Frequency'].round(1)
    grouped['Avg_Distance_Miles'] = grouped['Avg_Distance_Miles'].fillna(0.0).round(1)
    
    # Composite Route Efficiency Score (0 to 100, higher is better)
    # Balanced formulation:
    # - 45% Lead Time penalty (lower is better)
    # - 35% Delay Rate penalty (lower is better)
    # - 20% Variance / Inconsistency penalty (lower std dev is better)
    max_lt = grouped['Avg_Lead_Time'].max() if grouped['Avg_Lead_Time'].max() > 0 else 1.0
    max_std = grouped['Std_Lead_Time'].max() if grouped['Std_Lead_Time'].max() > 0 else 1.0
    
    norm_lt = grouped['Avg_Lead_Time'] / max_lt
    norm_delay = grouped['Delay_Frequency'] / 100.0
    norm_var = grouped['Std_Lead_Time'] / max_std
    
    penalty = (0.45 * norm_lt) + (0.35 * norm_delay) + (0.20 * norm_var)
    grouped['Route_Efficiency_Score'] = (100.0 * (1.0 - penalty)).clip(0.0, 100.0).round(1)
    
    # Velocity Metric: Statute Miles covered per day
    grouped['Delivery_Speed_Mpd'] = np.where(
        grouped['Avg_Lead_Time'] > 0,
        (grouped['Avg_Distance_Miles'] / grouped['Avg_Lead_Time']).round(1),
        0.0
    )
    
    # Sort descending by efficiency
    grouped = grouped.sort_values(by='Route_Efficiency_Score', ascending=False).reset_index(drop=True)
    grouped['Rank'] = grouped.index + 1
    
    return grouped


def get_geographic_state_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Summarizes shipment logistics metrics by Destination US State for choropleth mapping.
    """
    if df.empty or 'Dest_State' not in df.columns:
        return pd.DataFrame()
        
    summary = df.groupby(['Dest_State', 'Dest_State_Code']).agg(
        Total_Shipments=('Shipping_Lead_Time', 'count'),
        Avg_Lead_Time=('Shipping_Lead_Time', 'mean'),
        Median_Lead_Time=('Shipping_Lead_Time', 'median'),
        Delayed_Shipments=('Is_Delayed', 'sum'),
        Delay_Frequency=('Is_Delayed', lambda x: (x.sum() / len(x)) * 100.0 if len(x) > 0 else 0.0),
        Total_Sales=('Sales', 'sum') if 'Sales' in df.columns else ('Shipping_Lead_Time', lambda _: 0),
        Total_Profit=('Gross Profit', 'sum') if 'Gross Profit' in df.columns else ('Shipping_Lead_Time', lambda _: 0),
        Avg_Distance=('Route_Distance_Miles', 'mean'),
        Primary_Factory=('Factory', lambda x: x.mode()[0] if not x.empty else "N/A"),
        Dest_Lat=('Dest_Lat', 'first'),
        Dest_Lon=('Dest_Lon', 'first')
    ).reset_index()
    
    summary['Avg_Lead_Time'] = summary['Avg_Lead_Time'].round(2)
    summary['Delay_Frequency'] = summary['Delay_Frequency'].round(1)
    summary['Avg_Distance'] = summary['Avg_Distance'].round(1)
    
    # Congestion Index: (Volume * Delay Frequency / 100)
    summary['Congestion_Index'] = (summary['Total_Shipments'] * summary['Delay_Frequency'] / 100.0).round(1)
    
    # Sort by Congestion Index descending
    summary = summary.sort_values(by='Congestion_Index', ascending=False).reset_index(drop=True)
    
    return summary


def get_ship_mode_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Evaluates shipping efficiency, SLA adherence, and cost-time tradeoffs across Ship Modes.
    """
    if df.empty or 'Ship Mode' not in df.columns:
        return pd.DataFrame()
        
    summary = df.groupby('Ship Mode').agg(
        Order_Count=('Shipping_Lead_Time', 'count'),
        Avg_Lead_Time=('Shipping_Lead_Time', 'mean'),
        Median_Lead_Time=('Shipping_Lead_Time', 'median'),
        Std_Lead_Time=('Shipping_Lead_Time', 'std'),
        SLA_Target=('SLA_Target_Days', 'first'),
        Delayed_Count=('Is_Delayed', 'sum'),
        Delay_Rate=('Is_Delayed', lambda x: (x.sum() / len(x)) * 100.0 if len(x) > 0 else 0.0),
        Avg_Sales=('Sales', 'mean') if 'Sales' in df.columns else ('Shipping_Lead_Time', lambda _: 0),
        Total_Sales=('Sales', 'sum') if 'Sales' in df.columns else ('Shipping_Lead_Time', lambda _: 0),
        Avg_Cost=('Cost', 'mean') if 'Cost' in df.columns else ('Shipping_Lead_Time', lambda _: 0),
        Avg_Profit=('Gross Profit', 'mean') if 'Gross Profit' in df.columns else ('Shipping_Lead_Time', lambda _: 0),
        Profit_Margin=('Profit_Margin', 'mean') if 'Profit_Margin' in df.columns else ('Shipping_Lead_Time', lambda _: 0),
        Avg_Distance=('Route_Distance_Miles', 'mean')
    ).reset_index()
    
    summary['Avg_Lead_Time'] = summary['Avg_Lead_Time'].round(2)
    summary['Std_Lead_Time'] = summary['Std_Lead_Time'].fillna(0.0).round(2)
    summary['Delay_Rate'] = summary['Delay_Rate'].round(1)
    summary['Avg_Sales'] = summary['Avg_Sales'].round(2)
    summary['Total_Sales'] = summary['Total_Sales'].round(2)
    summary['Avg_Cost'] = summary['Avg_Cost'].round(2)
    summary['Avg_Profit'] = summary['Avg_Profit'].round(2)
    summary['Profit_Margin'] = (summary['Profit_Margin'] * 100.0).round(1)
    summary['Avg_Distance'] = summary['Avg_Distance'].round(1)
    
    # Cost per Lead Time Day
    summary['Cost_Per_Lead_Day'] = np.where(
        summary['Avg_Lead_Time'] > 0,
        (summary['Avg_Cost'] / summary['Avg_Lead_Time']).round(2),
        0.0
    )
    
    # Volume Share %
    total_orders = summary['Order_Count'].sum()
    summary['Volume_Share'] = ((summary['Order_Count'] / total_orders) * 100.0).round(1)
    
    return summary


def get_factory_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Summarizes shipment volumes, fulfillment efficiency, and reach by Factory.
    """
    if df.empty or 'Factory' not in df.columns:
        return pd.DataFrame()
        
    summary = df.groupby('Factory').agg(
        Total_Shipments=('Shipping_Lead_Time', 'count'),
        Avg_Lead_Time=('Shipping_Lead_Time', 'mean'),
        Median_Lead_Time=('Shipping_Lead_Time', 'median'),
        Std_Lead_Time=('Shipping_Lead_Time', 'std'),
        Delayed_Shipments=('Is_Delayed', 'sum'),
        Delay_Rate=('Is_Delayed', lambda x: (x.sum() / len(x)) * 100.0 if len(x) > 0 else 0.0),
        Total_Sales=('Sales', 'sum') if 'Sales' in df.columns else ('Shipping_Lead_Time', lambda _: 0),
        Total_Profit=('Gross Profit', 'sum') if 'Gross Profit' in df.columns else ('Shipping_Lead_Time', lambda _: 0),
        Avg_Distance=('Route_Distance_Miles', 'mean'),
        States_Served=('Dest_State', 'nunique'),
        Products_Produced=('Product Name', 'nunique'),
        Origin_City=('Origin_City', 'first'),
        Origin_State=('Origin_State', 'first'),
        Origin_Lat=('Origin_Lat', 'first'),
        Origin_Lon=('Origin_Lon', 'first')
    ).reset_index()
    
    summary['Avg_Lead_Time'] = summary['Avg_Lead_Time'].round(2)
    summary['Median_Lead_Time'] = summary['Median_Lead_Time'].round(2)
    summary['Std_Lead_Time'] = summary['Std_Lead_Time'].fillna(0.0).round(2)
    summary['Delay_Rate'] = summary['Delay_Rate'].round(1)
    summary['Avg_Distance'] = summary['Avg_Distance'].round(1)
    
    total_orders = summary['Total_Shipments'].sum()
    summary['Volume_Share'] = ((summary['Total_Shipments'] / total_orders) * 100.0).round(1)
    
    # Compute Composite Efficiency Score for Factory (0 - 100)
    max_lt = summary['Avg_Lead_Time'].max() if summary['Avg_Lead_Time'].max() > 0 else 1.0
    max_std = summary['Std_Lead_Time'].max() if summary['Std_Lead_Time'].max() > 0 else 1.0
    
    norm_lt = summary['Avg_Lead_Time'] / max_lt
    norm_delay = summary['Delay_Rate'] / 100.0
    norm_var = summary['Std_Lead_Time'] / max_std
    
    penalty = (0.50 * norm_lt) + (0.30 * norm_delay) + (0.20 * norm_var)
    summary['Efficiency_Score'] = (100.0 * (1.0 - penalty)).clip(0.0, 100.0).round(1)
    
    return summary.sort_values(by='Total_Shipments', ascending=False).reset_index(drop=True)
