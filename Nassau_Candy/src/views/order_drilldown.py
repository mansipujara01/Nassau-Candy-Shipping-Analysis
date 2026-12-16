"""
Page 5: Order-Level Drill-Down & Operational Exception Handling View.
Features:
- Automated SLA Alerts & Summary Metrics for high-value orders (> $50) breaching delay thresholds
- Specific Order ID & Customer ID multi-filters
- Dedicated High-Value SLA Breach Triage Queue for customer service interventions
- Searchable full order registry with formatted CSV export
- Order fulfillment timeline visualizer (Order Placed -> Shipped)
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime
from ..config import FACTORIES, FACTORY_COLORS, US_STATE_COORDINATES
from ..data_engine import compute_route_leaderboard
from ..ui_components import render_kpi_card


def render_order_drilldown(df: pd.DataFrame, filter_state: dict):
    """Renders Page 5: Order-Level Drill-Down & Exception Handling."""
    if df.empty:
        st.warning("⚠️ No shipment records match the current filter criteria. Please broaden your sidebar filters.")
        return

    delayed_col = 'Is_Delayed_Slider' if 'Is_Delayed_Slider' in df.columns else 'Is_Delayed'
    
    if st.session_state.pop("just_arrived_from_alert", False):
        st.toast("🚨 Showing High-Value Orders breaching SLA in the Triage Queue below.", icon="⚠️")

    # 1. Automated SLA Alerts for High-Value Orders (> $50)
    high_val_all = df[df['Sales'] > 50.0]
    high_val_delayed = df[(df['Sales'] > 50.0) & (df[delayed_col])]
    high_val_delayed_count = len(high_val_delayed)
    high_val_delayed_rev = high_val_delayed['Sales'].sum() if high_val_delayed_count > 0 else 0.0

    # High-Priority SLA Alert Banner
    if high_val_delayed_count > 0:
        st.markdown(f"""
        <div style="background: linear-gradient(90deg, rgba(255, 82, 82, 0.20) 0%, rgba(255, 140, 66, 0.15) 100%); border-left: 5px solid #FF5252; border-radius: 8px; padding: 14px 20px; margin-bottom: 16px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 4px 15px rgba(255, 82, 82, 0.15);">
            <div style="display: flex; align-items: center; gap: 14px;">
                <span style="font-size: 1.6rem;">🚨</span>
                <div>
                    <span style="color: #FF5252; font-weight: 800; font-size: 0.95rem; text-transform: uppercase; letter-spacing: 0.05em;">
                        Automated SLA Breach Alert: High-Value Customer Intervention Required
                    </span><br>
                    <span style="color: #E8F0F8; font-size: 0.88rem;">
                        <b>{high_val_delayed_count} high-value orders (&gt; $50)</b> representing <b>${high_val_delayed_rev:,.2f} in revenue</b> have breached lead-time targets (> {filter_state['lead_time_threshold']} days). Review the <b>Priority Triage Queue</b> below.
                    </span>
                </div>
            </div>
            <div>
                <span style="background: #FF5252; color: white; padding: 5px 12px; border-radius: 4px; font-weight: 700; font-size: 0.76rem; text-transform: uppercase;">
                    URGENT TRIAGE
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # 2. Top Metric Cards for Order Operations
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        render_kpi_card(
            title="Total Active Orders",
            value=f"{len(df):,}",
            subtext="Line items in filter",
            delta_type="positive",
            icon="📋"
        )
    with m2:
        all_delayed_count = df[delayed_col].sum()
        render_kpi_card(
            title="Orders Breaching SLA",
            value=f"{all_delayed_count:,}",
            subtext=f"> {filter_state['lead_time_threshold']}d lead-time threshold",
            delta_type="negative" if all_delayed_count > 0 else "positive",
            icon="⚠️"
        )
    with m3:
        render_kpi_card(
            title="High-Value Orders (> $50)",
            value=f"{len(high_val_all):,}",
            subtext=f"Total: ${high_val_all['Sales'].sum():,.1f}",
            delta_type="positive",
            icon="💎"
        )
    with m4:
        render_kpi_card(
            title="High-Value at Risk",
            value=f"{high_val_delayed_count} orders",
            subtext=f"${high_val_delayed_rev:,.2f} revenue delayed",
            delta_type="negative" if high_val_delayed_count > 0 else "positive",
            icon="🚨"
        )

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

    # 3. Main Operational Sections (Tabs for Triage, Advanced Search, and Timeline)
    tab_triage, tab_registry, tab_timeline = st.tabs([
        "🚨 High-Value SLA Breach Triage Queue",
        "🔍 Expanded Order & Customer Search / Export",
        "⏱️ Route Fulfillment Timeline Visualizer"
    ])

    # TAB 1: High-Value SLA Breach Triage Queue (Operational Exception Handling)
    with tab_triage:
        st.markdown("""
        <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin-bottom: 12px;">
            <h4 style="margin: 0; color: #FFFFFF; font-size: 1.05rem;">🚨 Operational Exception Queue: High-Value Orders (> $50) Breaching SLA</h4>
            <p style="margin: 3px 0 0 0; color: #8EA6C1; font-size: 0.78rem;">
                Prioritized queue for customer service and logistics dispatch teams to initiate immediate customer outreach.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if not high_val_delayed.empty:
            triage_df = high_val_delayed.copy()
            
            # Add recommended operational intervention action
            def assign_intervention(row):
                days_over = row['Days_Delayed'] if 'Days_Delayed' in row and row['Days_Delayed'] > 0 else (row['Shipping_Lead_Time'] - 5)
                if days_over >= 3:
                    return "🔴 Critical: Direct Customer Phone Call + Expedited Replacement"
                elif days_over >= 1:
                    return "🟠 High: Carrier Priority Escalation & Tracking Notice"
                else:
                    return "🟡 Moderate: Proactive Delivery Status Notification"

            triage_df['Intervention_Action'] = triage_df.apply(assign_intervention, axis=1)

            display_triage = triage_df[[
                'Order ID', 'Customer ID', 'City', 'Dest_State', 'Product Name', 
                'Units', 'Sales', 'Shipping_Lead_Time', 'SLA_Target_Days', 'Days_Delayed', 'Intervention_Action'
            ]].copy()

            display_triage.columns = [
                'Order ID', 'Customer ID', 'City', 'State', 'Product SKU', 
                'Units', 'Sales ($)', 'Lead Time (d)', 'SLA Target (d)', 'Days Over SLA', 'Recommended Action'
            ]

            st.dataframe(
                display_triage.style.format({
                    'Sales ($)': '${:.2f}',
                    'Lead Time (d)': '{:.1f}',
                    'SLA Target (d)': '{:.0f}',
                    'Days Over SLA': '{:.1f}'
                }),
                use_container_width=True,
                hide_index=True
            )

            # Export Triage Queue
            triage_csv = display_triage.to_csv(index=False).encode('utf-8')
            timestamp_str = datetime.now().strftime("%Y%m%d_%H%M")
            st.download_button(
                label=f"📥 Export High-Value SLA Breach Queue ({len(display_triage)} Orders) to CSV",
                data=triage_csv,
                file_name=f"nassau_high_value_sla_breach_queue_{timestamp_str}.csv",
                mime="text/csv",
                help="Download formatted priority exception queue for customer service intervention."
            )
        else:
            st.success("✅ Excellent! No high-value orders (> $50) are currently breaching fulfillment lead-time thresholds under the selected filters.")

    # TAB 2: Expanded Order & Customer Search / Export
    with tab_registry:
        st.markdown("""
        <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin-bottom: 12px;">
            <h4 style="margin: 0; color: #FFFFFF; font-size: 1.05rem;">🔍 Expanded Order & Customer Search Engine</h4>
            <p style="margin: 3px 0 0 0; color: #8EA6C1; font-size: 0.78rem;">
                Filter by specific Order IDs, Customer IDs, exception status, or free-text search with CSV export.
            </p>
        </div>
        """, unsafe_allow_html=True)

        # Advanced Search Filters Row
        search_c1, search_c2, search_c3 = st.columns([1.5, 1.5, 1.2])

        with search_c1:
            # Multi-select specific Order IDs
            all_order_ids = sorted(df['Order ID'].dropna().unique().tolist())
            selected_order_ids = st.multiselect(
                "Filter by Specific Order ID(s)",
                options=all_order_ids,
                default=[],
                placeholder="Type or select Order ID (e.g. US-2021-...)"
            )

        with search_c2:
            # Multi-select specific Customer IDs
            all_customer_ids = sorted([str(c) for c in df['Customer ID'].dropna().unique().tolist()])
            selected_customer_ids = st.multiselect(
                "Filter by Customer Account ID(s)",
                options=all_customer_ids,
                default=[],
                placeholder="Type or select Customer ID (e.g. 103800)"
            )

        with search_c3:
            # Exception Status Filter
            status_options = [
                "All Orders",
                "🚨 Breaching SLA Only (Delayed)",
                "✅ Compliant Orders Only (On Time)",
                "💎 High-Value Orders Only (> $50)",
                "🚨💎 High-Value Delayed Only (> $50 & Delayed)"
            ]
            default_status_idx = 0
            if "drilldown_default_filter" in st.session_state:
                target_filter = st.session_state.pop("drilldown_default_filter")
                if target_filter in status_options:
                    default_status_idx = status_options.index(target_filter)

            status_filter = st.selectbox(
                "Filter by Operational Status",
                options=status_options,
                index=default_status_idx
            )

        # Free-text Search Bar
        search_query = st.text_input(
            "Free-Text Search (City, Postal Code, Product Name, Factory)",
            value="",
            placeholder="Type keyword to filter records..."
        )

        # Apply Search Filters
        filtered_registry = df.copy()

        if selected_order_ids:
            filtered_registry = filtered_registry[filtered_registry['Order ID'].isin(selected_order_ids)]

        if selected_customer_ids:
            filtered_registry = filtered_registry[filtered_registry['Customer ID'].astype(str).isin(selected_customer_ids)]

        if status_filter == "🚨 Breaching SLA Only (Delayed)":
            filtered_registry = filtered_registry[filtered_registry[delayed_col]]
        elif status_filter == "✅ Compliant Orders Only (On Time)":
            filtered_registry = filtered_registry[~filtered_registry[delayed_col]]
        elif status_filter == "💎 High-Value Orders Only (> $50)":
            filtered_registry = filtered_registry[filtered_registry['Sales'] > 50.0]
        elif status_filter == "🚨💎 High-Value Delayed Only (> $50 & Delayed)":
            filtered_registry = filtered_registry[(filtered_registry['Sales'] > 50.0) & (filtered_registry[delayed_col])]

        if search_query:
            q = search_query.strip().lower()
            filtered_registry = filtered_registry[
                filtered_registry['City'].astype(str).str.lower().str.contains(q) |
                filtered_registry['Postal Code'].astype(str).str.lower().str.contains(q) |
                filtered_registry['Product Name'].astype(str).str.lower().str.contains(q) |
                filtered_registry['Factory'].astype(str).str.lower().str.contains(q)
            ]

        # Display Registry Columns
        cols_to_show = [
            'Order ID', 'Order Date', 'Ship Date', 'Ship Mode', 'Customer ID',
            'Factory', 'Dest_State', 'City', 'Product Name', 'Units', 
            'Shipping_Lead_Time', 'SLA_Target_Days', delayed_col, 'Sales', 'Gross Profit'
        ]
        available_cols = [c for c in cols_to_show if c in filtered_registry.columns]
        
        display_registry = filtered_registry[available_cols].copy()
        if 'Order Date' in display_registry.columns:
            display_registry['Order Date'] = display_registry['Order Date'].dt.strftime('%Y-%m-%d')
        if 'Ship Date' in display_registry.columns:
            display_registry['Ship Date'] = display_registry['Ship Date'].dt.strftime('%Y-%m-%d')
        if delayed_col in display_registry.columns:
            display_registry['Status'] = np.where(display_registry[delayed_col], 'Delayed', 'On Time')
            display_registry = display_registry.drop(columns=[delayed_col])

        # Summary Bar
        st.markdown(f"""
        <div style="display: flex; justify-content: space-between; align-items: center; background: #0D2137; padding: 8px 14px; border-radius: 6px; border: 1px solid #1E3D5F; margin-bottom: 10px;">
            <span style="color: #8EA6C1; font-size: 0.85rem;">
                Showing <b>{len(display_registry):,}</b> matching order records | Total Value: <b>${filtered_registry['Sales'].sum():,.2f}</b>
            </span>
            <span style="color: #00D4B2; font-weight: 700; font-size: 0.85rem;">
                Operational Exception View Ready
            </span>
        </div>
        """, unsafe_allow_html=True)

        st.dataframe(display_registry.head(250), use_container_width=True, hide_index=True)

        # Export Button for Filtered Registry
        csv_bytes = display_registry.to_csv(index=False).encode('utf-8')
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M")
        st.download_button(
            label=f"📥 Export Filtered Dataset to CSV ({len(display_registry):,} Orders)",
            data=csv_bytes,
            file_name=f"nassau_candy_filtered_orders_{timestamp_str}.csv",
            mime="text/csv",
            help="Click to export all currently filtered order records with full operational details."
        )

    # TAB 3: Route Fulfillment Timeline Visualizer
    with tab_timeline:
        st.markdown("""
        <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin-bottom: 12px;">
            <h4 style="margin: 0; color: #FFFFFF; font-size: 1.05rem;">⏱️ Route Fulfillment Timeline Visualizer</h4>
            <p style="margin: 3px 0 0 0; color: #8EA6C1; font-size: 0.78rem;">
                Select an origin factory and destination state to inspect physical fulfillment handoff stages.
            </p>
        </div>
        """, unsafe_allow_html=True)

        col_sel1, col_sel2, col_summary = st.columns([1, 1, 2])

        with col_sel1:
            available_factories = sorted(df['Factory'].unique().tolist())
            selected_factory = st.selectbox("Select Origin Factory", options=available_factories, index=0, key="drilldown_fac")

        with col_sel2:
            factory_states = sorted(df[df['Factory'] == selected_factory]['Dest_State'].unique().tolist())
            selected_state = st.selectbox("Select Destination State", options=factory_states, index=0 if factory_states else None, key="drilldown_state")

        route_sub = df[(df['Factory'] == selected_factory) & (df['Dest_State'] == selected_state)]

        with col_summary:
            if not route_sub.empty:
                r_vol = len(route_sub)
                r_avg_lt = route_sub['Shipping_Lead_Time'].mean()
                r_delay = (route_sub['Is_Delayed'].sum() / r_vol * 100.0) if r_vol > 0 else 0.0
                r_dist = route_sub['Route_Distance_Miles'].iloc[0] if 'Route_Distance_Miles' in route_sub.columns else 0.0

                st.markdown(f"""
                <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px;">
                    <div style="color: #8EA6C1; font-size: 0.78rem; text-transform: uppercase; font-weight: 600;">Selected Route Summary</div>
                    <div style="color: #00D4B2; font-size: 1.15rem; font-weight: 700; margin: 2px 0;">{selected_factory} ➔ {selected_state}</div>
                    <div style="display: flex; gap: 16px; margin-top: 6px; font-size: 0.85rem; color: #E8F0F8;">
                        <span>📦 <b>{r_vol:,}</b> Shipments</span>
                        <span>⏱️ <b>{r_avg_lt:.1f}</b> Days Avg</span>
                        <span>🚨 <b>{r_delay:.1f}%</b> Delayed</span>
                        <span>📍 <b>{r_dist:.0f}</b> Miles</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.info("No shipments found for this specific route.")

        st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

        if not route_sub.empty:
            col_time1, col_time2 = st.columns([1.5, 1])

            with col_time1:
                st.markdown("""
                <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin-bottom: 10px;">
                    <h4 style="margin: 0; color: #FFFFFF; font-size: 1.0rem;">⏱️ Order Fulfillment Timeline (Sample Orders on Selected Route)</h4>
                    <p style="margin: 2px 0 0 0; color: #8EA6C1; font-size: 0.76rem;">Visualizing Order Placed ➔ Fulfillment / Ship Date</p>
                </div>
                """, unsafe_allow_html=True)

                sample_orders = route_sub.head(8).copy()
                sample_orders['Order_Date_Str'] = sample_orders['Order Date'].dt.strftime('%b %d, %Y')
                sample_orders['Ship_Date_Str'] = sample_orders['Ship Date'].dt.strftime('%b %d, %Y')
                sample_orders['Status'] = np.where(sample_orders['Is_Delayed'], 'Delayed', 'On Time')

                for _, r in sample_orders.iterrows():
                    badge_color = "#FF5252" if r['Status'] == 'Delayed' else "#00E676"
                    st.markdown(f"""
                    <div style="background: #0D2137; border: 1px solid #1E3D5F; border-radius: 6px; padding: 10px 14px; margin-bottom: 8px; display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <span style="color: #00D4B2; font-weight: 700; font-size: 0.85rem;">{r['Order ID']}</span>
                            <span style="color: #8EA6C1; font-size: 0.78rem; margin-left: 10px;">Cust: <b>{r['Customer ID']}</b> | SKU: {r['Product Name']}</span>
                        </div>
                        <div style="display: flex; align-items: center; gap: 14px; font-size: 0.80rem;">
                            <span style="color: #E8F0F8;">Placed: <b>{r['Order_Date_Str']}</b></span>
                            <span style="color: #00D4B2;">➔</span>
                            <span style="color: #E8F0F8;">Shipped: <b>{r['Ship_Date_Str']}</b></span>
                            <span style="color: #FFB300;">({r['Shipping_Lead_Time']:.0f} days)</span>
                            <span style="background: {badge_color}; color: white; padding: 2px 8px; border-radius: 12px; font-weight: 700; font-size: 0.72rem;">{r['Status']}</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

            with col_time2:
                st.markdown("""
                <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin-bottom: 10px;">
                    <h4 style="margin: 0; color: #FFFFFF; font-size: 1.0rem;">📈 Lead Time Trend on Route</h4>
                    <p style="margin: 2px 0 0 0; color: #8EA6C1; font-size: 0.76rem;">Historical performance over time</p>
                </div>
                """, unsafe_allow_html=True)

                if 'Order_YearMonth' in route_sub.columns:
                    route_trend = route_sub.groupby('Order_YearMonth').agg(
                        Avg_LT=('Shipping_Lead_Time', 'mean'),
                        Orders=('Shipping_Lead_Time', 'count')
                    ).reset_index().sort_values(by='Order_YearMonth')

                    fig_rt = px.line(
                        route_trend,
                        x='Order_YearMonth',
                        y='Avg_LT',
                        markers=True,
                        labels={'Avg_LT': 'Avg Lead Time (d)', 'Order_YearMonth': 'Month'}
                    )
                    fig_rt.update_traces(line=dict(color='#00D4B2', width=2.5), marker=dict(size=6, color='#00D4B2'))
                    fig_rt.update_layout(
                        plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)',
                        margin=dict(l=10, r=10, t=10, b=30),
                        xaxis=dict(showgrid=False, tickfont=dict(color='#8EA6C1', size=9)),
                        yaxis=dict(showgrid=True, gridcolor='#1E3D5F', tickfont=dict(color='#8EA6C1', size=9)),
                        height=240
                    )
                    st.plotly_chart(fig_rt, use_container_width=True)
