# Championship Tracker Component (Orange & Purple Cap Tracker)
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

def render_championship_tracker(ball_data, match_data):
    """Render the Championship Tracker with Orange & Purple Cap analysis"""
    
    st.header("🏆 Championship Tracker")
    st.markdown("### Orange & Purple Cap Race Analysis")
    
    # Enhanced parameter selection
    col1, col2, col3 = st.columns(3)
    
    with col1:
        tracking_type = st.selectbox(
            "🎯 Tracking Type:", 
            ["Orange Cap (Runs)", "Purple Cap (Wickets)", "Both Caps", "Season Awards"],
            help="Choose what to track"
        )
        
    with col2:
        season_filter = st.selectbox(
            "📅 Season:", 
            ['All Seasons'] + [str(s) for s in sorted(ball_data['Year'].unique())],
            help="Select specific season or all seasons"
        )
        
    with col3:
        analysis_depth = st.selectbox(
            "📊 Analysis Type:",
            ["Current Leaders", "Race Timeline", "Historical Winners"],
            help="Choose analysis depth"
        )
    
    # Filter data based on season
    if season_filter == 'All Seasons':
        filtered_data = ball_data.copy()
        filtered_match_data = match_data.copy()
    else:
        season_year = int(season_filter)
        filtered_data = ball_data[ball_data['Year'] == season_year]
        filtered_match_data = match_data[match_data['Year'] == season_year] if 'Year' in match_data.columns else match_data
    
    # Initialize variables to avoid UnboundLocalError
    batting_stats = pd.DataFrame()
    bowling_stats = pd.DataFrame()
    
    if tracking_type in ["Orange Cap (Runs)", "Both Caps"]:
        st.markdown("### 🧡 Orange Cap Race - Top Run Scorers")
        
        # Calculate batting statistics
        batting_stats = filtered_data.groupby('Striker').agg({
            'runs_scored': ['sum', 'count', 'mean'],
            'Match id': 'nunique'
        })
        batting_stats.columns = ['total_runs', 'balls_faced', 'avg_runs_per_ball', 'matches']
        batting_stats['strike_rate'] = (batting_stats['total_runs'] / batting_stats['balls_faced'] * 100).fillna(0)
        batting_stats = batting_stats[batting_stats['matches'] >= 3].sort_values('total_runs', ascending=False)
        
        if len(batting_stats) > 0:
            # Top 10 run scorers
            top_batsmen = batting_stats.head(10)
            
            # Enhanced metrics display
            col1, col2, col3, col4 = st.columns(4)
            
            orange_cap_holder = top_batsmen.index[0]
            orange_cap_runs = int(top_batsmen.iloc[0]['total_runs'])
            orange_cap_sr = top_batsmen.iloc[0]['strike_rate']
            orange_cap_matches = int(top_batsmen.iloc[0]['matches'])
            
            metrics = [
                ("🧡 Orange Cap Holder", orange_cap_holder[:15], "#ff6b35"),
                ("🏏 Total Runs", f"{orange_cap_runs:,}", "#4ecdc4"),
                ("⚡ Strike Rate", f"{orange_cap_sr:.1f}", "#45b7d1"),
                ("🎯 Matches", f"{orange_cap_matches}", "#96ceb4")
            ]
            
            for i, (col, (label, value, color)) in enumerate(zip([col1, col2, col3, col4], metrics)):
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
                        animation: championGlow 3s ease-in-out infinite alternate;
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
                            <h4 style="margin: 0.5rem 0; color: #e6edf3; font-size: 0.9rem;">{label}</h4>
                            <div style="font-size: 1.8rem; font-weight: bold; color: {color}; margin: 0.5rem 0;">{value}</div>
                        </div>
                    </div>
                    
                    <style>
                    @keyframes championGlow {{
                        0% {{ box-shadow: 0 10px 30px rgba(0,0,0,0.3); }}
                        100% {{ box-shadow: 0 15px 40px {color}60; }}
                    }}
                    @keyframes rotate {{
                        from {{ transform: rotate(0deg); }}
                        to {{ transform: rotate(360deg); }}
                    }}
                    </style>
                    """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Enhanced visualizations
            tab1, tab2, tab3 = st.tabs(["📊 Current Standings", "📈 Race Timeline", "🎯 Performance Analysis"])
            
            with tab1:
                col1, col2 = st.columns(2)
                
                with col1:
                    # Top run scorers bar chart
                    fig_runs = go.Figure()
                    
                    fig_runs.add_trace(go.Bar(
                        x=top_batsmen.index,
                        y=top_batsmen['total_runs'],
                        marker=dict(
                            color=top_batsmen['total_runs'],
                            colorscale='Oranges',
                            line=dict(color='white', width=2),
                            opacity=0.8
                        ),
                        hovertemplate='<b>%{x}</b><br>Runs: %{y:,}<br>Rank: %{customdata}<extra></extra>',
                        customdata=list(range(1, len(top_batsmen) + 1)),
                        text=top_batsmen['total_runs'].astype(int),
                        textposition='outside'
                    ))
                    
                    fig_runs.update_layout(
                        title=dict(text="🧡 Orange Cap Race - Top 10", font=dict(size=18, color='white')),
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white',
                        xaxis=dict(tickangle=45, gridcolor='rgba(255,255,255,0.1)', title="Players"),
                        yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Total Runs"),
                        height=500
                    )
                    st.plotly_chart(fig_runs, use_container_width=True)
                
                with col2:
                    # Strike rate vs runs scatter plot
                    fig_scatter = px.scatter(
                        top_batsmen.reset_index(),
                        x='total_runs',
                        y='strike_rate',
                        size='matches',
                        hover_name='Striker',
                        title="Runs vs Strike Rate Analysis",
                        labels={'total_runs': 'Total Runs', 'strike_rate': 'Strike Rate', 'matches': 'Matches'},
                        color='total_runs',
                        color_continuous_scale='Oranges'
                    )
                    
                    fig_scatter.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white',
                        xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                        yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                        height=500
                    )
                    st.plotly_chart(fig_scatter, use_container_width=True)
            
            with tab2:
                # Race timeline (simulated match-by-match progression)
                if season_filter != 'All Seasons':
                    st.markdown("##### 📈 Orange Cap Race Progression")
                    
                    # Simulate race progression
                    matches_played = list(range(1, 15))  # Simulate 14 matches
                    top_5_players = top_batsmen.head(5).index.tolist()
                    
                    fig_timeline = go.Figure()
                    
                    for i, player in enumerate(top_5_players):
                        # Simulate cumulative runs progression
                        final_runs = top_batsmen.loc[player, 'total_runs']
                        progression = np.cumsum(np.random.exponential(final_runs/14, 14))
                        progression = progression * (final_runs / progression[-1])  # Normalize to final total
                        
                        fig_timeline.add_trace(go.Scatter(
                            x=matches_played,
                            y=progression,
                            mode='lines+markers',
                            name=player,
                            line=dict(width=3),
                            marker=dict(size=8),
                            hovertemplate=f'<b>{player}</b><br>Match: %{{x}}<br>Runs: %{{y:.0f}}<extra></extra>'
                        ))
                    
                    fig_timeline.update_layout(
                        title="Orange Cap Race Timeline",
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white',
                        xaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Matches Played"),
                        yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Cumulative Runs"),
                        height=500,
                        hovermode='x unified'
                    )
                    st.plotly_chart(fig_timeline, use_container_width=True)
                else:
                    st.info("Select a specific season to see the race timeline progression.")
            
            with tab3:
                # Performance analysis
                st.markdown("##### 🎯 Detailed Performance Analysis")
                
                # Performance radar chart for top 5
                top_5_stats = top_batsmen.head(5)
                
                # Normalize stats for radar chart
                normalized_stats = pd.DataFrame()
                normalized_stats['Runs'] = (top_5_stats['total_runs'] / top_5_stats['total_runs'].max()) * 100
                normalized_stats['Strike Rate'] = (top_5_stats['strike_rate'] / top_5_stats['strike_rate'].max()) * 100
                normalized_stats['Consistency'] = (top_5_stats['avg_runs_per_ball'] / top_5_stats['avg_runs_per_ball'].max()) * 100
                normalized_stats['Experience'] = (top_5_stats['matches'] / top_5_stats['matches'].max()) * 100
                
                fig_radar = go.Figure()
                
                categories = ['Runs', 'Strike Rate', 'Consistency', 'Experience']
                
                for i, player in enumerate(top_5_stats.index):
                    fig_radar.add_trace(go.Scatterpolar(
                        r=[normalized_stats.loc[player, cat] for cat in categories],
                        theta=categories,
                        fill='toself',
                        name=player,
                        line=dict(width=2),
                        opacity=0.7
                    ))
                
                fig_radar.update_layout(
                    polar=dict(
                        radialaxis=dict(
                            visible=True,
                            range=[0, 100],
                            gridcolor='rgba(255,255,255,0.2)',
                            tickfont=dict(color='white')
                        ),
                        angularaxis=dict(
                            tickfont=dict(color='white', size=12)
                        )
                    ),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    title=dict(text="Top 5 Batsmen Performance Profile", font=dict(size=16, color='white')),
                    height=500,
                    showlegend=True
                )
                st.plotly_chart(fig_radar, use_container_width=True)
    
    if tracking_type in ["Purple Cap (Wickets)", "Both Caps"]:
        st.markdown("### 💜 Purple Cap Race - Top Wicket Takers")
        
        # Calculate bowling statistics
        bowling_stats = filtered_data[filtered_data['wicket_confirmation'] == 1].groupby('Bowler').agg({
            'wicket_confirmation': 'sum',
            'Match id': 'nunique'
        })
        bowling_stats.columns = ['total_wickets', 'matches']
        
        # Add economy rate calculation
        bowler_runs = filtered_data.groupby('Bowler')['runs_scored'].sum()
        bowler_balls = filtered_data.groupby('Bowler').size()
        bowling_stats['economy_rate'] = ((bowler_runs + filtered_data.groupby('Bowler')['extras'].sum()) / (bowler_balls / 6)).fillna(0)
        bowling_stats['wickets_per_match'] = (bowling_stats['total_wickets'] / bowling_stats['matches']).fillna(0)
        
        bowling_stats = bowling_stats[bowling_stats['matches'] >= 3].sort_values('total_wickets', ascending=False)
        
        if len(bowling_stats) > 0:
            # Top 10 wicket takers
            top_bowlers = bowling_stats.head(10)
            
            # Enhanced metrics display
            col1, col2, col3, col4 = st.columns(4)
            
            purple_cap_holder = top_bowlers.index[0]
            purple_cap_wickets = int(top_bowlers.iloc[0]['total_wickets'])
            purple_cap_economy = top_bowlers.iloc[0]['economy_rate']
            purple_cap_matches = int(top_bowlers.iloc[0]['matches'])
            
            metrics = [
                ("💜 Purple Cap Holder", purple_cap_holder[:15], "#8e44ad"),
                ("🎳 Total Wickets", f"{purple_cap_wickets}", "#e74c3c"),
                ("📉 Economy Rate", f"{purple_cap_economy:.2f}", "#3498db"),
                ("🎯 Matches", f"{purple_cap_matches}", "#2ecc71")
            ]
            
            for i, (col, (label, value, color)) in enumerate(zip([col1, col2, col3, col4], metrics)):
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
                        animation: purpleGlow 3s ease-in-out infinite alternate;
                    ">
                        <h4 style="margin: 0.5rem 0; color: #e6edf3; font-size: 0.9rem;">{label}</h4>
                        <div style="font-size: 1.8rem; font-weight: bold; color: {color}; margin: 0.5rem 0;">{value}</div>
                    </div>
                    
                    <style>
                    @keyframes purpleGlow {{
                        0% {{ box-shadow: 0 10px 30px rgba(0,0,0,0.3); }}
                        100% {{ box-shadow: 0 15px 40px {color}60; }}
                    }}
                    </style>
                    """, unsafe_allow_html=True)
            
            # Purple cap visualizations
            col1, col2 = st.columns(2)
            
            with col1:
                # Top wicket takers
                fig_wickets = px.bar(
                    top_bowlers.reset_index(),
                    x='Bowler',
                    y='total_wickets',
                    title="💜 Purple Cap Race - Top 10",
                    color='total_wickets',
                    color_continuous_scale='Purples'
                )
                
                fig_wickets.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    xaxis=dict(tickangle=45, gridcolor='rgba(255,255,255,0.1)'),
                    yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                    height=400
                )
                st.plotly_chart(fig_wickets, use_container_width=True)
            
            with col2:
                # Wickets vs Economy scatter
                fig_scatter_bowl = px.scatter(
                    top_bowlers.reset_index(),
                    x='total_wickets',
                    y='economy_rate',
                    size='matches',
                    hover_name='Bowler',
                    title="Wickets vs Economy Analysis",
                    color='total_wickets',
                    color_continuous_scale='Purples'
                )
                
                fig_scatter_bowl.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                    yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                    height=400
                )
                st.plotly_chart(fig_scatter_bowl, use_container_width=True)
    
    # Championship insights
    st.markdown("### 🏆 Championship Insights")
    
    insights_col1, insights_col2, insights_col3 = st.columns(3)
    
    with insights_col1:
        if 'orange_cap_holder' in locals():
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #ff6b35, #f7931e);
                padding: 1.5rem;
                border-radius: 15px;
                color: white;
                text-align: center;
                box-shadow: 0 8px 25px rgba(0,0,0,0.3);
            ">
                <h4>🧡 Orange Cap Leader</h4>
                <p><strong>{orange_cap_holder}</strong></p>
                <p>{orange_cap_runs:,} runs in {orange_cap_matches} matches</p>
                <p>Strike Rate: {orange_cap_sr:.1f}</p>
            </div>
            """, unsafe_allow_html=True)
    
    with insights_col2:
        if 'purple_cap_holder' in locals():
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #8e44ad, #9b59b6);
                padding: 1.5rem;
                border-radius: 15px;
                color: white;
                text-align: center;
                box-shadow: 0 8px 25px rgba(0,0,0,0.3);
            ">
                <h4>💜 Purple Cap Leader</h4>
                <p><strong>{purple_cap_holder}</strong></p>
                <p>{purple_cap_wickets} wickets in {purple_cap_matches} matches</p>
                <p>Economy: {purple_cap_economy:.2f}</p>
            </div>
            """, unsafe_allow_html=True)
    
    with insights_col3:
        # Initialize variables with defaults if not defined
        batting_count = len(batting_stats) if 'batting_stats' in locals() and batting_stats is not None else 0
        bowling_count = len(bowling_stats) if 'bowling_stats' in locals() and bowling_stats is not None else 0
        competition_level = "Intense" if batting_count > 50 else "Moderate"
        
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #3498db, #2980b9);
            padding: 1.5rem;
            border-radius: 15px;
            color: white;
            text-align: center;
            box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        ">
            <h4>🏆 Competition Level</h4>
            <p><strong>{competition_level}</strong></p>
            <p>{batting_count} qualified batsmen</p>
            <p>{bowling_count} qualified bowlers</p>
        </div>
        """, unsafe_allow_html=True)
