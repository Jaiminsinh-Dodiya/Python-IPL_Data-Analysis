# IPL Analytics Enhanced Web Dashboard - Modern UI with Flask
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.offline as pyo
from flask import Flask, render_template, request, jsonify, url_for
import json
import warnings
warnings.filterwarnings('ignore')

# Initialize Flask app
app = Flask(__name__)

# Global variables for data
ball_data = None
match_data = None
player_data = None
team_data = None

def load_data():
    """Load all IPL datasets"""
    global ball_data, match_data, player_data, team_data
    
    print("📥 Loading IPL Datasets...")
    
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
    
    print("✅ Data loaded and preprocessed successfully!")

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('modern_dashboard.html')

@app.route('/api/get_options')
def get_options():
    """Get dropdown options for the dashboard"""
    seasons = sorted(ball_data['Year'].unique())
    venues = sorted(match_data['Venue'].unique())
    teams = sorted(match_data['Match_Winner'].dropna().unique())
    players = sorted(set(ball_data['Striker'].unique()) | set(ball_data['Bowler'].unique()))
    
    return jsonify({
        'seasons': ['All Seasons'] + [str(s) for s in seasons],
        'venues': ['All Venues'] + venues,
        'teams': teams,
        'players': players[:100]  # Limit for performance
    })

@app.route('/api/season_insights')
def season_insights():
    """API endpoint for season insights"""
    season = request.args.get('season', 'All Seasons')
    
    if season == 'All Seasons':
        season_data = ball_data.copy()
        match_season_data = match_data.copy()
    else:
        season_year = int(season)
        season_data = ball_data[ball_data['Year'] == season_year]
        match_season_data = match_data[match_data['Year'] == season_year]
    
    # Calculate metrics
    total_runs = int(season_data['runs_scored'].sum())
    total_wickets = int(season_data['wicket_confirmation'].sum())
    total_matches = match_season_data['Match_ID'].nunique()
    total_sixes = len(season_data[season_data['runs_scored'] == 6])
    total_fours = len(season_data[season_data['runs_scored'] == 4])
    
    # Team runs
    team_runs = season_data.groupby('Batting team')['runs_scored'].sum().sort_values(ascending=False).head(10)
    
    # Top performers
    top_batsmen = season_data.groupby('Striker')['runs_scored'].sum().sort_values(ascending=False).head(10)
    top_bowlers = season_data[season_data['wicket_confirmation'] == 1].groupby('Bowler').size().sort_values(ascending=False).head(10)
    
    return jsonify({
        'metrics': {
            'total_runs': total_runs,
            'total_wickets': total_wickets,
            'total_matches': total_matches,
            'total_sixes': total_sixes,
            'total_fours': total_fours
        },
        'team_runs': {
            'teams': team_runs.index.tolist(),
            'runs': team_runs.values.tolist()
        },
        'top_batsmen': {
            'players': top_batsmen.index.tolist(),
            'runs': top_batsmen.values.tolist()
        },
        'top_bowlers': {
            'players': top_bowlers.index.tolist(),
            'wickets': top_bowlers.values.tolist()
        }
    })

@app.route('/api/venue_impact')
def venue_impact():
    """API endpoint for venue impact analysis"""
    venue = request.args.get('venue', 'All Venues')
    
    if venue == 'All Venues':
        venue_data = match_data.copy()
    else:
        venue_data = match_data[match_data['Venue'] == venue]
    
    # Calculate venue statistics
    total_matches = len(venue_data)
    avg_first_innings = venue_data['First_Innings_Score'].mean()
    avg_second_innings = venue_data['Second_Innings_Score'].mean()
    
    # Toss impact
    toss_win_match_win = len(venue_data[venue_data['Toss_Winner'] == venue_data['Match_Winner']])
    toss_impact = (toss_win_match_win / total_matches * 100) if total_matches > 0 else 0
    
    # Toss decisions
    toss_decisions = venue_data['Toss_Decision'].value_counts()
    
    return jsonify({
        'metrics': {
            'total_matches': total_matches,
            'avg_first_innings': round(avg_first_innings, 1),
            'avg_second_innings': round(avg_second_innings, 1),
            'toss_impact': round(toss_impact, 1)
        },
        'toss_decisions': {
            'labels': toss_decisions.index.tolist(),
            'values': toss_decisions.values.tolist()
        }
    })

@app.route('/api/orange_purple_cap')
def orange_purple_cap():
    """API endpoint for Orange & Purple Cap tracker"""
    season = request.args.get('season', 'All Seasons')
    
    if season == 'All Seasons':
        season_data = ball_data.copy()
    else:
        season_year = int(season)
        season_data = ball_data[ball_data['Year'] == season_year]
    
    # Orange Cap (Top Run Scorers)
    orange_cap_data = season_data.groupby('Striker')['runs_scored'].sum().sort_values(ascending=False).head(10)
    
    # Purple Cap (Top Wicket Takers)
    purple_cap_data = season_data[season_data['wicket_confirmation'] == 1].groupby('Bowler').size().sort_values(ascending=False).head(10)
    
    # Current leaders
    orange_leader = orange_cap_data.index[0] if len(orange_cap_data) > 0 else "N/A"
    orange_runs = orange_cap_data.iloc[0] if len(orange_cap_data) > 0 else 0
    purple_leader = purple_cap_data.index[0] if len(purple_cap_data) > 0 else "N/A"
    purple_wickets = purple_cap_data.iloc[0] if len(purple_cap_data) > 0 else 0
    
    return jsonify({
        'leaders': {
            'orange_leader': orange_leader,
            'orange_runs': int(orange_runs),
            'purple_leader': purple_leader,
            'purple_wickets': int(purple_wickets)
        },
        'orange_cap': {
            'players': orange_cap_data.index.tolist(),
            'runs': orange_cap_data.values.tolist()
        },
        'purple_cap': {
            'players': purple_cap_data.index.tolist(),
            'wickets': purple_cap_data.values.tolist()
        }
    })

@app.route('/api/player_career')
def player_career():
    """API endpoint for player career analysis"""
    player_name = request.args.get('player')
    
    if not player_name:
        return jsonify({'error': 'Player name required'})
    
    # Get player's career data
    player_batting = ball_data[ball_data['Striker'] == player_name]
    player_bowling = ball_data[ball_data['Bowler'] == player_name]
    
    if len(player_batting) == 0 and len(player_bowling) == 0:
        return jsonify({'error': 'No data found for player'})
    
    # Career statistics by season
    batting_by_season = player_batting.groupby('Year')['runs_scored'].sum()
    bowling_by_season = player_bowling[player_bowling['wicket_confirmation'] == 1].groupby('Year').size()
    
    # Overall career stats
    total_runs = player_batting['runs_scored'].sum()
    total_balls_faced = len(player_batting)
    strike_rate = (total_runs / total_balls_faced * 100) if total_balls_faced > 0 else 0
    
    total_wickets = player_bowling['wicket_confirmation'].sum()
    runs_conceded = player_bowling['runs_scored'].sum() + player_bowling['extras'].sum()
    balls_bowled = len(player_bowling)
    economy_rate = (runs_conceded / (balls_bowled / 6)) if balls_bowled > 0 else 0
    
    return jsonify({
        'career_stats': {
            'batting': {
                'total_runs': int(total_runs),
                'strike_rate': round(strike_rate, 1),
                'balls_faced': total_balls_faced
            },
            'bowling': {
                'total_wickets': int(total_wickets),
                'economy_rate': round(economy_rate, 2),
                'balls_bowled': balls_bowled
            }
        },
        'batting_progression': {
            'years': batting_by_season.index.tolist(),
            'runs': batting_by_season.values.tolist()
        },
        'bowling_progression': {
            'years': bowling_by_season.index.tolist(),
            'wickets': bowling_by_season.values.tolist()
        }
    })

@app.route('/api/head_to_head')
def head_to_head():
    """API endpoint for head-to-head analysis"""
    team1 = request.args.get('team1')
    team2 = request.args.get('team2')
    
    if not team1 or not team2 or team1 == team2:
        return jsonify({'error': 'Please select two different teams'})
    
    # Get head-to-head matches
    h2h_matches = match_data[
        (match_data['Teams'].str.contains(team1)) & 
        (match_data['Teams'].str.contains(team2))
    ]
    
    if len(h2h_matches) == 0:
        return jsonify({'error': f'No matches found between {team1} and {team2}'})
    
    # Calculate head-to-head stats
    team1_wins = len(h2h_matches[h2h_matches['Match_Winner'] == team1])
    team2_wins = len(h2h_matches[h2h_matches['Match_Winner'] == team2])
    total_matches = len(h2h_matches)
    
    # Recent matches
    recent_matches = h2h_matches.sort_values('Date', ascending=False).head(5)
    
    return jsonify({
        'summary': {
            'total_matches': total_matches,
            'team1_wins': team1_wins,
            'team2_wins': team2_wins,
            'team1_win_rate': round((team1_wins / total_matches) * 100, 1),
            'team2_win_rate': round((team2_wins / total_matches) * 100, 1)
        },
        'recent_matches': recent_matches[['Date', 'Venue', 'Match_Winner', 'Win_Type']].to_dict('records')
    })

@app.route('/api/match_predict', methods=['POST'])
def match_predict():
    """API endpoint for match prediction"""
    data = request.json
    
    team1 = data['team1']
    team2 = data['team2']
    venue = data['venue']
    toss_winner = data['toss_winner']
    toss_decision = data['toss_decision']
    
    # Enhanced prediction logic
    team1_matches = match_data[match_data['Teams'].str.contains(team1)]
    team2_matches = match_data[match_data['Teams'].str.contains(team2)]
    
    team1_wins = len(team1_matches[team1_matches['Match_Winner'] == team1])
    team2_wins = len(team2_matches[team2_matches['Match_Winner'] == team2])
    
    team1_win_rate = (team1_wins / len(team1_matches)) * 100 if len(team1_matches) > 0 else 50
    team2_win_rate = (team2_wins / len(team2_matches)) * 100 if len(team2_matches) > 0 else 50
    
    # Venue advantage
    venue_matches = match_data[match_data['Venue'] == venue]
    if len(venue_matches) > 0:
        venue_team1_wins = len(venue_matches[venue_matches['Match_Winner'] == team1])
        venue_team2_wins = len(venue_matches[venue_matches['Match_Winner'] == team2])
        venue_total = venue_team1_wins + venue_team2_wins
        
        if venue_total > 0:
            venue_team1_rate = (venue_team1_wins / venue_total) * 100
            venue_team2_rate = (venue_team2_wins / venue_total) * 100
            
            # Weight venue performance
            team1_win_rate = (team1_win_rate * 0.7) + (venue_team1_rate * 0.3)
            team2_win_rate = (team2_win_rate * 0.7) + (venue_team2_rate * 0.3)
    
    # Toss advantage
    if toss_winner == team1:
        team1_win_rate += 5
    else:
        team2_win_rate += 5
    
    # Normalize to 100%
    total = team1_win_rate + team2_win_rate
    team1_prob = (team1_win_rate / total) * 100
    team2_prob = (team2_win_rate / total) * 100
    
    predicted_winner = team1 if team1_prob > team2_prob else team2
    confidence = max(team1_prob, team2_prob)
    
    return jsonify({
        'predicted_winner': predicted_winner,
        'confidence': round(confidence, 1),
        'team1_prob': round(team1_prob, 1),
        'team2_prob': round(team2_prob, 1)
    })

@app.route('/api/score_predict', methods=['POST'])
def score_predict():
    """API endpoint for score prediction"""
    data = request.json
    
    team = data['team']
    venue = data['venue']
    toss_decision = data['toss_decision']
    
    # Get historical scores at venue
    venue_scores = match_data[match_data['Venue'] == venue]['First_Innings_Score'].dropna()
    
    if len(venue_scores) == 0:
        return jsonify({'error': 'No historical data for this venue'})
    
    # Base prediction from venue average
    predicted_score = venue_scores.mean()
    
    # Adjust based on team performance
    team_matches = match_data[match_data['Teams'].str.contains(team)]
    if len(team_matches) > 0:
        team_avg = team_matches['First_Innings_Score'].mean()
        overall_avg = match_data['First_Innings_Score'].mean()
        adjustment = (team_avg - overall_avg) * 0.3
        predicted_score += adjustment
    
    # Toss decision adjustment
    if toss_decision == 'bat':
        predicted_score += 5  # Slight advantage for batting first
    else:
        predicted_score -= 3  # Slight disadvantage for chasing
    
    # Confidence interval
    lower_bound = max(0, predicted_score - 20)
    upper_bound = predicted_score + 20
    
    return jsonify({
        'predicted_score': round(predicted_score, 0),
        'lower_bound': round(lower_bound, 0),
        'upper_bound': round(upper_bound, 0),
        'venue_avg': round(venue_scores.mean(), 1),
        'venue_matches': len(venue_scores)
    })

@app.route('/api/playing_xi')
def playing_xi():
    """API endpoint for best playing XI recommendation"""
    team = request.args.get('team')
    
    if not team:
        return jsonify({'error': 'Team name required'})
    
    # Get team players
    team_ball_data = ball_data[
        (ball_data['Batting team'] == team) | 
        (ball_data['Bowling team'] == team)
    ]
    
    team_batsmen = team_ball_data[team_ball_data['Batting team'] == team]['Striker'].unique()
    team_bowlers = team_ball_data[team_ball_data['Bowling team'] == team]['Bowler'].unique()
    
    # Batting stats
    batting_stats = ball_data.groupby('Striker').agg({
        'runs_scored': ['sum', 'count'],
        'Match id': 'nunique'
    })
    batting_stats.columns = ['total_runs', 'balls_faced', 'matches_played']
    batting_stats['avg_runs_per_match'] = batting_stats['total_runs'] / batting_stats['matches_played']
    batting_stats['strike_rate'] = (batting_stats['total_runs'] / batting_stats['balls_faced']) * 100
    
    # Bowling stats
    bowling_stats = ball_data.groupby('Bowler').agg({
        'wicket_confirmation': 'sum',
        'runs_scored': 'sum',
        'extras': 'sum',
        'Match id': 'nunique'
    })
    bowling_stats['runs_conceded'] = bowling_stats['runs_scored'] + bowling_stats['extras']
    bowling_stats['balls_bowled'] = ball_data.groupby('Bowler').size()
    bowling_stats['economy_rate'] = (bowling_stats['runs_conceded'] / (bowling_stats['balls_bowled'] / 6))
    bowling_stats['avg_wickets_per_match'] = bowling_stats['wicket_confirmation'] / bowling_stats['Match id']
    
    # Filter for team players
    team_batting_stats = batting_stats[batting_stats.index.isin(team_batsmen)]
    team_bowling_stats = bowling_stats[bowling_stats.index.isin(team_bowlers)]
    
    # Select best players (minimum 5 matches)
    qualified_batsmen = team_batting_stats[team_batting_stats['matches_played'] >= 5]
    qualified_bowlers = team_bowling_stats[team_bowling_stats['Match id'] >= 5]
    
    top_batsmen = qualified_batsmen.nlargest(6, 'avg_runs_per_match')
    top_bowlers = qualified_bowlers.nlargest(4, 'avg_wickets_per_match')
    
    # All-rounders
    all_rounders = set(top_batsmen.index) & set(top_bowlers.index)
    
    return jsonify({
        'top_batsmen': [
            {
                'name': player,
                'avg_runs': round(stats['avg_runs_per_match'], 1),
                'strike_rate': round(stats['strike_rate'], 1),
                'matches': int(stats['matches_played'])
            }
            for player, stats in top_batsmen.iterrows()
        ],
        'top_bowlers': [
            {
                'name': player,
                'avg_wickets': round(stats['avg_wickets_per_match'], 1),
                'economy_rate': round(stats['economy_rate'], 1),
                'matches': int(stats['Match id'])
            }
            for player, stats in top_bowlers.iterrows()
        ],
        'all_rounders': list(all_rounders)
    })

if __name__ == '__main__':
    print("🚀 Starting IPL Analytics Enhanced Web Dashboard...")
    print("=" * 60)
    
    # Load data
    load_data()
    
    print("🌐 Starting enhanced web server...")
    print("📱 Dashboard will open at: http://localhost:5000")
    print("🎨 Features: Modern UI | Glass Morphism | Advanced Animations")
    print("=" * 60)
    
    # Start the Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)
