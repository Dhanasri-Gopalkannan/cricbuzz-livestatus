import streamlit as st
import pandas as pd
from utils.db_connection import get_db_connection

def show():
    st.title("🛠️ CRUD Operations")
    st.markdown("---")
    
    # Database connection
    db = get_db_connection()
    
    # Operation selection
    operation = st.radio(
        "Select Operation:",
        ["Create - Add New Player", "Read - View Players", "Update - Modify Player", "Delete - Remove Player"]
    )
    
    st.markdown("---")
    
    if "Create" in operation:
        create_player(db)
    elif "Read" in operation:
        read_players(db)
    elif "Update" in operation:
        update_player(db)
    elif "Delete" in operation:
        delete_player(db)

def create_player(db):
    """Create new player record"""
    st.subheader("➕ Add New Player")
    
    with st.form("create_player_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            player_name = st.text_input("Player Name*")
            country = st.selectbox("Country*", ["India", "Australia", "England", "Pakistan", "New Zealand", "South Africa", "West Indies", "Sri Lanka", "Bangladesh", "Other"])
            playing_role = st.selectbox("Playing Role*", ["Batsman", "Bowler", "All-rounder", "Wicket-keeper", "Wicket-keeper Batsman"])
        
        with col2:
            batting_style = st.selectbox("Batting Style*", ["Right Handed Bat", "Left Handed Bat"])
            bowling_style = st.selectbox("Bowling Style", ["Right-arm fast", "Right-arm medium", "Right-arm offbreak", "Right-arm legbreak", 
                                                         "Left-arm fast", "Left-arm medium", "Left-arm orthodox", "Left-arm chinaman", "N/A"])
            date_of_birth = st.date_input("Date of Birth")
        
        # Player stats section
        st.subheader("Player Statistics (Optional)")
        col3, col4 = st.columns(2)
        
        with col3:
            format_type = st.selectbox("Format", ["Test", "ODI", "T20I"])
            total_runs = st.number_input("Total Runs", min_value=0, value=0)
            batting_average = st.number_input("Batting Average", min_value=0.0, value=0.0, format="%.2f")
            strike_rate = st.number_input("Strike Rate", min_value=0.0, value=0.0, format="%.2f")
        
        with col4:
            centuries = st.number_input("Centuries", min_value=0, value=0)
            half_centuries = st.number_input("Half Centuries", min_value=0, value=0)
            highest_score = st.number_input("Highest Score", min_value=0, value=0)
            matches_played = st.number_input("Matches Played", min_value=0, value=0)
        
        submitted = st.form_submit_button("Add Player")
        
        if submitted:
            if not player_name:
                st.error("Player Name is required!")
                return
            
            try:
                # Insert player
                player_query = """
                    INSERT INTO players (player_name, country, playing_role, batting_style, bowling_style, date_of_birth)
                    VALUES (:name, :country, :role, :batting, :bowling, :dob)
                """
                
                player_params = {
                    'name': player_name,
                    'country': country,
                    'role': playing_role,
                    'batting': batting_style,
                    'bowling': bowling_style,
                    'dob': date_of_birth
                }
                
                result = db.execute_query(player_query, player_params)
                
                # If stats provided, insert them too
                if total_runs > 0 or matches_played > 0:
                    # Get the last inserted player ID
                    last_id_query = "SELECT last_insert_rowid() as player_id"
                    last_id_result = db.execute_query(last_id_query)
                    
                    if isinstance(last_id_result, pd.DataFrame) and not last_id_result.empty:
                        player_id = last_id_result.iloc[0]['player_id']
                        
                        stats_query = """
                            INSERT INTO player_stats (player_id, format, total_runs, batting_average, strike_rate,
                            centuries, half_centuries, highest_score, matches_played)
                            VALUES (:pid, :format, :runs, :avg, :sr, :cent, :half, :high, :matches)
                        """
                        
                        stats_params = {
                            'pid': player_id,
                            'format': format_type,
                            'runs': total_runs,
                            'avg': batting_average,
                            'sr': strike_rate,
                            'cent': centuries,
                            'half': half_centuries,
                            'high': highest_score,
                            'matches': matches_played
                        }
                        
                        db.execute_query(stats_query, stats_params)
                
                st.success(f"✅ Player '{player_name}' added successfully!")
                
            except Exception as e:
                st.error(f"❌ Error adding player: {str(e)}")

def read_players(db):
    """Read and display player records"""
    st.subheader("👥 View All Players")
    
    # Filters
    col1, col2 = st.columns(2)
    with col1:
        country_filter = st.selectbox("Filter by Country", ["All"] + ["India", "Australia", "England", "Pakistan", "New Zealand"])
    with col2:
        role_filter = st.selectbox("Filter by Role", ["All"] + ["Batsman", "Bowler", "All-rounder", "Wicket-keeper"])
    
    # Build query
    query = "SELECT * FROM players WHERE 1=1"
    params = {}
    
    if country_filter != "All":
        query += " AND country = :country"
        params['country'] = country_filter
    
    if role_filter != "All":
        query += " AND playing_role LIKE :role"
        params['role'] = f'%{role_filter}%'
    
    query += " ORDER BY player_name"
    
    players = db.execute_query(query, params)
    
    if isinstance(players, pd.DataFrame) and not players.empty:
        st.dataframe(players, use_container_width=True)
        
        # Show player count
        st.info(f"📊 Total players found: {len(players)}")
        
        # Player details expander
        st.subheader("📋 Player Details")
        for _, player in players.iterrows():
            with st.expander(f"{player['player_name']} ({player['country']})"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Role**: {player['playing_role']}")
                    st.write(f"**Batting Style**: {player['batting_style']}")
                    st.write(f"**Bowling Style**: {player['bowling_style']}")
                
                with col2:
                    if pd.notna(player['date_of_birth']):
                        st.write(f"**Date of Birth**: {player['date_of_birth']}")
                    st.write(f"**Player ID**: {player['player_id']}")
                
                # Show player stats if available
                stats_query = """
                    SELECT format, total_runs, batting_average, strike_rate, centuries, matches_played
                    FROM player_stats 
                    WHERE player_id = :pid
                """
                stats = db.execute_query(stats_query, {'pid': player['player_id']})
                
                if isinstance(stats, pd.DataFrame) and not stats.empty:
                    st.write("**Statistics:**")
                    st.dataframe(stats, use_container_width=True)
    else:
        st.info("No players found matching the criteria.")

def update_player(db):
    """Update player record"""
    st.subheader("✏️ Update Player Information")
    
    # Get all players for selection
    players = db.execute_query("SELECT player_id, player_name, country FROM players ORDER BY player_name")
    
    if isinstance(players, pd.DataFrame) and not players.empty:
        player_options = [f"{row['player_name']} ({row['country']}) - ID: {row['player_id']}" for _, row in players.iterrows()]
        selected_player = st.selectbox("Select Player to Update", player_options)
        
        if selected_player:
            # Extract player ID from selection
            player_id = int(selected_player.split("ID: ")[1])
            
            # Get current player data
            current_data = db.execute_query("SELECT * FROM players WHERE player_id = :pid", {'pid': player_id})
            
            if isinstance(current_data, pd.DataFrame) and not current_data.empty:
                current = current_data.iloc[0]
                
                with st.form("update_player_form"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        new_name = st.text_input("Player Name", value=current['player_name'])
                        new_country = st.selectbox("Country", 
                                                 ["India", "Australia", "England", "Pakistan", "New Zealand", "South Africa", "West Indies", "Sri Lanka", "Bangladesh", "Other"],
                                                 index=["India", "Australia", "England", "Pakistan", "New Zealand", "South Africa", "West Indies", "Sri Lanka", "Bangladesh", "Other"].index(current['country']) if current['country'] in ["India", "Australia", "England", "Pakistan", "New Zealand", "South Africa", "West Indies", "Sri Lanka", "Bangladesh", "Other"] else 0)
                        new_role = st.selectbox("Playing Role", 
                                              ["Batsman", "Bowler", "All-rounder", "Wicket-keeper", "Wicket-keeper Batsman"],
                                              index=["Batsman", "Bowler", "All-rounder", "Wicket-keeper", "Wicket-keeper Batsman"].index(current['playing_role']) if current['playing_role'] in ["Batsman", "Bowler", "All-rounder", "Wicket-keeper", "Wicket-keeper Batsman"] else 0)
                    
                    with col2:
                        new_batting = st.selectbox("Batting Style", 
                                                 ["Right Handed Bat", "Left Handed Bat"],
                                                 index=0 if current['batting_style'] == "Right Handed Bat" else 1)
                        new_bowling = st.selectbox("Bowling Style", 
                                                 ["Right-arm fast", "Right-arm medium", "Right-arm offbreak", "Right-arm legbreak", 
                                                  "Left-arm fast", "Left-arm medium", "Left-arm orthodox", "Left-arm chinaman", "N/A"],
                                                 index=0)
                    
                    submitted = st.form_submit_button("Update Player")
                    
                    if submitted:
                        if not new_name:
                            st.error("Player Name is required!")
                            return
                        
                        try:
                            update_query = """
                                UPDATE players 
                                SET player_name = :name, country = :country, playing_role = :role,
                                    batting_style = :batting, bowling_style = :bowling
                                WHERE player_id = :pid
                            """
                            
                            params = {
                                'name': new_name,
                                'country': new_country,
                                'role': new_role,
                                'batting': new_batting,
                                'bowling': new_bowling,
                                'pid': player_id
                            }
                            
                            result = db.execute_query(update_query, params)
                            st.success(f"✅ Player '{new_name}' updated successfully!")
                            
                        except Exception as e:
                            st.error(f"❌ Error updating player: {str(e)}")
    else:
        st.info("No players available to update.")

def delete_player(db):
    """Delete player record"""
    st.subheader("🗑️ Delete Player")
    st.warning("⚠️ This action cannot be undone. Please be cautious!")
    
    # Get all players for selection
    players = db.execute_query("SELECT player_id, player_name, country FROM players ORDER BY player_name")
    
    if isinstance(players, pd.DataFrame) and not players.empty:
        player_options = [f"{row['player_name']} ({row['country']}) - ID: {row['player_id']}" for _, row in players.iterrows()]
        selected_player = st.selectbox("Select Player to Delete", player_options)
        
        if selected_player:
            # Extract player ID from selection
            player_id = int(selected_player.split("ID: ")[1])
            player_name = selected_player.split(" (")[0]
            
            # Show confirmation
            if st.button("Delete Player", type="secondary"):
                try:
                    # First delete associated stats
                    db.execute_query("DELETE FROM player_stats WHERE player_id = :pid", {'pid': player_id})
                    
                    # Then delete player
                    result = db.execute_query("DELETE FROM players WHERE player_id = :pid", {'pid': player_id})
                    
                    st.success(f"✅ Player '{player_name}' deleted successfully!")
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"❌ Error deleting player: {str(e)}")
    else:
        st.info("No players available to delete.")