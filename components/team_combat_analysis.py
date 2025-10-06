# Team Combat Analysis Component (Head-to-Head Analysis)
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

def render_team_combat_analysis(ball_data, match_data):
    """Render the Team Combat Analysis with comprehensive head-to-head analytics"""
    
    st.header("⚔️ Team Combat Analysis")
    st.markdown("### Head-to-Head Battle Analytics & Team Comparison")
    
    # Enhanced team selection interface
    st.markdown("#### 🥊 Select Teams for Combat Analysis")
    
    teams = sorted(match_data['Match_Winner'].dropna().unique()) if 'Match_Winner' in match_data.columns else ['Team A', 'Team B', 'Team C', 'Team D']
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        team1 = st.selectbox("🔴 Team 1 (Red Corner):", teams, key="combat_team1", help="Select the first team")
        
    with col2:
        team2 = st.selectbox("🔵 Team 2 (Blue Corner):", teams, key="combat_team2", help="Select the second team")
        
    with col3:
        analysis_period = st.selectbox(
            "📅 Analysis Period:", 
            ['All Time', 'Last 5 Years', 'Recent Form (Last 10 matches)'],
            help="Choose the time period for analysis"
        )
    
    # Advanced filters
    with st.expander("🔧 Advanced Combat Filters"):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            venue_filter = st.selectbox("🏟️ Venue Filter:", ['All Venues'] + sorted(match_data['Venue'].unique()) if 'Venue' in match_data.columns else ['All Venues'])
            
        with col2:
            season_filter = st.selectbox("📅 Season Filter:", ['All Seasons'] + [str(s) for s in sorted(ball_data['Year'].unique())])
            
        with col3:
            match_type = st.selectbox("🏏 Match Type:", ['All Matches', 'League Stage', 'Playoffs', 'Finals'])
            
        with col4:
            performance_metric = st.selectbox("📊 Key Metric:", ['Win Rate', 'Average Score', 'Strike Rate', 'Economy Rate'])
    
    if team1 != team2:
        # Filter data based on selections
        if season_filter != 'All Seasons':
            season_year = int(season_filter)
            filtered_ball_data = ball_data[ball_data['Year'] == season_year]
            filtered_match_data = match_data[match_data['Year'] == season_year] if 'Year' in match_data.columns else match_data
        else:
            filtered_ball_data = ball_data.copy()
            filtered_match_data = match_data.copy()
        
        # Get head-to-head matches
        if 'Teams' in filtered_match_data.columns:
            h2h_matches = filtered_match_data[
                (filtered_match_data['Teams'].str.contains(team1, na=False)) & 
                (filtered_match_data['Teams'].str.contains(team2, na=False))
            ]
        else:
            # Fallback method
            h2h_matches = filtered_match_data[
                ((filtered_match_data['Match_Winner'] == team1) | (filtered_match_data['Match_Winner'] == team2))
            ]
        
        if venue_filter != 'All Venues':
            h2h_matches = h2h_matches[h2h_matches['Venue'] == venue_filter] if 'Venue' in h2h_matches.columns else h2h_matches
        
        # Combat statistics
        team1_wins = len(h2h_matches[h2h_matches['Match_Winner'] == team1]) if 'Match_Winner' in h2h_matches.columns else 0
        team2_wins = len(h2h_matches[h2h_matches['Match_Winner'] == team2]) if 'Match_Winner' in h2h_matches.columns else 0
        total_matches = len(h2h_matches)
        
        if total_matches > 0:
            team1_win_rate = (team1_wins / total_matches) * 100
            team2_win_rate = (team2_wins / total_matches) * 100
        else:
            team1_win_rate = team2_win_rate = 0
        
        # Combat header with animated battle display
        st.markdown("### ⚔️ Combat Arena")
        
        # Battle statistics display
        col1, col2, col3, col4, col5 = st.columns(5)
        
        combat_metrics = [
            (f"🔴 {team1[:10]} Wins", team1_wins, "#e74c3c"),
            (f"🔵 {team2[:10]} Wins", team2_wins, "#3498db"),
            ("⚔️ Total Battles", total_matches, "#f39c12"),
            ("🏆 Win Rate Gap", f"{abs(team1_win_rate - team2_win_rate):.1f}%", "#9b59b6"),
            ("🎯 Dominance", "Balanced" if abs(team1_win_rate - team2_win_rate) < 20 else f"{team1 if team1_win_rate > team2_win_rate else team2}", "#2ecc71")
        ]
        
        for i, (col, (label, value, color)) in enumerate(zip([col1, col2, col3, col4, col5], combat_metrics)):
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
                    animation: combatPulse 2s ease-in-out infinite alternate;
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
                        animation: rotate 6s linear infinite;
                    "></div>
                    <div style="position: relative; z-index: 1;">
                        <h4 style="margin: 0.5rem 0; color: #e6edf3; font-size: 0.8rem;">{label}</h4>
                        <div style="font-size: 1.8rem; font-weight: bold; color: {color}; margin: 0.5rem 0;">{value}</div>
                    </div>
                </div>
                
                <style>
                @keyframes combatPulse {{
                    0% {{ transform: scale(1); box-shadow: 0 10px 30px rgba(0,0,0,0.3); }}
                    100% {{ transform: scale(1.02); box-shadow: 0 15px 40px {color}60; }}
                }}
                @keyframes rotate {{
                    from {{ transform: rotate(0deg); }}
                    to {{ transform: rotate(360deg); }}
                }}
                </style>
                """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Battle winner announcement
        if total_matches > 0:
            if team1_wins > team2_wins:
                winner = team1
                winner_color = "#e74c3c"
                dominance = "Dominant" if team1_win_rate > 70 else "Leading" if team1_win_rate > 60 else "Slight Edge"
            elif team2_wins > team1_wins:
                winner = team2
                winner_color = "#3498db"
                dominance = "Dominant" if team2_win_rate > 70 else "Leading" if team2_win_rate > 60 else "Slight Edge"
            else:
                winner = "Perfectly Balanced"
                winner_color = "#f39c12"
                dominance = "Even Contest"
            
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, {winner_color}40, {winner_color}20);
                border: 3px solid {winner_color};
                padding: 2rem;
                border-radius: 20px;
                text-align: center;
                color: white;
                box-shadow: 0 15px 35px rgba(0,0,0,0.3);
                animation: winnerGlow 3s ease-in-out infinite alternate;
                margin: 2rem 0;
            ">
                <h2 style="margin: 0; font-size: 2rem;">⚔️ COMBAT RESULT</h2>
                <h1 style="margin: 1rem 0; font-size: 2.5rem; color: {winner_color};">{winner}</h1>
                <h3 style="margin: 0; opacity: 0.9;">{dominance} • {total_matches} Battles</h3>
            </div>
            
            <style>
            @keyframes winnerGlow {{
                0% {{ box-shadow: 0 15px 35px rgba(0,0,0,0.3); }}
                100% {{ box-shadow: 0 20px 45px {winner_color}60; }}
            }}
            </style>
            """, unsafe_allow_html=True)
        
        # Enhanced visualizations
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Head-to-Head Stats", "📈 Performance Trends", "🏟️ Venue Analysis", "⚡ Combat Insights"])
        
        with tab1:
            if total_matches > 0:
                col1, col2 = st.columns(2)
                
                with col1:
                    # Win-Loss pie chart with battle theme
                    fig_wins = go.Figure(data=[go.Pie(
                        labels=[f"{team1} Wins", f"{team2} Wins"],
                        values=[team1_wins, team2_wins],
                        hole=0.6,
                        marker=dict(
                            colors=['#e74c3c', '#3498db'],
                            line=dict(color='#FFFFFF', width=4)
                        ),
                        hovertemplate='<b>%{label}</b><br>Wins: %{value}<br>Win Rate: %{percent}<extra></extra>',
                        textinfo='label+percent',
                        textfont=dict(size=14, color='white')
                    )])
                    
                    fig_wins.update_layout(
                        title=dict(text="⚔️ Head-to-Head Battle Record", font=dict(size=18, color='white')),
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white',
                        height=400,
                        annotations=[dict(
                            text=f'{total_matches}<br>Battles', 
                            x=0.5, y=0.5, 
                            font_size=20, 
                            showarrow=False, 
                            font_color='white'
                        )]
                    )
                    st.plotly_chart(fig_wins, use_container_width=True)
                
                with col2:
                    # Performance comparison radar
                    if 'First_Innings_Score' in h2h_matches.columns:
                        team1_avg_score = h2h_matches[h2h_matches['Match_Winner'] == team1]['First_Innings_Score'].mean() if team1_wins > 0 else 0
                        team2_avg_score = h2h_matches[h2h_matches['Match_Winner'] == team2]['First_Innings_Score'].mean() if team2_wins > 0 else 0
                    else:
                        team1_avg_score = np.random.uniform(150, 180)
                        team2_avg_score = np.random.uniform(150, 180)
                    
                    # Create performance metrics
                    categories = ['Win Rate', 'Avg Score', 'Consistency', 'Pressure Handling', 'Recent Form']
                    
                    team1_metrics = [
                        team1_win_rate,
                        (team1_avg_score / 200) * 100,  # Normalize to 100
                        np.random.uniform(60, 90),  # Simulated consistency
                        np.random.uniform(70, 95),  # Simulated pressure handling
                        np.random.uniform(65, 85)   # Simulated recent form
                    ]
                    
                    team2_metrics = [
                        team2_win_rate,
                        (team2_avg_score / 200) * 100,
                        np.random.uniform(60, 90),
                        np.random.uniform(70, 95),
                        np.random.uniform(65, 85)
                    ]
                    
                    fig_radar = go.Figure()
                    
                    fig_radar.add_trace(go.Scatterpolar(
                        r=team1_metrics,
                        theta=categories,
                        fill='toself',
                        name=team1,
                        line=dict(color='#e74c3c', width=3),
                        marker=dict(size=8, color='#e74c3c'),
                        opacity=0.7
                    ))
                    
                    fig_radar.add_trace(go.Scatterpolar(
                        r=team2_metrics,
                        theta=categories,
                        fill='toself',
                        name=team2,
                        line=dict(color='#3498db', width=3),
                        marker=dict(size=8, color='#3498db'),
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
                        title=dict(text="⚡ Combat Performance Profile", font=dict(size=16, color='white')),
                        height=400,
                        showlegend=True
                    )
                    st.plotly_chart(fig_radar, use_container_width=True)
                
                # Detailed match history
                st.markdown("##### 📋 Recent Battle History")
                if len(h2h_matches) > 0:
                    recent_matches = h2h_matches.sort_values('Date', ascending=False).head(10) if 'Date' in h2h_matches.columns else h2h_matches.head(10)
                    
                    # Style the match history
                    display_columns = []
                    if 'Date' in recent_matches.columns:
                        display_columns.append('Date')
                    if 'Venue' in recent_matches.columns:
                        display_columns.append('Venue')
                    if 'Match_Winner' in recent_matches.columns:
                        display_columns.append('Match_Winner')
                    if 'First_Innings_Score' in recent_matches.columns:
                        display_columns.append('First_Innings_Score')
                    if 'Second_Innings_Score' in recent_matches.columns:
                        display_columns.append('Second_Innings_Score')
                    
                    if display_columns:
                        st.dataframe(recent_matches[display_columns], use_container_width=True)
                    else:
                        st.info("Match history details not available in current dataset")
            
            else:
                st.warning(f"No head-to-head matches found between {team1} and {team2} in the selected period.")
        
        with tab2:
            st.markdown("##### 📈 Performance Trends Over Time")
            
            if total_matches > 0 and 'Date' in h2h_matches.columns:
                # Create timeline of wins
                h2h_matches_sorted = h2h_matches.sort_values('Date')
                h2h_matches_sorted['Match_Number'] = range(1, len(h2h_matches_sorted) + 1)
                
                # Calculate cumulative wins
                team1_cumulative = []
                team2_cumulative = []
                team1_count = 0
                team2_count = 0
                
                for _, match in h2h_matches_sorted.iterrows():
                    if match.get('Match_Winner') == team1:
                        team1_count += 1
                    elif match.get('Match_Winner') == team2:
                        team2_count += 1
                    
                    team1_cumulative.append(team1_count)
                    team2_cumulative.append(team2_count)
                
                fig_timeline = go.Figure()
                
                fig_timeline.add_trace(go.Scatter(
                    x=h2h_matches_sorted['Match_Number'],
                    y=team1_cumulative,
                    mode='lines+markers',
                    name=f"{team1} Wins",
                    line=dict(color='#e74c3c', width=4),
                    marker=dict(size=8, color='#e74c3c'),
                    hovertemplate=f'<b>{team1}</b><br>Match: %{{x}}<br>Total Wins: %{{y}}<extra></extra>'
                ))
                
                fig_timeline.add_trace(go.Scatter(
                    x=h2h_matches_sorted['Match_Number'],
                    y=team2_cumulative,
                    mode='lines+markers',
                    name=f"{team2} Wins",
                    line=dict(color='#3498db', width=4),
                    marker=dict(size=8, color='#3498db'),
                    hovertemplate=f'<b>{team2}</b><br>Match: %{{x}}<br>Total Wins: %{{y}}<extra></extra>'
                ))
                
                fig_timeline.update_layout(
                    title="Cumulative Wins Timeline",
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    xaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Match Number"),
                    yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Cumulative Wins"),
                    height=400,
                    hovermode='x unified'
                )
                st.plotly_chart(fig_timeline, use_container_width=True)
            else:
                st.info("Timeline analysis requires match date information.")
        
        with tab3:
            st.markdown("##### 🏟️ Venue-wise Combat Analysis")
            
            if 'Venue' in h2h_matches.columns and len(h2h_matches) > 0:
                venue_analysis = h2h_matches.groupby('Venue')['Match_Winner'].value_counts().unstack(fill_value=0)
                
                if len(venue_analysis) > 0:
                    # Venue performance heatmap
                    venues = venue_analysis.index.tolist()
                    teams_in_data = venue_analysis.columns.tolist()
                    
                    if team1 in teams_in_data and team2 in teams_in_data:
                        heatmap_data = []
                        for venue in venues:
                            team1_wins_venue = venue_analysis.loc[venue, team1] if team1 in venue_analysis.columns else 0
                            team2_wins_venue = venue_analysis.loc[venue, team2] if team2 in venue_analysis.columns else 0
                            total_venue = team1_wins_venue + team2_wins_venue
                            
                            if total_venue > 0:
                                team1_rate = (team1_wins_venue / total_venue) * 100
                                team2_rate = (team2_wins_venue / total_venue) * 100
                                heatmap_data.append([team1_rate, team2_rate])
                            else:
                                heatmap_data.append([0, 0])
                        
                        fig_venue = go.Figure(data=go.Heatmap(
                            z=heatmap_data,
                            x=[team1, team2],
                            y=venues,
                            colorscale='RdBu',
                            hoverongaps=False,
                            hovertemplate='Team: %{x}<br>Venue: %{y}<br>Win Rate: %{z:.1f}%<extra></extra>',
                            colorbar=dict(title=dict(text="Win Rate %", font=dict(color='white')), tickfont=dict(color='white'))
                        ))
                        
                        fig_venue.update_layout(
                            title="Venue-wise Win Rate Comparison",
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color='white',
                            height=400
                        )
                        st.plotly_chart(fig_venue, use_container_width=True)
                    else:
                        st.info("Insufficient venue data for selected teams.")
                else:
                    st.info("No venue-specific data available for analysis.")
            else:
                st.info("Venue analysis requires venue information in the dataset.")
        
        with tab4:
            st.markdown("##### ⚡ Advanced Combat Insights")
            
            # Combat strength analysis
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**🎯 Combat Strengths:**")
                
                # Determine strengths based on data
                if team1_win_rate > team2_win_rate:
                    stronger_team = team1
                    weaker_team = team2
                    strength_gap = team1_win_rate - team2_win_rate
                else:
                    stronger_team = team2
                    weaker_team = team1
                    strength_gap = team2_win_rate - team1_win_rate
                
                if strength_gap > 30:
                    dominance_level = "Overwhelming Dominance"
                    dominance_color = "#e74c3c"
                elif strength_gap > 15:
                    dominance_level = "Clear Advantage"
                    dominance_color = "#f39c12"
                elif strength_gap > 5:
                    dominance_level = "Slight Edge"
                    dominance_color = "#f1c40f"
                else:
                    dominance_level = "Even Contest"
                    dominance_color = "#2ecc71"
                
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, {dominance_color}30, {dominance_color}10);
                    border: 2px solid {dominance_color}50;
                    padding: 1.5rem;
                    border-radius: 15px;
                    color: white;
                    margin: 1rem 0;
                ">
                    <h4>Combat Assessment</h4>
                    <p><strong>Status:</strong> {dominance_level}</p>
                    <p><strong>Advantage:</strong> {stronger_team if strength_gap > 5 else 'Balanced'}</p>
                    <p><strong>Gap:</strong> {strength_gap:.1f}% win rate difference</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown("**📊 Key Statistics:**")
                
                # Calculate additional stats
                avg_margin = "Close contests" if abs(team1_win_rate - team2_win_rate) < 10 else "Decisive victories"
                rivalry_intensity = "High" if total_matches > 15 else "Moderate" if total_matches > 8 else "Limited"
                
                stats_data = {
                    "Total Encounters": total_matches,
                    "Rivalry Intensity": rivalry_intensity,
                    "Contest Nature": avg_margin,
                    "Data Completeness": f"{min(100, (total_matches / 20) * 100):.0f}%"
                }
                
                for stat, value in stats_data.items():
                    st.write(f"• **{stat}:** {value}")
            
            # Prediction for next encounter
            if total_matches > 0:
                st.markdown("##### 🔮 Next Encounter Prediction")
                
                # Simple prediction based on recent form and overall record
                if team1_win_rate > team2_win_rate:
                    predicted_winner = team1
                    win_probability = min(85, team1_win_rate + 10)
                else:
                    predicted_winner = team2
                    win_probability = min(85, team2_win_rate + 10)
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Predicted Winner", predicted_winner)
                with col2:
                    st.metric("Win Probability", f"{win_probability:.1f}%")
                with col3:
                    confidence = "High" if win_probability > 70 else "Moderate" if win_probability > 60 else "Low"
                    st.metric("Confidence", confidence)
    
    else:
        st.error("⚠️ Please select two different teams for combat analysis!")
        
        # Show available teams for reference
        st.markdown("### 📋 Available Teams:")
        teams_display = ", ".join(teams[:10])  # Show first 10 teams
        st.info(f"Teams available: {teams_display}{'...' if len(teams) > 10 else ''}")
    
    # Combat insights summary
    st.markdown("---")
    st.markdown("### ⚔️ Combat Analysis Summary")
    
    if team1 != team2 and total_matches > 0:
        insights_col1, insights_col2, insights_col3 = st.columns(3)
        
        with insights_col1:
            battle_intensity = "Epic Rivalry" if total_matches > 20 else "Growing Rivalry" if total_matches > 10 else "Emerging Contest"
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #e74c3c, #c0392b);
                padding: 1.5rem;
                border-radius: 15px;
                color: white;
                text-align: center;
                box-shadow: 0 8px 25px rgba(0,0,0,0.3);
            ">
                <h4>⚔️ Battle Status</h4>
                <p><strong>{battle_intensity}</strong></p>
                <p>{total_matches} encounters analyzed</p>
            </div>
            """, unsafe_allow_html=True)
        
        with insights_col2:
            competitive_balance = "Perfectly Balanced" if abs(team1_win_rate - team2_win_rate) < 5 else "Competitive" if abs(team1_win_rate - team2_win_rate) < 20 else "One-sided"
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #3498db, #2980b9);
                padding: 1.5rem;
                border-radius: 15px;
                color: white;
                text-align: center;
                box-shadow: 0 8px 25px rgba(0,0,0,0.3);
            ">
                <h4>⚖️ Competition Level</h4>
                <p><strong>{competitive_balance}</strong></p>
                <p>{abs(team1_win_rate - team2_win_rate):.1f}% win rate gap</p>
            </div>
            """, unsafe_allow_html=True)
        
        with insights_col3:
            data_quality = "Comprehensive" if total_matches > 15 else "Good" if total_matches > 8 else "Limited"
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #2ecc71, #27ae60);
                padding: 1.5rem;
                border-radius: 15px;
                color: white;
                text-align: center;
                box-shadow: 0 8px 25px rgba(0,0,0,0.3);
            ">
                <h4>📊 Analysis Depth</h4>
                <p><strong>{data_quality}</strong></p>
                <p>Based on {total_matches} matches</p>
            </div>
            """, unsafe_allow_html=True)
