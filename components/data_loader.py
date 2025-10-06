# IPL Analytics - Data Loading Component
import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class IPLDataLoader:
    """Professional data loading and preprocessing component"""
    
    def __init__(self, data_path="Datasets/"):
        self.data_path = data_path
        self.ball_data = None
        self.match_data = None
        self.player_data = None
        self.team_data = None
        
    def load_all_data(self):
        """Load and preprocess all IPL datasets"""
        try:
            print("📥 Loading IPL Datasets...")
            
            # Load datasets
            self.ball_data = pd.read_csv(f'{self.data_path}IPL_BallByBall2008_2024(Updated).csv', low_memory=False)
            self.match_data = pd.read_csv(f'{self.data_path}team_performance_dataset_2008to2024.csv')
            self.player_data = pd.read_csv(f'{self.data_path}Players_Info_2024.csv')
            self.team_data = pd.read_csv(f'{self.data_path}ipl_teams_2024_info.csv')
            
            print(f"✅ Ball-by-ball data: {self.ball_data.shape}")
            print(f"✅ Match data: {self.match_data.shape}")
            print(f"✅ Player data: {self.player_data.shape}")
            print(f"✅ Team data: {self.team_data.shape}")
            
            # Preprocess data
            self._preprocess_data()
            
            print("✅ Data preprocessing completed!")
            return True
            
        except FileNotFoundError as e:
            print(f"❌ Error loading data: {e}")
            return False
    
    def _preprocess_data(self):
        """Clean and preprocess the loaded data"""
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
        
        # Add derived columns
        self.ball_data['total_runs'] = self.ball_data['runs_scored'] + self.ball_data['extras']
        
    def get_data_summary(self):
        """Get summary statistics of loaded data"""
        if self.ball_data is None:
            return "No data loaded"
        
        return {
            'total_matches': self.match_data['Match_ID'].nunique(),
            'total_balls': len(self.ball_data),
            'total_players': len(self.player_data),
            'total_teams': len(self.team_data),
            'seasons_covered': f"{self.ball_data['Year'].min()}-{self.ball_data['Year'].max()}",
            'total_runs': self.ball_data['runs_scored'].sum(),
            'total_wickets': self.ball_data['wicket_confirmation'].sum()
        }
    
    def get_seasons(self):
        """Get available seasons"""
        if self.ball_data is not None:
            return sorted(self.ball_data['Year'].unique())
        return []
    
    def get_teams(self):
        """Get available teams"""
        if self.match_data is not None:
            return sorted(self.match_data['Match_Winner'].dropna().unique())
        return []
    
    def get_venues(self):
        """Get available venues"""
        if self.match_data is not None:
            return sorted(self.match_data['Venue'].unique())
        return []
    
    def get_players(self, limit=None):
        """Get available players"""
        if self.ball_data is not None:
            players = sorted(set(self.ball_data['Striker'].unique()) | set(self.ball_data['Bowler'].unique()))
            return players[:limit] if limit else players
        return []
