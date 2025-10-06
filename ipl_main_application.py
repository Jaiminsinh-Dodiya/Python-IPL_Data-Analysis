# IPL Analytics Professional Dashboard - Main Application
# National Level Hackathon Project

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Visualization Libraries
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Interactive Widgets
import ipywidgets as widgets
from IPython.display import display, HTML, clear_output

# Import custom modules
from ipl_utils import *
from ipl_dashboards import IPLDashboards
from ipl_predictive_models import IPLPredictiveModels

class IPLAnalyticsApp:
    def __init__(self):
        self.load_data()
        self.dashboards = IPLDashboards(self.ball_data, self.match_data, self.player_data, self.team_data)
        self.models = IPLPredictiveModels(self.ball_data, self.match_data, self.player_data, self.team_data)
        
    def load_data(self):
        """Load and preprocess all IPL datasets"""
        print("🏏 Loading IPL Analytics Professional Dashboard...")
        print("=" * 60)
        
        try:
            # Load datasets
            self.ball_data = pd.read_csv('Datasets/IPL_BallByBall2008_2024(Updated).csv')
            self.match_data = pd.read_csv('Datasets/team_performance_dataset_2008to2024.csv')
            self.player_data = pd.read_csv('Datasets/Players_Info_2024.csv')
            self.team_data = pd.read_csv('Datasets/ipl_teams_2024_info.csv')
            
            print(f"✅ Ball-by-ball data: {self.ball_data.shape}")
            print(f"✅ Match data: {self.match_data.shape}")
            print(f"✅ Player data: {self.player_data.shape}")
            print(f"✅ Team data: {self.team_data.shape}")
            
            # Preprocess data
            self.preprocess_data()
            print("✅ Data preprocessing completed!")
            
        except FileNotFoundError as e:
            print(f"❌ Error loading data: {e}")
            print("Please ensure all CSV files are in the 'Datasets' folder")
            
    def preprocess_data(self):
        """Clean and preprocess the data"""
        # Clean ball data
        self.ball_data['Date'] = pd.to_datetime(self.ball_data['Date'])
        self.ball_data['runs_scored'] = pd.to_numeric(self.ball_data['runs_scored'], errors='coerce').fillna(0)
        self.ball_data['extras'] = pd.to_numeric(self.ball_data['extras'], errors='coerce').fillna(0)
        self.ball_data['wicket_confirmation'] = pd.to_numeric(self.ball_data['wicket_confirmation'], errors='coerce').fillna(0)
        self.ball_data['Year'] = self.ball_data['Date'].dt.year
        
        # Clean match data
        self.match_data['Date'] = pd.to_datetime(self.match_data['Date'])
        self.match_data['First_Innings_Score'] = pd.to_numeric(self.match_data['First_Innings_Score'], errors='coerce')
        self.match_data['Second_Innings_Score'] = pd.to_numeric(self.match_data['Second_Innings_Score'], errors='coerce')
        self.match_data['Year'] = self.match_data['Date'].dt.year
        
    def create_orange_purple_cap_tracker(self):
        """Dashboard 4: Orange & Purple Cap Tracker"""
        print("🏆 Creating Orange & Purple Cap Tracker...")
        
        # Season selector
        seasons = sorted(self.ball_data['Year'].unique())
        season_dropdown = widgets.Dropdown(
            options=['All Seasons'] + [str(s) for s in seasons],
            value='All Seasons',
            description='Season:',
            style={'description_width': 'initial'}
        )
        
        output = widgets.Output()
        
        def update_cap_tracker(change):
            with output:
                clear_output(wait=True)
                
                selected_season = change['new']
                
                if selected_season == 'All Seasons':
                    season_data = self.ball_data.copy()
                    title_suffix = "(All Seasons)"
                else:
                    season_year = int(selected_season)
                    season_data = self.ball_data[self.ball_data['Year'] == season_year]
                    title_suffix = f"({selected_season})"
                
                # Orange Cap (Top Run Scorers)
                orange_cap_data = season_data.groupby('Striker')['runs_scored'].sum().sort_values(ascending=False).head(10)
                
                # Purple Cap (Top Wicket Takers)
                purple_cap_data = season_data[season_data['wicket_confirmation'] == 1].groupby('Bowler').size().sort_values(ascending=False).head(10)
                
                # Display current leaders
                orange_cap_leader = orange_cap_data.index[0]
                orange_cap_runs = orange_cap_data.iloc[0]
                purple_cap_leader = purple_cap_data.index[0]
                purple_cap_wickets = purple_cap_data.iloc[0]
                
                # Metrics display
                metrics_html = f"""
                <div style="display: flex; flex-wrap: wrap; gap: 15px; margin-bottom: 20px;">
                    {create_metric_card("🧡 Orange Cap Leader", orange_cap_leader, f"{orange_cap_runs} runs", "#ff8c00")}
                    {create_metric_card("💜 Purple Cap Leader", purple_cap_leader, f"{int(purple_cap_wickets)} wickets", "#8a2be2")}
                </div>
                """
                display(HTML(metrics_html))
                
                # Create visualization
                fig = make_subplots(
                    rows=1, cols=2,
                    subplot_titles=(f'Orange Cap Race {title_suffix}', f'Purple Cap Race {title_suffix}')
                )
                
                # Orange Cap chart
                fig.add_trace(
                    go.Bar(x=orange_cap_data.values, y=orange_cap_data.index,
                           orientation='h', name='Runs', marker_color='#ff8c00'),
                    row=1, col=1
                )
                
                # Purple Cap chart
                fig.add_trace(
                    go.Bar(x=purple_cap_data.values, y=purple_cap_data.index,
                           orientation='h', name='Wickets', marker_color='#8a2be2'),
                    row=1, col=2
                )
                
                fig.update_layout(
                    height=600,
                    title_text=f"Orange & Purple Cap Tracker {title_suffix}",
                    title_x=0.5,
                    showlegend=False
                )
                
                fig.show()
                
                # Detailed stats table
                stats_html = f"""
                <div style="display: flex; gap: 20px; margin-top: 20px;">
                    <div style="flex: 1; background: #fff3cd; padding: 15px; border-radius: 10px;">
                        <h4>🧡 Top 5 Run Scorers</h4>
                        <table style="width: 100%; border-collapse: collapse;">
                            <tr style="background: #ffc107; color: white;">
                                <th style="padding: 8px; border: 1px solid #ddd;">Rank</th>
                                <th style="padding: 8px; border: 1px solid #ddd;">Player</th>
                                <th style="padding: 8px; border: 1px solid #ddd;">Runs</th>
                            </tr>
                """
                
                for i, (player, runs) in enumerate(orange_cap_data.head(5).items(), 1):
                    stats_html += f"""
                            <tr>
                                <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">{i}</td>
                                <td style="padding: 8px; border: 1px solid #ddd;">{player}</td>
                                <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">{runs}</td>
                            </tr>
                    """
                
                stats_html += """
                        </table>
                    </div>
                    <div style="flex: 1; background: #e7d3ff; padding: 15px; border-radius: 10px;">
                        <h4>💜 Top 5 Wicket Takers</h4>
                        <table style="width: 100%; border-collapse: collapse;">
                            <tr style="background: #8a2be2; color: white;">
                                <th style="padding: 8px; border: 1px solid #ddd;">Rank</th>
                                <th style="padding: 8px; border: 1px solid #ddd;">Player</th>
                                <th style="padding: 8px; border: 1px solid #ddd;">Wickets</th>
                            </tr>
                """
                
                for i, (player, wickets) in enumerate(purple_cap_data.head(5).items(), 1):
                    stats_html += f"""
                            <tr>
                                <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">{i}</td>
                                <td style="padding: 8px; border: 1px solid #ddd;">{player}</td>
                                <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">{int(wickets)}</td>
                            </tr>
                    """
                
                stats_html += """
                        </table>
                    </div>
                </div>
                """
                
                display(HTML(stats_html))
        
        season_dropdown.observe(update_cap_tracker, names='value')
        update_cap_tracker({'new': 'All Seasons'})
        
        return widgets.VBox([season_dropdown, output])
    
    def create_player_career_tracker(self):
        """Dashboard 5: Player Career Tracker"""
        print("📈 Creating Player Career Tracker...")
        
        # Get all players
        all_players = sorted(set(self.ball_data['Striker'].unique()) | set(self.ball_data['Bowler'].unique()))
        
        player_dropdown = widgets.Dropdown(
            options=all_players,
            description='Select Player:',
            style={'description_width': 'initial'}
        )
        
        output = widgets.Output()
        
        def update_career_tracker(change):
            with output:
                clear_output(wait=True)
                
                selected_player = change['new']
                
                # Get player's career data
                player_batting = self.ball_data[self.ball_data['Striker'] == selected_player]
                player_bowling = self.ball_data[self.ball_data['Bowler'] == selected_player]
                
                if len(player_batting) == 0 and len(player_bowling) == 0:
                    display(HTML(f"<p style='color: red;'>No data found for {selected_player}</p>"))
                    return
                
                # Career statistics by season
                batting_by_season = player_batting.groupby('Year')['runs_scored'].sum()
                bowling_by_season = player_bowling[player_bowling['wicket_confirmation'] == 1].groupby('Year').size()
                
                # Overall career stats
                total_runs = player_batting['runs_scored'].sum()
                total_balls_faced = len(player_batting)
                strike_rate = calculate_strike_rate(total_runs, total_balls_faced)
                
                total_wickets = player_bowling['wicket_confirmation'].sum()
                runs_conceded = player_bowling['runs_scored'].sum() + player_bowling['extras'].sum()
                balls_bowled = len(player_bowling)
                economy_rate = calculate_economy_rate(runs_conceded, balls_bowled / 6)
                
                # Display career summary
                career_html = f"""
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            padding: 20px; border-radius: 15px; color: white; margin-bottom: 20px;">
                    <h2>📈 {selected_player} - Career Overview</h2>
                    <div style="display: flex; justify-content: space-around; margin-top: 15px;">
                        <div style="text-align: center;">
                            <h3>🏏 Batting</h3>
                            <p><strong>Total Runs:</strong> {total_runs}</p>
                            <p><strong>Strike Rate:</strong> {strike_rate:.1f}</p>
                            <p><strong>Balls Faced:</strong> {total_balls_faced}</p>
                        </div>
                        <div style="text-align: center;">
                            <h3>🎳 Bowling</h3>
                            <p><strong>Total Wickets:</strong> {int(total_wickets)}</p>
                            <p><strong>Economy Rate:</strong> {economy_rate:.2f}</p>
                            <p><strong>Balls Bowled:</strong> {balls_bowled}</p>
                        </div>
                    </div>
                </div>
                """
                display(HTML(career_html))
                
                # Create career progression chart
                fig = make_subplots(
                    rows=2, cols=1,
                    subplot_titles=(f'{selected_player} - Runs by Season', f'{selected_player} - Wickets by Season'),
                    vertical_spacing=0.1
                )
                
                # Batting progression
                if len(batting_by_season) > 0:
                    fig.add_trace(
                        go.Scatter(x=batting_by_season.index, y=batting_by_season.values,
                                 mode='lines+markers', name='Runs', line_color='#e74c3c'),
                        row=1, col=1
                    )
                
                # Bowling progression
                if len(bowling_by_season) > 0:
                    fig.add_trace(
                        go.Scatter(x=bowling_by_season.index, y=bowling_by_season.values,
                                 mode='lines+markers', name='Wickets', line_color='#9b59b6'),
                        row=2, col=1
                    )
                
                fig.update_layout(
                    height=600,
                    title_text=f"Career Progression: {selected_player}",
                    title_x=0.5,
                    showlegend=False
                )
                
                fig.show()
        
        player_dropdown.observe(update_career_tracker, names='value')
        if all_players:
            update_career_tracker({'new': all_players[0]})
        
        return widgets.VBox([player_dropdown, output])
    
    def create_main_dashboard(self):
        """Create the main dashboard with all features"""
        
        # Welcome header
        welcome_html = """
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 30px; border-radius: 20px; color: white; text-align: center; margin-bottom: 30px;">
            <h1>🏏 IPL Analytics Professional Dashboard</h1>
            <h3>Comprehensive Cricket Analytics & Predictive Modeling Platform</h3>
            <p><strong>National Level Hackathon Project</strong></p>
            <p>Features: 10+ Interactive Dashboards | Advanced ML Models | Real-time Analytics</p>
        </div>
        """
        
        display(HTML(welcome_html))
        
        # Create tab layout
        tab_contents = [
            self.dashboards.create_season_insights_dashboard(),
            self.dashboards.create_venue_impact_dashboard(),
            self.dashboards.create_head_to_head_dashboard(),
            self.create_orange_purple_cap_tracker(),
            self.create_player_career_tracker(),
            self.models.create_match_outcome_predictor(),
            self.models.create_score_predictor(),
            self.models.create_playing_xi_recommender(),
        ]
        
        tab_titles = [
            "📊 Season Insights",
            "🏟️ Venue Impact",
            "⚔️ Head-to-Head",
            "🏆 Orange & Purple Cap",
            "📈 Player Career",
            "🎯 Match Predictor",
            "📊 Score Predictor",
            "👥 Playing XI"
        ]
        
        tab_widget = widgets.Tab(children=tab_contents)
        for i, title in enumerate(tab_titles):
            tab_widget.set_title(i, title)
        
        return tab_widget

# Initialize and run the application
def run_ipl_analytics():
    """Main function to run the IPL Analytics Dashboard"""
    try:
        app = IPLAnalyticsApp()
        dashboard = app.create_main_dashboard()
        display(dashboard)
        
        # Footer
        footer_html = """
        <div style="background: #2c3e50; color: white; padding: 20px; 
                    border-radius: 10px; text-align: center; margin-top: 30px;">
            <h4>🚀 IPL Analytics Professional Dashboard</h4>
            <p>Developed for National Level Hackathon | Advanced Cricket Analytics Platform</p>
            <p><strong>Features:</strong> Interactive Dashboards | ML Predictions | Real-time Insights</p>
        </div>
        """
        display(HTML(footer_html))
        
    except Exception as e:
        error_html = f"""
        <div style="background: #e74c3c; color: white; padding: 20px; border-radius: 10px;">
            <h3>❌ Error Loading Dashboard</h3>
            <p>{str(e)}</p>
            <p>Please ensure all required files are in the correct location.</p>
        </div>
        """
        display(HTML(error_html))

if __name__ == "__main__":
    run_ipl_analytics()

print("🎯 IPL Analytics Professional Dashboard Ready!")
