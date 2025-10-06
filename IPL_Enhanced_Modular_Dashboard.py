# IPL Enhanced Modular Dashboard - Main Application
import streamlit as st
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Import modular components
from components.season_intelligence import render_season_intelligence
from components.venue_performance import render_venue_performance
from components.team_combat_analysis import render_team_combat_analysis
from components.championship_tracker import render_championship_tracker
from components.player_evolution_monitor import render_player_evolution_monitor
from components.match_predictor import render_match_predictor
from components.score_intelligence_engine import render_score_intelligence_engine
from components.squad_optimization_lab import render_squad_optimization_lab
from components.fantasy_team_builder import render_fantasy_team_builder
from components.future_predictor import render_future_predictor
from components.advanced_analytics import render_advanced_analytics

# Page configuration
st.set_page_config(
    page_title="CricketIQ Analytics Hub",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced CSS with dark/grey theme and animations
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    :root {
        --primary-gradient: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
        --secondary-gradient: linear-gradient(135deg, #4a4a4a 0%, #2c2c2c 100%);
        --glass-bg: rgba(255, 255, 255, 0.05);
        --glass-border: rgba(255, 255, 255, 0.1);
        --dark-bg: #1a1a1a;
        --darker-bg: #0d1117;
        --grey-bg: #21262d;
    }
    
    .stApp {
        background: var(--darker-bg);
        background-image: 
            radial-gradient(circle at 25% 25%, #2c2c2c 0%, transparent 50%),
            radial-gradient(circle at 75% 75%, #1a1a1a 0%, transparent 50%),
            linear-gradient(45deg, transparent 30%, rgba(255,255,255,0.02) 50%, transparent 70%);
        font-family: 'Inter', sans-serif;
        color: #e6edf3;
        animation: backgroundShift 20s ease-in-out infinite;
    }
    
    @keyframes backgroundShift {
        0%, 100% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
    }
    
    .main-header {
        background: var(--glass-bg);
        backdrop-filter: blur(20px);
        border: 1px solid var(--glass-border);
        padding: 2rem;
        border-radius: 20px;
        text-align: center;
        margin: 1rem 0 2rem 0;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
        position: relative;
        overflow: hidden;
        border-image: linear-gradient(45deg, #2c3e50, #34495e, #2c3e50) 1;
        animation: headerGlow 3s ease-in-out infinite alternate;
    }
    
    @keyframes headerGlow {
        0% { box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37); }
        100% { box-shadow: 0 12px 40px 0 rgba(52, 73, 94, 0.5); }
    }
    
    .sidebar .sidebar-content {
        background: var(--glass-bg);
        backdrop-filter: blur(15px);
    }
    
    @keyframes slideIn {
        from { opacity: 0; transform: translateX(-30px); }
        to { opacity: 1; transform: translateX(0); }
    }
</style>
""", unsafe_allow_html=True)

# Data loading function
@st.cache_data
def load_data():
    """Load and preprocess IPL data"""
    try:
        print("📥 Loading IPL Datasets...")
        
        ball_data = pd.read_csv('Datasets/IPL_BallByBall2008_2024(Updated).csv', low_memory=False)
        match_data = pd.read_csv('Datasets/team_performance_dataset_2008to2024.csv')
        
        # Preprocess data
        ball_data['Date'] = pd.to_datetime(ball_data['Date'], errors='coerce')
        ball_data['runs_scored'] = pd.to_numeric(ball_data['runs_scored'], errors='coerce').fillna(0)
        ball_data['extras'] = pd.to_numeric(ball_data['extras'], errors='coerce').fillna(0)
        ball_data['wicket_confirmation'] = pd.to_numeric(ball_data['wicket_confirmation'], errors='coerce').fillna(0)
        ball_data['Year'] = ball_data['Date'].dt.year
        
        match_data['Date'] = pd.to_datetime(match_data['Date'], errors='coerce')
        if 'First_Innings_Score' in match_data.columns:
            match_data['First_Innings_Score'] = pd.to_numeric(match_data['First_Innings_Score'], errors='coerce')
        if 'Second_Innings_Score' in match_data.columns:
            match_data['Second_Innings_Score'] = pd.to_numeric(match_data['Second_Innings_Score'], errors='coerce')
        match_data['Year'] = match_data['Date'].dt.year
        
        print("✅ Data loaded successfully!")
        return ball_data, match_data
        
    except FileNotFoundError as e:
        st.error(f"❌ Data files not found: {e}")
        st.info("Please ensure the dataset files are in the 'Datasets/' directory")
        return None, None
    except Exception as e:
        st.error(f"❌ Error loading data: {e}")
        return None, None

# Load data
ball_data, match_data = load_data()

if ball_data is None or match_data is None:
    st.stop()

# Main header
st.markdown("""
<div class="main-header">
    <h1>🏏 CricketIQ Analytics Hub</h1>
    <h3>Advanced Cricket Intelligence & Performance Analytics Platform</h3>
    <p><strong>Elite Sports Analytics Solution</strong></p>
    <p>Powered by: Machine Learning | Real-time Insights | Predictive Intelligence | Data Science</p>
</div>
""", unsafe_allow_html=True)

# Enhanced sidebar
st.sidebar.markdown("## 🎯 Analytics Command Center")
dashboard_option = st.sidebar.selectbox(
    "Select Intelligence Module:",
    [
        "📊 Season Intelligence Hub",
        "🏟️ Venue Performance Matrix", 
        "⚔️ Team Combat Analysis",
        "🏆 Championship Tracker",
        "📈 Player Evolution Monitor",
        "🎯 Match Outcome Predictor",
        "📊 Score Intelligence Engine",
        "👥 Squad Optimization Lab",
        "🎮 Fantasy Dream Team Builder",
        "🔮 Future Performance Predictor",
        "🌟 Advanced Analytics Center"
    ]
)

# Render selected dashboard component
if dashboard_option == "📊 Season Intelligence Hub":
    render_season_intelligence(ball_data, match_data)

elif dashboard_option == "🏟️ Venue Performance Matrix":
    render_venue_performance(ball_data, match_data)

elif dashboard_option == "⚔️ Team Combat Analysis":
    render_team_combat_analysis(ball_data, match_data)

elif dashboard_option == "🏆 Championship Tracker":
    render_championship_tracker(ball_data, match_data)

elif dashboard_option == "📈 Player Evolution Monitor":
    render_player_evolution_monitor(ball_data, match_data)

elif dashboard_option == "🎮 Fantasy Dream Team Builder":
    render_fantasy_team_builder(ball_data, match_data)

elif dashboard_option == "🔮 Future Performance Predictor":
    render_future_predictor(ball_data, match_data)

elif dashboard_option == "🌟 Advanced Analytics Center":
    render_advanced_analytics(ball_data, match_data)

elif dashboard_option == "🎯 Match Outcome Predictor":
    render_match_predictor(ball_data, match_data)

elif dashboard_option == "📊 Score Intelligence Engine":
    render_score_intelligence_engine(ball_data, match_data)

elif dashboard_option == "👥 Squad Optimization Lab":
    render_squad_optimization_lab(ball_data, match_data)

else:
    # Placeholder for other components
    st.header(f"{dashboard_option}")
    st.info("🚧 This module is under development. More features coming soon!")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; padding: 20px; background: var(--glass-bg); 
            backdrop-filter: blur(15px); border-radius: 15px; margin-top: 2rem;">
    <h4>🚀 CricketIQ Analytics Hub</h4>
    <p>Elite Sports Intelligence Platform | Advanced Cricket Analytics Solution</p>
    <p><strong>Powered by:</strong> Machine Learning | Predictive Intelligence | Real-time Analytics | Data Science</p>
</div>
""", unsafe_allow_html=True)
