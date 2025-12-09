import requests
import pandas as pd
import streamlit as st
from datetime import datetime, timedelta
import json
import time

class CricbuzzAPI:
    def __init__(self, api_key=None):
        self.base_url = "https://cricbuzz-cricket.p.rapidapi.com"
        self.headers = {
            'x-rapidapi-key':'9173e0649bmshce7d6a082287c16p165a13jsna5ed11f083ad',
            'x-rapidapi-host': 'cricbuzz-cricket.p.rapidapi.com'
        }
        self.api_key = api_key or self.get_api_key()
    
    def get_api_key(self):
        """Get API key from environment or session state"""
        import os
        # Check environment variable first
        api_key = os.environ.get("CRICBUZZ_API_KEY")
        
        if not api_key:
            # Check session state
            if 'api_key' in st.session_state:
                api_key = st.session_state.api_key
        
        return api_key
    
    def get_matches(self):
        """Get live and recent matches - WORKING VERSION"""
        try:
            # Use the correct endpoint for matches
            url = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/live"
            
            headers = {
                'x-rapidapi-key': '9173e0649bmshce7d6a082287c16p165a13jsna5ed11f083ad',
                'x-rapidapi-host': 'cricbuzz-cricket.p.rapidapi.com'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                st.success(f"✅ API Connected! Status: {response.status_code}")
                
                # Debug: Show raw response structure
                # st.json(data)
                
                return self.parse_matches_simplified(data)
            else:
                st.error(f"❌ API Error {response.status_code}: {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            st.error(f"❌ Network error: {str(e)}")
            return None
        except Exception as e:
            st.error(f"❌ Error fetching matches: {str(e)}")
            return None
    
    def parse_matches_simplified(self, data):
        """Simplified parsing of API response"""
        matches_list = []
        
        try:
            # The API response has 'typeMatches' array
            if 'typeMatches' in data:
                for match_type in data['typeMatches']:
                    match_type_name = match_type.get('matchType', 'Unknown')
                    
                    # Each match type has 'seriesAdWrapper' array
                    for series_wrapper in match_type.get('seriesAdWrapper', []):
                        series_name = series_wrapper.get('seriesName', '')
                        
                        # Each series has 'matches' array
                        for match in series_wrapper.get('matches', []):
                            match_info = match.get('matchInfo', {})
                            
                            # Create simplified match object
                            simple_match = {
                                'id': match_info.get('matchId', ''),
                                'series_name': series_name,
                                'description': match_info.get('matchDesc', ''),
                                'team1': match_info.get('team1', {}).get('teamName', 'Team 1'),
                                'team2': match_info.get('team2', {}).get('teamName', 'Team 2'),
                                'team1_score': '',
                                'team2_score': '',
                                'venue': match_info.get('venueInfo', {}).get('ground', 'Unknown Venue'),
                                'city': match_info.get('venueInfo', {}).get('city', ''),
                                'status': match_info.get('status', 'Scheduled'),
                                'date': match_info.get('startDate', ''),
                                'time': match_info.get('startTime', ''),
                                'match_type': match_type_name,
                                'format': match_info.get('matchFormat', ''),
                                'is_live': 'live' in match_info.get('status', '').lower() or 
                                         'in progress' in match_info.get('status', '').lower()
                            }
                            
                            # Try to get scores if available
                            if 'matchScore' in match:
                                match_score = match['matchScore']
                                # Parse team scores
                                team1_score_data = match_score.get('team1Score', {})
                                team2_score_data = match_score.get('team2Score', {})
                                
                                if team1_score_data:
                                    simple_match['team1_score'] = f"{team1_score_data.get('runs', 0)}/{team1_score_data.get('wickets', 0)}"
                                
                                if team2_score_data:
                                    simple_match['team2_score'] = f"{team2_score_data.get('runs', 0)}/{team2_score_data.get('wickets', 0)}"
                            
                            matches_list.append(simple_match)
            
            return matches_list
            
        except Exception as e:
            st.error(f"❌ Error parsing matches: {str(e)}")
            return []
    
    def get_match_details(self, match_id):
        """Get detailed match information"""
        try:
            url = f"https://cricbuzz-cricket.p.rapidapi.com/mcenter/v1/{match_id}/hscard"
            
            headers = {
                'x-rapidapi-key': self.api_key,
                'x-rapidapi-host': 'cricbuzz-cricket.p.rapidapi.com'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            else:
                st.error(f"Match details error: {response.status_code}")
                return None
        except Exception as e:
            st.error(f"Error fetching match details: {str(e)}")
            return None
    
    def test_api_connection(self):
        """Test if API key is working"""
        try:
            url = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/live"
            
            headers = {
                'x-rapidapi-key': self.api_key,
                'x-rapidapi-host': 'cricbuzz-cricket.p.rapidapi.com'
            }
            
            response = requests.get(url, headers=headers, timeout=5)
            
            return response.status_code == 200
        except:
            return False

# Sample data for fallback
def get_sample_matches():
    """Get sample matches for demo"""
    return [
        {
            'id': '12345',
            'series_name': 'ICC World Cup 2023',
            'description': 'India vs Australia - Final',
            'team1': 'India',
            'team2': 'Australia',
            'team1_score': '240/10',
            'team2_score': '241/4',
            'venue': 'Narendra Modi Stadium',
            'city': 'Ahmedabad',
            'status': 'Australia won by 6 wickets',
            'date': '2023-11-19',
            'time': '14:30',
            'match_type': 'International',
            'format': 'ODI',
            'is_live': False
        },
        {
            'id': '12346',
            'series_name': 'ICC World Test Championship',
            'description': 'Australia vs India - 2nd Test',
            'team1': 'Australia',
            'team2': 'India',
            'team1_score': '285/4',
            'team2_score': '245/10',
            'venue': 'Melbourne Cricket Ground',
            'city': 'Melbourne',
            'status': 'Day 2 - Session 2',
            'date': '2024-01-15',
            'time': '10:30',
            'match_type': 'Test',
            'format': 'Test',
            'is_live': True
        },
        {
            'id': '12347',
            'series_name': 'IPL 2024',
            'description': 'Mumbai Indians vs Chennai Super Kings',
            'team1': 'Mumbai Indians',
            'team2': 'Chennai Super Kings',
            'team1_score': '185/5',
            'team2_score': '120/3',
            'venue': 'Wankhede Stadium',
            'city': 'Mumbai',
            'status': 'Live - CSK need 66 runs in 42 balls',
            'date': '2024-04-10',
            'time': '19:30',
            'match_type': 'League',
            'format': 'T20',
            'is_live': True
        }
    ]