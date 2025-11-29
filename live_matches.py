import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import time

def show():
    st.title("⚡ Live Matches")
    st.markdown("---")
    
   
    col1, col2 = st.columns([3, 1])
    with col2:
        if st.button("🔄 Refresh Live Data"):
            st.rerun()
    
    
    st.subheader("🌐 Live Match Data from Cricbuzz API")
    
  
    st.info("""
    **Note**: For full API integration, you would need to:
    1. Get API key from https://rapidapi.com/cricketapilive/api/cricbuzz-cricket/
    2. Add your API key to the environment variables
    3. Uncomment and configure the API calls in the code
    """)
    
    
    sample_matches = get_sample_live_matches()
    
    if sample_matches:
        for match in sample_matches:
            display_match_card(match)
    else:
        st.warning("No live matches currently available.")
    
    st.markdown("---")
    
    
    st.subheader("📅 Recent Completed Matches")
    
    
    from utils.db_connection import get_db_connection
    db = get_db_connection()
    
    recent_matches = db.execute_query("""
        SELECT match_description, team1_name, team2_name, venue_name, match_date, 
               winning_team, victory_margin, victory_type
        FROM matches 
        WHERE status = 'Completed'
        ORDER BY match_date DESC 
        LIMIT 5
    """)
    
    if isinstance(recent_matches, pd.DataFrame) and not recent_matches.empty:
        for _, match in recent_matches.iterrows():
            with st.container():
                col1, col2, col3 = st.columns([2, 1, 2])
                
                with col1:
                    st.write(f"**{match['match_description']}**")
                    st.write(f"📍 {match['venue_name']}")
                    st.write(f"📅 {match['match_date']}")
                
                with col2:
                    st.write("**VS**")
                    st.write(f"🏟️ {match['team1_name']} vs {match['team2_name']}")
                
                with col3:
                    st.success(f"✅ **{match['winning_team']} won**")
                    st.write(f"**{match['victory_margin']} {match['victory_type']}**")
                
                st.markdown("---")
    else:
        st.info("No recent matches found in database.")

def get_sample_live_matches():
    """Get sample live matches data (replace with actual API call)"""
    return [
        {
            'series_name': 'ICC World Test Championship',
            'match_desc': 'Australia vs India - 2nd Test',
            'team1': {'name': 'Australia', 'score': '285/4'},
            'team2': {'name': 'India', 'score': '245'},
            'venue': {'name': 'Melbourne Cricket Ground', 'city': 'Melbourne'},
            'status': 'Day 2 - Session 2',
            'current_batsmen': ['S Smith: 85*', 'T Head: 45*'],
            'current_bowlers': ['J Bumrah: 12-2-45-2'],
            'match_date': '2024-01-15'
        },
        {
            'series_name': 'SA20 League 2024',
            'match_desc': 'Paarl Royals vs Pretoria Capitals',
            'team1': {'name': 'Paarl Royals', 'score': '182/6'},
            'team2': {'name': 'Pretoria Capitals', 'score': '156/8'},
            'venue': {'name': 'Boland Park', 'city': 'Paarl'},
            'status': 'Completed',
            'result': 'Paarl Royals won by 26 runs',
            'match_date': '2024-01-14'
        }
    ]

def display_match_card(match):
    """Display a match card with all details"""
    with st.container():
        col1, col2, col3 = st.columns([2, 1, 2])
        
        with col1:
            st.subheader(f"🏆 {match['series_name']}")
            st.write(f"**{match['match_desc']}**")
            st.write(f"📍 {match['venue']['name']}, {match['venue']['city']}")
            st.write(f"📅 {match['match_date']}")
        
        with col2:
           
            st.write("### Scorecard")
            st.write(f"**{match['team1']['name']}**")
            st.write(f"`{match['team1']['score']}`")
            st.write("---")
            st.write(f"**{match['team2']['name']}**") 
            st.write(f"`{match['team2']['score']}`")
        
        with col3:
            
            if 'Completed' in match['status']:
                st.success(f"✅ {match['status']}")
                if 'result' in match:
                    st.info(f"**{match['result']}**")
            else:
                st.error(f"🔴 {match['status']}")
                
                
                if 'current_batsmen' in match:
                    st.write("**Batting:**")
                    for batsman in match['current_batsmen']:
                        st.write(f"• {batsman}")
                
                if 'current_bowlers' in match:
                    st.write("**Bowling:**")
                    for bowler in match['current_bowlers']:
                        st.write(f"• {bowler}")
        
        st.markdown("---")