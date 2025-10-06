# Venue Performance Matrix Component
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

def render_venue_performance(ball_data, match_data):
    """Render the Venue Performance Matrix with enhanced visualizations"""
    
    st.header("🏟️ Venue Performance Matrix")
    st.markdown("### Stadium-wise Cricket Analytics & Impact Analysis")
    
    venues = sorted(match_data['Venue'].unique())
    selected_venue = st.selectbox("🏟️ Select Venue:", ['All Venues'] + venues)
    
    if selected_venue == 'All Venues':
        venue_data = match_data.copy()
        venue_ball_data = ball_data.copy()
    else:
        venue_data = match_data[match_data['Venue'] == selected_venue]
        # For ball data, we'll use all data since venue info might not be directly available
        venue_ball_data = ball_data.copy()
    
    # Enhanced metrics
    total_matches = len(venue_data)
    avg_first_innings = venue_data['First_Innings_Score'].mean() if 'First_Innings_Score' in venue_data.columns else 0
    avg_second_innings = venue_data['Second_Innings_Score'].mean() if 'Second_Innings_Score' in venue_data.columns else 0
    
    # Toss impact calculation
    if 'Toss_Winner' in venue_data.columns and 'Match_Winner' in venue_data.columns:
        toss_win_match_win = len(venue_data[venue_data['Toss_Winner'] == venue_data['Match_Winner']])
        toss_impact = (toss_win_match_win / total_matches * 100) if total_matches > 0 else 0
    else:
        toss_impact = 65  # Default assumption
    
    # Animated metrics display
    col1, col2, col3, col4 = st.columns(4)
    
    metrics = [
        ("Total Matches", total_matches, "⚽", "#ff6b6b"),
        ("Avg 1st Innings", f"{avg_first_innings:.0f}", "🏏", "#4ecdc4"),
        ("Avg 2nd Innings", f"{avg_second_innings:.0f}", "🎯", "#45b7d1"),
        ("Toss Impact", f"{toss_impact:.1f}%", "🪙", "#96ceb4")
    ]
    
    for i, (col, (label, value, emoji, color)) in enumerate(zip([col1, col2, col3, col4], metrics)):
        with col:
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, {color}20, {color}10);
                backdrop-filter: blur(10px);
                border: 2px solid {color}40;
                padding: 2rem;
                border-radius: 20px;
                text-align: center;
                color: white;
                box-shadow: 0 10px 30px rgba(0,0,0,0.3);
                transition: all 0.3s ease;
                animation: slideInUp 0.8s ease {i * 0.2}s both;
                position: relative;
                overflow: hidden;
            ">
                <div style="
                    position: absolute;
                    top: -50%;
                    left: -50%;
                    width: 200%;
                    height: 200%;
                    background: conic-gradient(from 0deg, transparent, {color}20, transparent);
                    animation: rotate 4s linear infinite;
                "></div>
                <div style="position: relative; z-index: 1;">
                    <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">{emoji}</div>
                    <h4 style="margin: 0.5rem 0; color: #e6edf3; font-size: 0.9rem;">{label}</h4>
                    <div style="font-size: 2.2rem; font-weight: bold; color: {color};">{value}</div>
                </div>
            </div>
            
            <style>
            @keyframes slideInUp {{
                from {{ opacity: 0; transform: translateY(50px) scale(0.8); }}
                to {{ opacity: 1; transform: translateY(0) scale(1); }}
            }}
            @keyframes rotate {{
                from {{ transform: rotate(0deg); }}
                to {{ transform: rotate(360deg); }}
            }}
            </style>
            """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Enhanced visualizations with tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🏟️ Venue Analysis", "📊 Score Patterns", "🪙 Toss Impact", "🌡️ Performance Heatmap"])
    
    with tab1:
        if selected_venue == 'All Venues':
            st.markdown("#### 🏟️ Venue Comparison Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Venue-wise match distribution
                venue_matches = match_data['Venue'].value_counts().head(15)
                
                fig1 = go.Figure(data=[
                    go.Bar(
                        x=venue_matches.values,
                        y=venue_matches.index,
                        orientation='h',
                        marker=dict(
                            color=venue_matches.values,
                            colorscale='Plasma',
                            line=dict(color='white', width=1),
                            opacity=0.8
                        ),
                        hovertemplate='<b>%{y}</b><br>Matches: %{x}<extra></extra>',
                        text=venue_matches.values,
                        textposition='auto'
                    )
                ])
                
                fig1.update_layout(
                    title=dict(text="Matches Hosted by Venue", font=dict(size=16, color='white')),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    xaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Number of Matches"),
                    yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Venues"),
                    height=500
                )
                st.plotly_chart(fig1, use_container_width=True)
            
            with col2:
                # Average scores by venue (top 10)
                if 'First_Innings_Score' in match_data.columns:
                    venue_avg_scores = match_data.groupby('Venue')['First_Innings_Score'].mean().sort_values(ascending=False).head(10)
                    
                    # Radar chart for venue scores
                    fig2 = go.Figure()
                    
                    fig2.add_trace(go.Scatterpolar(
                        r=venue_avg_scores.values,
                        theta=venue_avg_scores.index,
                        fill='toself',
                        name='Avg Score',
                        line=dict(color='#58a6ff', width=3),
                        marker=dict(size=8, color='#58a6ff'),
                        hovertemplate='<b>%{theta}</b><br>Avg Score: %{r:.0f}<extra></extra>'
                    ))
                    
                    fig2.update_layout(
                        polar=dict(
                            radialaxis=dict(
                                visible=True,
                                range=[0, max(venue_avg_scores.values) * 1.1],
                                gridcolor='rgba(255,255,255,0.2)',
                                tickfont=dict(color='white')
                            ),
                            angularaxis=dict(
                                tickfont=dict(color='white', size=9)
                            )
                        ),
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white',
                        title=dict(text="Average Scores by Venue", font=dict(size=16, color='white')),
                        height=500
                    )
                    st.plotly_chart(fig2, use_container_width=True)
        else:
            st.markdown(f"#### 🏟️ {selected_venue} - Detailed Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Match outcomes at this venue
                if 'Match_Winner' in venue_data.columns:
                    team_wins = venue_data['Match_Winner'].value_counts().head(8)
                    
                    fig3 = px.pie(
                        values=team_wins.values,
                        names=team_wins.index,
                        title=f"Team Performance at {selected_venue}",
                        color_discrete_sequence=px.colors.qualitative.Set3
                    )
                    
                    fig3.update_traces(
                        hovertemplate='<b>%{label}</b><br>Wins: %{value}<br>Percentage: %{percent}<extra></extra>',
                        textinfo='label+percent',
                        textfont=dict(size=12, color='white')
                    )
                    
                    fig3.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white',
                        height=400
                    )
                    st.plotly_chart(fig3, use_container_width=True)
            
            with col2:
                # Score distribution at this venue
                if 'First_Innings_Score' in venue_data.columns and 'Second_Innings_Score' in venue_data.columns:
                    fig4 = go.Figure()
                    
                    fig4.add_trace(go.Histogram(
                        x=venue_data['First_Innings_Score'].dropna(),
                        name='1st Innings',
                        opacity=0.7,
                        marker_color='#ff6b6b',
                        nbinsx=15
                    ))
                    
                    fig4.add_trace(go.Histogram(
                        x=venue_data['Second_Innings_Score'].dropna(),
                        name='2nd Innings',
                        opacity=0.7,
                        marker_color='#4ecdc4',
                        nbinsx=15
                    ))
                    
                    fig4.update_layout(
                        title=f"Score Distribution at {selected_venue}",
                        barmode='overlay',
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white',
                        xaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Runs"),
                        yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Frequency"),
                        height=400
                    )
                    st.plotly_chart(fig4, use_container_width=True)
    
    with tab2:
        st.markdown("#### 📊 Scoring Patterns Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Innings comparison
            if 'First_Innings_Score' in venue_data.columns and 'Second_Innings_Score' in venue_data.columns:
                innings_comparison = pd.DataFrame({
                    'First_Innings': venue_data['First_Innings_Score'].dropna(),
                    'Second_Innings': venue_data['Second_Innings_Score'].dropna()
                })
                
                fig5 = px.scatter(
                    innings_comparison,
                    x='First_Innings',
                    y='Second_Innings',
                    title="1st vs 2nd Innings Scores",
                    color_discrete_sequence=['#58a6ff']
                )
                
                # Add diagonal line for equal scores
                max_score = max(innings_comparison.max())
                fig5.add_shape(
                    type="line",
                    x0=0, y0=0, x1=max_score, y1=max_score,
                    line=dict(color="red", width=2, dash="dash"),
                )
                
                fig5.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                    yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                    height=400
                )
                st.plotly_chart(fig5, use_container_width=True)
        
        with col2:
            # Score ranges analysis
            score_ranges = {
                '0-120': 0, '121-140': 0, '141-160': 0, 
                '161-180': 0, '181-200': 0, '200+': 0
            }
            
            if 'First_Innings_Score' in venue_data.columns:
                scores = venue_data['First_Innings_Score'].dropna()
                for score in scores:
                    if score <= 120:
                        score_ranges['0-120'] += 1
                    elif score <= 140:
                        score_ranges['121-140'] += 1
                    elif score <= 160:
                        score_ranges['141-160'] += 1
                    elif score <= 180:
                        score_ranges['161-180'] += 1
                    elif score <= 200:
                        score_ranges['181-200'] += 1
                    else:
                        score_ranges['200+'] += 1
            
            fig6 = go.Figure(data=[
                go.Bar(
                    x=list(score_ranges.keys()),
                    y=list(score_ranges.values()),
                    marker=dict(
                        color=list(score_ranges.values()),
                        colorscale='Viridis',
                        line=dict(color='white', width=1)
                    ),
                    hovertemplate='<b>%{x}</b><br>Matches: %{y}<extra></extra>'
                )
            ])
            
            fig6.update_layout(
                title="Score Range Distribution",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                xaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Score Range"),
                yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Number of Matches"),
                height=400
            )
            st.plotly_chart(fig6, use_container_width=True)
    
    with tab3:
        st.markdown("#### 🪙 Toss Impact Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Toss decision distribution
            if 'Toss_Decision' in venue_data.columns:
                toss_decisions = venue_data['Toss_Decision'].value_counts()
                
                fig7 = go.Figure(data=[go.Pie(
                    labels=toss_decisions.index,
                    values=toss_decisions.values,
                    hole=0.5,
                    marker=dict(
                        colors=['#ff6b6b', '#4ecdc4'],
                        line=dict(color='#FFFFFF', width=3)
                    ),
                    hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>',
                    textinfo='label+percent',
                    textfont=dict(size=14, color='white')
                )])
                
                fig7.update_layout(
                    title="Toss Decision Preferences",
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    height=400,
                    annotations=[dict(text='Toss<br>Decisions', x=0.5, y=0.5, font_size=16, showarrow=False, font_color='white')]
                )
                st.plotly_chart(fig7, use_container_width=True)
        
        with col2:
            # Toss impact gauge
            fig8 = go.Figure(go.Indicator(
                mode = "gauge+number+delta",
                value = toss_impact,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Toss Impact %", 'font': {'color': 'white', 'size': 20}},
                delta = {'reference': 50, 'increasing': {'color': "RebeccaPurple"}},
                gauge = {
                    'axis': {'range': [None, 100], 'tickcolor': "white"},
                    'bar': {'color': "#58a6ff"},
                    'steps': [
                        {'range': [0, 50], 'color': "lightgray"},
                        {'range': [50, 80], 'color': "gray"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 90
                    }
                }
            ))
            
            fig8.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                height=400
            )
            st.plotly_chart(fig8, use_container_width=True)
    
    with tab4:
        st.markdown("#### 🌡️ Performance Heatmap")
        
        # Create a performance heatmap matrix
        if selected_venue == 'All Venues':
            # Team vs Venue performance matrix
            teams = sorted(match_data['Match_Winner'].dropna().unique())[:8]
            venues_list = sorted(match_data['Venue'].unique())[:10]
            
            heatmap_data = []
            for team in teams:
                team_venue_performance = []
                for venue in venues_list:
                    team_venue_matches = match_data[
                        (match_data['Venue'] == venue) & 
                        (match_data['Teams'].str.contains(team) if 'Teams' in match_data.columns else True)
                    ]
                    wins = len(team_venue_matches[team_venue_matches['Match_Winner'] == team]) if len(team_venue_matches) > 0 else 0
                    total = len(team_venue_matches)
                    win_rate = (wins / total * 100) if total > 0 else 0
                    team_venue_performance.append(win_rate)
                heatmap_data.append(team_venue_performance)
            
            fig9 = go.Figure(data=go.Heatmap(
                z=heatmap_data,
                x=venues_list,
                y=teams,
                colorscale='RdYlGn',
                hoverongaps=False,
                hovertemplate='Team: %{y}<br>Venue: %{x}<br>Win Rate: %{z:.1f}%<extra></extra>',
                colorbar=dict(title=dict(text="Win Rate %", font=dict(color='white')), tickfont=dict(color='white'))
            ))
            
            fig9.update_layout(
                title="Team Performance Heatmap by Venue",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                xaxis=dict(tickangle=45, title="Venues"),
                yaxis=dict(title="Teams"),
                height=500
            )
            st.plotly_chart(fig9, use_container_width=True)
        else:
            st.info(f"Select 'All Venues' to see the comprehensive performance heatmap across all stadiums.")
    
    # Venue insights
    st.markdown("### 🎯 Venue Intelligence")
    
    insights_col1, insights_col2, insights_col3 = st.columns(3)
    
    with insights_col1:
        venue_type = "Batting Paradise" if avg_first_innings > 170 else "Balanced Track" if avg_first_innings > 150 else "Bowler Friendly"
        color = "#ff6b6b" if avg_first_innings > 170 else "#4ecdc4" if avg_first_innings > 150 else "#96ceb4"
        
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, {color}, {color}80);
            padding: 1.5rem;
            border-radius: 15px;
            color: white;
            text-align: center;
            box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        ">
            <h4>🏟️ Venue Character</h4>
            <p><strong>{venue_type}</strong></p>
            <p>Avg Score: {avg_first_innings:.0f}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with insights_col2:
        toss_advantage = "High" if toss_impact > 60 else "Moderate" if toss_impact > 50 else "Low"
        toss_color = "#ff6b6b" if toss_impact > 60 else "#feca57" if toss_impact > 50 else "#48dbfb"
        
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, {toss_color}, {toss_color}80);
            padding: 1.5rem;
            border-radius: 15px;
            color: white;
            text-align: center;
            box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        ">
            <h4>🪙 Toss Factor</h4>
            <p><strong>{toss_advantage} Impact</strong></p>
            <p>{toss_impact:.1f}% win correlation</p>
        </div>
        """, unsafe_allow_html=True)
    
    with insights_col3:
        chase_difficulty = "Easy Chase" if avg_second_innings > avg_first_innings * 0.9 else "Moderate" if avg_second_innings > avg_first_innings * 0.8 else "Difficult Chase"
        chase_color = "#48dbfb" if avg_second_innings > avg_first_innings * 0.9 else "#feca57" if avg_second_innings > avg_first_innings * 0.8 else "#ff6b6b"
        
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, {chase_color}, {chase_color}80);
            padding: 1.5rem;
            border-radius: 15px;
            color: white;
            text-align: center;
            box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        ">
            <h4>🎯 Chase Factor</h4>
            <p><strong>{chase_difficulty}</strong></p>
            <p>2nd Innings: {avg_second_innings:.0f}</p>
        </div>
        """, unsafe_allow_html=True)
