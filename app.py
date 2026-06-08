import streamlit as st
import database as db

st.set_page_config(page_title="Swiggy Finance", page_icon="🛵", layout="wide")

# ── CSS ────────────────────────────────────────────────────────────────────
def inject_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

    /* Global Overrides */
    html, body, [class*="css"] { 
        font-family: 'Outfit', sans-serif !important; 
        color: #1e293b !important;
    }

    .stApp { 
        background-color: #f8fafc !important; 
    }

    /* Sidebar - Deep Dark for Contrast */
    section[data-testid="stSidebar"] {
        background-color: #0f172a !important;
    }
    section[data-testid="stSidebar"] * {
        color: #ffffff !important;
    }
    section[data-testid="stSidebar"] .stButton > button {
        background-color: transparent !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        text-align: left !important;
        padding: 10px 15px !important;
        margin-bottom: 5px !important;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        background-color: #f97316 !important;
        border-color: #f97316 !important;
    }

    /* Titles */
    h1, h2, h3, .section-title { 
        color: #0f172a !important; 
        font-weight: 800 !important;
        margin-top: 25px !important;
    }
    .section-title {
        border-left: 6px solid #f97316;
        padding-left: 15px;
        font-size: 22px;
    }

    /* Cards - White with Shadow */
    .stat-card {
        background-color: #ffffff !important;
        border-radius: 16px !important;
        padding: 25px !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08) !important;
        border: 1px solid #e2e8f0 !important;
        text-align: center !important;
        margin-bottom: 15px !important;
    }
    .stat-card .label { 
        font-size: 14px !important; 
        color: #64748b !important; 
        text-transform: uppercase !important; 
        font-weight: 700 !important;
        letter-spacing: 1px !important;
    }
    .stat-card .value { 
        font-size: 36px !important; 
        font-weight: 800 !important; 
        color: #f97316 !important; 
        margin: 10px 0 !important;
    }
    .stat-card .sub { 
        font-size: 13px !important; 
        color: #475569 !important;
        font-weight: 500 !important;
    }

    /* Net Balance Hero Card */
    .net-card {
        background: linear-gradient(135deg, #f97316 0%, #ea580c 100%) !important;
        border-radius: 20px !important;
        padding: 40px !important;
        text-align: center !important;
        color: #ffffff !important;
        box-shadow: 0 10px 30px rgba(249, 115, 22, 0.3) !important;
        margin-bottom: 30px !important;
    }
    .net-card .net-label { 
        font-size: 16px !important; 
        font-weight: 700 !important; 
        letter-spacing: 2px !important; 
        color: rgba(255,255,255,0.9) !important;
    }
    .net-card .net-value { 
        font-size: 56px !important; 
        font-weight: 900 !important; 
        color: #ffffff !important;
        margin: 10px 0 !important;
    }

    /* Flow Cards */
    .flow-card {
        background-color: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 16px !important;
        padding: 25px !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05) !important;
    }
    .flow-card h4 { 
        color: #1e293b !important; 
        font-weight: 800 !important;
        border-bottom: 2px solid #f97316;
        display: inline-block;
        padding-bottom: 5px;
        margin-bottom: 20px !important;
    }
    .flow-row { 
        display: flex; 
        justify-content: space-between; 
        padding: 10px 0 !important; 
        font-size: 15px !important; 
        border-bottom: 1px dashed #e2e8f0 !important;
    }
    .flow-row:last-child { border-bottom: none !important; }
    .flow-row span { color: #64748b !important; font-weight: 500 !important; }
    .flow-row b { color: #0f172a !important; font-weight: 700 !important; }
    .flow-total { 
        border-top: 2px solid #f97316 !important; 
        margin-top: 15px !important; 
        padding-top: 15px !important;
        font-size: 18px !important; 
    }

    /* Inputs & Forms */
    label, [data-testid="stWidgetLabel"] p {
        color: #1e293b !important;
        font-weight: 700 !important;
        font-size: 15px !important;
    }
    .stTextInput input, .stNumberInput input, .stSelectbox [data-baseweb="select"], .stTextArea textarea {
        background-color: #ffffff !important;
        color: #1e293b !important;
        border: 2px solid #cbd5e1 !important;
        border-radius: 12px !important;
        padding: 10px !important;
    }
    .stTextInput input:focus, .stNumberInput input:focus {
        border-color: #f97316 !important;
    }

    /* Buttons */
    .stButton > button {
        background: #f97316 !important;
        color: #ffffff !important;
        border-radius: 12px !important;
        font-weight: 800 !important;
        font-size: 16px !important;
        padding: 15px 30px !important;
        border: none !important;
        box-shadow: 0 4px 15px rgba(249, 115, 22, 0.4) !important;
        transition: all 0.3s ease !important;
    }
    .stButton > button:hover {
        background: #ea580c !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(249, 115, 22, 0.5) !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { 
        background: #f1f5f9 !important; 
        padding: 8px !important; 
        border-radius: 15px !important; 
    }
    .stTabs [data-baseweb="tab"] { 
        color: #64748b !important; 
        font-weight: 700 !important;
        padding: 10px 20px !important;
    }
    .stTabs [aria-selected="true"] { 
        background: #ffffff !important; 
        color: #f97316 !important; 
        border-radius: 10px !important;
        box-shadow: 0 4px 10px rgba(0,0,0,0.05) !important;
    }

    /* Metrics */
    [data-testid="stMetricValue"] { color: #0f172a !important; font-weight: 900 !important; }
    [data-testid="stMetricLabel"] { color: #64748b !important; font-weight: 700 !important; }
    [data-testid="stMetricDelta"] { font-weight: 700 !important; }

    /* Tables */
    .stDataFrame, [data-testid="stTable"] {
        border: 1px solid #e2e8f0 !important;
        border-radius: 12px !important;
        background-color: #ffffff !important;
    }
    
    /* Expander */
    .stExpander {
        background-color: #ffffff !important;
        border-radius: 12px !important;
        border: 1px solid #e2e8f0 !important;
    }
    /* Progress Bars */
    .goal-bar-wrap { 
        background: #e2e8f0 !important; 
        border-radius: 20px !important; 
        height: 14px !important; 
        margin: 15px 0 !important; 
        overflow: hidden !important;
    }
    .goal-bar-fill { 
        background: linear-gradient(90deg, #f97316, #fbbf24) !important; 
        height: 100% !important; 
        transition: width 0.8s ease-in-out !important; 
    }
    </style>
    """, unsafe_allow_html=True)


# ── SESSION INIT ────────────────────────────────────────────────────────────
def init_session():
    if "page" not in st.session_state:
        st.session_state.page = "Dashboard"


# ── SIDEBAR ─────────────────────────────────────────────────────────────────
def show_sidebar():
    with st.sidebar:
        st.markdown(f"""
        <div style="text-align: center; padding: 20px 0;">
            <h2 style="color: #f97316 !important; margin: 0;">🛵 Swiggy</h2>
            <h4 style="color: #ffffff !important; margin: 0; font-weight: 400; opacity: 0.8;">Finance Tracker</h4>
        </div>
        <hr style="border-color: rgba(255,255,255,0.1); margin: 10px 0 20px 0;">
        """, unsafe_allow_html=True)
        
        pages = [
            ("📊", "Dashboard"),
            ("➕", "Add Transaction"),
            ("📋", "Transactions"),
            ("📈", "Analytics"),
            ("💰", "Cash Flow"),
            ("🎯", "Savings Goals"),
            ("📤", "Export"),
        ]
        for icon, name in pages:
            active = "🟠 " if st.session_state.page == name else "   "
            if st.button(f"{active}{icon} {name}", key=f"nav_{name}", use_container_width=True):
                st.session_state.page = name; st.rerun()


# ── MAIN ─────────────────────────────────────────────────────────────────────
def main():
    init_session()
    try:
        db.init_database()
    except Exception as e:
        st.error(f"DB Error: {e}"); return

    inject_css()
    show_sidebar()

    page = st.session_state.page
    uid  = 1  # Fixed ID for the single user mode

    if   page == "Dashboard":        from modules.dashboard       import show; show(uid)
    elif page == "Add Transaction":  from modules.add_transaction  import show; show(uid)
    elif page == "Transactions":     from modules.transactions     import show; show(uid)
    elif page == "Analytics":        from modules.analytics        import show; show(uid)
    elif page == "Cash Flow":        from modules.cash_flow        import show; show(uid)
    elif page == "Savings Goals":    from modules.goals            import show; show(uid)
    elif page == "Export":           from modules.export_page      import show; show(uid)


if __name__ == "__main__":
    main()
