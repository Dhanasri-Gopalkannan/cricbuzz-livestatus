import sqlalchemy as db
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text
import os

class DatabaseConnection:
    def __init__(self):
        self.engine = None
        self.connect()
    
    def connect(self):
        """Create database connection"""
        try:
            
            self.engine = create_engine('sqlite:///cricket_analytics.db', echo=False)
            
            
            self.initialize_database()
            
            st.success("✅ Database connection established successfully!")
            return self.engine
        except Exception as e:
            st.error(f"❌ Database connection failed: {str(e)}")
            return None
    
    def initialize_database(self):
        """Initialize database with required tables and sample data"""
        try:
            with self.engine.connect() as conn:
                
                self.create_tables(conn)
                
                self.insert_sample_data(conn)
        except Exception as e:
            st.warning(f"Database initialization note: {str(e)}")
    
    def create_tables(self, conn):
        """Create required database tables"""
        
        
        players_table = """
        CREATE TABLE IF NOT EXISTS players (
            player_id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT NOT NULL,
            country TEXT NOT NULL,
            playing_role TEXT,
            batting_style TEXT,
            bowling_style TEXT,
            date_of_birth DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        
        
        venues_table = """
        CREATE TABLE IF NOT EXISTS venues (
            venue_id INTEGER PRIMARY KEY AUTOINCREMENT,
            venue_name TEXT NOT NULL,
            city TEXT,
            country TEXT,
            capacity INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        
       
        matches_table = """
        CREATE TABLE IF NOT EXISTS matches (
            match_id INTEGER PRIMARY KEY AUTOINCREMENT,
            match_description TEXT,
            team1_name TEXT,
            team2_name TEXT,
            venue_name TEXT,
            venue_city TEXT,
            match_date DATE,
            winning_team TEXT,
            victory_margin TEXT,
            victory_type TEXT,
            toss_winner TEXT,
            toss_decision TEXT,
            status TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        
        
        player_stats_table = """
        CREATE TABLE IF NOT EXISTS player_stats (
            stat_id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER,
            format TEXT,
            total_runs INTEGER DEFAULT 0,
            batting_average REAL DEFAULT 0,
            strike_rate REAL DEFAULT 0,
            centuries INTEGER DEFAULT 0,
            half_centuries INTEGER DEFAULT 0,
            highest_score INTEGER DEFAULT 0,
            total_wickets INTEGER DEFAULT 0,
            bowling_average REAL DEFAULT 0,
            economy_rate REAL DEFAULT 0,
            best_bowling TEXT,
            matches_played INTEGER DEFAULT 0,
            innings_played INTEGER DEFAULT 0,
            FOREIGN KEY (player_id) REFERENCES players(player_id)
        );
        """
        
        
        series_table = """
        CREATE TABLE IF NOT EXISTS series (
            series_id INTEGER PRIMARY KEY AUTOINCREMENT,
            series_name TEXT,
            host_country TEXT,
            match_type TEXT,
            start_date DATE,
            end_date DATE,
            total_matches INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        
        
        partnerships_table = """
        CREATE TABLE IF NOT EXISTS batting_partnerships (
            partnership_id INTEGER PRIMARY KEY AUTOINCREMENT,
            match_id INTEGER,
            player1_id INTEGER,
            player2_id INTEGER,
            partnership_runs INTEGER,
            innings_number INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (match_id) REFERENCES matches(match_id),
            FOREIGN KEY (player1_id) REFERENCES players(player_id),
            FOREIGN KEY (player2_id) REFERENCES players(player_id)
        );
        """
        
        tables = [players_table, venues_table, matches_table, player_stats_table, series_table, partnerships_table]
        
        for table in tables:
            conn.execute(text(table))
        
        conn.commit()
    
    def insert_sample_data(self, conn):
        """Insert sample data for demonstration"""
        
        
        result = conn.execute(text("SELECT COUNT(*) FROM players"))
        count = result.fetchone()[0]
        
        if count > 0:
            return  # Data already exists
        
        
        sample_players = [
            ("Virat Kohli", "India", "Batsman", "Right Handed Bat", "Right-arm medium", "1988-11-05"),
            ("Rohit Sharma", "India", "Batsman", "Right Handed Bat", "Right-arm offbreak", "1987-04-30"),
            ("Jasprit Bumrah", "India", "Bowler", "Right Handed Bat", "Right-arm fast", "1993-12-06"),
            ("Steve Smith", "Australia", "Batsman", "Right Handed Bat", "Right-arm legbreak", "1989-06-02"),
            ("Pat Cummins", "Australia", "Bowler", "Right Handed Bat", "Right-arm fast", "1993-05-08"),
            ("Ben Stokes", "England", "All-rounder", "Left Handed Bat", "Right-arm fast-medium", "1991-06-04"),
            ("Kane Williamson", "New Zealand", "Batsman", "Right Handed Bat", "Right-arm offbreak", "1990-08-08"),
            ("Babar Azam", "Pakistan", "Batsman", "Right Handed Bat", "Right-arm offbreak", "1994-10-15"),
        ]
        
        for player in sample_players:
            conn.execute(text("""
                INSERT INTO players (player_name, country, playing_role, batting_style, bowling_style, date_of_birth)
                VALUES (:name, :country, :role, :batting, :bowling, :dob)
            """), {
                'name': player[0], 'country': player[1], 'role': player[2],
                'batting': player[3], 'bowling': player[4], 'dob': player[5]
            })
        
        
        sample_venues = [
            ("Narendra Modi Stadium", "Ahmedabad", "India", 132000),
            ("Melbourne Cricket Ground", "Melbourne", "Australia", 100024),
            ("Eden Gardens", "Kolkata", "India", 68000),
            ("Lord's Cricket Ground", "London", "England", 30000),
            ("Sydney Cricket Ground", "Sydney", "Australia", 48000),
        ]
        
        for venue in sample_venues:
            conn.execute(text("""
                INSERT INTO venues (venue_name, city, country, capacity)
                VALUES (:name, :city, :country, :capacity)
            """), {
                'name': venue[0], 'city': venue[1], 'country': venue[2], 'capacity': venue[3]
            })
        
        
        sample_matches = [
            ("India vs Australia - Final", "India", "Australia", "Narendra Modi Stadium", "Ahmedabad", 
             "2023-11-19", "India", "6 wickets", "wickets", "Australia", "bat", "Completed"),
            ("England vs New Zealand - 1st Test", "England", "New Zealand", "Lord's Cricket Ground", "London",
             "2024-06-02", "England", "267 runs", "runs", "England", "bat", "Completed"),
        ]
        
        for match in sample_matches:
            conn.execute(text("""
                INSERT INTO matches (match_description, team1_name, team2_name, venue_name, venue_city, 
                match_date, winning_team, victory_margin, victory_type, toss_winner, toss_decision, status)
                VALUES (:desc, :team1, :team2, :venue, :city, :date, :winner, :margin, :vtype, :toss_win, :toss_dec, :status)
            """), {
                'desc': match[0], 'team1': match[1], 'team2': match[2], 'venue': match[3], 
                'city': match[4], 'date': match[5], 'winner': match[6], 'margin': match[7],
                'vtype': match[8], 'toss_win': match[9], 'toss_dec': match[10], 'status': match[11]
            })
        
        
        sample_stats = [
            (1, "ODI", 12898, 57.32, 93.62, 46, 65, 183, 4, 166.25, 5.09, "1/11", 275, 265),
            (2, "ODI", 10709, 49.12, 90.68, 31, 55, 264, 9, 112.33, 5.32, "2/27", 262, 254),
            (4, "Test", 8792, 58.61, 54.97, 30, 37, 239, 19, 53.21, 3.45, "3/18", 99, 176),
        ]
        
        for stat in sample_stats:
            conn.execute(text("""
                INSERT INTO player_stats (player_id, format, total_runs, batting_average, strike_rate, 
                centuries, half_centuries, highest_score, total_wickets, bowling_average, economy_rate, 
                best_bowling, matches_played, innings_played)
                VALUES (:pid, :format, :runs, :avg, :sr, :cent, :half, :high, :wickets, :bowl_avg, :econ, :best, :matches, :innings)
            """), {
                'pid': stat[0], 'format': stat[1], 'runs': stat[2], 'avg': stat[3], 'sr': stat[4],
                'cent': stat[5], 'half': stat[6], 'high': stat[7], 'wickets': stat[8], 'bowl_avg': stat[9],
                'econ': stat[10], 'best': stat[11], 'matches': stat[12], 'innings': stat[13]
            })
        
        conn.commit()
    
    def execute_query(self, query, params=None):
        """Execute SQL query and return results"""
        try:
            with self.engine.connect() as conn:
                if params:
                    result = conn.execute(text(query), params)
                else:
                    result = conn.execute(text(query))
                
                if query.strip().upper().startswith('SELECT'):
                    columns = result.keys()
                    data = result.fetchall()
                    return pd.DataFrame(data, columns=columns)
                else:
                    conn.commit()
                    return f"Query executed successfully. Rows affected: {result.rowcount}"
        except Exception as e:
            return f"Error executing query: {str(e)}"
    
    def get_tables(self):
        """Get list of all tables in database"""
        try:
            with self.engine.connect() as conn:
                query = "SELECT name FROM sqlite_master WHERE type='table'"
                result = conn.execute(text(query))
                tables = [row[0] for row in result.fetchall()]
                return tables
        except Exception as e:
            return f"Error fetching tables: {str(e)}"


def get_db_connection():
    if 'db_connection' not in st.session_state:
        st.session_state.db_connection = DatabaseConnection()
    return st.session_state.db_connection