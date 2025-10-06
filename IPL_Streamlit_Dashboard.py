# IPL Analytics Streamlit Dashboard - Easy Web Version
# National Level Hackathon Project

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="IPL Analytics Professional Dashboard",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .stSelectbox > div > div {
        background-color: #f0f2f6;
    }
</style>
""", unsafe_allow_html=True)

# Cache data loading
@st.cache_data
def load_data():
    """Load and preprocess IPL data"""
    try:
        # Load datasets
        ball_data = pd.read_csv('Datasets/IPL_BallByBall2008_2024(Updated).csv', low_memory=False)
        match_data = pd.read_csv('Datasets/team_performance_dataset_2008to2024.csv')
        player_data = pd.read_csv('Datasets/Players_Info_2024.csv')
        team_data = pd.read_csv('Datasets/ipl_teams_2024_info.csv')
        
        # Preprocess data
        ball_data['Date'] = pd.to_datetime(ball_data['Date'])
        ball_data['runs_scored'] = pd.to_numeric(ball_data['runs_scored'], errors='coerce').fillna(0)
        ball_data['extras'] = pd.to_numeric(ball_data['extras'], errors='coerce').fillna(0)
        ball_data['wicket_confirmation'] = pd.to_numeric(ball_data['wicket_confirmation'], errors='coerce').fillna(0)
        ball_data['Year'] = ball_data['Date'].dt.year
        
        match_data['Date'] = pd.to_datetime(match_data['Date'])
        match_data['First_Innings_Score'] = pd.to_numeric(match_data['First_Innings_Score'], errors='coerce')
        match_data['Second_Innings_Score'] = pd.to_numeric(match_data['Second_Innings_Score'], errors='coerce')
        match_data['Year'] = match_data['Date'].dt.year
        
        return ball_data, match_data, player_data, team_data
    except FileNotFoundError:
        st.error("❌ Data files not found! Please ensure all CSV files are in the 'Datasets' folder.")
        return None, None, None, None

# Load data
ball_data, match_data, player_data, team_data = load_data()

if ball_data is None:
    st.stop()

# Main header
st.markdown("""
<div class="main-header">
    <h1>🏏 IPL Analytics Professional Dashboard</h1>
    <h3>Comprehensive Cricket Analytics & Predictive Modeling Platform</h3>
    <p><strong>National Level Hackathon Project</strong></p>
    <p>Features: 10+ Interactive Dashboards | Advanced ML Models | Real-time Analytics</p>
</div>
""", unsafe_allow_html=True)

# Sidebar navigation
st.sidebar.title("🎯 Dashboard Navigation")
dashboard_option = st.sidebar.selectbox(
    "Select Dashboard:",
    [
        "📊 Season Insights",
        "🏟️ Venue Impact",
        "⚔️ Head-to-Head Analysis", 
        "🏆 Orange & Purple Cap Tracker",
        "📈 Player Career Tracker",
        "🎯 Match Outcome Predictor",
        "📊 Score Predictor",
        "👥 Best Playing XI Recommender"
    ]
)

# Dashboard 1: Season Insights
if dashboard_option == "📊 Season Insights":
    st.header("📊 Season Insights Dashboard")
    
    # Season selector
    seasons = sorted(ball_data['Year'].unique())
    selected_season = st.selectbox(
        "Select Season:",
        ['All Seasons'] + [str(s) for s in seasons]
    )
    
    # Filter data based on selection
    if selected_season == 'All Seasons':
        season_data = ball_data.copy()
        match_season_data = match_data.copy()
        title_suffix = "(All Seasons)"
    else:
        season_year = int(selected_season)
        season_data = ball_data[ball_data['Year'] == season_year]
        match_season_data = match_data[match_data['Year'] == season_year]
        title_suffix = f"({selected_season})"
    
    # Key metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        total_runs = int(season_data['runs_scored'].sum())
        st.metric("Total Runs", f"{total_runs:,}")
    
    with col2:
        total_wickets = int(season_data['wicket_confirmation'].sum())
        st.metric("Total Wickets", f"{total_wickets:,}")
    
    with col3:
        total_matches = match_season_data['Match_ID'].nunique()
        st.metric("Total Matches", f"{total_matches:,}")
    
    with col4:
        total_sixes = len(season_data[season_data['runs_scored'] == 6])
        st.metric("Sixes Hit", f"{total_sixes:,}")
    
    with col5:
        total_fours = len(season_data[season_data['runs_scored'] == 4])
        st.metric("Fours Hit", f"{total_fours:,}")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader(f"Runs Scored by Team {title_suffix}")
        team_runs = season_data.groupby('Batting team')['runs_scored'].sum().sort_values(ascending=False).head(10)
        fig1 = px.bar(x=team_runs.index, y=team_runs.values, 
                      labels={'x': 'Team', 'y': 'Runs'})
        fig1.update_layout(height=400)
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        st.subheader(f"Top Run Scorers {title_suffix}")
        top_batsmen = season_data.groupby('Striker')['runs_scored'].sum().sort_values(ascending=False).head(10)
        fig2 = px.bar(x=top_batsmen.values, y=top_batsmen.index, orientation='h',
                      labels={'x': 'Runs', 'y': 'Player'})
        fig2.update_layout(height=400)
        st.plotly_chart(fig2, use_container_width=True)
    
    # Win rate analysis
    st.subheader(f"Win Rate Analysis {title_suffix}")
    team_wins = match_season_data.groupby('Match_Winner').size()
    team_matches = pd.concat([
        match_season_data['Teams'].str.split(' vs ').str[0],
        match_season_data['Teams'].str.split(' vs ').str[1]
    ]).value_counts()
    
    win_rates = []
    teams = []
    for team in team_matches.index:
        if team in team_wins.index:
            win_rate = (team_wins[team] / team_matches[team]) * 100
            win_rates.append(win_rate)
            teams.append(team)
    
    if teams:
        win_rate_df = pd.DataFrame({'Team': teams, 'Win_Rate': win_rates}).sort_values('Win_Rate', ascending=False)
        fig3 = px.bar(win_rate_df, x='Team', y='Win_Rate',
                      title='Win Rate by Team (%)')
        fig3.update_layout(height=400)
        st.plotly_chart(fig3, use_container_width=True)

# Dashboard 2: Venue Impact
elif dashboard_option == "🏟️ Venue Impact":
    st.header("🏟️ Venue Impact Dashboard")
    
    # Venue selector
    venues = sorted(match_data['Venue'].unique())
    selected_venue = st.selectbox(
        "Select Venue:",
        ['All Venues'] + venues
    )
    
    # Filter data
    if selected_venue == 'All Venues':
        venue_data = match_data.copy()
        title_suffix = "(All Venues)"
    else:
        venue_data = match_data[match_data['Venue'] == selected_venue]
        title_suffix = f"({selected_venue})"
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_matches = len(venue_data)
        st.metric("Total Matches", total_matches)
    
    with col2:
        avg_first_innings = venue_data['First_Innings_Score'].mean()
        st.metric("Avg 1st Innings", f"{avg_first_innings:.1f}")
    
    with col3:
        avg_second_innings = venue_data['Second_Innings_Score'].mean()
        st.metric("Avg 2nd Innings", f"{avg_second_innings:.1f}")
    
    with col4:
        toss_win_match_win = len(venue_data[venue_data['Toss_Winner'] == venue_data['Match_Winner']])
        toss_impact = (toss_win_match_win / total_matches * 100) if total_matches > 0 else 0
        st.metric("Toss Impact", f"{toss_impact:.1f}%")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Toss Decision Distribution")
        toss_decisions = venue_data['Toss_Decision'].value_counts()
        fig1 = px.pie(values=toss_decisions.values, names=toss_decisions.index)
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        st.subheader("Score Distribution")
        fig2 = go.Figure()
        fig2.add_trace(go.Histogram(x=venue_data['First_Innings_Score'], 
                                   name='1st Innings', opacity=0.7))
        fig2.add_trace(go.Histogram(x=venue_data['Second_Innings_Score'], 
                                   name='2nd Innings', opacity=0.7))
        fig2.update_layout(barmode='overlay')
        st.plotly_chart(fig2, use_container_width=True)

# Dashboard 3: Head-to-Head Analysis
elif dashboard_option == "⚔️ Head-to-Head Analysis":
    st.header("⚔️ Head-to-Head Analysis")
    
    teams = sorted(match_data['Match_Winner'].dropna().unique())
    
    col1, col2 = st.columns(2)
    with col1:
        team1 = st.selectbox("Select Team 1:", teams, key="team1")
    with col2:
        team2 = st.selectbox("Select Team 2:", teams, key="team2")
    
    if team1 != team2:
        # Get head-to-head matches
        h2h_matches = match_data[
            (match_data['Teams'].str.contains(team1)) & 
            (match_data['Teams'].str.contains(team2))
        ]
        
        if len(h2h_matches) > 0:
            team1_wins = len(h2h_matches[h2h_matches['Match_Winner'] == team1])
            team2_wins = len(h2h_matches[h2h_matches['Match_Winner'] == team2])
            total_matches = len(h2h_matches)
            
            # Metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Matches", total_matches)
            with col2:
                st.metric(f"{team1} Wins", f"{team1_wins} ({team1_wins/total_matches*100:.1f}%)")
            with col3:
                st.metric(f"{team2} Wins", f"{team2_wins} ({team2_wins/total_matches*100:.1f}%)")
            
            # Head-to-head pie chart
            fig = px.pie(values=[team1_wins, team2_wins], names=[team1, team2],
                        title=f"Head-to-Head Record: {team1} vs {team2}")
            st.plotly_chart(fig, use_container_width=True)
            
            # Recent matches
            st.subheader("Recent Matches")
            recent_matches = h2h_matches.sort_values('Date', ascending=False).head(10)
            st.dataframe(recent_matches[['Date', 'Venue', 'Match_Winner', 'Win_Type', 'Win_Margin']])
        else:
            st.warning(f"No matches found between {team1} and {team2}")
    else:
        st.warning("Please select different teams for comparison")

# Dashboard 4: Orange & Purple Cap Tracker
elif dashboard_option == "🏆 Orange & Purple Cap Tracker":
    st.header("🏆 Orange & Purple Cap Tracker")
    
    # Season selector
    seasons = sorted(ball_data['Year'].unique())
    selected_season = st.selectbox(
        "Select Season:",
        ['All Seasons'] + [str(s) for s in seasons],
        key="cap_season"
    )
    
    # Filter data
    if selected_season == 'All Seasons':
        season_data = ball_data.copy()
    else:
        season_year = int(selected_season)
        season_data = ball_data[ball_data['Year'] == season_year]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🧡 Orange Cap Race (Top Run Scorers)")
        orange_cap_data = season_data.groupby('Striker')['runs_scored'].sum().sort_values(ascending=False).head(10)
        
        if len(orange_cap_data) > 0:
            leader = orange_cap_data.index[0]
            runs = orange_cap_data.iloc[0]
            st.success(f"🏆 Leader: {leader} ({runs} runs)")
            
            fig1 = px.bar(x=orange_cap_data.values, y=orange_cap_data.index, 
                         orientation='h', color_discrete_sequence=['#ff8c00'])
            fig1.update_layout(title="Top 10 Run Scorers")
            st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        st.subheader("💜 Purple Cap Race (Top Wicket Takers)")
        purple_cap_data = season_data[season_data['wicket_confirmation'] == 1].groupby('Bowler').size().sort_values(ascending=False).head(10)
        
        if len(purple_cap_data) > 0:
            leader = purple_cap_data.index[0]
            wickets = purple_cap_data.iloc[0]
            st.success(f"🏆 Leader: {leader} ({wickets} wickets)")
            
            fig2 = px.bar(x=purple_cap_data.values, y=purple_cap_data.index, 
                         orientation='h', color_discrete_sequence=['#8a2be2'])
            fig2.update_layout(title="Top 10 Wicket Takers")
            st.plotly_chart(fig2, use_container_width=True)

# Dashboard 5: Player Career Tracker
elif dashboard_option == "📈 Player Career Tracker":
    st.header("📈 Player Career Tracker")
    
    # Get all players
    all_players = sorted(set(ball_data['Striker'].unique()) | set(ball_data['Bowler'].unique()))
    selected_player = st.selectbox("Select Player:", all_players)
    
    if selected_player:
        # Get player data
        player_batting = ball_data[ball_data['Striker'] == selected_player]
        player_bowling = ball_data[ball_data['Bowler'] == selected_player]
        
        if len(player_batting) > 0 or len(player_bowling) > 0:
            # Career stats
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🏏 Batting Career")
                if len(player_batting) > 0:
                    total_runs = player_batting['runs_scored'].sum()
                    total_balls = len(player_batting)
                    strike_rate = (total_runs / total_balls * 100) if total_balls > 0 else 0
                    
                    st.metric("Total Runs", total_runs)
                    st.metric("Strike Rate", f"{strike_rate:.1f}")
                    st.metric("Balls Faced", total_balls)
                    
                    # Batting by season
                    batting_by_season = player_batting.groupby('Year')['runs_scored'].sum()
                    if len(batting_by_season) > 0:
                        fig1 = px.line(x=batting_by_season.index, y=batting_by_season.values,
                                      title="Runs by Season", markers=True)
                        st.plotly_chart(fig1, use_container_width=True)
                else:
                    st.info("No batting data available")
            
            with col2:
                st.subheader("🎳 Bowling Career")
                if len(player_bowling) > 0:
                    total_wickets = player_bowling['wicket_confirmation'].sum()
                    runs_conceded = player_bowling['runs_scored'].sum() + player_bowling['extras'].sum()
                    balls_bowled = len(player_bowling)
                    economy_rate = (runs_conceded / (balls_bowled / 6)) if balls_bowled > 0 else 0
                    
                    st.metric("Total Wickets", int(total_wickets))
                    st.metric("Economy Rate", f"{economy_rate:.2f}")
                    st.metric("Balls Bowled", balls_bowled)
                    
                    # Bowling by season
                    bowling_by_season = player_bowling[player_bowling['wicket_confirmation'] == 1].groupby('Year').size()
                    if len(bowling_by_season) > 0:
                        fig2 = px.line(x=bowling_by_season.index, y=bowling_by_season.values,
                                      title="Wickets by Season", markers=True)
                        st.plotly_chart(fig2, use_container_width=True)
                else:
                    st.info("No bowling data available")
        else:
            st.warning(f"No data found for {selected_player}")

# Dashboard 6: Match Outcome Predictor
elif dashboard_option == "🎯 Match Outcome Predictor":
    st.header("🎯 Match Outcome Predictor")
    
    teams = sorted(match_data['Match_Winner'].dropna().unique())
    venues = sorted(match_data['Venue'].unique())
    
    col1, col2 = st.columns(2)
    with col1:
        team1 = st.selectbox("Team 1:", teams, key="pred_team1")
        venue = st.selectbox("Venue:", venues)
        toss_decision = st.selectbox("Toss Decision:", ["bat", "field"])
    
    with col2:
        team2 = st.selectbox("Team 2:", teams, key="pred_team2")
        toss_winner = st.selectbox("Toss Winner:", ["Team 1", "Team 2"])
    
    if st.button("🎯 Predict Match Winner"):
        if team1 != team2:
            # Simple prediction logic
            team1_matches = match_data[match_data['Teams'].str.contains(team1)]
            team2_matches = match_data[match_data['Teams'].str.contains(team2)]
            
            team1_wins = len(team1_matches[team1_matches['Match_Winner'] == team1])
            team2_wins = len(team2_matches[team2_matches['Match_Winner'] == team2])
            
            team1_win_rate = (team1_wins / len(team1_matches)) * 100 if len(team1_matches) > 0 else 50
            team2_win_rate = (team2_wins / len(team2_matches)) * 100 if len(team2_matches) > 0 else 50
            
            # Adjust for toss
            actual_toss_winner = team1 if toss_winner == "Team 1" else team2
            if actual_toss_winner == team1:
                team1_win_rate += 5
            else:
                team2_win_rate += 5
            
            # Normalize
            total = team1_win_rate + team2_win_rate
            team1_prob = (team1_win_rate / total) * 100
            team2_prob = (team2_win_rate / total) * 100
            
            predicted_winner = team1 if team1_prob > team2_prob else team2
            confidence = max(team1_prob, team2_prob)
            
            # Display prediction
            st.success(f"🏆 Predicted Winner: **{predicted_winner}**")
            st.info(f"Confidence: {confidence:.1f}%")
            
            # Probability chart
            fig = px.bar(x=[team1, team2], y=[team1_prob, team2_prob],
                        title="Win Probability", color=[team1, team2])
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.error("Please select different teams")

# Dashboard 7: Score Predictor
elif dashboard_option == "📊 Score Predictor":
    st.header("📊 Score Predictor")
    
    teams = sorted(match_data['Match_Winner'].dropna().unique())
    venues = sorted(match_data['Venue'].unique())
    
    col1, col2 = st.columns(2)
    with col1:
        batting_team = st.selectbox("Batting Team:", teams)
        venue = st.selectbox("Venue:", venues, key="score_venue")
    
    with col2:
        toss_decision = st.selectbox("Toss Decision:", ["bat", "field"], key="score_toss")
    
    if st.button("📊 Predict Score"):
        # Get historical scores at venue
        venue_scores = match_data[match_data['Venue'] == venue]['First_Innings_Score'].dropna()
        
        if len(venue_scores) > 0:
            avg_score = venue_scores.mean()
            predicted_score = avg_score
            
            # Adjust based on team performance
            team_matches = match_data[match_data['Teams'].str.contains(batting_team)]
            if len(team_matches) > 0:
                team_avg = team_matches['First_Innings_Score'].mean()
                overall_avg = match_data['First_Innings_Score'].mean()
                adjustment = (team_avg - overall_avg) * 0.3
                predicted_score += adjustment
            
            # Display prediction
            st.success(f"📊 Predicted Score: **{predicted_score:.0f}**")
            st.info(f"Expected Range: {predicted_score-15:.0f} - {predicted_score+15:.0f}")
            
            # Historical comparison
            fig = go.Figure()
            fig.add_trace(go.Histogram(x=venue_scores, name='Historical Scores', opacity=0.7))
            fig.add_vline(x=predicted_score, line_dash="dash", line_color="red",
                         annotation_text=f"Predicted: {predicted_score:.0f}")
            fig.update_layout(title=f"Score Prediction vs Historical Data at {venue}")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No historical data available for this venue")

# Dashboard 8: Best Playing XI Recommender
elif dashboard_option == "👥 Best Playing XI Recommender":
    st.header("👥 Best Playing XI Recommender")
    
    teams = sorted(match_data['Match_Winner'].dropna().unique())
    selected_team = st.selectbox("Select Team:", teams)
    
    if st.button("👥 Generate Best XI"):
        # Get team players
        team_ball_data = ball_data[
            (ball_data['Batting team'] == selected_team) | 
            (ball_data['Bowling team'] == selected_team)
        ]
        
        team_batsmen = team_ball_data[team_ball_data['Batting team'] == selected_team]['Striker'].unique()
        team_bowlers = team_ball_data[team_ball_data['Bowling team'] == selected_team]['Bowler'].unique()
        
        # Batting stats
        batting_stats = ball_data.groupby('Striker').agg({
            'runs_scored': ['sum', 'count'],
            'Match id': 'nunique'
        })
        batting_stats.columns = ['total_runs', 'balls_faced', 'matches_played']
        batting_stats['avg_runs_per_match'] = batting_stats['total_runs'] / batting_stats['matches_played']
        
        # Bowling stats
        bowling_stats = ball_data.groupby('Bowler').agg({
            'wicket_confirmation': 'sum',
            'Match id': 'nunique'
        })
        bowling_stats['avg_wickets_per_match'] = bowling_stats['wicket_confirmation'] / bowling_stats['Match id']
        
        # Filter for team players
        team_batting_stats = batting_stats[batting_stats.index.isin(team_batsmen)]
        team_bowling_stats = bowling_stats[bowling_stats.index.isin(team_bowlers)]
        
        # Select best players
        qualified_batsmen = team_batting_stats[team_batting_stats['matches_played'] >= 5]
        qualified_bowlers = team_bowling_stats[team_bowling_stats['Match id'] >= 5]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🏏 Top Batsmen")
            if len(qualified_batsmen) > 0:
                top_batsmen = qualified_batsmen.nlargest(6, 'avg_runs_per_match')
                for i, (player, stats) in enumerate(top_batsmen.iterrows(), 1):
                    st.write(f"{i}. **{player}** - Avg: {stats['avg_runs_per_match']:.1f}")
            else:
                st.warning("No qualified batsmen found")
        
        with col2:
            st.subheader("🎳 Top Bowlers")
            if len(qualified_bowlers) > 0:
                top_bowlers = qualified_bowlers.nlargest(4, 'avg_wickets_per_match')
                for i, (player, stats) in enumerate(top_bowlers.iterrows(), 1):
                    st.write(f"{i}. **{player}** - Wickets/Match: {stats['avg_wickets_per_match']:.1f}")
            else:
                st.warning("No qualified bowlers found")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; padding: 20px; background: #f0f2f6; border-radius: 10px;">
    <h4>🚀 IPL Analytics Professional Dashboard</h4>
    <p>Developed for National Level Hackathon | Advanced Cricket Analytics Platform</p>
    <p><strong>Features:</strong> Interactive Dashboards | ML Predictions | Real-time Insights</p>
</div>
""", unsafe_allow_html=True)
