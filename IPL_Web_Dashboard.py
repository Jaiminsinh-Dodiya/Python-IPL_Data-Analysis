# IPL Analytics Web Dashboard - Browser-based Version
# National Level Hackathon Project

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.offline as pyo
from flask import Flask, render_template, request, jsonify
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
    return render_template('dashboard.html')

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

@app.route('/api/match_predict', methods=['POST'])
def match_predict():
    """API endpoint for match prediction"""
    data = request.json
    
    # Simple prediction logic (you can enhance this with actual ML model)
    team1 = data['team1']
    team2 = data['team2']
    venue = data['venue']
    toss_winner = data['toss_winner']
    toss_decision = data['toss_decision']
    
    # Get historical data for teams
    team1_matches = match_data[match_data['Teams'].str.contains(team1)]
    team2_matches = match_data[match_data['Teams'].str.contains(team2)]
    
    team1_wins = len(team1_matches[team1_matches['Match_Winner'] == team1])
    team2_wins = len(team2_matches[team2_matches['Match_Winner'] == team2])
    
    team1_win_rate = (team1_wins / len(team1_matches)) * 100 if len(team1_matches) > 0 else 50
    team2_win_rate = (team2_wins / len(team2_matches)) * 100 if len(team2_matches) > 0 else 50
    
    # Adjust for toss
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

@app.route('/api/get_options')
def get_options():
    """Get dropdown options for the dashboard"""
    seasons = sorted(ball_data['Year'].unique())
    venues = sorted(match_data['Venue'].unique())
    teams = sorted(match_data['Match_Winner'].dropna().unique())
    
    return jsonify({
        'seasons': ['All Seasons'] + [str(s) for s in seasons],
        'venues': ['All Venues'] + venues,
        'teams': teams
    })

# Create templates directory and HTML file
import os
if not os.path.exists('templates'):
    os.makedirs('templates')

# HTML Template
html_template = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>IPL Analytics Professional Dashboard</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
        }
        
        .header {
            background: rgba(255, 255, 255, 0.95);
            padding: 20px;
            text-align: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        
        .header h1 {
            color: #2c3e50;
            margin-bottom: 10px;
        }
        
        .container {
            max-width: 1200px;
            margin: 20px auto;
            padding: 0 20px;
        }
        
        .dashboard-tabs {
            display: flex;
            background: rgba(255, 255, 255, 0.95);
            border-radius: 10px;
            margin-bottom: 20px;
            overflow: hidden;
        }
        
        .tab-button {
            flex: 1;
            padding: 15px;
            background: #f8f9fa;
            border: none;
            cursor: pointer;
            transition: all 0.3s;
            font-weight: 600;
        }
        
        .tab-button.active {
            background: #007bff;
            color: white;
        }
        
        .tab-content {
            display: none;
            background: rgba(255, 255, 255, 0.95);
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 20px;
        }
        
        .tab-content.active {
            display: block;
        }
        
        .metrics-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 30px;
        }
        
        .metric-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }
        
        .metric-card h3 {
            font-size: 14px;
            margin-bottom: 10px;
            opacity: 0.9;
        }
        
        .metric-card .value {
            font-size: 32px;
            font-weight: bold;
            margin-bottom: 5px;
        }
        
        .metric-card .subtitle {
            font-size: 12px;
            opacity: 0.8;
        }
        
        .controls {
            display: flex;
            gap: 15px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }
        
        .control-group {
            display: flex;
            flex-direction: column;
            gap: 5px;
        }
        
        .control-group label {
            font-weight: 600;
            color: #2c3e50;
        }
        
        select, button {
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 14px;
        }
        
        button {
            background: #007bff;
            color: white;
            border: none;
            cursor: pointer;
            transition: background 0.3s;
        }
        
        button:hover {
            background: #0056b3;
        }
        
        .chart-container {
            margin: 20px 0;
            background: white;
            border-radius: 10px;
            padding: 20px;
        }
        
        .prediction-result {
            background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            margin: 20px 0;
        }
        
        .loading {
            text-align: center;
            padding: 40px;
            color: #666;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🏏 IPL Analytics Professional Dashboard</h1>
        <p>Comprehensive Cricket Analytics & Predictive Modeling Platform</p>
        <p><strong>National Level Hackathon Project</strong></p>
    </div>
    
    <div class="container">
        <div class="dashboard-tabs">
            <button class="tab-button active" onclick="showTab('season-insights')">📊 Season Insights</button>
            <button class="tab-button" onclick="showTab('venue-impact')">🏟️ Venue Impact</button>
            <button class="tab-button" onclick="showTab('match-predictor')">🎯 Match Predictor</button>
        </div>
        
        <!-- Season Insights Tab -->
        <div id="season-insights" class="tab-content active">
            <h2>📊 Season Insights Dashboard</h2>
            <div class="controls">
                <div class="control-group">
                    <label>Select Season:</label>
                    <select id="season-select" onchange="loadSeasonInsights()">
                        <option value="All Seasons">All Seasons</option>
                    </select>
                </div>
            </div>
            
            <div id="season-metrics" class="metrics-grid">
                <div class="loading">Loading metrics...</div>
            </div>
            
            <div class="chart-container">
                <div id="season-charts"></div>
            </div>
        </div>
        
        <!-- Venue Impact Tab -->
        <div id="venue-impact" class="tab-content">
            <h2>🏟️ Venue Impact Dashboard</h2>
            <div class="controls">
                <div class="control-group">
                    <label>Select Venue:</label>
                    <select id="venue-select" onchange="loadVenueImpact()">
                        <option value="All Venues">All Venues</option>
                    </select>
                </div>
            </div>
            
            <div id="venue-metrics" class="metrics-grid">
                <div class="loading">Loading metrics...</div>
            </div>
            
            <div class="chart-container">
                <div id="venue-charts"></div>
            </div>
        </div>
        
        <!-- Match Predictor Tab -->
        <div id="match-predictor" class="tab-content">
            <h2>🎯 Match Outcome Predictor</h2>
            <div class="controls">
                <div class="control-group">
                    <label>Team 1:</label>
                    <select id="team1-select">
                        <option value="">Select Team 1</option>
                    </select>
                </div>
                <div class="control-group">
                    <label>Team 2:</label>
                    <select id="team2-select">
                        <option value="">Select Team 2</option>
                    </select>
                </div>
                <div class="control-group">
                    <label>Venue:</label>
                    <select id="match-venue-select">
                        <option value="">Select Venue</option>
                    </select>
                </div>
                <div class="control-group">
                    <label>Toss Winner:</label>
                    <select id="toss-winner-select">
                        <option value="Team 1">Team 1</option>
                        <option value="Team 2">Team 2</option>
                    </select>
                </div>
                <div class="control-group">
                    <label>Toss Decision:</label>
                    <select id="toss-decision-select">
                        <option value="bat">Bat First</option>
                        <option value="field">Field First</option>
                    </select>
                </div>
                <div class="control-group">
                    <label>&nbsp;</label>
                    <button onclick="predictMatch()">Predict Winner</button>
                </div>
            </div>
            
            <div id="prediction-result"></div>
        </div>
    </div>
    
    <script>
        let options = {};
        
        // Load initial options
        fetch('/api/get_options')
            .then(response => response.json())
            .then(data => {
                options = data;
                populateDropdowns();
                loadSeasonInsights();
            });
        
        function populateDropdowns() {
            // Season dropdown
            const seasonSelect = document.getElementById('season-select');
            options.seasons.forEach(season => {
                const option = document.createElement('option');
                option.value = season;
                option.textContent = season;
                seasonSelect.appendChild(option);
            });
            
            // Venue dropdowns
            const venueSelect = document.getElementById('venue-select');
            const matchVenueSelect = document.getElementById('match-venue-select');
            options.venues.forEach(venue => {
                const option1 = document.createElement('option');
                option1.value = venue;
                option1.textContent = venue;
                venueSelect.appendChild(option1);
                
                if (venue !== 'All Venues') {
                    const option2 = document.createElement('option');
                    option2.value = venue;
                    option2.textContent = venue;
                    matchVenueSelect.appendChild(option2);
                }
            });
            
            // Team dropdowns
            const team1Select = document.getElementById('team1-select');
            const team2Select = document.getElementById('team2-select');
            options.teams.forEach(team => {
                const option1 = document.createElement('option');
                option1.value = team;
                option1.textContent = team;
                team1Select.appendChild(option1);
                
                const option2 = document.createElement('option');
                option2.value = team;
                option2.textContent = team;
                team2Select.appendChild(option2);
            });
        }
        
        function showTab(tabId) {
            // Hide all tabs
            document.querySelectorAll('.tab-content').forEach(tab => {
                tab.classList.remove('active');
            });
            document.querySelectorAll('.tab-button').forEach(button => {
                button.classList.remove('active');
            });
            
            // Show selected tab
            document.getElementById(tabId).classList.add('active');
            event.target.classList.add('active');
            
            // Load data for the tab
            if (tabId === 'season-insights') {
                loadSeasonInsights();
            } else if (tabId === 'venue-impact') {
                loadVenueImpact();
            }
        }
        
        function loadSeasonInsights() {
            const season = document.getElementById('season-select').value;
            
            fetch(`/api/season_insights?season=${season}`)
                .then(response => response.json())
                .then(data => {
                    // Update metrics
                    const metricsHtml = `
                        <div class="metric-card">
                            <h3>Total Runs</h3>
                            <div class="value">${data.metrics.total_runs.toLocaleString()}</div>
                            <div class="subtitle">Runs scored</div>
                        </div>
                        <div class="metric-card">
                            <h3>Total Wickets</h3>
                            <div class="value">${data.metrics.total_wickets.toLocaleString()}</div>
                            <div class="subtitle">Wickets taken</div>
                        </div>
                        <div class="metric-card">
                            <h3>Total Matches</h3>
                            <div class="value">${data.metrics.total_matches.toLocaleString()}</div>
                            <div class="subtitle">Matches played</div>
                        </div>
                        <div class="metric-card">
                            <h3>Sixes Hit</h3>
                            <div class="value">${data.metrics.total_sixes.toLocaleString()}</div>
                            <div class="subtitle">Maximum hits</div>
                        </div>
                        <div class="metric-card">
                            <h3>Fours Hit</h3>
                            <div class="value">${data.metrics.total_fours.toLocaleString()}</div>
                            <div class="subtitle">Boundary hits</div>
                        </div>
                    `;
                    document.getElementById('season-metrics').innerHTML = metricsHtml;
                    
                    // Create charts
                    createSeasonCharts(data);
                });
        }
        
        function createSeasonCharts(data) {
            // Team runs chart
            const teamRunsTrace = {
                x: data.team_runs.teams,
                y: data.team_runs.runs,
                type: 'bar',
                marker: {color: '#e74c3c'},
                name: 'Runs'
            };
            
            // Top batsmen chart
            const batsmenTrace = {
                x: data.top_batsmen.runs,
                y: data.top_batsmen.players,
                type: 'bar',
                orientation: 'h',
                marker: {color: '#f39c12'},
                name: 'Runs'
            };
            
            // Create subplots
            Plotly.newPlot('season-charts', [teamRunsTrace], {
                title: 'Runs Scored by Team',
                height: 400
            });
        }
        
        function loadVenueImpact() {
            const venue = document.getElementById('venue-select').value;
            
            fetch(`/api/venue_impact?venue=${venue}`)
                .then(response => response.json())
                .then(data => {
                    // Update metrics
                    const metricsHtml = `
                        <div class="metric-card">
                            <h3>Total Matches</h3>
                            <div class="value">${data.metrics.total_matches}</div>
                            <div class="subtitle">Matches played</div>
                        </div>
                        <div class="metric-card">
                            <h3>Avg 1st Innings</h3>
                            <div class="value">${data.metrics.avg_first_innings}</div>
                            <div class="subtitle">Average score</div>
                        </div>
                        <div class="metric-card">
                            <h3>Avg 2nd Innings</h3>
                            <div class="value">${data.metrics.avg_second_innings}</div>
                            <div class="subtitle">Average score</div>
                        </div>
                        <div class="metric-card">
                            <h3>Toss Impact</h3>
                            <div class="value">${data.metrics.toss_impact}%</div>
                            <div class="subtitle">Toss winners who win</div>
                        </div>
                    `;
                    document.getElementById('venue-metrics').innerHTML = metricsHtml;
                    
                    // Create toss decision pie chart
                    const pieTrace = {
                        labels: data.toss_decisions.labels,
                        values: data.toss_decisions.values,
                        type: 'pie'
                    };
                    
                    Plotly.newPlot('venue-charts', [pieTrace], {
                        title: 'Toss Decision Distribution',
                        height: 400
                    });
                });
        }
        
        function predictMatch() {
            const team1 = document.getElementById('team1-select').value;
            const team2 = document.getElementById('team2-select').value;
            const venue = document.getElementById('match-venue-select').value;
            const tossWinner = document.getElementById('toss-winner-select').value;
            const tossDecision = document.getElementById('toss-decision-select').value;
            
            if (!team1 || !team2 || !venue) {
                alert('Please select all required fields');
                return;
            }
            
            if (team1 === team2) {
                alert('Please select different teams');
                return;
            }
            
            const actualTossWinner = tossWinner === 'Team 1' ? team1 : team2;
            
            fetch('/api/match_predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    team1: team1,
                    team2: team2,
                    venue: venue,
                    toss_winner: actualTossWinner,
                    toss_decision: tossDecision
                })
            })
            .then(response => response.json())
            .then(data => {
                const resultHtml = `
                    <div class="prediction-result">
                        <h2>🏆 Match Prediction</h2>
                        <h3>Predicted Winner: ${data.predicted_winner}</h3>
                        <p><strong>Confidence:</strong> ${data.confidence}%</p>
                        <div style="display: flex; justify-content: space-around; margin-top: 20px;">
                            <div>
                                <h4>${team1}</h4>
                                <p>${data.team1_prob}%</p>
                            </div>
                            <div>
                                <h4>${team2}</h4>
                                <p>${data.team2_prob}%</p>
                            </div>
                        </div>
                    </div>
                `;
                document.getElementById('prediction-result').innerHTML = resultHtml;
            });
        }
    </script>
</body>
</html>
'''

# Write the HTML template
with open('templates/dashboard.html', 'w') as f:
    f.write(html_template)

if __name__ == '__main__':
    print("🚀 Starting IPL Analytics Web Dashboard...")
    print("=" * 50)
    
    # Load data
    load_data()
    
    print("🌐 Starting web server...")
    print("📱 Dashboard will open at: http://localhost:5000")
    print("🔄 Loading... Please wait for browser to open")
    print("=" * 50)
    
    # Start the Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)