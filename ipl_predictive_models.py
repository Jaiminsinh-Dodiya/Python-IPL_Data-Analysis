# IPL Predictive Models - Professional Implementation
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
import ipywidgets as widgets
from IPython.display import display, HTML, clear_output
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.metrics import accuracy_score, classification_report, mean_squared_error, r2_score
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from ipl_utils import *

class IPLPredictiveModels:
    def __init__(self, ball_data, match_data, player_data, team_data):
        self.ball_data = ball_data
        self.match_data = match_data
        self.player_data = player_data
        self.team_data = team_data
        self.models = {}
        self.encoders = {}
        
    def prepare_match_features(self, match_data):
        """Prepare features for match prediction"""
        features = match_data.copy()
        
        # Encode categorical variables
        le_venue = LabelEncoder()
        le_team1 = LabelEncoder()
        le_team2 = LabelEncoder()
        le_toss_winner = LabelEncoder()
        le_toss_decision = LabelEncoder()
        
        # Extract team names from 'Teams' column
        features['Team1'] = features['Teams'].str.split(' vs ').str[0]
        features['Team2'] = features['Teams'].str.split(' vs ').str[1]
        
        # Encode features
        features['Venue_encoded'] = le_venue.fit_transform(features['Venue'])
        features['Team1_encoded'] = le_team1.fit_transform(features['Team1'])
        features['Team2_encoded'] = le_team2.fit_transform(features['Team2'])
        features['Toss_Winner_encoded'] = le_toss_winner.fit_transform(features['Toss_Winner'])
        features['Toss_Decision_encoded'] = le_toss_decision.fit_transform(features['Toss_Decision'])
        
        # Store encoders
        self.encoders['venue'] = le_venue
        self.encoders['team1'] = le_team1
        self.encoders['team2'] = le_team2
        self.encoders['toss_winner'] = le_toss_winner
        self.encoders['toss_decision'] = le_toss_decision
        
        # Add derived features
        features['Year'] = pd.to_datetime(features['Date']).dt.year
        features['Month'] = pd.to_datetime(features['Date']).dt.month
        features['DayOfWeek'] = pd.to_datetime(features['Date']).dt.dayofweek
        
        return features
    
    def create_match_outcome_predictor(self):
        """Model 6: Match Outcome Predictor"""
        print("🎯 Training Match Outcome Predictor...")
        
        # Prepare data
        features_df = self.prepare_match_features(self.match_data)
        
        # Select features for prediction
        feature_columns = [
            'Venue_encoded', 'Team1_encoded', 'Team2_encoded', 
            'Toss_Winner_encoded', 'Toss_Decision_encoded',
            'Year', 'Month', 'DayOfWeek'
        ]
        
        X = features_df[feature_columns]
        
        # Create target variable (1 if Team1 wins, 0 if Team2 wins)
        y = (features_df['Match_Winner'] == features_df['Team1']).astype(int)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Train model
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        self.models['match_outcome'] = model
        
        print(f"✅ Match Outcome Predictor trained with {accuracy:.2%} accuracy")
        
        # Create interactive predictor
        venues = sorted(self.match_data['Venue'].unique())
        teams = sorted(self.match_data['Match_Winner'].dropna().unique())
        
        team1_dropdown = widgets.Dropdown(options=teams, description='Team 1:')
        team2_dropdown = widgets.Dropdown(options=teams, description='Team 2:')
        venue_dropdown = widgets.Dropdown(options=venues, description='Venue:')
        toss_winner_dropdown = widgets.Dropdown(options=['Team 1', 'Team 2'], description='Toss Winner:')
        toss_decision_dropdown = widgets.Dropdown(options=['bat', 'field'], description='Toss Decision:')
        
        predict_button = widgets.Button(description="Predict Winner", button_style='success')
        output = widgets.Output()
        
        def predict_match_outcome(b):
            with output:
                clear_output(wait=True)
                
                try:
                    # Prepare prediction data
                    team1 = team1_dropdown.value
                    team2 = team2_dropdown.value
                    venue = venue_dropdown.value
                    toss_winner = team1 if toss_winner_dropdown.value == 'Team 1' else team2
                    toss_decision = toss_decision_dropdown.value
                    
                    if team1 == team2:
                        display(HTML("<p style='color: red;'>Please select different teams.</p>"))
                        return
                    
                    # Encode inputs
                    venue_encoded = self.encoders['venue'].transform([venue])[0]
                    team1_encoded = self.encoders['team1'].transform([team1])[0]
                    team2_encoded = self.encoders['team2'].transform([team2])[0]
                    toss_winner_encoded = self.encoders['toss_winner'].transform([toss_winner])[0]
                    toss_decision_encoded = self.encoders['toss_decision'].transform([toss_decision])[0]
                    
                    # Create prediction input
                    prediction_input = [[
                        venue_encoded, team1_encoded, team2_encoded,
                        toss_winner_encoded, toss_decision_encoded,
                        2024, 4, 1  # Default values for year, month, day
                    ]]
                    
                    # Make prediction
                    prediction_proba = model.predict_proba(prediction_input)[0]
                    team1_win_prob = prediction_proba[1] * 100
                    team2_win_prob = prediction_proba[0] * 100
                    
                    predicted_winner = team1 if team1_win_prob > team2_win_prob else team2
                    confidence = max(team1_win_prob, team2_win_prob)
                    
                    # Display prediction
                    result_html = f"""
                    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                                padding: 20px; border-radius: 15px; color: white; text-align: center;">
                        <h2>🏆 Match Prediction</h2>
                        <h3>Predicted Winner: <span style="color: #ffeb3b;">{predicted_winner}</span></h3>
                        <p><strong>Confidence:</strong> {confidence:.1f}%</p>
                        <div style="display: flex; justify-content: space-around; margin-top: 20px;">
                            <div>
                                <h4>{team1}</h4>
                                <p>{team1_win_prob:.1f}%</p>
                            </div>
                            <div>
                                <h4>{team2}</h4>
                                <p>{team2_win_prob:.1f}%</p>
                            </div>
                        </div>
                    </div>
                    """
                    display(HTML(result_html))
                    
                    # Create visualization
                    fig = go.Figure(data=[
                        go.Bar(name='Win Probability', 
                               x=[team1, team2], 
                               y=[team1_win_prob, team2_win_prob],
                               marker_color=['#e74c3c', '#27ae60'])
                    ])
                    
                    fig.update_layout(
                        title='Win Probability Prediction',
                        yaxis_title='Probability (%)',
                        height=400
                    )
                    
                    fig.show()
                    
                except Exception as e:
                    display(HTML(f"<p style='color: red;'>Error: {str(e)}</p>"))
        
        predict_button.on_click(predict_match_outcome)
        
        return widgets.VBox([
            widgets.HTML("<h3>🎯 Match Outcome Predictor</h3>"),
            widgets.HBox([team1_dropdown, team2_dropdown]),
            widgets.HBox([venue_dropdown, toss_winner_dropdown]),
            toss_decision_dropdown,
            predict_button,
            output
        ])
    
    def create_score_predictor(self):
        """Model 7: Score Predictor"""
        print("📊 Training Score Predictor...")
        
        # Prepare features for score prediction
        features_df = self.prepare_match_features(self.match_data)
        
        # Select features
        feature_columns = [
            'Venue_encoded', 'Team1_encoded', 'Toss_Decision_encoded',
            'Year', 'Month'
        ]
        
        X = features_df[feature_columns].dropna()
        y = features_df['First_Innings_Score'].dropna()
        
        # Align X and y
        valid_indices = features_df['First_Innings_Score'].dropna().index
        X = X.loc[valid_indices]
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Train model
        model = RandomForestRegressor(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = model.predict(X_test)
        r2 = r2_score(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        
        self.models['score_predictor'] = model
        
        print(f"✅ Score Predictor trained with R² = {r2:.3f}, RMSE = {rmse:.1f}")
        
        # Create interactive predictor
        venues = sorted(self.match_data['Venue'].unique())
        teams = sorted(self.match_data['Match_Winner'].dropna().unique())
        
        team_dropdown = widgets.Dropdown(options=teams, description='Batting Team:')
        venue_dropdown = widgets.Dropdown(options=venues, description='Venue:')
        toss_decision_dropdown = widgets.Dropdown(options=['bat', 'field'], description='Toss Decision:')
        
        predict_button = widgets.Button(description="Predict Score", button_style='info')
        output = widgets.Output()
        
        def predict_score(b):
            with output:
                clear_output(wait=True)
                
                try:
                    team = team_dropdown.value
                    venue = venue_dropdown.value
                    toss_decision = toss_decision_dropdown.value
                    
                    # Encode inputs
                    venue_encoded = self.encoders['venue'].transform([venue])[0]
                    team_encoded = self.encoders['team1'].transform([team])[0]
                    toss_decision_encoded = self.encoders['toss_decision'].transform([toss_decision])[0]
                    
                    # Create prediction input
                    prediction_input = [[
                        venue_encoded, team_encoded, toss_decision_encoded,
                        2024, 4  # Default values
                    ]]
                    
                    # Make prediction
                    predicted_score = model.predict(prediction_input)[0]
                    
                    # Calculate confidence interval (±15 runs typical variation)
                    lower_bound = max(0, predicted_score - 15)
                    upper_bound = predicted_score + 15
                    
                    # Display prediction
                    result_html = f"""
                    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                                padding: 20px; border-radius: 15px; color: white; text-align: center;">
                        <h2>📊 Score Prediction</h2>
                        <h3>Predicted Score: <span style="color: #ffeb3b;">{predicted_score:.0f}</span></h3>
                        <p><strong>Expected Range:</strong> {lower_bound:.0f} - {upper_bound:.0f}</p>
                        <p><strong>Team:</strong> {team}</p>
                        <p><strong>Venue:</strong> {venue}</p>
                    </div>
                    """
                    display(HTML(result_html))
                    
                    # Historical comparison at venue
                    venue_scores = self.match_data[self.match_data['Venue'] == venue]['First_Innings_Score'].dropna()
                    
                    fig = go.Figure()
                    
                    fig.add_trace(go.Histogram(
                        x=venue_scores,
                        name='Historical Scores',
                        opacity=0.7,
                        marker_color='lightblue'
                    ))
                    
                    fig.add_vline(
                        x=predicted_score,
                        line_dash="dash",
                        line_color="red",
                        annotation_text=f"Predicted: {predicted_score:.0f}"
                    )
                    
                    fig.update_layout(
                        title=f'Score Prediction vs Historical Data at {venue}',
                        xaxis_title='Score',
                        yaxis_title='Frequency',
                        height=400
                    )
                    
                    fig.show()
                    
                except Exception as e:
                    display(HTML(f"<p style='color: red;'>Error: {str(e)}</p>"))
        
        predict_button.on_click(predict_score)
        
        return widgets.VBox([
            widgets.HTML("<h3>📊 Score Predictor</h3>"),
            team_dropdown,
            venue_dropdown,
            toss_decision_dropdown,
            predict_button,
            output
        ])
    
    def create_playing_xi_recommender(self):
        """Model 8: Best Playing XI Recommender"""
        print("👥 Creating Playing XI Recommender...")
        
        # Analyze player performance
        player_stats = {}
        
        # Batting performance
        batting_stats = self.ball_data.groupby('Striker').agg({
            'runs_scored': ['sum', 'count'],
            'Match id': 'nunique'
        }).round(2)
        
        batting_stats.columns = ['total_runs', 'balls_faced', 'matches_played']
        batting_stats['strike_rate'] = (batting_stats['total_runs'] / batting_stats['balls_faced'] * 100).round(2)
        batting_stats['avg_runs_per_match'] = (batting_stats['total_runs'] / batting_stats['matches_played']).round(2)
        
        # Bowling performance
        bowling_stats = self.ball_data.groupby('Bowler').agg({
            'wicket_confirmation': 'sum',
            'runs_scored': 'sum',
            'extras': 'sum',
            'Match id': 'nunique'
        }).round(2)
        
        bowling_stats['runs_conceded'] = bowling_stats['runs_scored'] + bowling_stats['extras']
        bowling_stats['balls_bowled'] = self.ball_data.groupby('Bowler').size()
        bowling_stats['economy_rate'] = (bowling_stats['runs_conceded'] / (bowling_stats['balls_bowled'] / 6)).round(2)
        bowling_stats['avg_wickets_per_match'] = (bowling_stats['wicket_confirmation'] / bowling_stats['Match id']).round(2)
        
        # Team selector
        teams = sorted(self.match_data['Match_Winner'].dropna().unique())
        team_dropdown = widgets.Dropdown(options=teams, description='Select Team:')
        
        generate_button = widgets.Button(description="Generate Best XI", button_style='success')
        output = widgets.Output()
        
        def generate_playing_xi(b):
            with output:
                clear_output(wait=True)
                
                selected_team = team_dropdown.value
                
                # Get players who have played for the selected team
                team_ball_data = self.ball_data[
                    (self.ball_data['Batting team'] == selected_team) | 
                    (self.ball_data['Bowling team'] == selected_team)
                ]
                
                team_batsmen = team_ball_data[team_ball_data['Batting team'] == selected_team]['Striker'].unique()
                team_bowlers = team_ball_data[team_ball_data['Bowling team'] == selected_team]['Bowler'].unique()
                
                # Filter stats for team players
                team_batting_stats = batting_stats[batting_stats.index.isin(team_batsmen)]
                team_bowling_stats = bowling_stats[bowling_stats.index.isin(team_bowlers)]
                
                # Select best players based on performance
                # Top 6 batsmen (minimum 5 matches)
                qualified_batsmen = team_batting_stats[team_batting_stats['matches_played'] >= 5]
                top_batsmen = qualified_batsmen.nlargest(6, 'avg_runs_per_match')
                
                # Top 4 bowlers (minimum 5 matches)
                qualified_bowlers = team_bowling_stats[team_bowling_stats['Match id'] >= 5]
                top_bowlers = qualified_bowlers.nlargest(4, 'avg_wickets_per_match')
                
                # All-rounder (player who appears in both lists)
                all_rounders = set(top_batsmen.index) & set(top_bowlers.index)
                
                # Display recommended XI
                xi_html = f"""
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            padding: 20px; border-radius: 15px; color: white;">
                    <h2>👥 Recommended Playing XI for {selected_team}</h2>
                    
                    <h3>🏏 Top Batsmen:</h3>
                    <ul>
                """
                
                for i, (player, stats) in enumerate(top_batsmen.head(6).iterrows(), 1):
                    xi_html += f"<li>{i}. {player} - Avg: {stats['avg_runs_per_match']:.1f}, SR: {stats['strike_rate']:.1f}</li>"
                
                xi_html += """
                    </ul>
                    
                    <h3>🎳 Top Bowlers:</h3>
                    <ul>
                """
                
                for i, (player, stats) in enumerate(top_bowlers.head(4).iterrows(), 1):
                    xi_html += f"<li>{i}. {player} - Wickets/Match: {stats['avg_wickets_per_match']:.1f}, Economy: {stats['economy_rate']:.1f}</li>"
                
                xi_html += "</ul>"
                
                if all_rounders:
                    xi_html += f"""
                    <h3>🌟 All-rounders Available:</h3>
                    <ul>
                    """
                    for player in list(all_rounders)[:2]:
                        xi_html += f"<li>{player}</li>"
                    xi_html += "</ul>"
                
                xi_html += "</div>"
                
                display(HTML(xi_html))
                
                # Create performance visualization
                fig = make_subplots(
                    rows=1, cols=2,
                    subplot_titles=('Top Batsmen Performance', 'Top Bowlers Performance')
                )
                
                # Batsmen chart
                fig.add_trace(
                    go.Bar(x=top_batsmen.head(6).index, 
                           y=top_batsmen.head(6)['avg_runs_per_match'],
                           name='Avg Runs/Match', marker_color='#e74c3c'),
                    row=1, col=1
                )
                
                # Bowlers chart
                fig.add_trace(
                    go.Bar(x=top_bowlers.head(4).index, 
                           y=top_bowlers.head(4)['avg_wickets_per_match'],
                           name='Avg Wickets/Match', marker_color='#9b59b6'),
                    row=1, col=2
                )
                
                fig.update_layout(
                    height=500,
                    title_text=f"Performance Analysis for {selected_team}",
                    showlegend=False
                )
                
                fig.update_xaxes(tickangle=45)
                fig.show()
        
        generate_button.on_click(generate_playing_xi)
        
        return widgets.VBox([
            widgets.HTML("<h3>👥 Best Playing XI Recommender</h3>"),
            team_dropdown,
            generate_button,
            output
        ])

print("🤖 IPL Predictive Models class created successfully!")
