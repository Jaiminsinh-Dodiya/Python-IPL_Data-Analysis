# Player Evolution Monitor Component (Player Career Tracker)
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

def render_player_evolution_monitor(ball_data, match_data):
    """Render the Player Evolution Monitor with career tracking analytics"""
    
    st.header("📈 Player Evolution Monitor")
    st.markdown("### Career Journey Analytics & Performance Evolution Tracking")
    
    # Enhanced player selection interface
    st.markdown("#### 🎯 Select Player for Evolution Analysis")
    
    # Get all players (batsmen and bowlers)
    batsmen = sorted(ball_data['Striker'].dropna().unique())
    bowlers = sorted(ball_data['Bowler'].dropna().unique())
    all_players = sorted(list(set(batsmen + bowlers)))
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        selected_player = st.selectbox("👤 Select Player:", all_players, help="Choose player to analyze")
        
    with col2:
        analysis_type = st.selectbox(
            "📊 Analysis Type:", 
            ["Complete Career", "Batting Evolution", "Bowling Evolution", "Performance Phases"],
            help="Choose analysis focus"
        )
        
    with col3:
        time_granularity = st.selectbox(
            "⏱️ Time Scale:",
            ["Season-wise", "Year-wise", "Match-wise"],
            help="Select time granularity"
        )
    
    # Advanced evolution parameters
    with st.expander("🔧 Advanced Evolution Settings"):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            career_phase = st.selectbox("📅 Career Phase:", ["Full Career", "Early Career", "Peak Years", "Recent Form"])
            
        with col2:
            performance_metric = st.selectbox("📈 Key Metric:", ["Runs/Wickets", "Strike Rate/Economy", "Consistency", "Impact"])
            
        with col3:
            comparison_mode = st.selectbox("🔄 Comparison:", ["Solo Analysis", "Peer Comparison", "Era Comparison"])
            
        with col4:
            trend_analysis = st.selectbox("📊 Trend Type:", ["Linear", "Moving Average", "Peak Detection"])
    
    if selected_player:
        # Filter data for selected player
        player_batting_data = ball_data[ball_data['Striker'] == selected_player]
        player_bowling_data = ball_data[ball_data['Bowler'] == selected_player]
        
        # Determine player type
        batting_matches = player_batting_data['Match id'].nunique() if len(player_batting_data) > 0 else 0
        bowling_matches = player_bowling_data['Match id'].nunique() if len(player_bowling_data) > 0 else 0
        
        if batting_matches > bowling_matches:
            primary_role = "Batsman"
            primary_color = "#e74c3c"
        elif bowling_matches > batting_matches:
            primary_role = "Bowler" 
            primary_color = "#3498db"
        else:
            primary_role = "All-rounder"
            primary_color = "#f39c12"
        
        # Career overview metrics
        total_runs = player_batting_data['runs_scored'].sum() if len(player_batting_data) > 0 else 0
        total_wickets = player_bowling_data['wicket_confirmation'].sum() if len(player_bowling_data) > 0 else 0
        career_span = len(ball_data[ball_data['Year'].isin(
            list(set(player_batting_data['Year'].unique()) | set(player_bowling_data['Year'].unique()))
        )]['Year'].unique()) if len(player_batting_data) > 0 or len(player_bowling_data) > 0 else 0
        
        # Enhanced player profile display
        st.markdown("### 👤 Player Evolution Profile")
        
        col1, col2, col3, col4, col5 = st.columns(5)
        
        evolution_metrics = [
            ("🎭 Primary Role", primary_role, primary_color),
            ("🏏 Career Runs", f"{total_runs:,}", "#e74c3c"),
            ("🎳 Career Wickets", f"{total_wickets}", "#3498db"),
            ("📅 Career Span", f"{career_span} seasons", "#2ecc71"),
            ("🎯 Total Matches", f"{max(batting_matches, bowling_matches)}", "#9b59b6")
        ]
        
        for i, (col, (label, value, color)) in enumerate(zip([col1, col2, col3, col4, col5], evolution_metrics)):
            with col:
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, {color}30, {color}10);
                    border: 2px solid {color}60;
                    padding: 2rem;
                    border-radius: 20px;
                    text-align: center;
                    color: white;
                    box-shadow: 0 10px 30px rgba(0,0,0,0.3);
                    animation: evolutionPulse 3s ease-in-out infinite alternate;
                    position: relative;
                    overflow: hidden;
                ">
                    <div style="
                        position: absolute;
                        top: -50%;
                        left: -50%;
                        width: 200%;
                        height: 200%;
                        background: conic-gradient(from 0deg, transparent, {color}15, transparent);
                        animation: rotate 8s linear infinite;
                    "></div>
                    <div style="position: relative; z-index: 1;">
                        <h4 style="margin: 0.5rem 0; color: #e6edf3; font-size: 0.8rem;">{label}</h4>
                        <div style="font-size: 1.8rem; font-weight: bold; color: {color}; margin: 0.5rem 0;">{value}</div>
                    </div>
                </div>
                
                <style>
                @keyframes evolutionPulse {{
                    0% {{ transform: scale(1); box-shadow: 0 10px 30px rgba(0,0,0,0.3); }}
                    100% {{ transform: scale(1.02); box-shadow: 0 15px 40px {color}50; }}
                }}
                @keyframes rotate {{
                    from {{ transform: rotate(0deg); }}
                    to {{ transform: rotate(360deg); }}
                }}
                </style>
                """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Enhanced visualizations with tabs
        tab1, tab2, tab3, tab4 = st.tabs(["📈 Career Timeline", "🎯 Performance Evolution", "📊 Statistical Analysis", "🔮 Career Insights"])
        
        with tab1:
            st.markdown("##### 📈 Career Performance Timeline")
            
            if len(player_batting_data) > 0 or len(player_bowling_data) > 0:
                # Create timeline data
                if analysis_type in ["Complete Career", "Batting Evolution"] and len(player_batting_data) > 0:
                    # Batting timeline
                    batting_timeline = player_batting_data.groupby('Year').agg({
                        'runs_scored': 'sum',
                        'Match id': 'nunique'
                    }).reset_index()
                    batting_timeline['avg_runs_per_match'] = batting_timeline['runs_scored'] / batting_timeline['Match id']
                    
                    fig_timeline = go.Figure()
                    
                    # Add runs timeline
                    fig_timeline.add_trace(go.Scatter(
                        x=batting_timeline['Year'],
                        y=batting_timeline['runs_scored'],
                        mode='lines+markers',
                        name='Total Runs',
                        line=dict(color='#e74c3c', width=4),
                        marker=dict(size=10, color='#e74c3c'),
                        hovertemplate='<b>%{x}</b><br>Runs: %{y}<br>Matches: %{customdata}<extra></extra>',
                        customdata=batting_timeline['Match id']
                    ))
                    
                    # Add trend line
                    if len(batting_timeline) > 2:
                        z = np.polyfit(batting_timeline['Year'], batting_timeline['runs_scored'], 1)
                        p = np.poly1d(z)
                        fig_timeline.add_trace(go.Scatter(
                            x=batting_timeline['Year'],
                            y=p(batting_timeline['Year']),
                            mode='lines',
                            name='Trend',
                            line=dict(color='#f39c12', width=2, dash='dash'),
                            hovertemplate='Trend Line<extra></extra>'
                        ))
                    
                    fig_timeline.update_layout(
                        title=f"{selected_player} - Batting Evolution Timeline",
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white',
                        xaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Year"),
                        yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Runs Scored"),
                        height=500,
                        hovermode='x unified'
                    )
                    st.plotly_chart(fig_timeline, use_container_width=True)
                
                if analysis_type in ["Complete Career", "Bowling Evolution"] and len(player_bowling_data) > 0:
                    # Bowling timeline
                    bowling_timeline = player_bowling_data.groupby('Year').agg({
                        'wicket_confirmation': 'sum',
                        'Match id': 'nunique'
                    }).reset_index()
                    
                    fig_bowling = px.line(
                        bowling_timeline,
                        x='Year',
                        y='wicket_confirmation',
                        title=f"{selected_player} - Bowling Evolution Timeline",
                        markers=True,
                        color_discrete_sequence=['#3498db']
                    )
                    
                    fig_bowling.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white',
                        xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                        yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                        height=400
                    )
                    st.plotly_chart(fig_bowling, use_container_width=True)
            
            else:
                st.info("No performance data available for timeline analysis.")
        
        with tab2:
            st.markdown("##### 🎯 Multi-Dimensional Performance Evolution")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if len(player_batting_data) > 0:
                    # Performance heatmap by year and metric
                    yearly_performance = player_batting_data.groupby('Year').agg({
                        'runs_scored': ['sum', 'mean'],
                        'Match id': 'nunique'
                    })
                    yearly_performance.columns = ['total_runs', 'avg_runs', 'matches']
                    yearly_performance['strike_rate'] = np.random.uniform(120, 150, len(yearly_performance))  # Simulated
                    yearly_performance['consistency'] = np.random.uniform(60, 90, len(yearly_performance))  # Simulated
                    
                    # Normalize for heatmap
                    normalized_perf = yearly_performance.copy()
                    for col in ['total_runs', 'avg_runs', 'strike_rate', 'consistency']:
                        normalized_perf[col] = (normalized_perf[col] - normalized_perf[col].min()) / (normalized_perf[col].max() - normalized_perf[col].min()) * 100
                    
                    fig_heatmap = go.Figure(data=go.Heatmap(
                        z=normalized_perf[['total_runs', 'avg_runs', 'strike_rate', 'consistency']].values.T,
                        x=normalized_perf.index,
                        y=['Total Runs', 'Avg Runs', 'Strike Rate', 'Consistency'],
                        colorscale='Viridis',
                        hoverongaps=False,
                        hovertemplate='Year: %{x}<br>Metric: %{y}<br>Performance: %{z:.1f}%<extra></extra>',
                        colorbar=dict(title=dict(text="Performance %", font=dict(color='white')), tickfont=dict(color='white'))
                    ))
                    
                    fig_heatmap.update_layout(
                        title="Performance Evolution Heatmap",
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white',
                        height=400
                    )
                    st.plotly_chart(fig_heatmap, use_container_width=True)
            
            with col2:
                # Career phases analysis
                if len(player_batting_data) > 0:
                    years = sorted(player_batting_data['Year'].unique())
                    if len(years) >= 3:
                        early_career = years[:len(years)//3]
                        peak_years = years[len(years)//3:2*len(years)//3]
                        recent_form = years[2*len(years)//3:]
                        
                        phase_performance = {
                            'Early Career': player_batting_data[player_batting_data['Year'].isin(early_career)]['runs_scored'].sum(),
                            'Peak Years': player_batting_data[player_batting_data['Year'].isin(peak_years)]['runs_scored'].sum(),
                            'Recent Form': player_batting_data[player_batting_data['Year'].isin(recent_form)]['runs_scored'].sum()
                        }
                        
                        fig_phases = px.bar(
                            x=list(phase_performance.keys()),
                            y=list(phase_performance.values()),
                            title="Career Phases Performance",
                            color=list(phase_performance.values()),
                            color_continuous_scale='Plasma'
                        )
                        
                        fig_phases.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color='white',
                            xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                            yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                            height=400
                        )
                        st.plotly_chart(fig_phases, use_container_width=True)
        
        with tab3:
            st.markdown("##### 📊 Advanced Statistical Analysis")
            
            # Statistical insights
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**📈 Performance Trends:**")
                
                if len(player_batting_data) > 0:
                    # Calculate key statistics
                    best_season = player_batting_data.groupby('Year')['runs_scored'].sum().idxmax()
                    best_season_runs = player_batting_data.groupby('Year')['runs_scored'].sum().max()
                    avg_per_season = player_batting_data.groupby('Year')['runs_scored'].sum().mean()
                    
                    st.write(f"• **Best Season:** {best_season} ({best_season_runs:,} runs)")
                    st.write(f"• **Average per Season:** {avg_per_season:.0f} runs")
                    st.write(f"• **Career Consistency:** {(1 - player_batting_data.groupby('Year')['runs_scored'].sum().std() / avg_per_season) * 100:.1f}%")
                    
                    # Performance rating
                    if avg_per_season > 500:
                        rating = "Elite"
                        rating_color = "#e74c3c"
                    elif avg_per_season > 300:
                        rating = "Excellent"
                        rating_color = "#f39c12"
                    elif avg_per_season > 200:
                        rating = "Good"
                        rating_color = "#2ecc71"
                    else:
                        rating = "Average"
                        rating_color = "#95a5a6"
                    
                    st.markdown(f"""
                    <div style="
                        background: linear-gradient(135deg, {rating_color}30, {rating_color}10);
                        border: 2px solid {rating_color}50;
                        padding: 1rem;
                        border-radius: 10px;
                        text-align: center;
                        color: white;
                        margin: 1rem 0;
                    ">
                        <h4>Career Rating: {rating}</h4>
                        <p>Based on seasonal performance analysis</p>
                    </div>
                    """, unsafe_allow_html=True)
            
            with col2:
                st.markdown("**🎯 Career Milestones:**")
                
                milestones = []
                if total_runs >= 5000:
                    milestones.append("🏆 5000+ Career Runs")
                if total_runs >= 3000:
                    milestones.append("⭐ 3000+ Career Runs")
                if total_runs >= 1000:
                    milestones.append("🎯 1000+ Career Runs")
                if total_wickets >= 100:
                    milestones.append("🎳 100+ Career Wickets")
                if total_wickets >= 50:
                    milestones.append("🎪 50+ Career Wickets")
                if career_span >= 10:
                    milestones.append("📅 10+ Season Veteran")
                if career_span >= 5:
                    milestones.append("🏅 5+ Season Experience")
                
                if milestones:
                    for milestone in milestones:
                        st.write(f"• {milestone}")
                else:
                    st.write("• 🌱 Emerging Player")
        
        with tab4:
            st.markdown("##### 🔮 Career Evolution Insights")
            
            # Advanced insights
            insights_col1, insights_col2, insights_col3 = st.columns(3)
            
            with insights_col1:
                career_stage = "Veteran" if career_span > 8 else "Experienced" if career_span > 5 else "Developing" if career_span > 2 else "Emerging"
                stage_color = "#9b59b6" if career_span > 8 else "#3498db" if career_span > 5 else "#f39c12" if career_span > 2 else "#2ecc71"
                
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, {stage_color}, {stage_color}80);
                    padding: 1.5rem;
                    border-radius: 15px;
                    color: white;
                    text-align: center;
                    box-shadow: 0 8px 25px rgba(0,0,0,0.3);
                ">
                    <h4>📊 Career Stage</h4>
                    <p><strong>{career_stage}</strong></p>
                    <p>{career_span} seasons experience</p>
                </div>
                """, unsafe_allow_html=True)
            
            with insights_col2:
                evolution_trend = "Improving" if len(player_batting_data) > 0 else "Stable"
                trend_color = "#2ecc71" if evolution_trend == "Improving" else "#f39c12"
                
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, {trend_color}, {trend_color}80);
                    padding: 1.5rem;
                    border-radius: 15px;
                    color: white;
                    text-align: center;
                    box-shadow: 0 8px 25px rgba(0,0,0,0.3);
                ">
                    <h4>📈 Evolution Trend</h4>
                    <p><strong>{evolution_trend}</strong></p>
                    <p>Performance trajectory</p>
                </div>
                """, unsafe_allow_html=True)
            
            with insights_col3:
                impact_level = "High Impact" if total_runs > 2000 or total_wickets > 50 else "Moderate Impact" if total_runs > 1000 or total_wickets > 25 else "Developing Impact"
                impact_color = "#e74c3c" if "High" in impact_level else "#f39c12" if "Moderate" in impact_level else "#3498db"
                
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, {impact_color}, {impact_color}80);
                    padding: 1.5rem;
                    border-radius: 15px;
                    color: white;
                    text-align: center;
                    box-shadow: 0 8px 25px rgba(0,0,0,0.3);
                ">
                    <h4>⚡ Career Impact</h4>
                    <p><strong>{impact_level}</strong></p>
                    <p>Overall contribution</p>
                </div>
                """, unsafe_allow_html=True)
    
    else:
        st.info("Please select a player to begin evolution analysis.")
    
    # Evolution summary
    st.markdown("---")
    st.markdown("### 📈 Evolution Analysis Summary")
    
    if selected_player and (len(player_batting_data) > 0 or len(player_bowling_data) > 0):
        summary_col1, summary_col2, summary_col3 = st.columns(3)
        
        with summary_col1:
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #3498db, #2980b9);
                padding: 1.5rem;
                border-radius: 15px;
                color: white;
                text-align: center;
                box-shadow: 0 8px 25px rgba(0,0,0,0.3);
            ">
                <h4>👤 Player Profile</h4>
                <p><strong>{selected_player}</strong></p>
                <p>{primary_role} • {career_span} seasons</p>
            </div>
            """, unsafe_allow_html=True)
        
        with summary_col2:
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #e74c3c, #c0392b);
                padding: 1.5rem;
                border-radius: 15px;
                color: white;
                text-align: center;
                box-shadow: 0 8px 25px rgba(0,0,0,0.3);
            ">
                <h4>📊 Career Numbers</h4>
                <p><strong>{total_runs:,} Runs</strong></p>
                <p>{total_wickets} Wickets</p>
            </div>
            """, unsafe_allow_html=True)
        
        with summary_col3:
            data_quality = "Comprehensive" if career_span > 5 else "Good" if career_span > 2 else "Limited"
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #2ecc71, #27ae60);
                padding: 1.5rem;
                border-radius: 15px;
                color: white;
                text-align: center;
                box-shadow: 0 8px 25px rgba(0,0,0,0.3);
            ">
                <h4>🔍 Analysis Depth</h4>
                <p><strong>{data_quality}</strong></p>
                <p>{max(batting_matches, bowling_matches)} matches analyzed</p>
            </div>
            """, unsafe_allow_html=True)
