import streamlit as st
import pandas as pd
from utils.db_connection import get_db_connection

def show():
    st.title("🔍 SQL Analytics & Queries")
    st.markdown("---")
    
    
    db = get_db_connection()
    
    
    query_categories = {
        "Beginner": get_beginner_queries(),
        "Intermediate": get_intermediate_queries(), 
        "Advanced": get_advanced_queries()
    }
    
    
    selected_category = st.selectbox("Select Query Category", list(query_categories.keys()))
    
    st.markdown("---")
    
    
    queries = query_categories[selected_category]
    
    for i, (title, query, description) in enumerate(queries):
        with st.expander(f"Query {i+1}: {title}", expanded=i==0):
            st.markdown(f"**Description**: {description}")
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.code(query, language="sql")
            
            with col2:
                if st.button("Run Query", key=f"run_{i}"):
                    with st.spinner("Executing query..."):
                        result = db.execute_query(query)
                        
                        if isinstance(result, pd.DataFrame):
                            st.success(f"✅ Query executed successfully! Found {len(result)} records.")
                            st.dataframe(result, use_container_width=True)
                            
                            
                            if not result.empty:
                                st.subheader("📊 Quick Stats")
                                st.write(f"**Columns**: {', '.join(result.columns)}")
                                st.write(f"**Total Records**: {len(result)}")
                        else:
                            st.error(f"❌ {result}")
            
            st.markdown("---")

def get_beginner_queries():
    """Return beginner level SQL queries"""
    return [
        (
            "Indian Players",
            """
            SELECT player_name, playing_role, batting_style, bowling_style
            FROM players 
            WHERE country = 'India'
            ORDER BY player_name;
            """,
            "Find all players who represent India. Display their full name, playing role, batting style, and bowling style."
        ),
        (
            "Recent Matches",
            """
            SELECT match_description, team1_name, team2_name, venue_name, venue_city, match_date
            FROM matches 
            WHERE match_date >= DATE('now', '-7 days')
            ORDER BY match_date DESC;
            """,
            "Show all cricket matches that were played in the last 7 days. Include match description, team names, venue, and date."
        ),
        (
            "Top Run Scorers",
            """
            SELECT p.player_name, ps.total_runs, ps.batting_average, ps.centuries
            FROM player_stats ps
            JOIN players p ON ps.player_id = p.player_id
            WHERE ps.format = 'ODI'
            ORDER BY ps.total_runs DESC 
            LIMIT 10;
            """,
            "List the top 10 highest run scorers in ODI cricket with their batting averages and centuries."
        ),
        (
            "Large Capacity Venues", 
            """
            SELECT venue_name, city, country, capacity
            FROM venues 
            WHERE capacity > 25000
            ORDER BY capacity DESC;
            """,
            "Display all cricket venues with seating capacity more than 25,000 spectators."
        ),
        (
            "Team Wins Count",
            """
            SELECT winning_team, COUNT(*) as wins
            FROM matches 
            WHERE winning_team IS NOT NULL
            GROUP BY winning_team 
            ORDER BY wins DESC;
            """,
            "Calculate how many matches each team has won. Show teams with most wins first."
        ),
        (
            "Players by Role",
            """
            SELECT playing_role, COUNT(*) as player_count
            FROM players 
            GROUP BY playing_role 
            ORDER BY player_count DESC;
            """,
            "Count how many players belong to each playing role (Batsman, Bowler, All-rounder, Wicket-keeper)."
        ),
        (
            "Highest Scores by Format",
            """
            SELECT format, MAX(highest_score) as highest_individual_score
            FROM player_stats 
            GROUP BY format;
            """,
            "Find the highest individual batting score achieved in each cricket format (Test, ODI, T20I)."
        ),
        (
            "2024 Series",
            """
            SELECT series_name, host_country, match_type, start_date, total_matches
            FROM series 
            WHERE strftime('%Y', start_date) = '2024'
            ORDER BY start_date;
            """,
            "Show all cricket series that started in the year 2024 with host country and match details."
        )
    ]

def get_intermediate_queries():
    """Return intermediate level SQL queries"""
    return [
        (
            "All-rounders with 1000+ Runs & 50+ Wickets",
            """
            SELECT p.player_name, ps.total_runs, ps.total_wickets, ps.format
            FROM players p
            JOIN player_stats ps ON p.player_id = ps.player_id
            WHERE ps.total_runs > 1000 AND ps.total_wickets > 50
            AND p.playing_role LIKE '%All-rounder%'
            ORDER BY ps.total_runs DESC;
            """,
            "Find all-rounder players who have scored more than 1000 runs AND taken more than 50 wickets."
        ),
        (
            "Recent Completed Matches",
            """
            SELECT match_description, team1_name, team2_name, winning_team, 
                   victory_margin, victory_type, venue_name, match_date
            FROM matches 
            WHERE status = 'Completed'
            ORDER BY match_date DESC 
            LIMIT 20;
            """,
            "Get details of the last 20 completed matches with victory information."
        ),
        (
            "Player Performance Across Formats",
            """
            SELECT p.player_name,
                   MAX(CASE WHEN ps.format = 'Test' THEN ps.total_runs END) as test_runs,
                   MAX(CASE WHEN ps.format = 'ODI' THEN ps.total_runs END) as odi_runs,
                   MAX(CASE WHEN ps.format = 'T20I' THEN ps.total_runs END) as t20i_runs,
                   AVG(ps.batting_average) as overall_avg
            FROM players p
            JOIN player_stats ps ON p.player_id = ps.player_id
            GROUP BY p.player_name
            HAVING COUNT(DISTINCT ps.format) >= 2
            ORDER BY overall_avg DESC;
            """,
            "Compare player performance across different formats for players who played at least 2 formats."
        ),
        (
            "Home vs Away Performance",
            """
            SELECT team, 
                   SUM(CASE WHEN venue_country = team_country THEN 1 ELSE 0 END) as home_wins,
                   SUM(CASE WHEN venue_country != team_country THEN 1 ELSE 0 END) as away_wins
            FROM (
                SELECT winning_team as team, 
                       (SELECT country FROM venues WHERE venue_name = m.venue_name) as venue_country,
                       CASE 
                           WHEN winning_team = 'India' THEN 'India'
                           WHEN winning_team = 'Australia' THEN 'Australia'
                           WHEN winning_team = 'England' THEN 'England'
                           ELSE 'Other'
                       END as team_country
                FROM matches m
                WHERE winning_team IS NOT NULL
            )
            GROUP BY team;
            """,
            "Analyze team performance when playing at home versus playing away."
        )
    ]

def get_advanced_queries():
    """Return advanced level SQL queries"""
    return [
        (
            "Toss Advantage Analysis",
            """
            SELECT 
                toss_decision,
                COUNT(*) as total_matches,
                SUM(CASE WHEN winning_team = toss_winner THEN 1 ELSE 0 END) as wins_after_toss,
                ROUND(SUM(CASE WHEN winning_team = toss_winner THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as win_percentage
            FROM matches
            WHERE toss_winner IS NOT NULL AND winning_team IS NOT NULL
            GROUP BY toss_decision
            ORDER BY win_percentage DESC;
            """,
            "Investigate whether winning the toss gives teams an advantage in winning matches."
        ),
        (
            "Economical Bowlers in Limited Overs",
            """
            SELECT p.player_name, ps.format, ps.economy_rate, ps.total_wickets, ps.matches_played
            FROM players p
            JOIN player_stats ps ON p.player_id = ps.player_id
            WHERE ps.format IN ('ODI', 'T20I')
            AND ps.matches_played >= 10
            AND ps.economy_rate IS NOT NULL
            ORDER BY ps.economy_rate ASC
            LIMIT 15;
            """,
            "Find the most economical bowlers in limited-overs cricket (ODI and T20 formats)."
        ),
        (
            "Player Consistency Analysis",
            """
            SELECT p.player_name, 
                   AVG(ps.batting_average) as avg_runs,
                   COUNT(ps.stat_id) as formats_played,
                   MAX(ps.highest_score) as career_best
            FROM players p
            JOIN player_stats ps ON p.player_id = ps.player_id
            WHERE ps.batting_average > 0
            GROUP BY p.player_name
            HAVING COUNT(ps.stat_id) >= 2
            ORDER BY avg_runs DESC;
            """,
            "Determine which batsmen are most consistent in their scoring across formats."
        ),
        (
            "Player Performance Ranking",
            """
            SELECT p.player_name, ps.format,
                   -- Batting points
                   (ps.total_runs * 0.01 + ps.batting_average * 0.5 + ps.strike_rate * 0.3) as batting_points,
                   -- Bowling points  
                   (ps.total_wickets * 2 + (50 - COALESCE(ps.bowling_average, 50)) * 0.5 + 
                    (6 - COALESCE(ps.economy_rate, 6)) * 2) as bowling_points,
                   -- Total points
                   (ps.total_runs * 0.01 + ps.batting_average * 0.5 + ps.strike_rate * 0.3 +
                    ps.total_wickets * 2 + (50 - COALESCE(ps.bowling_average, 50)) * 0.5 + 
                    (6 - COALESCE(ps.economy_rate, 6)) * 2) as total_points
            FROM players p
            JOIN player_stats ps ON p.player_id = ps.player_id
            WHERE ps.matches_played >= 10
            ORDER BY total_points DESC
            LIMIT 20;
            """,
            "Comprehensive player performance ranking using weighted batting and bowling metrics."
        )
    ]