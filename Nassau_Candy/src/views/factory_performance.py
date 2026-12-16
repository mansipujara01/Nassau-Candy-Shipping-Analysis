"""
Page 4: Factory Performance View for Nassau Candy Logistics Dashboard.
Detailed operational breakdown for all five manufacturing factories:
- Lot's O' Nuts (Casa Grande, AZ)
- Wicked Choccy's (Savannah, GA)
- Sugar Shack (Thief River Falls, MN)
- Secret Factory (Rock Island, IL)
- The Other Factory (Memphis, TN)
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from ..config import FACTORIES, FACTORY_COLORS, COLORS
from ..data_engine import get_factory_summary, compute_route_leaderboard
from ..ui_components import render_kpi_card


def render_factory_performance(df: pd.DataFrame, filter_state: dict):
    """Renders Page 4: Factory Performance."""
    if df.empty:
        st.warning("⚠️ No shipment records match the current filter criteria.")
        return

    factory_summary = get_factory_summary(df)
    if factory_summary.empty:
        st.warning("⚠️ No factory data available.")
        return

    # 1. Factory Profiles & KPI Cards
    st.markdown("<h3 style='color: #FFFFFF; font-size: 1.15rem; font-weight: 700; margin-bottom: 12px;'>🏭 Facility Operational Benchmarks</h3>", unsafe_allow_html=True)

    cols = st.columns(5)
    fac_map = factory_summary.set_index('Factory').to_dict(orient='index')

    for i, (fac_name, meta) in enumerate(FACTORIES.items()):
        with cols[i]:
            if fac_name in fac_map:
                row = fac_map[fac_name]
                vol = row['Total_Shipments']
                share = row['Volume_Share']
                lead_t = row['Avg_Lead_Time']
                score = row['Efficiency_Score']
                delay_r = row['Delay_Rate']

                delta_type = "positive" if score >= 75.0 else ("neutral" if score >= 60.0 else "negative")
                render_kpi_card(
                    title=fac_name,
                    value=f"{vol:,}",
                    subtext=f"{lead_t:.1f}d avg | Score: {score:.1f}",
                    delta_type=delta_type,
                    icon="🏭"
                )
            else:
                render_kpi_card(
                    title=fac_name,
                    value="0 orders",
                    subtext="No activity in filter",
                    delta_type="neutral",
                    icon="🏭"
                )

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

    # 2. Section: Product Distribution across Factories & Lead Time Comparison
    row2_col1, row2_col2 = st.columns([1.3, 1])

    with row2_col1:
        st.markdown("""
        <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin-bottom: 12px;">
            <h4 style="margin: 0; color: #FFFFFF; font-size: 1.05rem;">🍫 Product Manufacturing Distribution</h4>
            <p style="margin: 3px 0 0 0; color: #8EA6C1; font-size: 0.78rem;">SKU production volume allocated across the five facilities</p>
        </div>
        """, unsafe_allow_html=True)

        prod_factory = df.groupby(['Factory', 'Product Name']).size().reset_index(name='Shipments')
        
        fig_prod = px.bar(
            prod_factory,
            x='Factory',
            y='Shipments',
            color='Product Name',
            title=None,
            barmode='stack'
        )
        fig_prod.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=10, r=10, t=10, b=30),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.5,
                xanchor="center",
                x=0.5,
                font=dict(color='#E8F0F8', size=9)
            ),
            xaxis=dict(tickfont=dict(color='#E8F0F8', size=11), showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='#1E3D5F', tickfont=dict(color='#8EA6C1', size=10)),
            height=340
        )
        st.plotly_chart(fig_prod, use_container_width=True)

    with row2_col2:
        st.markdown("""
        <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin-bottom: 12px;">
            <h4 style="margin: 0; color: #FFFFFF; font-size: 1.05rem;">⏱️ Factory Lead Time & Variance</h4>
            <p style="margin: 3px 0 0 0; color: #8EA6C1; font-size: 0.78rem;">Average fulfillment speed with standard deviation error bars</p>
        </div>
        """, unsafe_allow_html=True)

        fig_fac_lt = go.Figure()
        fig_fac_lt.add_trace(go.Bar(
            x=factory_summary['Factory'],
            y=factory_summary['Avg_Lead_Time'],
            error_y=dict(type='data', array=factory_summary['Std_Lead_Time'], visible=True, color='#8EA6C1'),
            marker=dict(color=[FACTORY_COLORS.get(f, '#00A3FF') for f in factory_summary['Factory']]),
            text=[f"{v:.1f}d" for v in factory_summary['Avg_Lead_Time']],
            textposition='outside'
        ))
        fig_fac_lt.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=10, r=10, t=10, b=30),
            xaxis=dict(tickfont=dict(color='#E8F0F8', size=10), showgrid=False),
            yaxis=dict(title='Avg Lead Time (Days)', showgrid=True, gridcolor='#1E3D5F', tickfont=dict(color='#8EA6C1', size=10)),
            height=340
        )
        st.plotly_chart(fig_fac_lt, use_container_width=True)

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # 3. Factory-to-State Performance Heatmap & High Lead Time Outlier Detection
    row3_col1, row3_col2 = st.columns([1.2, 1])

    with row3_col1:
        st.markdown("""
        <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin-bottom: 12px;">
            <h4 style="margin: 0; color: #FFFFFF; font-size: 1.05rem;">🗺️ Factory-to-State Fulfillment Matrix</h4>
            <p style="margin: 3px 0 0 0; color: #8EA6C1; font-size: 0.78rem;">Average lead time (days) for factory shipments to top consuming destination states</p>
        </div>
        """, unsafe_allow_html=True)

        top_dest_states = df['Dest_State'].value_counts().head(12).index.tolist()
        matrix_df = df[df['Dest_State'].isin(top_dest_states)].pivot_table(
            index='Factory',
            columns='Dest_State',
            values='Shipping_Lead_Time',
            aggfunc='mean'
        ).round(1)

        fig_matrix = px.imshow(
            matrix_df,
            color_continuous_scale=[[0, '#00E676'], [0.4, '#00D4B2'], [0.7, '#FFB300'], [1, '#FF5252']],
            labels=dict(x="Destination State", y="Manufacturing Factory", color="Avg Lead Time (d)"),
            text_auto=True
        )
        fig_matrix.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=10, r=10, t=10, b=10),
            xaxis=dict(tickfont=dict(color='#E8F0F8', size=10)),
            yaxis=dict(tickfont=dict(color='#E8F0F8', size=10)),
            height=300
        )
        st.plotly_chart(fig_matrix, use_container_width=True)

    with row3_col2:
        st.markdown("""
        <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin-bottom: 12px;">
            <h4 style="margin: 0; color: #FFFFFF; font-size: 1.05rem;">⚠️ High Lead-Time Outlier Corridors</h4>
            <p style="margin: 3px 0 0 0; color: #8EA6C1; font-size: 0.78rem;">Corridors exceeding 1.5× IQR threshold or SLA non-compliance</p>
        </div>
        """, unsafe_allow_html=True)

        routes = compute_route_leaderboard(df, group_col="Route_State", min_volume=3)
        if not routes.empty:
            q75 = routes['Avg_Lead_Time'].quantile(0.75)
            q25 = routes['Avg_Lead_Time'].quantile(0.25)
            iqr = q75 - q25
            outlier_cutoff = q75 + (1.2 * iqr)
            
            outliers = routes[routes['Avg_Lead_Time'] >= outlier_cutoff].sort_values(by='Avg_Lead_Time', ascending=False)
            if outliers.empty:
                outliers = routes.head(5)

            display_outliers = outliers[['Route_State', 'Total_Shipments', 'Avg_Lead_Time', 'Delay_Frequency', 'Avg_Distance_Miles']].head(6).copy()
            display_outliers.columns = ['Outlier Corridor', 'Orders', 'Lead Time (d)', 'Delay Rate (%)', 'Distance (mi)']

            st.dataframe(
                display_outliers.style.format({
                    'Orders': '{:,}',
                    'Lead Time (d)': '{:.2f}',
                    'Delay Rate (%)': '{:.1f}%',
                    'Distance (mi)': '{:.0f}'
                }),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No route records match the threshold.")
