import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.db_connection import get_db_connection

def show():
    st.title("📊 Player Statistics")
    st.markdown("---")
    
    
    db = get_db_connection()
    
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        country_filter = st.selectbox("Country", ["All", "India", "Australia", "England", "Pakistan", "New Zealand"])
    with col2:
        format_filter = st.selectbox("Format", ["All", "Test", "ODI", "T20I"])
    with col3:
        role_filter = st.selectbox("Role", ["All", "Batsman", "Bowler", "All-rounder", "Wicket-keeper"])
    with col4:
        stat_type = st.selectbox("Stat Type", ["Batting", "Bowling", "Fielding", "All-round"])
    
    st.markdown("---")
    
    
    if stat_type == "Batting":
        show_batting_stats(db, country_filter, format_filter, role_filter)
    elif stat_type == "Bowling":
        show_bowling_stats(db, country_filter, format_filter, role_filter)
    elif stat_type == "All-round":
        show_allround_stats(db, country_filter, format_filter)
    else:
        show_fielding_stats(db, country_filter, format_filter)

def show_batting_stats(db, country, format, role):
    """Display batting statistics"""
    st.subheader("🏏 Top Batsmen Statistics")
    
    
    query = """
        SELECT p.player_name, p.country, p.playing_role, ps.format,
               ps.total_runs, ps.batting_average, ps.strike_rate,
               ps.centuries, ps.half_centuries, ps.highest_score,
               ps.matches_played, ps.innings_played
        FROM players p
        JOIN player_stats ps ON p.player_id = ps.player_id
        WHERE 1=1
    """
    
    params = {}
    
    if country != "All":
        query += " AND p.country = :country"
        params['country'] = country
    
    if format != "All":
        query += " AND ps.format = :format"
        params['format'] = format
    
    if role != "All":
        query += " AND p.playing_role LIKE :role"
        params['role'] = f'%{role}%'
    
    query += " ORDER BY ps.total_runs DESC LIMIT 20"
    
    batting_stats = db.execute_query(query, params)
    
    if isinstance(batting_stats, pd.DataFrame) and not batting_stats.empty:
       
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            top_scorer = batting_stats.iloc[0]
            st.metric("Highest Run Scorer", top_scorer['player_name'], f"{top_scorer['total_runs']} runs")
        
        with col2:
            best_avg = batting_stats.loc[batting_stats['batting_average'].idxmax()]
            st.metric("Best Average", best_avg['player_name'], f"{best_avg['batting_average']:.2f}")
        
        with col3:
            most_centuries = batting_stats.loc[batting_stats['centuries'].idxmax()]
            st.metric("Most Centuries", most_centuries['player_name'], f"{most_centuries['centuries']}")
        
        with col4:
            highest_score = batting_stats.loc[batting_stats['highest_score'].idxmax()]
            st.metric("Highest Score", highest_score['player_name'], f"{highest_score['highest_score']}")
        
        st.markdown("---")
        
        
        st.dataframe(batting_stats, use_container_width=True)
        
        
        col1, col2 = st.columns(2)
        
        with col1:
            
            fig = px.scatter(batting_stats.head(10), x='total_runs', y='batting_average',
                           hover_data=['player_name'], size='centuries',
                           title="Runs vs Batting Average (Top 10)")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            
            fig = px.bar(batting_stats.head(10), x='player_name', y='centuries',
                       title="Centuries by Player (Top 10)")
            st.plotly_chart(fig, use_container_width=True)
    
    else:
        st.info("No batting statistics found for the selected filters.")

def show_bowling_stats(db, country, format, role):
    """Display bowling statistics"""
    st.subheader("🎯 Top Bowlers Statistics")
    
    query = """
        SELECT p.player_name, p.country, p.playing_role, ps.format,
               ps.total_wickets, ps.bowling_average, ps.economy_rate,
               ps.best_bowling, ps.matches_played
        FROM players p
        JOIN player_stats ps ON p.player_id = ps.player_id
        WHERE ps.total_wickets > 0
    """
    
    params = {}
    
    if country != "All":
        query += " AND p.country = :country"
        params['country'] = country
    
    if format != "All":
        query += " AND ps.format = :format"
        params['format'] = format
    
    if role != "All":
        query += " AND p.playing_role LIKE :role"
        params['role'] = f'%{role}%'
    
    query += " ORDER BY ps.total_wickets DESC LIMIT 20"
    
    bowling_stats = db.execute_query(query, params)
    
    if isinstance(bowling_stats, pd.DataFrame) and not bowling_stats.empty:
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            top_wickets = bowling_stats.iloc[0]
            st.metric("Most Wickets", top_wickets['player_name'], f"{top_wickets['total_wickets']} wickets")
        
        with col2:
            best_avg = bowling_stats.loc[bowling_stats['bowling_average'].idxmin()]
            st.metric("Best Average", best_avg['player_name'], f"{best_avg['bowling_average']:.2f}")
        
        with col3:
            best_economy = bowling_stats.loc[bowling_stats['economy_rate'].idxmin()]
            st.metric("Best Economy", best_economy['player_name'], f"{best_economy['economy_rate']:.2f}")
        
        with col4:
            st.metric("Total Bowlers", len(bowling_stats))
        
        st.markdown("---")
        
        
        st.dataframe(bowling_stats, use_container_width=True)
        
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.scatter(bowling_stats.head(10), x='total_wickets', y='economy_rate',
                           hover_data=['player_name'], size='bowling_average',
                           title="Wickets vs Economy Rate (Top 10)")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(bowling_stats.head(10), x='player_name', y='total_wickets',
                       title="Wickets by Player (Top 10)")
            st.plotly_chart(fig, use_container_width=True)
    
    else:
        st.info("No bowling statistics found for the selected filters.")

def show_allround_stats(db, country, format):
    """Display all-rounder statistics"""
    st.subheader("🌟 All-rounder Performance")
    
    query = """
        SELECT p.player_name, p.country, ps.format,
               ps.total_runs, ps.batting_average, ps.total_wickets, ps.bowling_average,
               (ps.total_runs * 0.01 + ps.total_wickets * 2) as performance_score
        FROM players p
        JOIN player_stats ps ON p.player_id = ps.player_id
        WHERE ps.total_runs > 500 AND ps.total_wickets > 10
    """
    
    params = {}
    
    if country != "All":
        query += " AND p.country = :country"
        params['country'] = country
    
    if format != "All":
        query += " AND ps.format = :format"
        params['format'] = format
    
    query += " ORDER BY performance_score DESC LIMIT 15"
    
    allround_stats = db.execute_query(query, params)
    
    if isinstance(allround_stats, pd.DataFrame) and not allround_stats.empty:
        st.dataframe(allround_stats, use_container_width=True)
        
       
        fig = px.scatter(allround_stats, x='total_runs', y='total_wickets',
                       hover_data=['player_name'], size='performance_score',
                       color='country', title="All-rounder Performance: Runs vs Wickets")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No all-rounder statistics found for the selected filters.")

def show_fielding_stats(db, country, format):
    """Display fielding statistics"""
    st.subheader("✋ Fielding Statistics")
    st.info("Fielding statistics module will be implemented with complete fielding data.")
    
   
    st.write("Fielding statistics including catches, stumpings, and run-outs will be displayed here when the data is available.")