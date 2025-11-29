import streamlit as st
import sys
import os


#sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))


st.set_page_config(
    page_title="Cricbuzz LiveStats - Cricket Analytics Dashboard",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .feature-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

def main():
    
    st.sidebar.title("🏏 Cricbuzz LiveStats")
    st.sidebar.markdown("---")
    
    
    page_options = {
        "🏠 Home": "Home",
        "⚡ Live Matches": "Live Matches", 
        "📊 Player Statistics": "Player Statistics",
        "🔍 SQL Analytics": "SQL Analytics",
        "🛠️ CRUD Operations": "CRUD Operations"
    }
    
    selected_page = st.sidebar.radio("Navigate to:", list(page_options.keys()))
    
    st.sidebar.markdown("---")
    st.sidebar.info("""
    **Real-time Cricket Analytics**
    
    Features:
    - Live Match Updates
    - Player Statistics  
    - SQL-driven Analytics
    - Data Management
    """)
    
    
    if page_options[selected_page] == "Home":
        import home
        home.show()
    elif page_options[selected_page] == "Live Matches":
        import live_matches
        live_matches.show()
    elif page_options[selected_page] == "Player Statistics":
        import top_stats
        top_stats.show()
    elif page_options[selected_page] == "SQL Analytics":
        import sql_queries
        sql_queries.show()
    elif page_options[selected_page] == "CRUD Operations":
        import crud_operations
        crud_operations.show() 

if __name__ == "__main__":
    main()