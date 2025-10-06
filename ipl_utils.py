# IPL Analytics Utility Functions
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px

# Color schemes for consistent visualization
TEAM_COLORS = {
    'Chennai Super Kings': '#FFFF3C',
    'Mumbai Indians': '#004BA0',
    'Royal Challengers Bangalore': '#EC1C24',
    'Kolkata Knight Riders': '#3A225D',
    'Delhi Capitals': '#17479E',
    'Punjab Kings': '#ED1A37',
    'Rajasthan Royals': '#E8298A',
    'Sunrisers Hyderabad': '#FF822A',
    'Gujarat Titans': '#1B2951',
    'Lucknow Super Giants': '#E31E24'
}

def create_metric_card(title, value, subtitle="", color="#1f77b4"):
    """Create a metric card for dashboard display"""
    return f"""
    <div style="
        background: linear-gradient(135deg, {color}20, {color}10);
        border-left: 4px solid {color};
        padding: 20px;
        margin: 10px 0;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    ">
        <h3 style="margin: 0; color: {color}; font-size: 14px; font-weight: 600;">{title}</h3>
        <h1 style="margin: 5px 0; color: #2c3e50; font-size: 32px; font-weight: 700;">{value}</h1>
        <p style="margin: 0; color: #7f8c8d; font-size: 12px;">{subtitle}</p>
    </div>
    """

def get_team_stats(team_name, match_data, season=None):
    """Get comprehensive team statistics"""
    if season:
        team_matches = match_data[(match_data['Teams'].str.contains(team_name)) & 
                                 (match_data['Year'] == season)]
    else:
        team_matches = match_data[match_data['Teams'].str.contains(team_name)]
    
    wins = len(team_matches[team_matches['Match_Winner'] == team_name])
    total_matches = len(team_matches)
    win_rate = (wins / total_matches * 100) if total_matches > 0 else 0
    
    return {
        'total_matches': total_matches,
        'wins': wins,
        'losses': total_matches - wins,
        'win_rate': win_rate
    }

def calculate_strike_rate(runs, balls):
    """Calculate strike rate"""
    return (runs / balls * 100) if balls > 0 else 0

def calculate_economy_rate(runs, overs):
    """Calculate economy rate"""
    return (runs / overs) if overs > 0 else 0

def get_player_stats(player_name, ball_data):
    """Get comprehensive player statistics"""
    # Batting stats
    batting_data = ball_data[ball_data['Striker'] == player_name]
    total_runs = batting_data['runs_scored'].sum()
    total_balls = len(batting_data)
    strike_rate = calculate_strike_rate(total_runs, total_balls)
    
    # Bowling stats
    bowling_data = ball_data[ball_data['Bowler'] == player_name]
    wickets = bowling_data['wicket_confirmation'].sum()
    runs_conceded = bowling_data['runs_scored'].sum() + bowling_data['extras'].sum()
    balls_bowled = len(bowling_data)
    overs_bowled = balls_bowled / 6
    economy_rate = calculate_economy_rate(runs_conceded, overs_bowled)
    
    return {
        'batting': {
            'runs': total_runs,
            'balls': total_balls,
            'strike_rate': strike_rate
        },
        'bowling': {
            'wickets': wickets,
            'runs_conceded': runs_conceded,
            'economy_rate': economy_rate,
            'balls_bowled': balls_bowled
        }
    }

def create_comparison_chart(data1, data2, labels, title, color1="#e74c3c", color2="#3498db"):
    """Create a comparison chart between two datasets"""
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name=labels[0],
        x=list(data1.keys()),
        y=list(data1.values()),
        marker_color=color1
    ))
    
    fig.add_trace(go.Bar(
        name=labels[1],
        x=list(data2.keys()),
        y=list(data2.values()),
        marker_color=color2
    ))
    
    fig.update_layout(
        title=title,
        barmode='group',
        height=500
    )
    
    return fig

def calculate_team_form(team_name, match_data, last_n_matches=5):
    """Calculate recent form of a team"""
    team_matches = match_data[match_data['Teams'].str.contains(team_name)].sort_values('Date', ascending=False)
    recent_matches = team_matches.head(last_n_matches)
    wins = len(recent_matches[recent_matches['Match_Winner'] == team_name])
    return wins / len(recent_matches) if len(recent_matches) > 0 else 0

def get_venue_stats(venue_name, match_data):
    """Get venue-specific statistics"""
    venue_matches = match_data[match_data['Venue'] == venue_name]
    
    avg_first_innings = venue_matches['First_Innings_Score'].mean()
    avg_second_innings = venue_matches['Second_Innings_Score'].mean()
    
    # Toss impact
    toss_win_match_win = len(venue_matches[venue_matches['Toss_Winner'] == venue_matches['Match_Winner']])
    toss_impact = (toss_win_match_win / len(venue_matches) * 100) if len(venue_matches) > 0 else 0
    
    # Bat vs Field preference
    bat_first = len(venue_matches[venue_matches['Toss_Decision'] == 'bat'])
    field_first = len(venue_matches[venue_matches['Toss_Decision'] == 'field'])
    
    return {
        'total_matches': len(venue_matches),
        'avg_first_innings': avg_first_innings,
        'avg_second_innings': avg_second_innings,
        'toss_impact': toss_impact,
        'bat_first_preference': bat_first / len(venue_matches) * 100 if len(venue_matches) > 0 else 0,
        'field_first_preference': field_first / len(venue_matches) * 100 if len(venue_matches) > 0 else 0
    }

print("🛠️ IPL Analytics utility functions loaded successfully!")
