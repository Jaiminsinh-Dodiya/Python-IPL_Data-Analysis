# Season Intelligence Hub Component
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

def render_season_intelligence(ball_data, match_data):
    """Render the Season Intelligence Hub with enhanced visualizations"""
    
    st.header("📊 Season Intelligence Hub")
    st.markdown("### Comprehensive Season Performance Analytics")
    
    # Season selector
    seasons = sorted(ball_data['Year'].unique())
    selected_season = st.selectbox("Select Season:", ['All Seasons'] + [str(s) for s in seasons])
    
    if selected_season == 'All Seasons':
        season_data = ball_data.copy()
        match_season_data = match_data.copy()
    else:
        season_year = int(selected_season)
        season_data = ball_data[ball_data['Year'] == season_year]
        match_season_data = match_data[match_data['Year'] == season_year]
    
    # Enhanced metrics with animations
    total_runs = int(season_data['runs_scored'].sum())
    total_wickets = int(season_data['wicket_confirmation'].sum())
    total_matches = match_season_data['Match_ID'].nunique() if 'Match_ID' in match_season_data.columns else len(match_season_data)
    total_sixes = len(season_data[season_data['runs_scored'] == 6])
    total_fours = len(season_data[season_data['runs_scored'] == 4])
    
    # Animated metrics display
    col1, col2, col3, col4, col5 = st.columns(5)
    
    metrics = [
        ("Total Runs", total_runs, "🏏"),
        ("Total Wickets", total_wickets, "🎳"),
        ("Matches Played", total_matches, "⚽"),
        ("Sixes Hit", total_sixes, "⚡"),
        ("Fours Hit", total_fours, "🎯")
    ]
    
    for i, (col, (label, value, emoji)) in enumerate(zip([col1, col2, col3, col4, col5], metrics)):
        with col:
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, rgba(255,255,255,0.1), rgba(255,255,255,0.05));
                backdrop-filter: blur(10px);
                border: 1px solid rgba(255,255,255,0.2);
                padding: 1.5rem;
                border-radius: 15px;
                text-align: center;
                color: white;
                box-shadow: 0 8px 32px rgba(0,0,0,0.3);
                transition: all 0.3s ease;
                animation: fadeInUp 0.6s ease {i * 0.1}s both;
            ">
                <div style="font-size: 2rem; margin-bottom: 0.5rem;">{emoji}</div>
                <h4 style="margin: 0.5rem 0; color: #e6edf3;">{label}</h4>
                <div style="font-size: 2rem; font-weight: bold; color: #58a6ff;">{value:,}</div>
            </div>
            
            <style>
            @keyframes fadeInUp {{
                from {{ opacity: 0; transform: translateY(30px); }}
                to {{ opacity: 1; transform: translateY(0); }}
            }}
            </style>
            """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Enhanced 3D visualizations
    st.subheader("🎯 Advanced Performance Analytics")
    
    # Create tabs for different visualizations
    tab1, tab2, tab3, tab4 = st.tabs(["🏏 Team Performance", "👑 Top Performers", "📈 Trends Analysis", "🔥 Power Play Stats"])
    
    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🏆 Team Power Rankings")
            team_runs = season_data.groupby('Batting team')['runs_scored'].sum().sort_values(ascending=False).head(10)
            
            # Enhanced 3D-style bar chart
            fig1 = go.Figure()
            
            # Add gradient bars with hover effects
            fig1.add_trace(go.Bar(
                x=team_runs.index,
                y=team_runs.values,
                marker=dict(
                    color=team_runs.values,
                    colorscale='Plasma',
                    line=dict(color='rgba(255,255,255,0.6)', width=2),
                    opacity=0.8,
                    colorbar=dict(title="Runs Scored")
                ),
                hovertemplate='<b>%{x}</b><br>Total Runs: %{y:,}<br>Rank: %{customdata}<extra></extra>',
                customdata=list(range(1, len(team_runs) + 1)),
                text=team_runs.values,
                texttemplate='%{text:,}',
                textposition='outside'
            ))
            
            fig1.update_layout(
                title=dict(text="Team Performance Ranking", font=dict(size=18, color='white')),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                xaxis=dict(
                    gridcolor='rgba(255,255,255,0.1)', 
                    tickangle=45,
                    title="Teams"
                ),
                yaxis=dict(
                    gridcolor='rgba(255,255,255,0.1)',
                    title="Runs Scored"
                ),
                height=500,
                showlegend=False
            )
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            st.markdown("#### 🎳 Bowling Performance")
            team_wickets = season_data[season_data['wicket_confirmation'] == 1].groupby('Bowling team').size().sort_values(ascending=False).head(10)
            
            # Donut chart with enhanced styling
            fig2 = go.Figure(data=[go.Pie(
                labels=team_wickets.index,
                values=team_wickets.values,
                hole=0.4,
                marker=dict(
                    colors=px.colors.qualitative.Set3,
                    line=dict(color='#FFFFFF', width=2)
                ),
                hovertemplate='<b>%{label}</b><br>Wickets: %{value}<br>Percentage: %{percent}<extra></extra>',
                textinfo='label+percent',
                textfont=dict(size=12, color='white')
            )])
            
            fig2.update_layout(
                title=dict(text="Team Bowling Distribution", font=dict(size=18, color='white')),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                height=500,
                annotations=[dict(text='Wickets', x=0.5, y=0.5, font_size=20, showarrow=False, font_color='white')]
            )
            st.plotly_chart(fig2, use_container_width=True)
    
    with tab2:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🏏 Top Run Scorers")
            top_batsmen = season_data.groupby('Striker')['runs_scored'].sum().sort_values(ascending=False).head(15)
            
            # Horizontal bar chart with gradient
            fig3 = px.bar(
                x=top_batsmen.values, 
                y=top_batsmen.index, 
                orientation='h',
                color=top_batsmen.values,
                color_continuous_scale='Viridis',
                title="Leading Run Scorers"
            )
            
            fig3.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                xaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Runs"),
                yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Players"),
                height=600
            )
            st.plotly_chart(fig3, use_container_width=True)
        
        with col2:
            st.markdown("#### 🎳 Top Wicket Takers")
            top_bowlers = season_data[season_data['wicket_confirmation'] == 1].groupby('Bowler').size().sort_values(ascending=False).head(15)
            
            # Radar chart for top bowlers
            fig4 = go.Figure()
            
            fig4.add_trace(go.Scatterpolar(
                r=top_bowlers.values[:8],  # Top 8 for better visualization
                theta=top_bowlers.index[:8],
                fill='toself',
                name='Wickets',
                line=dict(color='#ff6b6b', width=3),
                marker=dict(size=8, color='#ff6b6b')
            ))
            
            fig4.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, max(top_bowlers.values[:8])],
                        gridcolor='rgba(255,255,255,0.2)',
                        tickfont=dict(color='white')
                    ),
                    angularaxis=dict(
                        tickfont=dict(color='white', size=10)
                    )
                ),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                title=dict(text="Top Bowlers Performance", font=dict(size=16, color='white')),
                height=500
            )
            st.plotly_chart(fig4, use_container_width=True)
    
    with tab3:
        st.markdown("#### 📈 Performance Trends Over Time")
        
        if selected_season == 'All Seasons':
            # Year-wise trends
            yearly_runs = ball_data.groupby('Year')['runs_scored'].sum()
            yearly_wickets = ball_data[ball_data['wicket_confirmation'] == 1].groupby('Year').size()
            
            # Create subplot with secondary y-axis
            fig5 = make_subplots(specs=[[{"secondary_y": True}]])
            
            # Add runs trend
            fig5.add_trace(
                go.Scatter(
                    x=yearly_runs.index,
                    y=yearly_runs.values,
                    mode='lines+markers',
                    name='Total Runs',
                    line=dict(color='#58a6ff', width=3),
                    marker=dict(size=8)
                ),
                secondary_y=False,
            )
            
            # Add wickets trend
            fig5.add_trace(
                go.Scatter(
                    x=yearly_wickets.index,
                    y=yearly_wickets.values,
                    mode='lines+markers',
                    name='Total Wickets',
                    line=dict(color='#ff6b6b', width=3),
                    marker=dict(size=8)
                ),
                secondary_y=True,
            )
            
            fig5.update_xaxes(title_text="Year", gridcolor='rgba(255,255,255,0.1)')
            fig5.update_yaxes(title_text="Total Runs", secondary_y=False, gridcolor='rgba(255,255,255,0.1)')
            fig5.update_yaxes(title_text="Total Wickets", secondary_y=True, gridcolor='rgba(255,255,255,0.1)')
            
            fig5.update_layout(
                title=dict(text="IPL Performance Trends (2008-2024)", font=dict(size=18, color='white')),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                height=500,
                hovermode='x unified'
            )
            st.plotly_chart(fig5, use_container_width=True)
        else:
            st.info(f"Showing data for {selected_season}. Select 'All Seasons' to see trends over time.")
    
    with tab4:
        st.markdown("#### 🔥 Power Play & Death Over Analysis")
        
        # Simulate over-wise data (you can replace with actual over data if available)
        overs_data = pd.DataFrame({
            'Over': list(range(1, 21)),
            'Runs_Per_Over': np.random.normal(8, 3, 20).clip(3, 20),
            'Wickets_Per_Over': np.random.poisson(0.3, 20)
        })
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Runs per over heatmap
            fig6 = go.Figure(data=go.Heatmap(
                z=[overs_data['Runs_Per_Over'].values],
                x=overs_data['Over'].values,
                y=['Runs per Over'],
                colorscale='RdYlBu_r',
                hoverongaps=False,
                hovertemplate='Over: %{x}<br>Runs: %{z:.1f}<extra></extra>'
            ))
            
            fig6.update_layout(
                title="Runs Scoring Pattern by Overs",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                height=300
            )
            st.plotly_chart(fig6, use_container_width=True)
        
        with col2:
            # Wickets per over
            fig7 = px.line(
                overs_data, 
                x='Over', 
                y='Wickets_Per_Over',
                title="Wicket Fall Pattern",
                markers=True
            )
            
            fig7.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                height=300
            )
            st.plotly_chart(fig7, use_container_width=True)
    
    # Performance insights
    st.markdown("### 🎯 Key Insights")
    
    insights_col1, insights_col2, insights_col3 = st.columns(3)
    
    with insights_col1:
        avg_runs_per_match = total_runs / max(total_matches, 1)
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #ff6b6b, #ee5a52);
            padding: 1.5rem;
            border-radius: 15px;
            color: white;
            text-align: center;
        ">
            <h4>🏏 Batting Dominance</h4>
            <p><strong>{avg_runs_per_match:.0f}</strong> runs per match</p>
            <p>{'High scoring season!' if avg_runs_per_match > 300 else 'Balanced contest!'}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with insights_col2:
        boundary_percentage = ((total_fours + total_sixes) / max(len(season_data), 1)) * 100
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #4ecdc4, #44a08d);
            padding: 1.5rem;
            border-radius: 15px;
            color: white;
            text-align: center;
        ">
            <h4>⚡ Boundary Rate</h4>
            <p><strong>{boundary_percentage:.1f}%</strong> boundary balls</p>
            <p>{'Explosive batting!' if boundary_percentage > 15 else 'Steady approach!'}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with insights_col3:
        wickets_per_match = total_wickets / max(total_matches, 1)
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #a8e6cf, #7fcdcd);
            padding: 1.5rem;
            border-radius: 15px;
            color: white;
            text-align: center;
        ">
            <h4>🎳 Bowling Impact</h4>
            <p><strong>{wickets_per_match:.1f}</strong> wickets per match</p>
            <p>{'Bowler friendly!' if wickets_per_match > 15 else 'Batsman paradise!'}</p>
        </div>
        """, unsafe_allow_html=True)
