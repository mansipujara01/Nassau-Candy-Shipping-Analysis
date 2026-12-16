"""
Page 3: Geographical Route Analysis View for Nassau Candy Logistics Dashboard.
Features:
- Physical Transit Corridors Map (Plotly Linehaul Network with lines connecting factories to destinations)
- US State Shipping Efficiency Heatmap (Plotly Choropleth with factory overlays)
- Interactive PyDeck 3D Great-Circle Arc & Scatter Map
- Regional Bottleneck Analysis & Top 5 Problem States
- Complete State-Level Route Efficiency Registry
"""

import streamlit as st
import pandas as pd
import numpy as np
import pydeck as pdk
import plotly.express as px
import plotly.graph_objects as go
from ..config import FACTORIES, FACTORY_COLORS, US_STATE_COORDINATES
from ..data_engine import compute_route_leaderboard, get_geographic_state_summary
from ..ui_components import render_kpi_card


def render_geographical_analysis(df: pd.DataFrame, filter_state: dict):
    """Renders Page 3: Geographical Route Analysis."""
    if df.empty:
        st.warning("⚠️ No shipment records match the current filter criteria. Please broaden your sidebar filters.")
        return

    state_summary = get_geographic_state_summary(df)
    route_leaderboard = compute_route_leaderboard(df, group_col="Route_State", min_volume=3)

    # 1. Geographic Header & High-Level Metrics
    overall_avg_lt = df['Shipping_Lead_Time'].mean() if len(df) > 0 else 0.0
    states_count = df['Dest_State'].nunique()
    delayed_states = state_summary[state_summary['Delay_Frequency'] > 20.0]
    high_delay_states_count = len(delayed_states)
    top_congested_state = state_summary.iloc[0]['Dest_State'] if not state_summary.empty else "N/A"

    g1, g2, g3, g4 = st.columns(4)
    with g1:
        render_kpi_card(
            title="Avg Lead Time (All States)",
            value=f"{overall_avg_lt:.1f} days",
            subtext=f"Serving {states_count} States/Provinces",
            delta_type="positive" if overall_avg_lt <= 5.0 else "neutral",
            icon="🗺️"
        )
    with g2:
        render_kpi_card(
            title="High Delay States",
            value=f"{high_delay_states_count}",
            subtext="> 20% Non-Compliance Rate",
            delta_type="negative" if high_delay_states_count > 0 else "positive",
            icon="🚨"
        )
    with g3:
        render_kpi_card(
            title="Highest Congestion State",
            value=f"{top_congested_state}",
            subtext=f"Index: {state_summary.iloc[0]['Congestion_Index']:.1f}" if not state_summary.empty else "",
            delta_type="negative",
            icon="⚠️"
        )
    with g4:
        render_kpi_card(
            title="Active Shipping Routes",
            value=f"{len(route_leaderboard):,}",
            subtext="Factory-to-State Corridors",
            delta_type="positive",
            icon="🛣️"
        )

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

    # 2. Interactive Map Section (Physical Transit Corridors / Heatmap / 3D Arcs)
    st.markdown("""
    <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 14px 18px; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center;">
        <div>
            <h4 style="margin: 0; color: #FFFFFF; font-size: 1.15rem;">🌐 Interactive United States Geospatial Network</h4>
            <p style="margin: 3px 0 0 0; color: #8EA6C1; font-size: 0.80rem;">
                Physically visualizing factory-to-destination transit corridors, route lead times, and bottleneck congestion.
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    map_tab1, map_tab2, map_tab3 = st.tabs([
        "🛣️ Physical Transit Corridors (Linehaul Routes)",
        "📊 State Lead Time Heatmap (Choropleth)",
        "🚀 3D Dynamic Arc Network (PyDeck)"
    ])

    # Valid route subset for mapping
    valid_routes = route_leaderboard.dropna(subset=['Origin_Lat', 'Origin_Lon', 'Dest_Lat', 'Dest_Lon']).copy()

    # TAB 1: Physical Transit Corridors Map (Plotly Linehaul Network)
    with map_tab1:
        if not valid_routes.empty:
            fig_corridors = go.Figure()

            # Color classification for corridors
            def get_corridor_color(lt):
                if lt <= 4.0:
                    return '#00E676'   # Emerald Green (Fast)
                elif lt <= 5.5:
                    return '#00D4B2'   # Cyan (Standard)
                elif lt <= 7.0:
                    return '#FFB300'   # Amber (Moderate Delay)
                else:
                    return '#FF5252'   # Coral Red (Critical Bottleneck)

            # Draw route line segments connecting origin factory to destination state
            # Max shipments for line width scaling
            max_ship = valid_routes['Total_Shipments'].max() if valid_routes['Total_Shipments'].max() > 0 else 1

            for _, r in valid_routes.iterrows():
                col = get_corridor_color(r['Avg_Lead_Time'])
                width = max(1.2, min(5.5, (r['Total_Shipments'] / max_ship) * 5.0 + 1.0))
                
                fig_corridors.add_trace(go.Scattergeo(
                    lon=[r['Origin_Lon'], r['Dest_Lon']],
                    lat=[r['Origin_Lat'], r['Dest_Lat']],
                    mode='lines',
                    line=dict(width=width, color=col),
                    opacity=0.75,
                    hoverinfo='text',
                    text=(
                        f"<b>Corridor:</b> {r['Route_State']}<br>"
                        f"<b>Origin:</b> {r['Factory']}<br>"
                        f"<b>Destination:</b> {r['Destination']}<br>"
                        f"<b>Volume:</b> {r['Total_Shipments']:,} shipments<br>"
                        f"<b>Avg Lead Time:</b> {r['Avg_Lead_Time']:.1f} days<br>"
                        f"<b>Delay Rate:</b> {r['Delay_Frequency']:.1f}%<br>"
                        f"<b>Distance:</b> {r['Avg_Distance_Miles']:,.0f} miles<br>"
                        f"<b>Efficiency Score:</b> {r['Route_Efficiency_Score']:.1f}/100"
                    ),
                    name=r['Factory'],
                    showlegend=False
                ))

            # Destination State Pins
            dest_valid = state_summary.dropna(subset=['Dest_Lat', 'Dest_Lon']).copy()
            fig_corridors.add_trace(go.Scattergeo(
                lon=dest_valid['Dest_Lon'],
                lat=dest_valid['Dest_Lat'],
                mode='markers',
                marker=dict(
                    size=6,
                    color='#8EA6C1',
                    symbol='circle',
                    line=dict(width=1, color='#FFFFFF')
                ),
                text=dest_valid.apply(
                    lambda d: f"<b>{d['Dest_State']}</b><br>Shipments: {d['Total_Shipments']:,}<br>Avg Lead Time: {d['Avg_Lead_Time']}d<br>Delay Rate: {d['Delay_Frequency']}%", 
                    axis=1
                ),
                hoverinfo='text',
                name='Destination States'
            ))

            # Factory Hub Pins (Larger, glowing markers with coordinates)
            fac_lats = [f['lat'] for f in FACTORIES.values()]
            fac_lons = [f['lon'] for f in FACTORIES.values()]
            fac_texts = [f"🏭 <b>{name}</b><br>{f['city']}, {f['state']}<br>Coords: {f['lat']:.3f}, {f['lon']:.3f}<br>Division: {f['primary_division']}" 
                         for name, f in FACTORIES.items()]
            fac_labels = list(FACTORIES.keys())

            fig_corridors.add_trace(go.Scattergeo(
                lon=fac_lons,
                lat=fac_lats,
                mode='markers+text',
                marker=dict(
                    size=16,
                    color=['#FF8C42', '#00D4B2', '#00A3FF', '#FF4D4D', '#FFD166'],
                    line=dict(width=2.5, color='#FFFFFF'),
                    symbol='circle'
                ),
                text=[f"  {k}" for k in fac_labels],
                textposition="top right",
                textfont=dict(color="#FFFFFF", size=10, family="Inter"),
                hoverinfo='text',
                hovertext=fac_texts,
                name="Factories"
            ))

            fig_corridors.update_layout(
                geo=dict(
                    scope='usa',
                    projection_type='albers usa',
                    showland=True,
                    landcolor='#0D2137',
                    countrycolor='#1E3D5F',
                    coastlinecolor='#1E3D5F',
                    subunitcolor='#1E3D5F',
                    showlakes=True,
                    lakecolor='#0B1D30',
                    bgcolor='rgba(0,0,0,0)'
                ),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=0, r=0, t=10, b=10),
                height=500
            )

            st.plotly_chart(fig_corridors, use_container_width=True)

            # Corridor Legend
            st.markdown("""
            <div style="display: flex; flex-wrap: wrap; gap: 18px; justify-content: center; align-items: center; background: #0D2137; padding: 10px 16px; border-radius: 6px; border: 1px solid #1E3D5F; font-size: 0.82rem;">
                <span style="color: #8EA6C1; font-weight: 700;">CORRIDOR EFFICIENCY:</span>
                <span style="color: #00E676; font-weight: 600;">━━ Fast (≤ 4.0d)</span>
                <span style="color: #00D4B2; font-weight: 600;">━━ Standard (4.1 - 5.5d)</span>
                <span style="color: #FFB300; font-weight: 600;">━━ Moderate Delay (5.6 - 7.0d)</span>
                <span style="color: #FF5252; font-weight: 600;">━━ Critical Bottleneck (> 7.0d)</span>
                <span style="color: #FFFFFF; margin-left: 10px;">🏭 Glowing Pins = 5 Manufacturing Factories</span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("No geospatial corridors match the current filter.")

    # TAB 2: State Lead Time Choropleth Heatmap
    with map_tab2:
        if not state_summary.empty:
            fig_map = px.choropleth(
                state_summary,
                locations='Dest_State_Code',
                locationmode="USA-states",
                color='Avg_Lead_Time',
                scope="usa",
                color_continuous_scale=[
                    [0.0, '#00E676'],    # Fast: Green
                    [0.35, '#00D4B2'],   # Standard: Teal
                    [0.65, '#FFB300'],   # Moderate Delay: Amber
                    [1.0, '#FF5252']     # Critical: Red
                ],
                labels={'Avg_Lead_Time': 'Avg Lead Time (Days)'},
                hover_name='Dest_State',
                hover_data={
                    'Dest_State_Code': False,
                    'Total_Shipments': ':,',
                    'Avg_Lead_Time': ':.2f',
                    'Delay_Frequency': ':.1f%',
                    'Primary_Factory': True
                }
            )

            # Overlay Factory Origin Markers
            fac_lats = [f['lat'] for f in FACTORIES.values()]
            fac_lons = [f['lon'] for f in FACTORIES.values()]
            fac_texts = [f"🏭 <b>{name}</b><br>{f['city']}, {f['state']}<br>Coords: {f['lat']:.3f}, {f['lon']:.3f}<br>Division: {f['primary_division']}" 
                         for name, f in FACTORIES.items()]
            fac_labels = list(FACTORIES.keys())

            fig_map.add_trace(go.Scattergeo(
                lon=fac_lons,
                lat=fac_lats,
                mode='markers+text',
                marker=dict(
                    size=14,
                    color=['#FF8C42', '#00D4B2', '#00A3FF', '#FF4D4D', '#FFD166'],
                    line=dict(width=2, color='#FFFFFF'),
                    symbol='circle'
                ),
                text=[f"  {k}" for k in fac_labels],
                textposition="top right",
                textfont=dict(color="#FFFFFF", size=10, family="Inter"),
                hoverinfo='text',
                hovertext=fac_texts,
                name="Factories"
            ))

            fig_map.update_layout(
                geo=dict(
                    bgcolor='rgba(0,0,0,0)',
                    lakecolor='#0B1D30',
                    showlakes=True,
                    landcolor='#0D2137',
                    countrycolor='#1E3D5F',
                    coastlinecolor='#1E3D5F'
                ),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=0, r=0, t=10, b=10),
                coloraxis_colorbar=dict(
                    title=dict(text="Avg Lead Time (Days)", font=dict(color='#E8F0F8', size=11)),
                    tickfont=dict(color='#E8F0F8', size=10),
                    len=0.75
                ),
                height=480
            )

            st.plotly_chart(fig_map, use_container_width=True)

            st.markdown("""
            <div style="display: flex; flex-wrap: wrap; gap: 10px; justify-content: center; align-items: center; background: #0D2137; padding: 10px 16px; border-radius: 6px; border: 1px solid #1E3D5F; font-size: 0.8rem;">
                <span style="color: #8EA6C1; font-weight: 700;">FACTORY HUBS:</span>
                <span style="background: rgba(255,140,66,0.15); border: 1px solid #FF8C42; color: #FF8C42; padding: 3px 8px; border-radius: 4px;">🏭 Lot's O' Nuts (AZ: 32.88, -111.77)</span>
                <span style="background: rgba(0,212,178,0.15); border: 1px solid #00D4B2; color: #00D4B2; padding: 3px 8px; border-radius: 4px;">🏭 Wicked Choccy's (GA: 32.08, -81.09)</span>
                <span style="background: rgba(0,163,255,0.15); border: 1px solid #00A3FF; color: #00A3FF; padding: 3px 8px; border-radius: 4px;">🏭 Sugar Shack (MN: 48.12, -96.18)</span>
                <span style="background: rgba(255,77,77,0.15); border: 1px solid #FF4D4D; color: #FF4D4D; padding: 3px 8px; border-radius: 4px;">🏭 Secret Factory (IL: 41.45, -90.57)</span>
                <span style="background: rgba(255,209,102,0.15); border: 1px solid #FFD166; color: #FFD166; padding: 3px 8px; border-radius: 4px;">🏭 The Other Factory (TN: 35.12, -89.97)</span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("No destination state data matching the current filter.")

    # TAB 3: PyDeck 3D Great-Circle Network Arcs
    with map_tab3:
        factory_records = []
        for name, data in FACTORIES.items():
            factory_records.append({
                "name": name,
                "city": data["city"],
                "state": data["state"],
                "division": data["primary_division"],
                "coordinates": [data["lon"], data["lat"]],
                "color": [255, 140, 66, 240] if "Nuts" in name else (
                    [0, 212, 178, 240] if "Choccy" in name else (
                        [0, 163, 255, 240] if "Sugar" in name else (
                            [255, 77, 77, 240] if "Secret" in name else [255, 209, 102, 240]
                        )
                    )
                ),
                "radius": 45000
            })
        factory_layer_df = pd.DataFrame(factory_records)

        def get_arc_color(lead_time):
            if lead_time <= 4.0:
                return [0, 230, 118, 160]   # Emerald Green
            elif lead_time <= 5.5:
                return [0, 212, 178, 160]   # Cyan
            elif lead_time <= 7.0:
                return [255, 179, 0, 180]   # Amber
            else:
                return [255, 82, 82, 200]   # Coral Red

        if not valid_routes.empty:
            valid_routes['arc_color'] = valid_routes['Avg_Lead_Time'].apply(get_arc_color)
            valid_routes['source_coord'] = valid_routes.apply(lambda r: [r['Origin_Lon'], r['Origin_Lat']], axis=1)
            valid_routes['target_coord'] = valid_routes.apply(lambda r: [r['Dest_Lon'], r['Dest_Lat']], axis=1)

            arc_layer = pdk.Layer(
                "ArcLayer",
                data=valid_routes,
                get_source_position="source_coord",
                get_target_position="target_coord",
                get_source_color="arc_color",
                get_target_color="arc_color",
                get_width="Total_Shipments",
                width_min_pixels=1.5,
                width_max_pixels=6,
                pickable=True,
                auto_highlight=True
            )

            factory_layer = pdk.Layer(
                "ScatterplotLayer",
                data=factory_layer_df,
                get_position="coordinates",
                get_fill_color="color",
                get_radius="radius",
                radius_min_pixels=8,
                radius_max_pixels=20,
                pickable=True
            )

            dest_layer = pdk.Layer(
                "ScatterplotLayer",
                data=state_summary.dropna(subset=['Dest_Lat', 'Dest_Lon']),
                get_position="[Dest_Lon, Dest_Lat]",
                get_fill_color="[142, 166, 193, 180]",
                get_radius=20000,
                radius_min_pixels=3,
                radius_max_pixels=8,
                pickable=True
            )

            view_state = pdk.ViewState(
                latitude=39.5,
                longitude=-98.35,
                zoom=3.4,
                pitch=35,
                bearing=0
            )

            deck = pdk.Deck(
                layers=[arc_layer, dest_layer, factory_layer],
                initial_view_state=view_state,
                tooltip={
                    "html": "<b>{Route_State}</b><br/>"
                            "Shipments: <b>{Total_Shipments}</b><br/>"
                            "Avg Lead Time: <b>{Avg_Lead_Time} days</b><br/>"
                            "Delay Rate: <b>{Delay_Frequency}%</b><br/>"
                            "Distance: <b>{Avg_Distance_Miles} miles</b>",
                    "style": {"backgroundColor": "#0A2540", "color": "#FFFFFF", "fontSize": "12px", "border": "1px solid #1E3D5F"}
                },
                map_style="dark"
            )
            st.pydeck_chart(deck, use_container_width=True)
        else:
            st.info("No geospatial routes available under current filter.")

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

    # 3. Regional Bottlenecks & Top 5 Problem States
    col_reg, col_prob = st.columns([1.3, 1])

    with col_reg:
        st.markdown("""
        <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin-bottom: 12px;">
            <h4 style="margin: 0; color: #FFFFFF; font-size: 1.05rem;">📍 Regional Bottleneck Analysis</h4>
            <p style="margin: 3px 0 0 0; color: #8EA6C1; font-size: 0.78rem;">Aggregated commercial territory performance and operational vulnerability</p>
        </div>
        """, unsafe_allow_html=True)

        if 'Region' in df.columns:
            reg_agg = df.groupby('Region').agg(
                Shipment_Volume=('Shipping_Lead_Time', 'count'),
                Avg_Lead_Time=('Shipping_Lead_Time', 'mean'),
                Delay_Frequency=('Is_Delayed', lambda x: (x.sum() / len(x)) * 100.0 if len(x) > 0 else 0.0),
                Avg_Distance=('Route_Distance_Miles', 'mean')
            ).reset_index().sort_values(by='Avg_Lead_Time', ascending=False)

            def diagnose_issue(row):
                if row['Avg_Lead_Time'] >= 5.0 and row['Shipment_Volume'] > 2000:
                    return "High volume cross-country delays (West/Atlantic corridors)"
                elif row['Delay_Frequency'] > 20.0:
                    return "Severe SLA non-compliance; modal upgrade needed"
                elif row['Avg_Distance'] > 1200:
                    return "Long-haul linehaul transit dependency"
                else:
                    return "Stable regional transit"

            reg_agg['Key_Issue'] = reg_agg.apply(diagnose_issue, axis=1)

            st.dataframe(
                reg_agg.rename(columns={
                    'Region': 'Territory',
                    'Avg_Lead_Time': 'Avg Lead Time (d)',
                    'Shipment_Volume': 'Orders',
                    'Delay_Frequency': 'Delay Rate (%)',
                    'Avg_Distance': 'Avg Miles',
                    'Key_Issue': 'Operational Diagnosis'
                }).style.format({
                    'Avg Lead Time (d)': '{:.2f}',
                    'Orders': '{:,}',
                    'Delay Rate (%)': '{:.1f}%',
                    'Avg Miles': '{:.0f}'
                }),
                use_container_width=True,
                hide_index=True
            )

    with col_prob:
        st.markdown("""
        <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin-bottom: 12px;">
            <h4 style="margin: 0; color: #FFFFFF; font-size: 1.05rem;">🚨 Top 5 Problem States</h4>
            <p style="margin: 3px 0 0 0; color: #8EA6C1; font-size: 0.78rem;">Ranked by Congestion Index (Volume × Delay Rate)</p>
        </div>
        """, unsafe_allow_html=True)

        if not state_summary.empty:
            top5_problem = state_summary.head(5)[[
                'Dest_State', 'Total_Shipments', 'Avg_Lead_Time', 'Delay_Frequency'
            ]].copy()
            
            top5_problem.columns = ['State', 'Volume', 'Avg Lead Time (d)', 'Delay Rate (%)']

            st.dataframe(
                top5_problem.style.format({
                    'Volume': '{:,}',
                    'Avg Lead Time (d)': '{:.2f}',
                    'Delay Rate (%)': '{:.1f}%'
                }),
                use_container_width=True,
                hide_index=True
            )

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # 4. State-Level Route Efficiency Analysis Table
    st.markdown("""
    <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin-bottom: 12px;">
        <h4 style="margin: 0; color: #FFFFFF; font-size: 1.05rem;">📋 Complete State-Level Route Efficiency Registry</h4>
        <p style="margin: 3px 0 0 0; color: #8EA6C1; font-size: 0.78rem;">Detailed metrics covering all destination states and territories</p>
    </div>
    """, unsafe_allow_html=True)

    if not state_summary.empty:
        full_state_tbl = state_summary[[
            'Dest_State', 'Dest_State_Code', 'Total_Shipments', 'Avg_Lead_Time', 
            'Delay_Frequency', 'Congestion_Index', 'Avg_Distance', 'Primary_Factory'
        ]].copy()
        full_state_tbl.columns = [
            'Destination State', 'Code', 'Total Shipments', 'Avg Lead Time (d)', 
            'Delay Rate (%)', 'Congestion Index', 'Avg Distance (mi)', 'Primary Origin Hub'
        ]

        st.dataframe(
            full_state_tbl.style.format({
                'Total Shipments': '{:,}',
                'Avg Lead Time (d)': '{:.2f}',
                'Delay Rate (%)': '{:.1f}%',
                'Congestion Index': '{:.1f}',
                'Avg Distance (mi)': '{:.0f}'
            }),
            use_container_width=True,
            hide_index=True
        )
