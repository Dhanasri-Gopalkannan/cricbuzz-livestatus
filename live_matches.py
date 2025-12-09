import streamlit as st
import pandas as pd
from datetime import datetime
import time
import os

# Import API client
from utils.api_client import CricbuzzAPI, get_sample_matches

def show():
    st.title("⚡ Live Matches")
    st.markdown("---")
    
    # API Key - Hardcoded (not shown to users)
    API_KEY = "9173e0649bmshce7d6a082287c16p165a13jsna5ed11f083ad"
    
    # Store in session state
    if 'api_key' not in st.session_state:
        st.session_state.api_key = API_KEY
    
    # Refresh controls
    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        st.write("### 🌐 Live Cricket Data")
    with col2:
        refresh_btn = st.button("🔄 Refresh Data", type="primary", use_container_width=True)
    with col3:
        auto_refresh = st.checkbox("Auto-refresh", value=False)
    
    if refresh_btn:
        st.rerun()
    
    # Auto-refresh logic
    if auto_refresh:
        time.sleep(10)
        st.rerun()
    
    # Initialize API with the hardcoded key
    api = CricbuzzAPI(API_KEY)
    
    # Test API connection quietly
    if 'api_tested' not in st.session_state:
        with st.spinner("Testing API connection..."):
            if api.test_api_connection():
                st.session_state.api_tested = True
                st.session_state.api_working = True
            else:
                st.session_state.api_tested = True
                st.session_state.api_working = False
    
    # Fetch matches data
    if 'matches_data' not in st.session_state or refresh_btn:
        with st.spinner("📡 Fetching live matches..."):
            if st.session_state.get('api_working', False):
                # Try to fetch real data
                matches_data = api.get_matches()
                
                if matches_data and len(matches_data) > 0:
                    st.session_state.matches_data = matches_data
                    st.session_state.data_source = "API"
                else:
                    # Fallback to sample data
                    st.session_state.matches_data = get_sample_matches()
                    st.session_state.data_source = "Sample"
            else:
                # Use sample data if API not working
                st.session_state.matches_data = get_sample_matches()
                st.session_state.data_source = "Sample"
    
    # Show data source indicator (small, unobtrusive)
    if st.session_state.get('data_source') == "API":
        st.success("✅ Connected to live data", icon="📡")
    else:
        st.info("📊 Showing sample data", icon="ℹ️")
    
    st.markdown("---")
    
    # Display matches
    if 'matches_data' in st.session_state:
        display_live_matches(st.session_state.matches_data)
    
    st.markdown("---")
    
    # Statistics section
    if 'matches_data' in st.session_state:
        display_match_statistics(st.session_state.matches_data)

def display_live_matches(matches_data):
    """Display matches in cards"""
    
    if not matches_data:
        st.warning("No match data available.")
        return
    
    # Filter options
    with st.expander("🔍 Filter Options", expanded=False):
        col1, col2, col3 = st.columns(3)
        with col1:
            show_live_only = st.checkbox("Live Matches Only", value=True)
        with col2:
            match_format = st.selectbox("Match Format", ["All", "Test", "ODI", "T20", "T20I", "League"])
        with col3:
            sort_by = st.selectbox("Sort By", ["Live First", "Date", "Series"])
    
    # Apply filters
    filtered_matches = matches_data
    
    if show_live_only:
        filtered_matches = [m for m in filtered_matches if m.get('is_live', False)]
    
    if match_format != "All":
        if match_format == "League":
            filtered_matches = [m for m in filtered_matches if 'league' in m.get('match_type', '').lower()]
        else:
            filtered_matches = [m for m in filtered_matches if match_format in m.get('format', '')]
    
    # Apply sorting
    if sort_by == "Live First":
        filtered_matches.sort(key=lambda x: (not x.get('is_live', False), x.get('date', '')), reverse=True)
    elif sort_by == "Date":
        filtered_matches.sort(key=lambda x: x.get('date', ''), reverse=True)
    elif sort_by == "Series":
        filtered_matches.sort(key=lambda x: x.get('series_name', ''))
    
    # Display matches
    if not filtered_matches:
        st.info("No matches found matching your filters.")
        return
    
    st.subheader(f"📋 Matches Found: {len(filtered_matches)}")
    
    for match in filtered_matches:
        display_match_card(match)

def display_match_card(match):
    """Display individual match card"""
    with st.container():
        # Custom CSS for match card
        st.markdown("""
        <style>
        .match-card {
            border-radius: 10px;
            padding: 15px;
            margin: 10px 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .match-card.live {
            background: linear-gradient(135deg, #ff416c 0%, #ff4b2b 100%);
        }
        .match-card.completed {
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        }
        .match-card.upcoming {
            background: linear-gradient(135deg, #4A00E0 0%, #8E2DE2 100%);
        }
        </style>
        """, unsafe_allow_html=True)
        
        # Determine card class based on status
        status = match.get('status', '').lower()
        is_live = match.get('is_live', False)
        
        card_class = "match-card "
        if is_live:
            card_class += "live"
        elif 'won' in status or 'completed' in status:
            card_class += "completed"
        else:
            card_class += "upcoming"
        
        st.markdown(f'<div class="{card_class}">', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([2, 1, 2])
        
        with col1:
            # Series and match info
            st.markdown(f"**🏆 {match['series_name']}**")
            st.markdown(f"**{match['description']}**")
            st.markdown(f"📍 {match['venue']}, {match['city']}")
            st.markdown(f"📅 {match['date']} ⏰ {match['time']}")
            st.markdown(f"🎯 {match['format']}")
        
        with col2:
            # Teams and scores
            st.markdown("**Scorecard**")
            
            # Team 1
            st.markdown(f"**{match['team1']}**")
            if match['team1_score']:
                st.markdown(f"`{match['team1_score']}`")
            else:
                st.markdown("`Yet to bat`")
            
            st.markdown("---")
            
            # Team 2
            st.markdown(f"**{match['team2']}**")
            if match['team2_score']:
                st.markdown(f"`{match['team2_score']}`")
            else:
                st.markdown("`Yet to bat`")
        
        with col3:
            # Match status
            if is_live:
                st.markdown('<div style="background-color: rgba(255,255,255,0.2); padding: 10px; border-radius: 5px;">', unsafe_allow_html=True)
                st.markdown("**🔴 LIVE**")
                st.markdown(f"**{match['status']}**")
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown(f"**{match['status']}**")
            
            # Quick stats
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("📊 Details", key=f"det_{match['id']}", use_container_width=True):
                    st.session_state[f"show_details_{match['id']}"] = True
            with col_b:
                if st.button("📈 Stats", key=f"stats_{match['id']}", use_container_width=True):
                    st.session_state[f"show_stats_{match['id']}"] = True
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Show details if clicked
        if st.session_state.get(f"show_details_{match['id']}", False):
            with st.expander(f"📋 Match Details: {match['description']}", expanded=True):
                show_match_details(match)
                if st.button("Close", key=f"close_{match['id']}"):
                    st.session_state[f"show_details_{match['id']}"] = False
                    st.rerun()

def display_match_statistics(matches_data):
    """Display match statistics"""
    st.subheader("📊 Match Statistics")
    
    if not matches_data:
        return
    
    df = pd.DataFrame(matches_data)
    
    # Calculate stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        live_matches = len([m for m in matches_data if m.get('is_live', False)])
        st.metric("Live Matches", live_matches, delta=f"{live_matches} active")
    
    with col2:
        total_matches = len(matches_data)
        st.metric("Total Matches", total_matches)
    
    with col3:
        completed = len([m for m in matches_data if 'won' in m.get('status', '').lower()])
        st.metric("Completed", completed)
    
    with col4:
        upcoming = len([m for m in matches_data if 'scheduled' in m.get('status', '').lower()])
        st.metric("Upcoming", upcoming)
    
    # Format distribution
    if 'format' in df.columns and not df['format'].empty:
        st.write("**Matches by Format:**")
        format_counts = df['format'].value_counts()
        st.bar_chart(format_counts)

def show_match_details(match):
    """Show detailed match information"""
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Match Information**")
        st.write(f"Match ID: `{match['id']}`")
        st.write(f"Series: {match['series_name']}")
        st.write(f"Venue: {match['venue']}")
        st.write(f"City: {match['city']}")
        st.write(f"Date: {match['date']}")
        st.write(f"Time: {match['time']}")
    
    with col2:
        st.write("**Match Details**")
        st.write(f"Format: {match['format']}")
        st.write(f"Type: {match['match_type']}")
        st.write(f"Status: {match['status']}")
        st.write(f"Live: {'Yes 🔴' if match.get('is_live', False) else 'No'}")
        
        st.write("**Scores**")
        st.write(f"{match['team1']}: {match['team1_score'] or 'Yet to bat'}")
        st.write(f"{match['team2']}: {match['team2_score'] or 'Yet to bat'}")