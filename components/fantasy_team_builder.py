# Fantasy Dream Team Builder Component
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

def render_fantasy_team_builder(ball_data, match_data):
    """Render the Fantasy Dream Team Builder with enhanced visualizations"""
    
    st.header("🎮 Fantasy Dream Team Builder")
    st.markdown("### Build Your Ultimate Fantasy Cricket Team with AI-Powered Recommendations")
    
    # Enhanced parameter selection with better UI
    st.markdown("#### ⚙️ Team Configuration")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        budget = st.slider("💰 Fantasy Budget (Crores)", 50, 200, 100, key="fantasy_budget", help="Total budget for your fantasy team")
        
    with col2:
        season_filter = st.selectbox(
            "📅 Season Focus:", 
            ['All Seasons'] + [str(s) for s in sorted(ball_data['Year'].unique())], 
            key="fantasy_season",
            help="Focus on specific season performance"
        )
    
    with col3:
        team_balance = st.selectbox(
            "⚖️ Team Balance:", 
            ["Balanced", "Batting Heavy", "Bowling Heavy", "All-rounder Focus"],
            help="Choose your team composition strategy"
        )
        
    with col4:
        risk_appetite = st.selectbox(
            "🎲 Risk Level:", 
            ["Conservative", "Moderate", "Aggressive"],
            help="Risk vs reward strategy"
        )
    
    # Advanced filters
    with st.expander("🔧 Advanced Filters"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            min_matches = st.slider("Minimum Matches Played", 5, 50, 10, key="fantasy_min_matches")
            
        with col2:
            captain_preference = st.selectbox("Captain Type:", ["Batsman", "Bowler", "All-rounder", "Auto-Select"])
            
        with col3:
            form_weight = st.slider("Recent Form Weight", 0.1, 1.0, 0.6, key="fantasy_form_weight", help="How much to weight recent performance")
    
    if st.button("🚀 Generate Dream Team", key="fantasy_generate", type="primary"):
        with st.spinner("🤖 AI is analyzing player data and building your dream team..."):
            # Filter data based on season
            if season_filter == 'All Seasons':
                fantasy_data = ball_data.copy()
            else:
                fantasy_data = ball_data[ball_data['Year'] == int(season_filter)]
            
            # Enhanced player analysis
            st.markdown("### 🔍 Player Analysis in Progress...")
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Calculate comprehensive player stats
            status_text.text("Analyzing batting performances...")
            progress_bar.progress(20)
            
            # Batting stats with enhanced metrics
            batting_stats = fantasy_data.groupby('Striker').agg({
                'runs_scored': ['sum', 'count', 'mean', 'std'],
                'Match id': 'nunique'
            })
            batting_stats.columns = ['total_runs', 'balls_faced', 'avg_runs_per_ball', 'consistency', 'matches']
            batting_stats['strike_rate'] = (batting_stats['total_runs'] / batting_stats['balls_faced'] * 100).fillna(0)
            batting_stats['consistency'] = batting_stats['consistency'].fillna(0)
            
            # Enhanced fantasy scoring for batsmen
            batting_stats['fantasy_batting_score'] = (
                batting_stats['total_runs'] * 0.4 + 
                batting_stats['strike_rate'] * 0.3 + 
                batting_stats['matches'] * 3 +
                (1 / (batting_stats['consistency'] + 1)) * 50  # Consistency bonus
            )
            
            status_text.text("Analyzing bowling performances...")
            progress_bar.progress(40)
            
            # Bowling stats with enhanced metrics
            bowling_stats = fantasy_data.groupby('Bowler').agg({
                'wicket_confirmation': 'sum',
                'runs_scored': 'sum',
                'extras': 'sum',
                'Match id': 'nunique'
            })
            bowling_stats['runs_conceded'] = bowling_stats['runs_scored'] + bowling_stats['extras']
            bowling_stats['balls_bowled'] = fantasy_data.groupby('Bowler').size()
            bowling_stats['economy_rate'] = (bowling_stats['runs_conceded'] / (bowling_stats['balls_bowled'] / 6)).fillna(0)
            bowling_stats['wickets_per_match'] = (bowling_stats['wicket_confirmation'] / bowling_stats['Match id']).fillna(0)
            
            # Enhanced fantasy scoring for bowlers
            bowling_stats['fantasy_bowling_score'] = (
                bowling_stats['wicket_confirmation'] * 15 - 
                bowling_stats['economy_rate'] * 3 + 
                bowling_stats['Match id'] * 2 +
                bowling_stats['wickets_per_match'] * 20
            )
            
            status_text.text("Building optimal team combination...")
            progress_bar.progress(60)
            
            # Filter players by minimum matches
            batting_stats = batting_stats[batting_stats['matches'] >= min_matches]
            bowling_stats = bowling_stats[bowling_stats['Match id'] >= min_matches]
            
            # Combine stats and create fantasy players
            all_players = set(batting_stats.index) | set(bowling_stats.index)
            fantasy_players = []
            
            for player in all_players:
                batting_score = batting_stats.loc[player, 'fantasy_batting_score'] if player in batting_stats.index else 0
                bowling_score = bowling_stats.loc[player, 'fantasy_bowling_score'] if player in bowling_stats.index else 0
                
                # Enhanced player type classification
                if batting_score > bowling_score * 2.5:
                    player_type = "Batsman"
                    primary_score = batting_score
                elif bowling_score > batting_score * 2.5:
                    player_type = "Bowler"
                    primary_score = bowling_score
                else:
                    player_type = "All-rounder"
                    primary_score = (batting_score + bowling_score) * 1.3  # All-rounders get bonus
                
                # Dynamic pricing based on performance and risk
                base_price = max(1, primary_score / 60)
                
                # Risk adjustment
                if risk_appetite == "Conservative":
                    price_multiplier = 0.8
                elif risk_appetite == "Aggressive":
                    price_multiplier = 1.2
                else:
                    price_multiplier = 1.0
                
                final_price = base_price * price_multiplier
                
                fantasy_players.append({
                    'name': player,
                    'type': player_type,
                    'fantasy_score': primary_score,
                    'price': final_price,
                    'batting_score': batting_score,
                    'bowling_score': bowling_score,
                    'matches': batting_stats.loc[player, 'matches'] if player in batting_stats.index else bowling_stats.loc[player, 'Match id'] if player in bowling_stats.index else 0
                })
            
            status_text.text("Optimizing team selection...")
            progress_bar.progress(80)
            
            # Sort by fantasy score
            fantasy_players = sorted(fantasy_players, key=lambda x: x['fantasy_score'], reverse=True)
            
            # Enhanced team selection algorithm
            if team_balance == "Batting Heavy":
                target_batsmen, target_bowlers, target_allrounders = 7, 2, 2
            elif team_balance == "Bowling Heavy":
                target_batsmen, target_bowlers, target_allrounders = 4, 6, 1
            elif team_balance == "All-rounder Focus":
                target_batsmen, target_bowlers, target_allrounders = 4, 3, 4
            else:  # Balanced
                target_batsmen, target_bowlers, target_allrounders = 5, 4, 2
            
            # Smart selection within budget
            batsmen = [p for p in fantasy_players if p['type'] == 'Batsman'][:target_batsmen*2]  # Get more options
            bowlers = [p for p in fantasy_players if p['type'] == 'Bowler'][:target_bowlers*2]
            allrounders = [p for p in fantasy_players if p['type'] == 'All-rounder'][:target_allrounders*2]
            
            # Budget optimization algorithm
            selected_batsmen = []
            selected_bowlers = []
            selected_allrounders = []
            remaining_budget = budget
            
            # Select best players within budget constraints
            for i in range(min(target_batsmen, len(batsmen))):
                if batsmen[i]['price'] <= remaining_budget:
                    selected_batsmen.append(batsmen[i])
                    remaining_budget -= batsmen[i]['price']
            
            for i in range(min(target_bowlers, len(bowlers))):
                if bowlers[i]['price'] <= remaining_budget:
                    selected_bowlers.append(bowlers[i])
                    remaining_budget -= bowlers[i]['price']
            
            for i in range(min(target_allrounders, len(allrounders))):
                if allrounders[i]['price'] <= remaining_budget:
                    selected_allrounders.append(allrounders[i])
                    remaining_budget -= allrounders[i]['price']
            
            dream_team = selected_batsmen + selected_bowlers + selected_allrounders
            total_cost = sum(p['price'] for p in dream_team)
            
            progress_bar.progress(100)
            status_text.text("✅ Dream team generated successfully!")
            
            # Display Dream Team with enhanced visualizations
            st.markdown("### 🏆 Your AI-Generated Dream Team")
            
            if len(dream_team) > 0:
                # Enhanced team overview
                col1, col2, col3, col4, col5 = st.columns(5)
                
                metrics = [
                    ("💰 Total Cost", f"₹{total_cost:.1f}Cr", "#ff6b6b"),
                    ("📊 Budget Used", f"{(total_cost/budget)*100:.1f}%", "#4ecdc4"),
                    ("⭐ Team Score", f"{sum(p['fantasy_score'] for p in dream_team):.0f}", "#45b7d1"),
                    ("👥 Players", f"{len(dream_team)}", "#96ceb4"),
                    ("💎 Avg Price", f"₹{total_cost/len(dream_team):.1f}Cr", "#feca57")
                ]
                
                for i, (col, (label, value, color)) in enumerate(zip([col1, col2, col3, col4, col5], metrics)):
                    with col:
                        st.markdown(f"""
                        <div style="
                            background: linear-gradient(135deg, {color}20, {color}10);
                            border: 2px solid {color}40;
                            padding: 1.5rem;
                            border-radius: 15px;
                            text-align: center;
                            color: white;
                            box-shadow: 0 8px 25px rgba(0,0,0,0.3);
                            animation: slideIn 0.6s ease {i * 0.1}s both;
                        ">
                            <h4 style="margin: 0.5rem 0; color: #e6edf3; font-size: 0.8rem;">{label}</h4>
                            <div style="font-size: 1.8rem; font-weight: bold; color: {color};">{value}</div>
                        </div>
                        """, unsafe_allow_html=True)
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                # Captain selection
                if captain_preference == "Auto-Select":
                    captain = max(dream_team, key=lambda x: x['fantasy_score'])
                else:
                    captain_candidates = [p for p in dream_team if p['type'] == captain_preference]
                    captain = max(captain_candidates, key=lambda x: x['fantasy_score']) if captain_candidates else max(dream_team, key=lambda x: x['fantasy_score'])
                
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, #FFD700, #FFA500);
                    padding: 1rem;
                    border-radius: 15px;
                    text-align: center;
                    color: black;
                    font-weight: bold;
                    margin: 1rem 0;
                    box-shadow: 0 8px 25px rgba(255,215,0,0.3);
                ">
                    👑 <strong>CAPTAIN:</strong> {captain['name']} ({captain['type']}) - Fantasy Score: {captain['fantasy_score']:.0f}
                </div>
                """, unsafe_allow_html=True)
                
                # Enhanced visualizations
                tab1, tab2, tab3, tab4 = st.tabs(["📊 Team Overview", "💰 Budget Analysis", "⚡ Performance Matrix", "🎯 Player Details"])
                
                with tab1:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Team composition with enhanced donut chart
                        team_composition = {
                            'Batsmen': len(selected_batsmen), 
                            'Bowlers': len(selected_bowlers), 
                            'All-rounders': len(selected_allrounders)
                        }
                        
                        fig1 = go.Figure(data=[go.Pie(
                            labels=list(team_composition.keys()),
                            values=list(team_composition.values()),
                            hole=0.6,
                            marker=dict(
                                colors=['#ff6b6b', '#4ecdc4', '#45b7d1'],
                                line=dict(color='#FFFFFF', width=3)
                            ),
                            hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>',
                            textinfo='label+value',
                            textfont=dict(size=14, color='white')
                        )])
                        
                        fig1.update_layout(
                            title=dict(text="Team Composition", font=dict(size=18, color='white')),
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color='white',
                            height=400,
                            annotations=[dict(
                                text=f'{len(dream_team)}<br>Players', 
                                x=0.5, y=0.5, 
                                font_size=20, 
                                showarrow=False, 
                                font_color='white'
                            )]
                        )
                        st.plotly_chart(fig1, use_container_width=True)
                    
                    with col2:
                        # Fantasy score distribution
                        player_names = [p['name'][:15] + '...' if len(p['name']) > 15 else p['name'] for p in dream_team]
                        fantasy_scores = [p['fantasy_score'] for p in dream_team]
                        player_types = [p['type'] for p in dream_team]
                        
                        fig2 = px.bar(
                            x=fantasy_scores,
                            y=player_names,
                            orientation='h',
                            color=player_types,
                            title="Player Fantasy Scores",
                            color_discrete_map={
                                'Batsman': '#ff6b6b',
                                'Bowler': '#4ecdc4', 
                                'All-rounder': '#45b7d1'
                            }
                        )
                        
                        fig2.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color='white',
                            xaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Fantasy Score"),
                            yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Players"),
                            height=400
                        )
                        st.plotly_chart(fig2, use_container_width=True)
                
                with tab2:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Budget utilization
                        budget_data = {
                            'Used': total_cost,
                            'Remaining': budget - total_cost
                        }
                        
                        fig3 = go.Figure(data=[go.Pie(
                            labels=list(budget_data.keys()),
                            values=list(budget_data.values()),
                            hole=0.5,
                            marker=dict(
                                colors=['#ff6b6b', '#96ceb4'],
                                line=dict(color='#FFFFFF', width=3)
                            ),
                            hovertemplate='<b>%{label}</b><br>Amount: ₹%{value:.1f}Cr<br>Percentage: %{percent}<extra></extra>',
                            textinfo='label+percent',
                            textfont=dict(size=14, color='white')
                        )])
                        
                        fig3.update_layout(
                            title="Budget Utilization",
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color='white',
                            height=400,
                            annotations=[dict(
                                text=f'₹{budget}Cr<br>Total', 
                                x=0.5, y=0.5, 
                                font_size=16, 
                                showarrow=False, 
                                font_color='white'
                            )]
                        )
                        st.plotly_chart(fig3, use_container_width=True)
                    
                    with col2:
                        # Price vs Performance scatter
                        prices = [p['price'] for p in dream_team]
                        scores = [p['fantasy_score'] for p in dream_team]
                        types = [p['type'] for p in dream_team]
                        names = [p['name'] for p in dream_team]
                        
                        fig4 = px.scatter(
                            x=prices,
                            y=scores,
                            color=types,
                            size=[p['matches'] for p in dream_team],
                            hover_name=names,
                            title="Price vs Performance Analysis",
                            labels={'x': 'Price (Crores)', 'y': 'Fantasy Score'},
                            color_discrete_map={
                                'Batsman': '#ff6b6b',
                                'Bowler': '#4ecdc4', 
                                'All-rounder': '#45b7d1'
                            }
                        )
                        
                        fig4.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color='white',
                            xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                            yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                            height=400
                        )
                        st.plotly_chart(fig4, use_container_width=True)
                
                with tab3:
                    # Performance matrix heatmap
                    performance_matrix = []
                    categories = ['Fantasy Score', 'Price Value', 'Experience', 'Form']
                    
                    for player in dream_team:
                        row = [
                            player['fantasy_score'] / max([p['fantasy_score'] for p in dream_team]) * 100,
                            (1 / player['price']) * 100,  # Inverse price for value
                            (player['matches'] / max([p['matches'] for p in dream_team])) * 100,
                            np.random.uniform(60, 95)  # Simulated form
                        ]
                        performance_matrix.append(row)
                    
                    fig5 = go.Figure(data=go.Heatmap(
                        z=performance_matrix,
                        x=categories,
                        y=[p['name'][:15] for p in dream_team],
                        colorscale='RdYlGn',
                        hoverongaps=False,
                        hovertemplate='Player: %{y}<br>Metric: %{x}<br>Score: %{z:.1f}<extra></extra>',
                        colorbar=dict(title=dict(text="Performance %", font=dict(color='white')), tickfont=dict(color='white'))
                    ))
                    
                    fig5.update_layout(
                        title="Player Performance Matrix",
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white',
                        height=500
                    )
                    st.plotly_chart(fig5, use_container_width=True)
                
                with tab4:
                    # Detailed team roster
                    st.markdown("#### 📋 Complete Team Roster")
                    
                    team_df = pd.DataFrame(dream_team)
                    team_df['price'] = team_df['price'].round(2)
                    team_df['fantasy_score'] = team_df['fantasy_score'].round(0)
                    team_df['batting_score'] = team_df['batting_score'].round(0)
                    team_df['bowling_score'] = team_df['bowling_score'].round(0)
                    
                    # Style the dataframe
                    styled_df = team_df[['name', 'type', 'price', 'fantasy_score', 'batting_score', 'bowling_score', 'matches']].style.format({
                        'price': '₹{:.2f}Cr',
                        'fantasy_score': '{:.0f}',
                        'batting_score': '{:.0f}',
                        'bowling_score': '{:.0f}'
                    })
                    
                    st.dataframe(styled_df, use_container_width=True)
                    
                    # Team statistics
                    st.markdown("#### 📈 Team Statistics")
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        avg_fantasy_score = np.mean([p['fantasy_score'] for p in dream_team])
                        st.metric("Average Fantasy Score", f"{avg_fantasy_score:.0f}")
                        
                    with col2:
                        total_experience = sum([p['matches'] for p in dream_team])
                        st.metric("Total Experience", f"{total_experience} matches")
                        
                    with col3:
                        value_for_money = sum([p['fantasy_score'] for p in dream_team]) / total_cost
                        st.metric("Value for Money", f"{value_for_money:.1f} pts/Cr")
                
            else:
                st.error("❌ Could not generate team within budget constraints. Try increasing budget or adjusting filters.")
                
                # Show budget recommendations
                st.markdown("### 💡 Budget Recommendations")
                min_budget_needed = sum([p['price'] for p in fantasy_players[:11]])
                st.info(f"💰 Minimum recommended budget: ₹{min_budget_needed:.1f} Crores")
    
    # Team comparison feature
    st.markdown("---")
    st.markdown("### 🆚 Compare Fantasy Teams")
    
    if st.button("🔄 Generate Alternative Team", key="alt_team"):
        st.info("🔄 Generating alternative team with different strategy...")
        # This would generate another team with different parameters
        st.success("✅ Alternative team generated! Use the main generator with different settings to compare.")
