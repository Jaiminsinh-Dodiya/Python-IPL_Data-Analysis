# IPL Analytics Dashboards - Professional Implementation
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
import ipywidgets as widgets
from IPython.display import display, HTML, clear_output
from ipl_utils import *

class IPLDashboards:
    def __init__(self, ball_data, match_data, player_data, team_data):
        self.ball_data = ball_data
        self.match_data = match_data
        self.player_data = player_data
        self.team_data = team_data
        
    def create_season_insights_dashboard(self):
        """Dashboard 1: Season Insights Dashboard"""
        seasons = sorted(self.ball_data['Year'].unique())
        season_dropdown = widgets.Dropdown(
            options=['All Seasons'] + [str(s) for s in seasons],
            value='All Seasons',
            description='Season:',
            style={'description_width': 'initial'}
        )
        
        output = widgets.Output()
        
        def update_season_dashboard(change):
            with output:
                clear_output(wait=True)
                
                selected_season = change['new']
                
                if selected_season == 'All Seasons':
                    season_data = self.ball_data.copy()
                    match_season_data = self.match_data.copy()
                    title_suffix = "(All Seasons)"
                else:
                    season_year = int(selected_season)
                    season_data = self.ball_data[self.ball_data['Year'] == season_year]
                    match_season_data = self.match_data[self.match_data['Year'] == season_year]
                    title_suffix = f"({selected_season})"
                
                # Key Metrics
                total_runs = season_data['runs_scored'].sum()
                total_wickets = season_data['wicket_confirmation'].sum()
                total_matches = match_season_data['Match_ID'].nunique()
                total_sixes = len(season_data[season_data['runs_scored'] == 6])
                total_fours = len(season_data[season_data['runs_scored'] == 4])
                
                # Display metrics
                metrics_html = f"""
                <div style="display: flex; flex-wrap: wrap; gap: 15px; margin-bottom: 20px;">
                    {create_metric_card("Total Runs", f"{total_runs:,}", "Runs scored", "#e74c3c")}
                    {create_metric_card("Total Wickets", f"{int(total_wickets):,}", "Wickets taken", "#9b59b6")}
                    {create_metric_card("Total Matches", f"{total_matches:,}", "Matches played", "#3498db")}
                    {create_metric_card("Sixes Hit", f"{total_sixes:,}", "Maximum hits", "#f39c12")}
                    {create_metric_card("Fours Hit", f"{total_fours:,}", "Boundary hits", "#27ae60")}
                </div>
                """
                display(HTML(metrics_html))
                
                # Create comprehensive analysis
                fig = make_subplots(
                    rows=2, cols=2,
                    subplot_titles=(
                        f'Runs Scored by Team {title_suffix}',
                        f'Win Rate by Team {title_suffix}',
                        f'Top Run Scorers {title_suffix}',
                        f'Top Wicket Takers {title_suffix}'
                    ),
                    specs=[[{"type": "bar"}, {"type": "bar"}],
                           [{"type": "bar"}, {"type": "bar"}]]
                )
                
                # Team runs analysis
                team_runs = season_data.groupby('Batting team')['runs_scored'].sum().sort_values(ascending=False)
                fig.add_trace(
                    go.Bar(x=team_runs.index, y=team_runs.values, 
                           name='Runs', marker_color='#e74c3c'),
                    row=1, col=1
                )
                
                # Win rate analysis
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
                
                win_rate_df = pd.DataFrame({'Team': teams, 'Win_Rate': win_rates}).sort_values('Win_Rate', ascending=False)
                
                fig.add_trace(
                    go.Bar(x=win_rate_df['Team'], y=win_rate_df['Win_Rate'],
                           name='Win Rate %', marker_color='#27ae60'),
                    row=1, col=2
                )
                
                # Top performers
                top_batsmen = season_data.groupby('Striker')['runs_scored'].sum().sort_values(ascending=False).head(10)
                fig.add_trace(
                    go.Bar(x=top_batsmen.values, y=top_batsmen.index, 
                           orientation='h', name='Runs', marker_color='#f39c12'),
                    row=2, col=1
                )
                
                top_bowlers = season_data[season_data['wicket_confirmation'] == 1].groupby('Bowler').size().sort_values(ascending=False).head(10)
                fig.add_trace(
                    go.Bar(x=top_bowlers.values, y=top_bowlers.index,
                           orientation='h', name='Wickets', marker_color='#9b59b6'),
                    row=2, col=2
                )
                
                fig.update_layout(
                    height=800,
                    title_text=f"IPL Season Insights Dashboard {title_suffix}",
                    title_x=0.5,
                    showlegend=False
                )
                
                fig.show()
        
        season_dropdown.observe(update_season_dashboard, names='value')
        update_season_dashboard({'new': 'All Seasons'})
        
        return widgets.VBox([season_dropdown, output])
    
    def create_venue_impact_dashboard(self):
        """Dashboard 2: Venue Impact Dashboard"""
        venues = sorted(self.match_data['Venue'].unique())
        venue_dropdown = widgets.Dropdown(
            options=['All Venues'] + venues,
            value='All Venues',
            description='Venue:',
            style={'description_width': 'initial'}
        )
        
        output = widgets.Output()
        
        def update_venue_dashboard(change):
            with output:
                clear_output(wait=True)
                
                selected_venue = change['new']
                
                if selected_venue == 'All Venues':
                    venue_data = self.match_data.copy()
                    title_suffix = "(All Venues)"
                else:
                    venue_data = self.match_data[self.match_data['Venue'] == selected_venue]
                    title_suffix = f"({selected_venue})"
                
                # Calculate venue statistics
                venue_stats = get_venue_stats(selected_venue, self.match_data) if selected_venue != 'All Venues' else {}
                
                total_matches = len(venue_data)
                avg_first_innings = venue_data['First_Innings_Score'].mean()
                avg_second_innings = venue_data['Second_Innings_Score'].mean()
                
                # Toss impact analysis
                toss_win_match_win = len(venue_data[venue_data['Toss_Winner'] == venue_data['Match_Winner']])
                toss_impact = (toss_win_match_win / total_matches * 100) if total_matches > 0 else 0
                
                # Display metrics
                metrics_html = f"""
                <div style="display: flex; flex-wrap: wrap; gap: 15px; margin-bottom: 20px;">
                    {create_metric_card("Total Matches", f"{total_matches:,}", "Matches played", "#3498db")}
                    {create_metric_card("Avg 1st Innings", f"{avg_first_innings:.1f}", "Average score", "#e74c3c")}
                    {create_metric_card("Avg 2nd Innings", f"{avg_second_innings:.1f}", "Average score", "#27ae60")}
                    {create_metric_card("Toss Impact", f"{toss_impact:.1f}%", "Toss winners who win match", "#f39c12")}
                </div>
                """
                display(HTML(metrics_html))
                
                # Create venue analysis plots
                fig = make_subplots(
                    rows=2, cols=2,
                    subplot_titles=(
                        'Average Scores by Venue (Top 10)',
                        f'Toss Decision Impact {title_suffix}',
                        f'Score Distribution {title_suffix}',
                        f'Win Type Analysis {title_suffix}'
                    ),
                    specs=[[{"type": "bar"}, {"type": "pie"}],
                           [{"type": "histogram"}, {"type": "bar"}]]
                )
                
                # Average scores by venue
                if selected_venue == 'All Venues':
                    venue_avg_scores = self.match_data.groupby('Venue')['First_Innings_Score'].mean().sort_values(ascending=False).head(10)
                    fig.add_trace(
                        go.Bar(x=venue_avg_scores.index, y=venue_avg_scores.values,
                               name='Avg Score', marker_color='#e74c3c'),
                        row=1, col=1
                    )
                    fig.update_xaxes(tickangle=45, row=1, col=1)
                else:
                    innings_comparison = [avg_first_innings, avg_second_innings]
                    innings_labels = ['1st Innings', '2nd Innings']
                    fig.add_trace(
                        go.Bar(x=innings_labels, y=innings_comparison,
                               name='Average Score', marker_color=['#e74c3c', '#27ae60']),
                        row=1, col=1
                    )
                
                # Toss decision distribution
                toss_decisions = venue_data['Toss_Decision'].value_counts()
                fig.add_trace(
                    go.Pie(labels=toss_decisions.index, values=toss_decisions.values,
                           name="Toss Decisions"),
                    row=1, col=2
                )
                
                # Score distribution
                fig.add_trace(
                    go.Histogram(x=venue_data['First_Innings_Score'], 
                               name='1st Innings', opacity=0.7, marker_color='#e74c3c'),
                    row=2, col=1
                )
                
                # Win type analysis
                win_types = venue_data['Win_Type'].value_counts()
                fig.add_trace(
                    go.Bar(x=win_types.index, y=win_types.values,
                           name='Win Types', marker_color='#9b59b6'),
                    row=2, col=2
                )
                
                fig.update_layout(
                    height=800,
                    title_text=f"Venue Impact Analysis {title_suffix}",
                    title_x=0.5,
                    showlegend=False
                )
                
                fig.show()
        
        venue_dropdown.observe(update_venue_dashboard, names='value')
        update_venue_dashboard({'new': 'All Venues'})
        
        return widgets.VBox([venue_dropdown, output])
    
    def create_head_to_head_dashboard(self):
        """Dashboard 3: Head-to-Head Analysis"""
        teams = sorted(self.match_data['Match_Winner'].dropna().unique())
        
        team1_dropdown = widgets.Dropdown(
            options=teams,
            value=teams[0] if teams else None,
            description='Team 1:',
            style={'description_width': 'initial'}
        )
        
        team2_dropdown = widgets.Dropdown(
            options=teams,
            value=teams[1] if len(teams) > 1 else teams[0],
            description='Team 2:',
            style={'description_width': 'initial'}
        )
        
        output = widgets.Output()
        
        def update_h2h_dashboard(change):
            with output:
                clear_output(wait=True)
                
                team1 = team1_dropdown.value
                team2 = team2_dropdown.value
                
                if team1 == team2:
                    display(HTML("<p style='color: red;'>Please select different teams for comparison.</p>"))
                    return
                
                # Get head-to-head matches
                h2h_matches = self.match_data[
                    (self.match_data['Teams'].str.contains(team1)) & 
                    (self.match_data['Teams'].str.contains(team2))
                ]
                
                if len(h2h_matches) == 0:
                    display(HTML(f"<p style='color: orange;'>No matches found between {team1} and {team2}.</p>"))
                    return
                
                # Calculate head-to-head stats
                team1_wins = len(h2h_matches[h2h_matches['Match_Winner'] == team1])
                team2_wins = len(h2h_matches[h2h_matches['Match_Winner'] == team2])
                total_matches = len(h2h_matches)
                
                # Display metrics
                metrics_html = f"""
                <div style="display: flex; flex-wrap: wrap; gap: 15px; margin-bottom: 20px;">
                    {create_metric_card("Total Matches", f"{total_matches:,}", "Head-to-head", "#3498db")}
                    {create_metric_card(f"{team1} Wins", f"{team1_wins:,}", f"Win rate: {team1_wins/total_matches*100:.1f}%", "#e74c3c")}
                    {create_metric_card(f"{team2} Wins", f"{team2_wins:,}", f"Win rate: {team2_wins/total_matches*100:.1f}%", "#27ae60")}
                </div>
                """
                display(HTML(metrics_html))
                
                # Create comparison charts
                fig = make_subplots(
                    rows=2, cols=2,
                    subplot_titles=(
                        'Head-to-Head Record',
                        'Wins by Season',
                        'Average Scores When Batting First',
                        'Recent Form (Last 5 Matches)'
                    ),
                    specs=[[{"type": "pie"}, {"type": "bar"}],
                           [{"type": "bar"}, {"type": "bar"}]]
                )
                
                # H2H pie chart
                fig.add_trace(
                    go.Pie(labels=[team1, team2], values=[team1_wins, team2_wins],
                           marker_colors=['#e74c3c', '#27ae60']),
                    row=1, col=1
                )
                
                # Wins by season
                h2h_by_season = h2h_matches.groupby(['Year', 'Match_Winner']).size().unstack(fill_value=0)
                if team1 in h2h_by_season.columns:
                    fig.add_trace(
                        go.Bar(x=h2h_by_season.index, y=h2h_by_season[team1],
                               name=team1, marker_color='#e74c3c'),
                        row=1, col=2
                    )
                if team2 in h2h_by_season.columns:
                    fig.add_trace(
                        go.Bar(x=h2h_by_season.index, y=h2h_by_season[team2],
                               name=team2, marker_color='#27ae60'),
                        row=1, col=2
                    )
                
                fig.update_layout(
                    height=800,
                    title_text=f"Head-to-Head Analysis: {team1} vs {team2}",
                    title_x=0.5
                )
                
                fig.show()
        
        team1_dropdown.observe(update_h2h_dashboard, names='value')
        team2_dropdown.observe(update_h2h_dashboard, names='value')
        update_h2h_dashboard({'new': team1_dropdown.value})
        
        return widgets.VBox([
            widgets.HBox([team1_dropdown, team2_dropdown]),
            output
        ])

print("🎯 IPL Dashboards class created successfully!")
