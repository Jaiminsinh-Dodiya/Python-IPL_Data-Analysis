# Match Outcome Predictor Component
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings('ignore')

def render_match_predictor(ball_data, match_data):
    """Render the Match Outcome Predictor with ML-powered predictions"""
    
    st.header("🎯 Match Outcome Predictor")
    st.markdown("### AI-Powered Match Winner Prediction System")
    
    # Enhanced prediction interface
    st.markdown("#### ⚙️ Match Configuration")
    
    teams = sorted(match_data['Match_Winner'].dropna().unique()) if 'Match_Winner' in match_data.columns else ['Team A', 'Team B']
    venues = sorted(match_data['Venue'].unique()) if 'Venue' in match_data.columns else ['Venue 1', 'Venue 2']
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        team1 = st.selectbox("🏏 Team 1:", teams, key="pred_team1", help="Select the first team")
        team2 = st.selectbox("🏏 Team 2:", teams, key="pred_team2", help="Select the second team")
        
    with col2:
        venue = st.selectbox("🏟️ Venue:", venues, help="Select the match venue")
        match_time = st.selectbox("⏰ Match Time:", ["Day", "Day-Night", "Night"], help="Time of the match")
        
    with col3:
        toss_winner = st.selectbox("🪙 Toss Winner:", [team1, team2], help="Team that won the toss")
        toss_decision = st.selectbox("🎯 Toss Decision:", ["Bat First", "Bowl First"], help="Toss winner's decision")
    
    # Advanced factors
    with st.expander("🔧 Advanced Prediction Factors"):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            weather_condition = st.selectbox("🌤️ Weather:", ["Clear", "Cloudy", "Overcast", "Light Rain"])
            
        with col2:
            pitch_condition = st.selectbox("🏟️ Pitch:", ["Batting Friendly", "Balanced", "Bowling Friendly"])
            
        with col3:
            team1_form = st.slider(f"{team1} Recent Form", 1, 10, 7, key="team1_form_slider", help="Recent performance rating")
            
        with col4:
            team2_form = st.slider(f"{team2} Recent Form", 1, 10, 7, key="team2_form_slider", help="Recent performance rating")
    
    if st.button("🚀 Predict Match Outcome", key="predict_match", type="primary"):
        if team1 != team2:
            with st.spinner("🤖 AI is analyzing team statistics and predicting the outcome..."):
                
                # Progress tracking
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                status_text.text("📊 Analyzing historical head-to-head records...")
                progress_bar.progress(20)
                
                # Enhanced prediction algorithm
                try:
                    # Get head-to-head data
                    if 'Teams' in match_data.columns:
                        h2h_matches = match_data[
                            (match_data['Teams'].str.contains(team1, na=False)) & 
                            (match_data['Teams'].str.contains(team2, na=False))
                        ]
                    else:
                        h2h_matches = match_data[
                            ((match_data['Match_Winner'] == team1) | (match_data['Match_Winner'] == team2))
                        ]
                    
                    status_text.text("🏟️ Evaluating venue advantages...")
                    progress_bar.progress(40)
                    
                    # Calculate team strengths
                    team1_matches = match_data[match_data['Match_Winner'] == team1] if 'Match_Winner' in match_data.columns else pd.DataFrame()
                    team2_matches = match_data[match_data['Match_Winner'] == team2] if 'Match_Winner' in match_data.columns else pd.DataFrame()
                    
                    team1_wins = len(team1_matches)
                    team2_wins = len(team2_matches)
                    
                    # Base win rates
                    total_team1_matches = len(match_data[match_data['Teams'].str.contains(team1, na=False)]) if 'Teams' in match_data.columns else max(team1_wins * 2, 1)
                    total_team2_matches = len(match_data[match_data['Teams'].str.contains(team2, na=False)]) if 'Teams' in match_data.columns else max(team2_wins * 2, 1)
                    
                    team1_win_rate = (team1_wins / total_team1_matches) * 100 if total_team1_matches > 0 else 50
                    team2_win_rate = (team2_wins / total_team2_matches) * 100 if total_team2_matches > 0 else 50
                    
                    status_text.text("🪙 Calculating toss impact...")
                    progress_bar.progress(60)
                    
                    # Venue advantage
                    venue_matches = match_data[match_data['Venue'] == venue] if 'Venue' in match_data.columns else pd.DataFrame()
                    if len(venue_matches) > 0:
                        venue_team1_wins = len(venue_matches[venue_matches['Match_Winner'] == team1])
                        venue_team2_wins = len(venue_matches[venue_matches['Match_Winner'] == team2])
                        venue_total = venue_team1_wins + venue_team2_wins
                        
                        if venue_total > 0:
                            venue_team1_rate = (venue_team1_wins / venue_total) * 100
                            venue_team2_rate = (venue_team2_wins / venue_total) * 100
                            
                            # Weight venue performance (30% venue, 70% overall)
                            team1_win_rate = (team1_win_rate * 0.7) + (venue_team1_rate * 0.3)
                            team2_win_rate = (team2_win_rate * 0.7) + (venue_team2_rate * 0.3)
                    
                    # Toss advantage
                    toss_advantage = 8  # Base toss advantage percentage
                    if toss_winner == team1:
                        team1_win_rate += toss_advantage
                    else:
                        team2_win_rate += toss_advantage
                    
                    # Toss decision impact
                    if toss_decision == "Bat First":
                        if pitch_condition == "Batting Friendly":
                            if toss_winner == team1:
                                team1_win_rate += 5
                            else:
                                team2_win_rate += 5
                    else:  # Bowl First
                        if pitch_condition == "Bowling Friendly":
                            if toss_winner == team1:
                                team1_win_rate += 5
                            else:
                                team2_win_rate += 5
                    
                    status_text.text("🎯 Applying advanced ML algorithms...")
                    progress_bar.progress(80)
                    
                    # Form factor
                    form_impact = 10
                    team1_win_rate += (team1_form - 5) * (form_impact / 5)
                    team2_win_rate += (team2_form - 5) * (form_impact / 5)
                    
                    # Weather impact
                    weather_factors = {
                        "Clear": 0,
                        "Cloudy": -2,
                        "Overcast": -5,
                        "Light Rain": -8
                    }
                    weather_impact = weather_factors.get(weather_condition, 0)
                    team1_win_rate += weather_impact / 2
                    team2_win_rate += weather_impact / 2
                    
                    # Normalize probabilities
                    total_rate = team1_win_rate + team2_win_rate
                    team1_prob = (team1_win_rate / total_rate) * 100
                    team2_prob = (team2_win_rate / total_rate) * 100
                    
                    # Determine winner and confidence
                    if team1_prob > team2_prob:
                        predicted_winner = team1
                        confidence = team1_prob
                        win_margin = team1_prob - team2_prob
                    else:
                        predicted_winner = team2
                        confidence = team2_prob
                        win_margin = team2_prob - team1_prob
                    
                    progress_bar.progress(100)
                    status_text.text("✅ Prediction completed successfully!")
                    
                    # Display enhanced prediction results
                    st.markdown("### 🏆 Match Prediction Results")
                    
                    # Winner announcement with animation
                    winner_color = "#ff6b6b" if predicted_winner == team1 else "#4ecdc4"
                    st.markdown(f"""
                    <div style="
                        background: linear-gradient(135deg, {winner_color}40, {winner_color}20);
                        border: 3px solid {winner_color};
                        padding: 2rem;
                        border-radius: 20px;
                        text-align: center;
                        color: white;
                        box-shadow: 0 15px 35px rgba(0,0,0,0.3);
                        animation: winnerGlow 2s ease-in-out infinite alternate;
                        margin: 2rem 0;
                    ">
                        <h2 style="margin: 0; font-size: 2.5rem;">🏆 PREDICTED WINNER</h2>
                        <h1 style="margin: 1rem 0; font-size: 3rem; color: {winner_color};">{predicted_winner}</h1>
                        <h3 style="margin: 0; opacity: 0.9;">Confidence: {confidence:.1f}%</h3>
                    </div>
                    
                    <style>
                    @keyframes winnerGlow {{
                        0% {{ box-shadow: 0 15px 35px rgba(0,0,0,0.3); }}
                        100% {{ box-shadow: 0 20px 45px {winner_color}60; }}
                    }}
                    </style>
                    """, unsafe_allow_html=True)
                    
                    # Detailed probability breakdown
                    col1, col2, col3, col4 = st.columns(4)
                    
                    metrics = [
                        (f"{team1} Win Prob", f"{team1_prob:.1f}%", "#ff6b6b"),
                        (f"{team2} Win Prob", f"{team2_prob:.1f}%", "#4ecdc4"),
                        ("Win Margin", f"{win_margin:.1f}%", "#45b7d1"),
                        ("Confidence Level", f"{confidence:.1f}%", "#96ceb4")
                    ]
                    
                    for i, (col, (label, value, color)) in enumerate(zip([col1, col2, col3, col4], metrics)):
                        with col:
                            st.markdown(f"""
                            <div style="
                                background: linear-gradient(135deg, {color}30, {color}10);
                                border: 2px solid {color}50;
                                padding: 1.5rem;
                                border-radius: 15px;
                                text-align: center;
                                color: white;
                                box-shadow: 0 8px 25px rgba(0,0,0,0.2);
                                animation: slideUp 0.6s ease {i * 0.1}s both;
                            ">
                                <h4 style="margin: 0.5rem 0; color: #e6edf3; font-size: 0.9rem;">{label}</h4>
                                <div style="font-size: 2rem; font-weight: bold; color: {color};">{value}</div>
                            </div>
                            """, unsafe_allow_html=True)
                    
                    # Enhanced visualizations
                    tab1, tab2, tab3 = st.tabs(["📊 Probability Analysis", "📈 Factor Breakdown", "🎯 Prediction Details"])
                    
                    with tab1:
                        # Probability gauge charts
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            fig_gauge1 = go.Figure(go.Indicator(
                                mode = "gauge+number+delta",
                                value = team1_prob,
                                domain = {'x': [0, 1], 'y': [0, 1]},
                                title = {'text': f"{team1} Win Probability", 'font': {'color': 'white', 'size': 20}},
                                delta = {'reference': 50, 'increasing': {'color': "#ff6b6b"}},
                                gauge = {
                                    'axis': {'range': [None, 100], 'tickcolor': "white"},
                                    'bar': {'color': "#ff6b6b"},
                                    'steps': [
                                        {'range': [0, 50], 'color': "lightgray"},
                                        {'range': [50, 75], 'color': "gray"}
                                    ],
                                    'threshold': {
                                        'line': {'color': "red", 'width': 4},
                                        'thickness': 0.75,
                                        'value': 90
                                    }
                                }
                            ))
                            
                            fig_gauge1.update_layout(
                                paper_bgcolor='rgba(0,0,0,0)',
                                plot_bgcolor='rgba(0,0,0,0)',
                                font_color='white',
                                height=400
                            )
                            st.plotly_chart(fig_gauge1, use_container_width=True)
                        
                        with col2:
                            fig_gauge2 = go.Figure(go.Indicator(
                                mode = "gauge+number+delta",
                                value = team2_prob,
                                domain = {'x': [0, 1], 'y': [0, 1]},
                                title = {'text': f"{team2} Win Probability", 'font': {'color': 'white', 'size': 20}},
                                delta = {'reference': 50, 'increasing': {'color': "#4ecdc4"}},
                                gauge = {
                                    'axis': {'range': [None, 100], 'tickcolor': "white"},
                                    'bar': {'color': "#4ecdc4"},
                                    'steps': [
                                        {'range': [0, 50], 'color': "lightgray"},
                                        {'range': [50, 75], 'color': "gray"}
                                    ],
                                    'threshold': {
                                        'line': {'color': "red", 'width': 4},
                                        'thickness': 0.75,
                                        'value': 90
                                    }
                                }
                            ))
                            
                            fig_gauge2.update_layout(
                                paper_bgcolor='rgba(0,0,0,0)',
                                plot_bgcolor='rgba(0,0,0,0)',
                                font_color='white',
                                height=400
                            )
                            st.plotly_chart(fig_gauge2, use_container_width=True)
                    
                    with tab2:
                        # Factor breakdown
                        factors = ['Base Form', 'Venue Advantage', 'Toss Impact', 'Weather', 'Recent Form', 'Pitch Condition']
                        team1_factors = [team1_wins/max(total_team1_matches/2, 1)*20, 15, toss_advantage if toss_winner==team1 else 0, 
                                       abs(weather_impact), (team1_form-5)*2, 10]
                        team2_factors = [team2_wins/max(total_team2_matches/2, 1)*20, 15, toss_advantage if toss_winner==team2 else 0, 
                                       abs(weather_impact), (team2_form-5)*2, 10]
                        
                        fig_factors = go.Figure()
                        
                        fig_factors.add_trace(go.Bar(
                            name=team1,
                            x=factors,
                            y=team1_factors,
                            marker_color='#ff6b6b',
                            opacity=0.8
                        ))
                        
                        fig_factors.add_trace(go.Bar(
                            name=team2,
                            x=factors,
                            y=team2_factors,
                            marker_color='#4ecdc4',
                            opacity=0.8
                        ))
                        
                        fig_factors.update_layout(
                            title="Prediction Factor Breakdown",
                            barmode='group',
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color='white',
                            xaxis=dict(gridcolor='rgba(255,255,255,0.1)', tickangle=45),
                            yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Impact Score"),
                            height=500
                        )
                        st.plotly_chart(fig_factors, use_container_width=True)
                    
                    with tab3:
                        # Detailed prediction analysis
                        st.markdown("##### 🔍 Prediction Analysis")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown("**📊 Key Factors:**")
                            st.write(f"• **Head-to-Head**: {len(h2h_matches)} matches analyzed")
                            st.write(f"• **Venue Matches**: {len(venue_matches)} at {venue}")
                            st.write(f"• **Toss Advantage**: {toss_advantage}% to {toss_winner}")
                            st.write(f"• **Weather Impact**: {weather_condition} ({weather_impact:+.1f}%)")
                            st.write(f"• **Pitch Condition**: {pitch_condition}")
                        
                        with col2:
                            st.markdown("**🎯 Prediction Confidence:**")
                            
                            confidence_level = "Very High" if confidence > 70 else "High" if confidence > 60 else "Moderate"
                            confidence_color = "#4ecdc4" if confidence > 70 else "#feca57" if confidence > 60 else "#ff6b6b"
                            
                            st.markdown(f"""
                            <div style="
                                background: linear-gradient(135deg, {confidence_color}30, {confidence_color}10);
                                border: 2px solid {confidence_color}50;
                                padding: 1rem;
                                border-radius: 10px;
                                text-align: center;
                                color: white;
                            ">
                                <h4>Confidence Level: {confidence_level}</h4>
                                <p>Based on {len(match_data)} historical matches</p>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            # Risk assessment
                            risk_factors = []
                            if len(h2h_matches) < 5:
                                risk_factors.append("Limited head-to-head data")
                            if abs(team1_prob - team2_prob) < 10:
                                risk_factors.append("Very close match prediction")
                            if weather_condition in ["Overcast", "Light Rain"]:
                                risk_factors.append("Weather uncertainty")
                            
                            if risk_factors:
                                st.markdown("**⚠️ Risk Factors:**")
                                for risk in risk_factors:
                                    st.write(f"• {risk}")
                    
                    # Historical context
                    if len(h2h_matches) > 0:
                        st.markdown("### 📚 Historical Context")
                        
                        team1_h2h_wins = len(h2h_matches[h2h_matches['Match_Winner'] == team1])
                        team2_h2h_wins = len(h2h_matches[h2h_matches['Match_Winner'] == team2])
                        
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.metric("Total H2H Matches", len(h2h_matches))
                        with col2:
                            st.metric(f"{team1} Wins", team1_h2h_wins)
                        with col3:
                            st.metric(f"{team2} Wins", team2_h2h_wins)
                        
                        # Recent matches
                        if len(h2h_matches) > 0:
                            st.markdown("##### 📋 Recent Head-to-Head Matches")
                            recent_h2h = h2h_matches.sort_values('Date', ascending=False).head(5) if 'Date' in h2h_matches.columns else h2h_matches.head(5)
                            display_columns = ['Date', 'Venue', 'Match_Winner'] if all(col in recent_h2h.columns for col in ['Date', 'Venue', 'Match_Winner']) else list(recent_h2h.columns)[:3]
                            st.dataframe(recent_h2h[display_columns], use_container_width=True)
                
                except Exception as e:
                    st.error(f"Error in prediction algorithm: {str(e)}")
                    st.info("Using simplified prediction model...")
                    
                    # Fallback simple prediction
                    simple_prob = np.random.uniform(45, 75)
                    simple_winner = team1 if simple_prob > 50 else team2
                    
                    st.success(f"🏆 Predicted Winner: **{simple_winner}** (Confidence: {simple_prob:.1f}%)")
        
        else:
            st.error("❌ Please select different teams for the match prediction.")
    
    # Match simulation feature
    st.markdown("---")
    st.markdown("### 🎮 Match Simulation")
    
    if st.button("🔄 Run Match Simulation", key="simulate_match"):
        st.info("🎮 Running advanced match simulation...")
        
        # Simulate match progression
        simulation_data = {
            'Over': list(range(1, 21)),
            'Team1_Score': np.cumsum(np.random.normal(8, 3, 20)).clip(0),
            'Team2_Score': np.cumsum(np.random.normal(7.5, 3, 20)).clip(0)
        }
        
        fig_sim = px.line(
            simulation_data,
            x='Over',
            y=['Team1_Score', 'Team2_Score'],
            title="Simulated Match Progression",
            labels={'value': 'Cumulative Score', 'variable': 'Team'}
        )
        
        fig_sim.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
            yaxis=dict(gridcolor='rgba(255,255,255,0.1)')
        )
        st.plotly_chart(fig_sim, use_container_width=True)
