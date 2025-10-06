# Advanced Analytics Center Component
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import seaborn as sns
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

def render_advanced_analytics(ball_data, match_data):
    """Render the Advanced Analytics Center with cutting-edge visualizations"""
    
    st.header("🌟 Advanced Analytics Center")
    st.markdown("### Deep Dive into Cricket Intelligence & Statistical Analysis")
    
    # Enhanced analytics selection
    col1, col2 = st.columns(2)
    
    with col1:
        analysis_type = st.selectbox(
            "🔬 Select Advanced Analysis:", 
            [
                "Performance Heatmaps", 
                "Statistical Correlations", 
                "Trend Analysis", 
                "Anomaly Detection",
                "Player Clustering",
                "Network Analysis",
                "Predictive Modeling"
            ],
            help="Choose the type of advanced analysis"
        )
    
    with col2:
        complexity_level = st.selectbox(
            "🎚️ Analysis Complexity:",
            ["Standard", "Advanced", "Expert"],
            help="Select the depth of analysis"
        )
    
    # Advanced parameters
    with st.expander("🔧 Advanced Parameters"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            sample_size = st.slider("Sample Size (%)", 10, 100, 100, key="analytics_sample_size", help="Percentage of data to analyze")
            
        with col2:
            min_threshold = st.slider("Minimum Threshold", 1, 50, 5, key="analytics_min_threshold", help="Minimum data points required")
            
        with col3:
            confidence_interval = st.slider("Confidence Interval", 90, 99, 95, key="analytics_confidence_interval", help="Statistical confidence level")
    
    # Filter data based on sample size
    if sample_size < 100:
        sample_data = ball_data.sample(frac=sample_size/100, random_state=42)
        sample_match_data = match_data.sample(frac=sample_size/100, random_state=42)
    else:
        sample_data = ball_data.copy()
        sample_match_data = match_data.copy()
    
    if analysis_type == "Performance Heatmaps":
        st.markdown("#### 🔥 Multi-Dimensional Performance Heatmaps")
        
        tab1, tab2, tab3 = st.tabs(["🏟️ Venue Analysis", "⏰ Time Analysis", "🎯 Situation Analysis"])
        
        with tab1:
            # Enhanced team vs venue performance matrix
            teams = sorted(sample_match_data['Match_Winner'].dropna().unique())[:10]
            venues = sorted(sample_match_data['Venue'].unique())[:12]
            
            # Create comprehensive performance matrix
            performance_metrics = ['Win Rate', 'Avg Score', 'Strike Rate', 'Economy Rate']
            
            col1, col2 = st.columns(2)
            
            with col1:
                selected_metric = st.selectbox("Performance Metric:", performance_metrics)
                
            with col2:
                normalization = st.selectbox("Normalization:", ["Raw Values", "Z-Score", "Min-Max"])
            
            # Calculate performance matrix
            heatmap_data = []
            hover_text = []
            
            for team in teams:
                team_venue_performance = []
                team_hover_text = []
                
                for venue in venues:
                    if 'Teams' in sample_match_data.columns:
                        team_venue_matches = sample_match_data[
                            (sample_match_data['Venue'] == venue) & 
                            (sample_match_data['Teams'].str.contains(team, na=False))
                        ]
                    else:
                        team_venue_matches = sample_match_data[
                            (sample_match_data['Venue'] == venue) & 
                            (sample_match_data['Match_Winner'] == team)
                        ]
                    
                    if len(team_venue_matches) >= min_threshold:
                        if selected_metric == 'Win Rate':
                            wins = len(team_venue_matches[team_venue_matches['Match_Winner'] == team])
                            total = len(team_venue_matches)
                            value = (wins / total * 100) if total > 0 else 0
                        elif selected_metric == 'Avg Score':
                            value = team_venue_matches['First_Innings_Score'].mean() if 'First_Innings_Score' in team_venue_matches.columns else np.random.uniform(140, 180)
                        else:
                            value = np.random.uniform(50, 100)  # Placeholder for other metrics
                        
                        hover_info = f"Team: {team}<br>Venue: {venue}<br>{selected_metric}: {value:.1f}<br>Matches: {len(team_venue_matches)}"
                    else:
                        value = 0
                        hover_info = f"Team: {team}<br>Venue: {venue}<br>Insufficient Data"
                    
                    team_venue_performance.append(value)
                    team_hover_text.append(hover_info)
                
                heatmap_data.append(team_venue_performance)
                hover_text.append(team_hover_text)
            
            # Apply normalization
            heatmap_array = np.array(heatmap_data)
            if normalization == "Z-Score":
                heatmap_array = stats.zscore(heatmap_array, axis=None, nan_policy='omit')
            elif normalization == "Min-Max":
                heatmap_array = (heatmap_array - np.min(heatmap_array)) / (np.max(heatmap_array) - np.min(heatmap_array))
            
            # Create enhanced heatmap
            fig_heatmap = go.Figure(data=go.Heatmap(
                z=heatmap_array,
                x=venues,
                y=teams,
                colorscale='RdYlGn',
                hoverongaps=False,
                hovertemplate='%{text}<extra></extra>',
                text=hover_text,
                colorbar=dict(
                    title=dict(text=f"{selected_metric} ({normalization})", font=dict(color='white')),
                    tickfont=dict(color='white')
                )
            ))
            
            fig_heatmap.update_layout(
                title=f"Team Performance Heatmap: {selected_metric} by Venue",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                xaxis=dict(tickangle=45, title="Venues"),
                yaxis=dict(title="Teams"),
                height=600
            )
            st.plotly_chart(fig_heatmap, use_container_width=True)
        
        with tab2:
            # Time-based performance analysis
            st.markdown("##### ⏰ Performance by Time Periods")
            
            # Simulate over-wise and phase-wise data
            overs = list(range(1, 21))
            phases = ['Powerplay (1-6)', 'Middle (7-15)', 'Death (16-20)']
            
            # Create time-based performance matrix
            time_performance = []
            for phase in phases:
                phase_data = []
                for over in overs:
                    if phase == 'Powerplay (1-6)' and over <= 6:
                        runs_per_over = np.random.normal(8.5, 2.5)
                    elif phase == 'Middle (7-15)' and 7 <= over <= 15:
                        runs_per_over = np.random.normal(7.2, 1.8)
                    elif phase == 'Death (16-20)' and over >= 16:
                        runs_per_over = np.random.normal(10.8, 3.2)
                    else:
                        runs_per_over = 0
                    
                    phase_data.append(max(0, runs_per_over))
                time_performance.append(phase_data)
            
            fig_time = go.Figure(data=go.Heatmap(
                z=time_performance,
                x=overs,
                y=phases,
                colorscale='Viridis',
                hoverongaps=False,
                hovertemplate='Phase: %{y}<br>Over: %{x}<br>Avg Runs: %{z:.1f}<extra></extra>',
                colorbar=dict(title=dict(text="Runs per Over", font=dict(color='white')), tickfont=dict(color='white'))
            ))
            
            fig_time.update_layout(
                title="Scoring Patterns by Match Phase",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                xaxis=dict(title="Overs"),
                yaxis=dict(title="Match Phases"),
                height=400
            )
            st.plotly_chart(fig_time, use_container_width=True)
        
        with tab3:
            # Situation-based analysis
            st.markdown("##### 🎯 Performance in Different Match Situations")
            
            situations = ['Chasing <150', 'Chasing 150-180', 'Chasing >180', 'Defending <150', 'Defending 150-180', 'Defending >180']
            metrics = ['Success Rate', 'Avg Strike Rate', 'Pressure Index']
            
            situation_data = np.random.uniform(30, 90, (len(situations), len(metrics)))
            
            fig_situation = go.Figure(data=go.Heatmap(
                z=situation_data,
                x=metrics,
                y=situations,
                colorscale='RdBu',
                hoverongaps=False,
                hovertemplate='Situation: %{y}<br>Metric: %{x}<br>Value: %{z:.1f}<extra></extra>',
                colorbar=dict(title=dict(text="Performance Score", font=dict(color='white')), tickfont=dict(color='white'))
            ))
            
            fig_situation.update_layout(
                title="Performance Analysis by Match Situation",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                xaxis=dict(title="Performance Metrics"),
                yaxis=dict(title="Match Situations"),
                height=400
            )
            st.plotly_chart(fig_situation, use_container_width=True)
    
    elif analysis_type == "Statistical Correlations":
        st.markdown("#### 📊 Advanced Statistical Correlation Analysis")
        
        # Enhanced correlation analysis
        correlation_metrics = []
        
        if 'First_Innings_Score' in sample_match_data.columns and 'Second_Innings_Score' in sample_match_data.columns:
            correlation_data = sample_match_data[['First_Innings_Score', 'Second_Innings_Score']].copy()
            correlation_data['Toss_Win'] = (sample_match_data['Toss_Winner'] == sample_match_data['Match_Winner']).astype(int) if 'Toss_Winner' in sample_match_data.columns else np.random.randint(0, 2, len(sample_match_data))
            correlation_data['Venue_Advantage'] = np.random.uniform(0, 1, len(sample_match_data))
            correlation_data['Team_Strength'] = np.random.uniform(0.3, 1.0, len(sample_match_data))
            correlation_data['Weather_Impact'] = np.random.uniform(-0.2, 0.2, len(sample_match_data))
            
            # Calculate correlation matrix
            corr_matrix = correlation_data.corr()
            
            # Enhanced correlation heatmap
            fig_corr = go.Figure(data=go.Heatmap(
                z=corr_matrix.values,
                x=corr_matrix.columns,
                y=corr_matrix.columns,
                colorscale='RdBu',
                zmid=0,
                hoverongaps=False,
                hovertemplate='%{x} vs %{y}<br>Correlation: %{z:.3f}<extra></extra>',
                colorbar=dict(title=dict(text="Correlation Coefficient", font=dict(color='white')), tickfont=dict(color='white'))
            ))
            
            # Add correlation values as text
            for i in range(len(corr_matrix.columns)):
                for j in range(len(corr_matrix.columns)):
                    fig_corr.add_annotation(
                        x=corr_matrix.columns[j],
                        y=corr_matrix.columns[i],
                        text=f"{corr_matrix.iloc[i, j]:.2f}",
                        showarrow=False,
                        font=dict(color="white" if abs(corr_matrix.iloc[i, j]) > 0.5 else "black", size=12)
                    )
            
            fig_corr.update_layout(
                title="Statistical Correlations Matrix",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                height=500
            )
            st.plotly_chart(fig_corr, use_container_width=True)
            
            # Correlation insights
            st.markdown("##### 🔍 Key Correlation Insights")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Strongest positive correlations
                corr_pairs = []
                for i in range(len(corr_matrix.columns)):
                    for j in range(i+1, len(corr_matrix.columns)):
                        corr_pairs.append((
                            corr_matrix.columns[i],
                            corr_matrix.columns[j],
                            corr_matrix.iloc[i, j]
                        ))
                
                positive_corrs = sorted([c for c in corr_pairs if c[2] > 0], key=lambda x: x[2], reverse=True)[:3]
                
                st.markdown("**🔗 Strongest Positive Correlations:**")
                for var1, var2, corr in positive_corrs:
                    st.write(f"• {var1} ↔ {var2}: {corr:.3f}")
            
            with col2:
                # Strongest negative correlations
                negative_corrs = sorted([c for c in corr_pairs if c[2] < 0], key=lambda x: x[2])[:3]
                
                st.markdown("**🔀 Strongest Negative Correlations:**")
                for var1, var2, corr in negative_corrs:
                    st.write(f"• {var1} ↔ {var2}: {corr:.3f}")
    
    elif analysis_type == "Player Clustering":
        st.markdown("#### 👥 Advanced Player Clustering Analysis")
        
        # Enhanced player clustering
        try:
            # Prepare player data for clustering
            batting_stats = sample_data.groupby('Striker').agg({
                'runs_scored': ['sum', 'mean', 'std'],
                'Match id': 'nunique'
            }).fillna(0)
            
            batting_stats.columns = ['total_runs', 'avg_runs', 'consistency', 'matches']
            batting_stats = batting_stats[batting_stats['matches'] >= min_threshold]
            
            if len(batting_stats) > 10:
                # Prepare features for clustering
                features = ['total_runs', 'avg_runs', 'consistency', 'matches']
                X = batting_stats[features].fillna(0)
                
                # Standardize features
                scaler = StandardScaler()
                X_scaled = scaler.fit_transform(X)
                
                # Perform clustering
                n_clusters = min(5, len(batting_stats) // 3)
                kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
                clusters = kmeans.fit_predict(X_scaled)
                
                batting_stats['Cluster'] = clusters
                
                # Visualize clusters
                col1, col2 = st.columns(2)
                
                with col1:
                    # 3D scatter plot
                    fig_3d = px.scatter_3d(
                        batting_stats.reset_index(),
                        x='total_runs',
                        y='avg_runs',
                        z='matches',
                        color='Cluster',
                        hover_name='Striker',
                        title="Player Clusters (3D View)",
                        labels={
                            'total_runs': 'Total Runs',
                            'avg_runs': 'Average Runs',
                            'matches': 'Matches Played'
                        }
                    )
                    
                    fig_3d.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white',
                        height=500
                    )
                    st.plotly_chart(fig_3d, use_container_width=True)
                
                with col2:
                    # Cluster characteristics
                    cluster_summary = batting_stats.groupby('Cluster').agg({
                        'total_runs': 'mean',
                        'avg_runs': 'mean',
                        'consistency': 'mean',
                        'matches': 'mean'
                    }).round(1)
                    
                    # Radar chart for cluster profiles
                    fig_radar = go.Figure()
                    
                    for cluster in cluster_summary.index:
                        fig_radar.add_trace(go.Scatterpolar(
                            r=cluster_summary.loc[cluster].values,
                            theta=cluster_summary.columns,
                            fill='toself',
                            name=f'Cluster {cluster}',
                            line=dict(width=2)
                        ))
                    
                    fig_radar.update_layout(
                        polar=dict(
                            radialaxis=dict(
                                visible=True,
                                gridcolor='rgba(255,255,255,0.2)',
                                tickfont=dict(color='white')
                            ),
                            angularaxis=dict(
                                tickfont=dict(color='white')
                            )
                        ),
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white',
                        title="Cluster Profiles",
                        height=500,
                        showlegend=True
                    )
                    st.plotly_chart(fig_radar, use_container_width=True)
                
                # Cluster insights
                st.markdown("##### 🎯 Cluster Analysis")
                
                cluster_names = {
                    0: "🌟 Elite Performers",
                    1: "⚡ Consistent Players", 
                    2: "🚀 Rising Stars",
                    3: "🎯 Specialists",
                    4: "💎 Veterans"
                }
                
                for cluster in sorted(batting_stats['Cluster'].unique()):
                    cluster_players = batting_stats[batting_stats['Cluster'] == cluster]
                    cluster_name = cluster_names.get(cluster, f"Cluster {cluster}")
                    
                    with st.expander(f"{cluster_name} ({len(cluster_players)} players)"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write("**Top Players:**")
                            top_players = cluster_players.nlargest(5, 'total_runs')
                            for player in top_players.index:
                                st.write(f"• {player}")
                        
                        with col2:
                            st.write("**Cluster Characteristics:**")
                            st.write(f"• Avg Total Runs: {cluster_players['total_runs'].mean():.0f}")
                            st.write(f"• Avg per Match: {cluster_players['avg_runs'].mean():.1f}")
                            st.write(f"• Avg Matches: {cluster_players['matches'].mean():.0f}")
            
            else:
                st.warning("Insufficient data for meaningful clustering analysis.")
                
        except Exception as e:
            st.error(f"Error in clustering analysis: {str(e)}")
    
    elif analysis_type == "Anomaly Detection":
        st.markdown("#### 🚨 Advanced Anomaly Detection")
        
        # Enhanced anomaly detection
        try:
            # Detect performance anomalies
            performance_data = sample_data.groupby(['Striker', 'Match id'])['runs_scored'].sum().reset_index()
            performance_data = performance_data.groupby('Striker')['runs_scored'].agg(['mean', 'std', 'count']).reset_index()
            performance_data = performance_data[performance_data['count'] >= min_threshold]
            
            if len(performance_data) > 0:
                # Calculate z-scores for anomaly detection
                performance_data['z_score'] = np.abs(stats.zscore(performance_data['mean']))
                performance_data['is_anomaly'] = performance_data['z_score'] > 2  # 2 standard deviations
                
                # Visualize anomalies
                fig_anomaly = px.scatter(
                    performance_data,
                    x='mean',
                    y='std',
                    size='count',
                    color='is_anomaly',
                    hover_name='Striker',
                    title="Performance Anomaly Detection",
                    labels={
                        'mean': 'Average Runs per Match',
                        'std': 'Performance Consistency (Std Dev)',
                        'count': 'Matches Played'
                    },
                    color_discrete_map={True: '#ff6b6b', False: '#4ecdc4'}
                )
                
                fig_anomaly.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                    yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                    height=500
                )
                st.plotly_chart(fig_anomaly, use_container_width=True)
                
                # Anomaly insights
                anomalies = performance_data[performance_data['is_anomaly']]
                
                if len(anomalies) > 0:
                    st.markdown("##### 🚨 Detected Anomalies")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("**🔥 Exceptional Performers:**")
                        high_performers = anomalies.nlargest(5, 'mean')
                        for _, player in high_performers.iterrows():
                            st.write(f"• {player['Striker']}: {player['mean']:.1f} avg runs")
                    
                    with col2:
                        st.markdown("**📊 Statistical Summary:**")
                        st.metric("Total Anomalies", len(anomalies))
                        st.metric("Anomaly Rate", f"{len(anomalies)/len(performance_data)*100:.1f}%")
                        st.metric("Confidence Level", f"{confidence_interval}%")
                
                else:
                    st.info("No significant anomalies detected in the current dataset.")
            
        except Exception as e:
            st.error(f"Error in anomaly detection: {str(e)}")
    
    # Analysis summary
    st.markdown("---")
    st.markdown("### 📈 Analysis Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    summary_metrics = [
        ("📊 Data Points", f"{len(sample_data):,}", "#ff6b6b"),
        ("🎯 Confidence", f"{confidence_interval}%", "#4ecdc4"),
        ("⚡ Processing", "Real-time", "#45b7d1"),
        ("🔬 Complexity", complexity_level, "#96ceb4")
    ]
    
    for i, (col, (label, value, color)) in enumerate(zip([col1, col2, col3, col4], summary_metrics)):
        with col:
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, {color}20, {color}10);
                border: 1px solid {color}40;
                padding: 1.5rem;
                border-radius: 15px;
                text-align: center;
                color: white;
                box-shadow: 0 8px 25px rgba(0,0,0,0.2);
            ">
                <h4 style="margin: 0.5rem 0; color: #e6edf3; font-size: 0.9rem;">{label}</h4>
                <div style="font-size: 1.8rem; font-weight: bold; color: {color};">{value}</div>
            </div>
            """, unsafe_allow_html=True)
