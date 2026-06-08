import streamlit as st
import database as db

st.set_page_config(page_title="Swiggy Finance", page_icon="🛵", layout="wide")

# ── CSS ────────────────────────────────────────────────────────────────────
def inject_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800;900&display=swap');

    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif !important;
        color: #1e293b !important;
    }

    .stApp {
        background: linear-gradient(135deg, #fef9f5 0%, #f8fafc 60%, #fff7ed 100%) !important;
    }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e1b4b 100%) !important;
        border-right: 1px solid rgba(249,115,22,0.2) !important;
    }
    section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }

    section[data-testid="stSidebar"] .stButton > button {
        background: rgba(255,255,255,0.04) !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        border-radius: 12px !important;
        text-align: left !important;
        padding: 12px 18px !important;
        margin-bottom: 6px !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        color: #cbd5e1 !important;
        transition: all 0.2s ease !important;
        box-shadow: none !important;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        background: linear-gradient(135deg, #f97316, #fb923c) !important;
        border-color: #f97316 !important;
        color: #ffffff !important;
        transform: translateX(4px) !important;
        box-shadow: 0 4px 15px rgba(249,115,22,0.35) !important;
    }

    /* ── Section Titles ── */
    h1, h2, h3 { color: #0f172a !important; font-weight: 800 !important; }
    .section-title {
        color: #0f172a !important;
        font-weight: 800 !important;
        font-size: 20px !important;
        margin: 28px 0 16px 0 !important;
        padding-left: 14px !important;
        border-left: 5px solid #f97316 !important;
        line-height: 1.3 !important;
    }

    /* ── Hero Net Card ── */
    .net-card {
        background: linear-gradient(135deg, #f97316 0%, #dc2626 100%) !important;
        border-radius: 24px !important;
        padding: 44px 36px !important;
        text-align: center !important;
        color: #fff !important;
        box-shadow: 0 20px 60px rgba(249,115,22,0.35), 0 4px 16px rgba(0,0,0,0.12) !important;
        margin-bottom: 30px !important;
        position: relative !important;
        overflow: hidden !important;
    }
    .net-card::before {
        content: '';
        position: absolute;
        top: -40px; right: -40px;
        width: 180px; height: 180px;
        border-radius: 50%;
        background: rgba(255,255,255,0.08);
        pointer-events: none;
    }
    .net-card .net-label {
        font-size: 13px !important;
        font-weight: 700 !important;
        letter-spacing: 2.5px !important;
        color: rgba(255,255,255,0.85) !important;
        text-transform: uppercase !important;
    }
    .net-card .net-value {
        font-size: 60px !important;
        font-weight: 900 !important;
        color: #fff !important;
        margin: 12px 0 8px !important;
        line-height: 1 !important;
        text-shadow: 0 2px 12px rgba(0,0,0,0.15) !important;
    }

    /* ── Stat Cards ── */
    .stat-card {
        background: #ffffff !important;
        border-radius: 18px !important;
        padding: 22px 18px !important;
        box-shadow: 0 2px 16px rgba(15,23,42,0.07), 0 1px 4px rgba(0,0,0,0.04) !important;
        border: 1px solid rgba(226,232,240,0.8) !important;
        text-align: center !important;
        margin-bottom: 16px !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
    }
    .stat-card:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 30px rgba(15,23,42,0.12) !important;
    }
    .stat-card .label {
        font-size: 11px !important;
        color: #94a3b8 !important;
        text-transform: uppercase !important;
        font-weight: 700 !important;
        letter-spacing: 1.2px !important;
    }
    .stat-card .value {
        font-size: 32px !important;
        font-weight: 900 !important;
        color: #f97316 !important;
        margin: 8px 0 4px !important;
        line-height: 1 !important;
    }
    .stat-card .sub {
        font-size: 12px !important;
        color: #64748b !important;
        font-weight: 500 !important;
    }

    /* ── Flow Cards ── */
    .flow-card {
        background: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 20px !important;
        padding: 28px !important;
        box-shadow: 0 4px 20px rgba(15,23,42,0.06) !important;
    }
    .flow-card h4 {
        color: #0f172a !important;
        font-weight: 800 !important;
        font-size: 15px !important;
        padding-bottom: 8px !important;
        margin-bottom: 18px !important;
        border-bottom: 2px solid #f97316 !important;
        display: block !important;
    }
    .flow-row {
        display: flex !important;
        justify-content: space-between !important;
        padding: 10px 0 !important;
        font-size: 14px !important;
        border-bottom: 1px dashed #f1f5f9 !important;
    }
    .flow-row:last-child { border-bottom: none !important; }
    .flow-row span { color: #64748b !important; font-weight: 500 !important; }
    .flow-row b { color: #0f172a !important; font-weight: 700 !important; }
    .flow-total {
        border-top: 2px solid #f97316 !important;
        margin-top: 12px !important;
        padding-top: 14px !important;
        font-size: 16px !important;
        border-bottom: none !important;
    }

    /* ── Forms: Force light theme on ALL Streamlit inputs ── */
    label, [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] span {
        color: #334155 !important;
        font-weight: 700 !important;
        font-size: 14px !important;
    }

    /* Target every possible input variant Streamlit renders */
    input, textarea, select,
    [data-baseweb="input"] input,
    [data-baseweb="textarea"] textarea,
    [data-baseweb="select"] input,
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stDateInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stSelectbox"] input {
        background-color: #ffffff !important;
        background: #ffffff !important;
        color: #1e293b !important;
        -webkit-text-fill-color: #1e293b !important;
        border-color: #e2e8f0 !important;
        border-radius: 10px !important;
        font-size: 15px !important;
        font-family: 'Outfit', sans-serif !important;
    }

    /* The outer wrapper boxes Streamlit puts around inputs */
    [data-baseweb="input"],
    [data-baseweb="textarea"],
    div[data-testid="stTextInput"] > div > div,
    div[data-testid="stNumberInput"] > div > div,
    div[data-testid="stDateInput"] > div > div,
    div[data-testid="stTextArea"] > div > div {
        background-color: #ffffff !important;
        border: 2px solid #e2e8f0 !important;
        border-radius: 12px !important;
        transition: border-color 0.2s, box-shadow 0.2s !important;
    }

    /* Selectbox container */
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stSelectbox"] [class*="ValueContainer"],
    .stSelectbox [data-baseweb="select"] > div {
        background-color: #ffffff !important;
        color: #1e293b !important;
        -webkit-text-fill-color: #1e293b !important;
        border: 2px solid #e2e8f0 !important;
        border-radius: 12px !important;
    }

    /* Selected option text in selectbox */
    [data-testid="stSelectbox"] [data-baseweb="select"] span,
    [data-testid="stSelectbox"] [data-baseweb="select"] div {
        color: #1e293b !important;
        -webkit-text-fill-color: #1e293b !important;
        background-color: transparent !important;
    }

    /* Selectbox dropdown list */
    [data-baseweb="popover"] ul,
    [data-baseweb="menu"] li,
    [role="listbox"],
    [role="option"] {
        background-color: #ffffff !important;
        color: #1e293b !important;
        -webkit-text-fill-color: #1e293b !important;
    }
    [role="option"]:hover,
    [data-baseweb="menu"] li:hover {
        background-color: #fff7ed !important;
        color: #ea580c !important;
        -webkit-text-fill-color: #ea580c !important;
    }

    /* Number input +/- stepper buttons */
    [data-testid="stNumberInput"] button {
        background-color: #f1f5f9 !important;
        color: #334155 !important;
        -webkit-text-fill-color: #334155 !important;
        border: 1px solid #e2e8f0 !important;
    }
    [data-testid="stNumberInput"] button:hover {
        background-color: #f97316 !important;
        color: #fff !important;
        -webkit-text-fill-color: #fff !important;
        border-color: #f97316 !important;
    }

    /* Focus glow */
    [data-baseweb="input"]:focus-within,
    div[data-testid="stTextInput"] > div > div:focus-within,
    div[data-testid="stNumberInput"] > div > div:focus-within,
    div[data-testid="stDateInput"] > div > div:focus-within,
    div[data-testid="stTextArea"] > div > div:focus-within {
        border-color: #f97316 !important;
        box-shadow: 0 0 0 3px rgba(249,115,22,0.15) !important;
    }

    /* ── Buttons ── */
    .stButton > button {
        background: linear-gradient(135deg, #f97316, #ea580c) !important;
        color: #fff !important;
        border-radius: 12px !important;
        font-weight: 800 !important;
        font-size: 15px !important;
        padding: 14px 28px !important;
        border: none !important;
        box-shadow: 0 6px 20px rgba(249,115,22,0.4) !important;
        transition: all 0.25s ease !important;
        letter-spacing: 0.3px !important;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #ea580c, #c2410c) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 10px 28px rgba(249,115,22,0.55) !important;
    }
    .stButton > button:active { transform: translateY(0) !important; }

    /* Download buttons */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #0f172a, #1e293b) !important;
        color: #fff !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 15px rgba(15,23,42,0.3) !important;
        border: none !important;
        transition: all 0.25s !important;
    }
    .stDownloadButton > button:hover {
        background: linear-gradient(135deg, #1e293b, #334155) !important;
        transform: translateY(-2px) !important;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        background: #f1f5f9 !important;
        padding: 6px !important;
        border-radius: 14px !important;
        gap: 4px !important;
    }
    .stTabs [data-baseweb="tab"] {
        color: #64748b !important;
        font-weight: 700 !important;
        font-size: 14px !important;
        padding: 10px 18px !important;
        border-radius: 10px !important;
        transition: all 0.2s !important;
    }
    .stTabs [data-baseweb="tab"]:hover { color: #f97316 !important; }
    .stTabs [aria-selected="true"] {
        background: #ffffff !important;
        color: #f97316 !important;
        box-shadow: 0 3px 10px rgba(0,0,0,0.08) !important;
    }

    /* ── Metrics ── */
    [data-testid="stMetric"] {
        background: #ffffff !important;
        border-radius: 16px !important;
        padding: 18px !important;
        border: 1px solid #e2e8f0 !important;
        box-shadow: 0 2px 12px rgba(15,23,42,0.06) !important;
    }
    [data-testid="stMetricValue"] { color: #0f172a !important; font-weight: 900 !important; font-size: 28px !important; }
    [data-testid="stMetricLabel"] { color: #64748b !important; font-weight: 700 !important; font-size: 13px !important; }
    [data-testid="stMetricDelta"] { font-weight: 700 !important; }

    /* ── Dataframes ── */
    .stDataFrame {
        border: 1px solid #e2e8f0 !important;
        border-radius: 16px !important;
        overflow: hidden !important;
        box-shadow: 0 2px 12px rgba(15,23,42,0.06) !important;
    }

    /* ── Expanders ── */
    .stExpander {
        background: #ffffff !important;
        border-radius: 14px !important;
        border: 1px solid #e2e8f0 !important;
        box-shadow: 0 2px 10px rgba(15,23,42,0.05) !important;
    }
    .stExpander summary {
        font-weight: 700 !important;
        color: #334155 !important;
        padding: 14px 18px !important;
    }

    /* ── Info / Success / Warning Alerts ── */
    .stAlert {
        border-radius: 14px !important;
        border: none !important;
        font-weight: 500 !important;
    }

    /* ── Progress / Goal Bars ── */
    .goal-bar-wrap {
        background: #e2e8f0 !important;
        border-radius: 20px !important;
        height: 12px !important;
        margin: 14px 0 !important;
        overflow: hidden !important;
    }
    .goal-bar-fill {
        background: linear-gradient(90deg, #f97316, #fbbf24) !important;
        height: 100% !important;
        border-radius: 20px !important;
        transition: width 1s cubic-bezier(.4,0,.2,1) !important;
    }

    /* ── Horizontal Divider ── */
    hr {
        border: none !important;
        border-top: 1px solid #e2e8f0 !important;
        margin: 24px 0 !important;
    }

    /* ── Radio Buttons: full custom pill style ── */
    [data-testid="stRadio"] > div {
        display: flex !important;
        flex-wrap: wrap !important;
        gap: 8px !important;
    }
    /* Hide the actual radio circle */
    [data-testid="stRadio"] [data-testid="stMarkdownContainer"],
    [data-testid="stRadio"] label {
        display: flex !important;
        align-items: center !important;
        gap: 6px !important;
        background: #f1f5f9 !important;
        border: 2px solid #e2e8f0 !important;
        border-radius: 10px !important;
        padding: 8px 16px !important;
        cursor: pointer !important;
        transition: all 0.2s ease !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        color: #475569 !important;
        -webkit-text-fill-color: #475569 !important;
        margin: 0 !important;
        user-select: none !important;
    }
    [data-testid="stRadio"] label:hover {
        background: #fff7ed !important;
        border-color: #fdba74 !important;
        color: #ea580c !important;
        -webkit-text-fill-color: #ea580c !important;
    }
    /* Style the checked state via the input inside the label */
    [data-testid="stRadio"] input[type="radio"]:checked + div,
    [data-testid="stRadio"] input[type="radio"]:checked ~ div {
        color: #ea580c !important;
        -webkit-text-fill-color: #ea580c !important;
    }
    [data-testid="stRadio"] label:has(input[type="radio"]:checked),
    [data-testid="stRadio"] label[data-selected="true"],
    [data-testid="stRadio"] div[data-selected="true"] {
        background: #fff7ed !important;
        border-color: #f97316 !important;
        color: #ea580c !important;
        -webkit-text-fill-color: #ea580c !important;
        box-shadow: 0 2px 8px rgba(249,115,22,0.18) !important;
    }
    /* Hide the raw radio circle dot */
    [data-testid="stRadio"] input[type="radio"] {
        width: 0 !important;
        height: 0 !important;
        opacity: 0 !important;
        position: absolute !important;
        pointer-events: none !important;
    }
    /* Ensure radio label text stays dark by default */
    [data-testid="stRadio"] p {
        color: #475569 !important;
        -webkit-text-fill-color: #475569 !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        margin: 0 !important;
    }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: #f1f5f9; border-radius: 10px; }
    ::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 10px; }
    ::-webkit-scrollbar-thumb:hover { background: #f97316; }
    </style>
    """, unsafe_allow_html=True)


# ── SESSION INIT ────────────────────────────────────────────────────────────
def init_session():
    if "page" not in st.session_state:
        st.session_state.page = "Dashboard"


# ── SIDEBAR ─────────────────────────────────────────────────────────────────
def show_sidebar():
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center; padding: 28px 16px 20px;">
            <div style="
                display:inline-flex; align-items:center; justify-content:center;
                width:60px; height:60px; border-radius:16px;
                background:linear-gradient(135deg,#f97316,#ea580c);
                box-shadow:0 8px 24px rgba(249,115,22,0.45);
                font-size:28px; margin-bottom:12px;">
                🛵
            </div>
            <div style="color:#f97316;font-size:20px;font-weight:900;letter-spacing:1px;">SWIGGY</div>
            <div style="color:#94a3b8;font-size:12px;font-weight:500;letter-spacing:2px;margin-top:2px;">FINANCE TRACKER</div>
        </div>
        <div style="height:1px;background:linear-gradient(90deg,transparent,rgba(249,115,22,0.4),transparent);margin:0 12px 20px;"></div>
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
            is_active = st.session_state.page == name
            label = f"{icon}  {name}"
            if is_active:
                st.markdown(f"""
                <div style="
                    background:linear-gradient(135deg,rgba(249,115,22,0.2),rgba(249,115,22,0.08));
                    border:1px solid rgba(249,115,22,0.4);
                    border-radius:12px; padding:12px 18px;
                    color:#fb923c; font-weight:700; font-size:14px;
                    margin-bottom:6px; cursor:default;
                    box-shadow:0 0 0 1px rgba(249,115,22,0.15) inset;">
                    {icon}&nbsp;&nbsp;{name}
                </div>""", unsafe_allow_html=True)
            else:
                if st.button(label, key=f"nav_{name}", use_container_width=True):
                    st.session_state.page = name; st.rerun()

        st.markdown("""
        <div style="position:fixed;bottom:20px;left:0;width:260px;text-align:center;">
            <div style="color:rgba(100,116,139,0.5);font-size:11px;font-weight:500;">
                Made with ❤️ for Swiggy Partners
            </div>
        </div>
        """, unsafe_allow_html=True)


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
