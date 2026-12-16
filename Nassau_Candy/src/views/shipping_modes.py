"""
Page 2: Shipping Mode Comparison View for Nassau Candy Logistics Dashboard.
Analyzes fulfillment speed, delay rates, cost-vs-time tradeoffs, and distribution profiles
across Standard Class, Second Class, First Class, and Same Day modes.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from ..config import COLORS, SHIP_MODE_COLORS
from ..data_engine import get_ship_mode_summary
from ..ui_components import render_kpi_card


def render_shipping_mode_comparison(df: pd.DataFrame, filter_state: dict):
    """Renders Page 2: Shipping Mode Comparison."""
    if df.empty:
        st.warning("⚠️ No shipment records match the current filter criteria.")
        return

    mode_summary = get_ship_mode_summary(df)
    if mode_summary.empty:
        st.warning("⚠️ No shipping mode data available.")
        return

    # 1. Mode Specific KPI Cards
    st.markdown("<h3 style='color: #FFFFFF; font-size: 1.15rem; font-weight: 700; margin-bottom: 12px;'>📊 Mode Performance Benchmarks</h3>", unsafe_allow_html=True)
    
    kpi_cols = st.columns(4)
    mode_dict = mode_summary.set_index('Ship Mode').to_dict(orient='index')
    
    modes_ordered = ["Standard Class", "Second Class", "First Class", "Same Day"]
    mode_icons = {"Standard Class": "🚚", "Second Class": "📦", "First Class": "✈️", "Same Day": "⚡"}
    
    for i, mode_name in enumerate(modes_ordered):
        with kpi_cols[i]:
            if mode_name in mode_dict:
                row = mode_dict[mode_name]
                lead_t = row['Avg_Lead_Time']
                sla = row['SLA_Target']
                delay_r = row['Delay_Rate']
                vol = row['Order_Count']
                share = row['Volume_Share']
                
                delta_type = "positive" if delay_r < 15.0 else ("neutral" if delay_r < 30.0 else "negative")
                render_kpi_card(
                    title=mode_name,
                    value=f"{lead_t:.1f} days",
                    subtext=f"{delay_r:.1f}% Delayed | {vol:,} orders ({share:.1f}%)",
                    delta_type=delta_type,
                    icon=mode_icons.get(mode_name, "📦")
                )
            else:
                render_kpi_card(
                    title=mode_name,
                    value="0 orders",
                    subtext="Not in current filter",
                    delta_type="neutral",
                    icon=mode_icons.get(mode_name, "📦")
                )

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

    # 2. Charts Section: Dual Axis Comparison & Cost vs Time Tradeoff
    col_chart1, col_chart2 = st.columns([1.2, 1])

    with col_chart1:
        st.markdown("""
        <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin-bottom: 12px;">
            <h4 style="margin: 0; color: #FFFFFF; font-size: 1.05rem;">⚖️ Lead Time vs. Delay Frequency by Mode</h4>
            <p style="margin: 3px 0 0 0; color: #8EA6C1; font-size: 0.78rem;">Comparing average fulfillment days (bar) against SLA delay rate (line)</p>
        </div>
        """, unsafe_allow_html=True)

        fig_dual = go.Figure()
        fig_dual.add_trace(go.Bar(
            x=mode_summary['Ship Mode'],
            y=mode_summary['Avg_Lead_Time'],
            name='Avg Lead Time (Days)',
            marker=dict(color='#00A3FF', line=dict(width=0)),
            text=[f"{v:.1f}d" for v in mode_summary['Avg_Lead_Time']],
            textposition='auto',
            yaxis='y1'
        ))
        fig_dual.add_trace(go.Scatter(
            x=mode_summary['Ship Mode'],
            y=mode_summary['Delay_Rate'],
            name='Delay Rate (%)',
            mode='lines+markers',
            marker=dict(size=9, color='#FF8C42', symbol='diamond'),
            line=dict(color='#FF8C42', width=3),
            yaxis='y2'
        ))

        fig_dual.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=10, r=10, t=10, b=30),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color='#E8F0F8', size=11)),
            xaxis=dict(tickfont=dict(color='#E8F0F8', size=11), showgrid=False),
            yaxis=dict(
                title=dict(text="Avg Lead Time (Days)", font=dict(color='#00A3FF', size=11)),
                tickfont=dict(color='#00A3FF', size=10),
                showgrid=True,
                gridcolor='#1E3D5F'
            ),
            yaxis2=dict(
                title=dict(text="Delay Rate (%)", font=dict(color='#FF8C42', size=11)),
                tickfont=dict(color='#FF8C42', size=10),
                overlaying='y',
                side='right',
                range=[0, max(60, mode_summary['Delay_Rate'].max() + 10)],
                showgrid=False
            ),
            height=320
        )
        st.plotly_chart(fig_dual, use_container_width=True)

    with col_chart2:
        st.markdown("""
        <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin-bottom: 12px;">
            <h4 style="margin: 0; color: #FFFFFF; font-size: 1.05rem;">💲 Cost vs. Lead Time Tradeoff</h4>
            <p style="margin: 3px 0 0 0; color: #8EA6C1; font-size: 0.78rem;">Average order fulfillment cost relative to delivery speed</p>
        </div>
        """, unsafe_allow_html=True)

        fig_scatter = px.scatter(
            mode_summary,
            x='Avg_Lead_Time',
            y='Avg_Cost',
            size='Order_Count',
            color='Ship Mode',
            color_discrete_map=SHIP_MODE_COLORS,
            text='Ship Mode',
            labels={
                'Avg_Lead_Time': 'Avg Lead Time (Days)',
                'Avg_Cost': 'Avg Shipping Cost / Order ($)',
                'Order_Count': 'Total Orders'
            }
        )
        fig_scatter.update_traces(
            textposition='top center',
            textfont=dict(color='#FFFFFF', size=11, family='Inter'),
            marker=dict(sizeref=mode_summary['Order_Count'].max() / 1500 + 1)
        )
        fig_scatter.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=10, r=10, t=10, b=30),
            showlegend=False,
            xaxis=dict(title='Avg Lead Time (Days)', showgrid=True, gridcolor='#1E3D5F', tickfont=dict(color='#8EA6C1')),
            yaxis=dict(title='Avg Cost ($)', showgrid=True, gridcolor='#1E3D5F', tickfont=dict(color='#8EA6C1')),
            height=320
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # 3. Lead Time Distribution Section (Boxplots & Distribution)
    dist_col1, dist_col2 = st.columns([1.2, 1])

    with dist_col1:
        st.markdown("""
        <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin-bottom: 12px;">
            <h4 style="margin: 0; color: #FFFFFF; font-size: 1.05rem;">📦 Lead-Time Variance & Quartile Distribution</h4>
            <p style="margin: 3px 0 0 0; color: #8EA6C1; font-size: 0.78rem;">Box plots showing median, IQR, and operational variability per mode</p>
        </div>
        """, unsafe_allow_html=True)

        fig_box = px.box(
            df,
            x='Ship Mode',
            y='Shipping_Lead_Time',
            color='Ship Mode',
            color_discrete_map=SHIP_MODE_COLORS,
            points="outliers",
            labels={'Shipping_Lead_Time': 'Lead Time (Days)', 'Ship Mode': 'Mode'}
        )
        fig_box.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=10, r=10, t=10, b=30),
            showlegend=False,
            xaxis=dict(tickfont=dict(color='#E8F0F8', size=11), showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='#1E3D5F', tickfont=dict(color='#8EA6C1', size=10)),
            height=280
        )
        st.plotly_chart(fig_box, use_container_width=True)

    with dist_col2:
        st.markdown("""
        <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin-bottom: 12px;">
            <h4 style="margin: 0; color: #FFFFFF; font-size: 1.05rem;">📊 Order Share Contribution</h4>
            <p style="margin: 3px 0 0 0; color: #8EA6C1; font-size: 0.78rem;">Volume percentage across carrier classes</p>
        </div>
        """, unsafe_allow_html=True)

        fig_bar = px.bar(
            mode_summary,
            x='Volume_Share',
            y='Ship Mode',
            orientation='h',
            text='Volume_Share',
            color='Ship Mode',
            color_discrete_map=SHIP_MODE_COLORS
        )
        fig_bar.update_traces(
            texttemplate='%{text:.1f}%',
            textposition='outside',
            showlegend=False
        )
        fig_bar.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=10, r=30, t=10, b=30),
            xaxis=dict(title='Volume Share (%)', showgrid=True, gridcolor='#1E3D5F', tickfont=dict(color='#8EA6C1')),
            yaxis=dict(autorange="reversed", tickfont=dict(color='#E8F0F8', size=11)),
            height=280
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # 4. Detailed Ship Mode Summary Table
    st.markdown("""
    <div style="background: #102A45; border: 1px solid #1E3D5F; border-radius: 8px; padding: 12px 18px; margin: 12px 0;">
        <h4 style="margin: 0; color: #FFFFFF; font-size: 1.05rem;">📋 Comprehensive Ship Mode Performance Matrix</h4>
    </div>
    """, unsafe_allow_html=True)

    display_table = mode_summary[[
        'Ship Mode', 'Order_Count', 'Volume_Share', 'Avg_Lead_Time', 'Median_Lead_Time',
        'Std_Lead_Time', 'SLA_Target', 'Delay_Rate', 'Avg_Sales', 'Avg_Cost', 'Profit_Margin'
    ]].copy()
    
    display_table.columns = [
        'Shipping Method', 'Shipments', 'Volume Share (%)', 'Avg Lead Time (d)', 'Median (d)',
        'Std Dev (d)', 'SLA Target (d)', 'Delay Rate (%)', 'Avg Sales ($)', 'Avg Cost ($)', 'Profit Margin (%)'
    ]

    st.dataframe(
        display_table.style.format({
            'Shipments': '{:,}',
            'Volume Share (%)': '{:.1f}%',
            'Avg Lead Time (d)': '{:.2f}',
            'Median (d)': '{:.1f}',
            'Std Dev (d)': '{:.2f}',
            'SLA Target (d)': '{:.0f}',
            'Delay Rate (%)': '{:.1f}%',
            'Avg Sales ($)': '${:.2f}',
            'Avg Cost ($)': '${:.2f}',
            'Profit Margin (%)': '{:.1f}%'
        }),
        use_container_width=True,
        hide_index=True
    )
