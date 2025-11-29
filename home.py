import streamlit as st

def show():
    st.markdown('<h1 class="main-header">🏏 Cricbuzz LiveStats</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("📊 Comprehensive Cricket Analytics Platform")
        st.markdown("""
        Welcome to **Cricbuzz LiveStats** - your ultimate destination for real-time cricket analytics, 
        player statistics, and data-driven insights. This platform integrates live match data with 
        advanced SQL analytics to deliver comprehensive cricket intelligence.
        
        ### 🚀 Key Features:
        - **⚡ Real-time Match Updates**: Live scores and detailed match information
        - **📊 Player Statistics**: Comprehensive performance metrics and trends
        - **🔍 SQL-driven Analytics**: 25+ pre-built analytical queries for deep insights
        - **🛠️ CRUD Operations**: Full data management capabilities
        - **💼 Business Use Cases**: Practical applications for various industries
        """)
    
    with col2:
        st.image("https://cdn.pixabay.com/photo/2013/07/12/17/22/cricket-151342_1280.png", 
                width=300, caption="Cricket Analytics Dashboard")
        
        st.info("""
        **Technologies Stack:**
        - Streamlit - Web Framework
        - SQL Database - Data Storage
        - Cricbuzz API - Live Data
        - Plotly - Visualizations
        - Pandas - Data Processing
        """)
    
    st.markdown("---")
    
    
    st.subheader("📈 Platform Overview")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="metric-card"><h3>450+</h3><p>Players Tracked</p></div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="metric-card"><h3>85+</h3><p>Venues Covered</p></div>', unsafe_allow_html=True)
    with col3:
        st.markdown('<div class="metric-card"><h3>25+</h3><p>Analytical Queries</p></div>', unsafe_allow_html=True)
    with col4:
        st.markdown('<div class="metric-card"><h3>50+</h3><p>Series Analyzed</p></div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    
    st.subheader("💼 Business Use Cases")
    
    use_cases = [
        {
            "icon": "📺",
            "title": "Sports Media & Broadcasting",
            "description": "Real-time updates for commentary teams, player analysis for pre-match discussions, historical trends for predictions"
        },
        {
            "icon": "🎮", 
            "title": "Fantasy Cricket Platforms",
            "description": "Player form analysis, head-to-head statistics, real-time score updates for fantasy leagues"
        },
        {
            "icon": "📈",
            "title": "Cricket Analytics Firms", 
            "description": "Advanced statistical modeling, performance trend analysis, data-driven team management insights"
        },
        {
            "icon": "🎓",
            "title": "Educational Institutions",
            "description": "Teaching database operations, SQL practice with real datasets, API integration learning"
        },
        {
            "icon": "🎲",
            "title": "Sports Betting & Prediction",
            "description": "Historical performance analysis, player form tracking, venue-specific insights for odds calculation"
        }
    ]
    
    for i, use_case in enumerate(use_cases):
        with st.container():
            cols = st.columns([1, 10])
            with cols[0]:
                st.markdown(f"<h1>{use_case['icon']}</h1>", unsafe_allow_html=True)
            with cols[1]:
                st.markdown(f"**{use_case['title']}**")
                st.markdown(use_case['description'])
            if i < len(use_cases) - 1:
                st.markdown("---")
    
    st.markdown("---")
    

    st.subheader("🚀 Getting Started")
    
    st.markdown("""
    ### Navigation Guide:
    1. **⚡ Live Matches**: View real-time match updates and scorecards
    2. **📊 Player Statistics**: Explore detailed player performance metrics
    3. **🔍 SQL Analytics**: Run 25+ pre-built analytical queries
    4. **🛠️ CRUD Operations**: Manage player and match data
    
    ### Quick Start:
    - Use the sidebar to navigate between different sections
    - The database comes pre-loaded with sample data
    - All SQL queries are ready to run immediately
    - CRUD operations allow full data management
    """)