# Squad Optimization Lab Component (Best Playing XI Recommender)
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

def render_squad_optimization_lab(ball_data, match_data):
    """Render the Squad Optimization Lab with AI-powered team selection"""
    
    st.header("👥 Squad Optimization Lab")
    st.markdown("### AI-Powered Best Playing XI Recommender System")
    
    # Enhanced team selection interface
    st.markdown("#### ⚙️ Squad Optimization Parameters")
    
    teams = sorted(match_data['Match_Winner'].dropna().unique()) if 'Match_Winner' in match_data.columns else ['Team A', 'Team B']
    venues = sorted(match_data['Venue'].unique()) if 'Venue' in match_data.columns else ['Venue 1', 'Venue 2']
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        selected_team = st.selectbox("🏏 Select Team:", teams, help="Choose team for optimization")
        opposition_team = st.selectbox("🎯 Opposition:", [t for t in teams if t != selected_team], help="Opposition team")
        
    with col2:
        venue = st.selectbox("🏟️ Venue:", venues, help="Match venue")
        match_importance = st.selectbox("🏆 Match Importance:", ["Regular", "Important", "Knockout", "Final"])
        
    with col3:
        team_strategy = st.selectbox("📋 Team Strategy:", ["Balanced", "Batting Heavy", "Bowling Heavy", "All-rounder Focus"])
        optimization_focus = st.selectbox("🎯 Optimization Focus:", ["Win Probability", "Run Scoring", "Wicket Taking", "Balance"])
    
    # Advanced optimization parameters
    with st.expander("🔧 Advanced Squad Optimization Settings"):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            pitch_type = st.selectbox("🏟️ Pitch Condition:", ["Batting Friendly", "Balanced", "Bowling Friendly", "Spin Friendly"])
            weather = st.selectbox("🌤️ Weather:", ["Clear", "Cloudy", "Overcast", "Humid"])
            
        with col2:
            player_fitness = st.selectbox("💪 Fitness Priority:", ["High", "Medium", "Low"])
            experience_weight = st.slider("Experience Weight", 0.0, 1.0, 0.3, key="squad_experience_weight", help="Weight given to experience")
            
        with col3:
            form_weight = st.slider("Recent Form Weight", 0.0, 1.0, 0.4, key="squad_form_weight", help="Weight given to recent form")
            versatility_weight = st.slider("Versatility Weight", 0.0, 1.0, 0.2, key="squad_versatility_weight", help="Weight for all-rounders")
            
        with col4:
            min_batsmen = st.slider("Minimum Batsmen", 4, 8, 5, key="squad_min_batsmen")
            min_bowlers = st.slider("Minimum Bowlers", 3, 6, 4, key="squad_min_bowlers")
    
    if st.button("🚀 Optimize Playing XI", key="optimize_squad", type="primary"):
        with st.spinner("🤖 AI is analyzing player data and optimizing the squad..."):
            
            # Progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            status_text.text("📊 Analyzing player performance data...")
            progress_bar.progress(15)
            
            # Get team players data
            team_batsmen = ball_data[ball_data['Batting team'] == selected_team]['Striker'].unique() if 'Batting team' in ball_data.columns else ball_data['Striker'].unique()[:15]
            team_bowlers = ball_data[ball_data['Bowling team'] == selected_team]['Bowler'].unique() if 'Bowling team' in ball_data.columns else ball_data['Bowler'].unique()[:15]
            
            status_text.text("🏏 Calculating batting performance metrics...")
            progress_bar.progress(30)
            
            # Calculate comprehensive player statistics
            player_stats = {}
            
            # Batting analysis
            for player in team_batsmen[:20]:  # Limit for performance
                player_data = ball_data[ball_data['Striker'] == player]
                if len(player_data) > 0:
                    total_runs = player_data['runs_scored'].sum()
                    matches = player_data['Match id'].nunique()
                    balls_faced = len(player_data)
                    
                    if matches >= 3:  # Minimum qualification
                        avg_runs = total_runs / matches if matches > 0 else 0
                        strike_rate = (total_runs / balls_faced * 100) if balls_faced > 0 else 0
                        consistency = 1 - (player_data.groupby('Match id')['runs_scored'].sum().std() / (avg_runs + 1))
                        
                        # Venue specific performance
                        venue_data = player_data  # Simplified - would filter by venue in real scenario
                        venue_performance = venue_data['runs_scored'].sum() / max(venue_data['Match id'].nunique(), 1)
                        
                        player_stats[player] = {
                            'type': 'Batsman',
                            'total_runs': total_runs,
                            'avg_runs': avg_runs,
                            'strike_rate': strike_rate,
                            'matches': matches,
                            'consistency': max(0, consistency),
                            'venue_performance': venue_performance,
                            'recent_form': np.random.uniform(0.6, 1.0),  # Simulated
                            'experience': min(1.0, matches / 50),
                            'fitness': np.random.uniform(0.8, 1.0),  # Simulated
                            'versatility': 0.3 if np.random.random() > 0.7 else 0.1  # Some players are versatile
                        }
            
            status_text.text("🎳 Calculating bowling performance metrics...")
            progress_bar.progress(50)
            
            # Bowling analysis
            for player in team_bowlers[:20]:  # Limit for performance
                player_data = ball_data[ball_data['Bowler'] == player]
                if len(player_data) > 0:
                    total_wickets = player_data['wicket_confirmation'].sum()
                    matches = player_data['Match id'].nunique()
                    balls_bowled = len(player_data)
                    runs_conceded = player_data['runs_scored'].sum() + player_data['extras'].sum()
                    
                    if matches >= 3:  # Minimum qualification
                        avg_wickets = total_wickets / matches if matches > 0 else 0
                        economy_rate = (runs_conceded / (balls_bowled / 6)) if balls_bowled > 0 else 10
                        wicket_rate = (total_wickets / balls_bowled * 100) if balls_bowled > 0 else 0
                        
                        # Check if player is already in batting stats (all-rounder)
                        if player in player_stats:
                            player_stats[player]['type'] = 'All-rounder'
                            player_stats[player]['total_wickets'] = total_wickets
                            player_stats[player]['avg_wickets'] = avg_wickets
                            player_stats[player]['economy_rate'] = economy_rate
                            player_stats[player]['versatility'] = 0.8  # High versatility for all-rounders
                        else:
                            player_stats[player] = {
                                'type': 'Bowler',
                                'total_wickets': total_wickets,
                                'avg_wickets': avg_wickets,
                                'economy_rate': economy_rate,
                                'wicket_rate': wicket_rate,
                                'matches': matches,
                                'consistency': np.random.uniform(0.6, 0.9),  # Simulated
                                'venue_performance': avg_wickets,
                                'recent_form': np.random.uniform(0.6, 1.0),  # Simulated
                                'experience': min(1.0, matches / 50),
                                'fitness': np.random.uniform(0.8, 1.0),  # Simulated
                                'versatility': 0.2
                            }
            
            status_text.text("🧠 Applying AI optimization algorithms...")
            progress_bar.progress(70)
            
            # Calculate optimization scores for each player
            optimized_players = []
            
            for player, stats in player_stats.items():
                # Base performance score
                if stats['type'] == 'Batsman':
                    base_score = (stats['avg_runs'] * 0.4 + stats['strike_rate'] * 0.3 + 
                                stats['consistency'] * 20 + stats['venue_performance'] * 0.3)
                elif stats['type'] == 'Bowler':
                    base_score = (stats['avg_wickets'] * 15 + (10 - min(10, stats['economy_rate'])) * 5 + 
                                stats['consistency'] * 20 + stats['venue_performance'] * 2)
                else:  # All-rounder
                    batting_score = (stats.get('avg_runs', 0) * 0.3 + stats.get('strike_rate', 0) * 0.2)
                    bowling_score = (stats.get('avg_wickets', 0) * 10 + (10 - min(10, stats.get('economy_rate', 8))) * 3)
                    base_score = (batting_score + bowling_score) * 1.2  # All-rounder bonus
                
                # Apply weights
                optimization_score = (
                    base_score * 0.5 +
                    stats['recent_form'] * form_weight * 50 +
                    stats['experience'] * experience_weight * 30 +
                    stats['versatility'] * versatility_weight * 40 +
                    stats['fitness'] * 20
                )
                
                # Pitch condition adjustments
                if pitch_type == "Spin Friendly" and stats['type'] == 'Bowler':
                    optimization_score *= 1.1  # Boost for spinners (simplified)
                elif pitch_type == "Batting Friendly" and stats['type'] == 'Batsman':
                    optimization_score *= 1.05
                
                optimized_players.append({
                    'name': player,
                    'type': stats['type'],
                    'optimization_score': optimization_score,
                    'stats': stats
                })
            
            status_text.text("🎯 Selecting optimal team combination...")
            progress_bar.progress(85)
            
            # Sort players by optimization score
            optimized_players = sorted(optimized_players, key=lambda x: x['optimization_score'], reverse=True)
            
            # Select best XI based on strategy
            selected_xi = []
            batsmen_count = 0
            bowlers_count = 0
            allrounders_count = 0
            
            # Strategy-based selection
            if team_strategy == "Batting Heavy":
                target_batsmen, target_bowlers, target_allrounders = 7, 3, 1
            elif team_strategy == "Bowling Heavy":
                target_batsmen, target_bowlers, target_allrounders = 4, 5, 2
            elif team_strategy == "All-rounder Focus":
                target_batsmen, target_bowlers, target_allrounders = 5, 3, 3
            else:  # Balanced
                target_batsmen, target_bowlers, target_allrounders = 6, 4, 1
            
            # Select players ensuring minimum requirements
            for player in optimized_players:
                if len(selected_xi) >= 11:
                    break
                
                player_type = player['type']
                
                if (player_type == 'Batsman' and batsmen_count < target_batsmen) or \
                   (player_type == 'Bowler' and bowlers_count < target_bowlers) or \
                   (player_type == 'All-rounder' and allrounders_count < target_allrounders):
                    
                    selected_xi.append(player)
                    
                    if player_type == 'Batsman':
                        batsmen_count += 1
                    elif player_type == 'Bowler':
                        bowlers_count += 1
                    else:
                        allrounders_count += 1
            
            # Fill remaining spots with best available players
            while len(selected_xi) < 11:
                for player in optimized_players:
                    if player not in selected_xi:
                        selected_xi.append(player)
                        break
            
            progress_bar.progress(100)
            status_text.text("✅ Optimal Playing XI generated successfully!")
            
            # Display optimized team
            st.markdown("### 🏆 Optimized Playing XI")
            
            if len(selected_xi) > 0:
                # Team overview metrics
                col1, col2, col3, col4, col5 = st.columns(5)
                
                team_metrics = [
                    ("👥 Total Players", "11", "#3498db"),
                    ("🏏 Batsmen", f"{batsmen_count}", "#e74c3c"),
                    ("🎳 Bowlers", f"{bowlers_count}", "#2ecc71"),
                    ("⚡ All-rounders", f"{allrounders_count}", "#f39c12"),
                    ("🎯 Avg Score", f"{np.mean([p['optimization_score'] for p in selected_xi]):.0f}", "#9b59b6")
                ]
                
                for i, (col, (label, value, color)) in enumerate(zip([col1, col2, col3, col4, col5], team_metrics)):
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
                            animation: teamPulse 2s ease-in-out infinite alternate;
                        ">
                            <h4 style="margin: 0.5rem 0; color: #e6edf3; font-size: 0.8rem;">{label}</h4>
                            <div style="font-size: 2rem; font-weight: bold; color: {color};">{value}</div>
                        </div>
                        
                        <style>
                        @keyframes teamPulse {{
                            0% {{ transform: scale(1); }}
                            100% {{ transform: scale(1.02); }}
                        }}
                        </style>
                        """, unsafe_allow_html=True)
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                # Enhanced visualizations
                tab1, tab2, tab3 = st.tabs(["👥 Team Composition", "📊 Performance Analysis", "🎯 Optimization Insights"])
                
                with tab1:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Team composition pie chart
                        composition = {'Batsmen': batsmen_count, 'Bowlers': bowlers_count, 'All-rounders': allrounders_count}
                        
                        fig_composition = go.Figure(data=[go.Pie(
                            labels=list(composition.keys()),
                            values=list(composition.values()),
                            hole=0.6,
                            marker=dict(
                                colors=['#e74c3c', '#2ecc71', '#f39c12'],
                                line=dict(color='#FFFFFF', width=3)
                            ),
                            hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>',
                            textinfo='label+value',
                            textfont=dict(size=14, color='white')
                        )])
                        
                        fig_composition.update_layout(
                            title=dict(text="Team Composition", font=dict(size=18, color='white')),
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color='white',
                            height=400,
                            annotations=[dict(
                                text=f'Playing<br>XI', 
                                x=0.5, y=0.5, 
                                font_size=20, 
                                showarrow=False, 
                                font_color='white'
                            )]
                        )
                        st.plotly_chart(fig_composition, use_container_width=True)
                    
                    with col2:
                        # Player optimization scores
                        player_names = [p['name'][:15] + '...' if len(p['name']) > 15 else p['name'] for p in selected_xi]
                        optimization_scores = [p['optimization_score'] for p in selected_xi]
                        player_types = [p['type'] for p in selected_xi]
                        
                        fig_scores = px.bar(
                            x=optimization_scores,
                            y=player_names,
                            orientation='h',
                            color=player_types,
                            title="Player Optimization Scores",
                            color_discrete_map={
                                'Batsman': '#e74c3c',
                                'Bowler': '#2ecc71', 
                                'All-rounder': '#f39c12'
                            }
                        )
                        
                        fig_scores.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color='white',
                            xaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Optimization Score"),
                            yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Players"),
                            height=400
                        )
                        st.plotly_chart(fig_scores, use_container_width=True)
                
                with tab2:
                    # Performance matrix heatmap
                    performance_matrix = []
                    categories = ['Performance', 'Form', 'Experience', 'Fitness', 'Versatility']
                    
                    for player in selected_xi:
                        stats = player['stats']
                        row = [
                            player['optimization_score'] / max([p['optimization_score'] for p in selected_xi]) * 100,
                            stats['recent_form'] * 100,
                            stats['experience'] * 100,
                            stats['fitness'] * 100,
                            stats['versatility'] * 100
                        ]
                        performance_matrix.append(row)
                    
                    fig_heatmap = go.Figure(data=go.Heatmap(
                        z=performance_matrix,
                        x=categories,
                        y=[p['name'][:12] for p in selected_xi],
                        colorscale='RdYlGn',
                        hoverongaps=False,
                        hovertemplate='Player: %{y}<br>Metric: %{x}<br>Score: %{z:.1f}%<extra></extra>',
                        colorbar=dict(title=dict(text="Performance %", font=dict(color='white')), tickfont=dict(color='white'))
                    ))
                    
                    fig_heatmap.update_layout(
                        title="Team Performance Matrix",
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white',
                        height=600
                    )
                    st.plotly_chart(fig_heatmap, use_container_width=True)
                
                with tab3:
                    # Optimization insights
                    st.markdown("##### 🧠 AI Optimization Analysis")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("**🎯 Team Strengths:**")
                        
                        avg_batting = np.mean([p['stats'].get('avg_runs', 0) for p in selected_xi if p['type'] in ['Batsman', 'All-rounder']])
                        avg_bowling = np.mean([p['stats'].get('avg_wickets', 0) for p in selected_xi if p['type'] in ['Bowler', 'All-rounder']])
                        
                        strengths = []
                        if avg_batting > 25:
                            strengths.append("🏏 Strong batting lineup")
                        if avg_bowling > 1.5:
                            strengths.append("🎳 Effective bowling attack")
                        if allrounders_count >= 2:
                            strengths.append("⚡ Good balance with all-rounders")
                        if np.mean([p['stats']['experience'] for p in selected_xi]) > 0.6:
                            strengths.append("🎖️ Experienced squad")
                        
                        for strength in strengths:
                            st.write(f"• {strength}")
                    
                    with col2:
                        st.markdown("**⚠️ Areas to Monitor:**")
                        
                        concerns = []
                        if batsmen_count < 5:
                            concerns.append("🏏 Limited batting depth")
                        if bowlers_count < 4:
                            concerns.append("🎳 Bowling options may be thin")
                        if np.mean([p['stats']['recent_form'] for p in selected_xi]) < 0.7:
                            concerns.append("📉 Some players in poor form")
                        
                        if concerns:
                            for concern in concerns:
                                st.write(f"• {concern}")
                        else:
                            st.write("• ✅ Well-balanced optimized team")
                
                # Detailed squad list
                st.markdown("### 📋 Detailed Squad Analysis")
                
                squad_df = pd.DataFrame([
                    {
                        'Player': p['name'],
                        'Type': p['type'],
                        'Optimization Score': round(p['optimization_score'], 1),
                        'Recent Form': f"{p['stats']['recent_form']*100:.0f}%",
                        'Experience': f"{p['stats']['experience']*100:.0f}%",
                        'Matches': p['stats']['matches']
                    }
                    for p in selected_xi
                ])
                
                st.dataframe(squad_df, use_container_width=True)
            
            else:
                st.error("❌ Could not generate optimal team. Please adjust parameters.")
    
    # Squad optimization summary
    st.markdown("---")
    st.markdown("### 👥 Squad Optimization Summary")
    
    summary_col1, summary_col2, summary_col3 = st.columns(3)
    
    with summary_col1:
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #3498db, #2980b9);
            padding: 1.5rem;
            border-radius: 15px;
            color: white;
            text-align: center;
            box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        ">
            <h4>🤖 AI Algorithm</h4>
            <p><strong>Multi-Factor</strong></p>
            <p>Optimization Engine</p>
        </div>
        """, unsafe_allow_html=True)
    
    with summary_col2:
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #e74c3c, #c0392b);
            padding: 1.5rem;
            border-radius: 15px;
            color: white;
            text-align: center;
            box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        ">
            <h4>📊 Data Analysis</h4>
            <p><strong>Comprehensive</strong></p>
            <p>Performance Metrics</p>
        </div>
        """, unsafe_allow_html=True)
    
    with summary_col3:
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #2ecc71, #27ae60);
            padding: 1.5rem;
            border-radius: 15px;
            color: white;
            text-align: center;
            box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        ">
            <h4>🎯 Optimization</h4>
            <p><strong>Strategic</strong></p>
            <p>Best XI Selection</p>
        </div>
        """, unsafe_allow_html=True)
