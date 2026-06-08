import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, timedelta
import database as db
from utils import format_inr, CATEGORY_LABELS, CATEGORY_COLORS


def show(uid):
    st.markdown('<div class="section-title">📊 Dashboard Overview</div>', unsafe_allow_html=True)

    today      = date.today()
    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)

    # ── Summaries ────────────────────────────────────────────────────────────
    s_today  = db.get_summary(uid, today, today)
    s_week   = db.get_summary(uid, week_start, today)
    s_month  = db.get_summary(uid, month_start, today)
    s_all    = db.get_summary(uid)

    def income(s):
        # True Profit is ONLY Swiggy Earnings
        return s.get("swiggy_earnings", 0)

    def expense(s):
        # True Loss is Petrol, Home transfers, and Other costs
        return (s.get("petrol", 0) + s.get("home_cash", 0) +
                s.get("home_upi", 0) + s.get("other", 0))

    def net(s): return income(s) - expense(s)

    # ── Net Balance Card (Hero) ──────────────────────────────────────────────
    net_all = net(s_all)
    st.markdown(f"""
    <div class="net-card">
        <div class="net-label">TOTAL NET SAVINGS (TRUE PROFIT)</div>
        <div class="net-value">{format_inr(net_all)}</div>
        <div style="font-weight:600; opacity:0.9;">
            Earnings: {format_inr(income(s_all))} &nbsp;|&nbsp; Expenses: {format_inr(expense(s_all))}
        </div>
        <div style="font-size: 12px; margin-top: 10px; opacity: 0.8;">
            *Calculated using only your Swiggy pay minus actual costs like petrol.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Period Cards ─────────────────────────────────────────────────────────
    periods = [
        ("📅 TODAY",      s_today),
        ("📆 THIS WEEK",  s_week),
        ("🗓️ THIS MONTH", s_month),
        ("🏆 ALL TIME",   s_all),
    ]
    cols = st.columns(4)
    for col, (label, s) in zip(cols, periods):
        with col:
            n = net(s)
            clr = "#16a34a" if n >= 0 else "#dc2626"
            st.markdown(f"""
            <div class="stat-card">
                <div class="label">{label}</div>
                <div class="value">{format_inr(income(s))}</div>
                <div class="sub">True Income</div>
                <div style="color:{clr}; font-size:15px; font-weight:700; margin-top:10px; background:rgba(0,0,0,0.03); padding:5px; border-radius:8px;">
                    Net: {format_inr(n)}
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    # ── Category Breakdown Cards ──────────────────────────────────────────────
    st.markdown('<div class="section-title">📌 Monthly Profit & Loss Breakdown</div>', unsafe_allow_html=True)
    cats = [
        ("🛵 Swiggy Pay",       "swiggy_earnings", "#f97316"),
        ("⛽ Petrol Spent",     "petrol",          "#dc2626"),
        ("🏠 Home Cash",        "home_cash",       "#9333ea"),
        ("📲 Home UPI",         "home_upi",        "#2563eb"),
        ("🧾 Others",           "other",           "#475569"),
    ]
    c1, c2, c3, c4, c5 = st.columns(5)
    for i, (label, key, color) in enumerate(cats):
        col = [c1, c2, c3, c4, c5][i % 5]
        with col:
            st.markdown(f"""
            <div class="stat-card" style="padding: 15px !important; border-top: 4px solid {color} !important;">
                <div class="label" style="font-size:11px !important;">{label}</div>
                <div class="value" style="color:{color}; font-size:22px !important; margin: 5px 0 !important;">{format_inr(s_month.get(key,0))}</div>
            </div>
            """, unsafe_allow_html=True)

    # ── Transfers Section (NEW) ──────────────────────────────────────────────
    st.markdown('<div class="section-title">🔄 Monthly Cash Transfers (Not Profit/Loss)</div>', unsafe_allow_html=True)
    st.markdown("_These are movements of money between your pocket (Cash) and your bank (UPI)._")
    tc1, tc2, tc3 = st.columns(3)
    
    cod_month = s_month.get("cod_collected", 0)
    upi_month = s_month.get("upi_to_swiggy", 0)
    diff      = cod_month - upi_month

    with tc1:
        st.markdown(f"""
        <div class="stat-card" style="border-top: 4px solid #16a34a !important;">
            <div class="label">💵 COD Collected</div>
            <div class="value" style="color:#16a34a;">{format_inr(cod_month)}</div>
            <div class="sub">Cash In Hand</div>
        </div>
        """, unsafe_allow_html=True)
    with tc2:
        st.markdown(f"""
        <div class="stat-card" style="border-top: 4px solid #e11d48 !important;">
            <div class="label">🔄 Settled to Swiggy</div>
            <div class="value" style="color:#e11d48;">{format_inr(upi_month)}</div>
            <div class="sub">Paid via UPI</div>
        </div>
        """, unsafe_allow_html=True)
    with tc3:
        clr = "#1e293b" if diff == 0 else ("#f97316" if diff > 0 else "#2563eb")
        st.markdown(f"""
        <div class="stat-card" style="border-top: 4px solid {clr} !important;">
            <div class="label">⚖️ Transfer Balance</div>
            <div class="value" style="color:{clr};">{format_inr(diff)}</div>
            <div class="sub">{'All Settled' if diff==0 else ('More Cash in Pocket' if diff > 0 else 'Settled Extra')}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ── Charts ────────────────────────────────────────────────────────────────
    ch1, ch2 = st.columns([3, 2])

    with ch1:
        st.markdown('<div class="section-title">📈 True Profit Trend (Last 30 Days)</div>', unsafe_allow_html=True)
        daily = db.get_daily_series(uid, 30)
        if not daily.empty:
            inc = daily[daily["type"] == "income"].groupby("date")["total"].sum().reset_index()
            exp = daily[daily["type"] == "expense"].groupby("date")["total"].sum().reset_index()
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=inc["date"], y=inc["total"], name="Income",
                                     fill="tozeroy", line=dict(color="#f97316", width=3),
                                     fillcolor="rgba(249,115,22,0.1)"))
            fig.add_trace(go.Scatter(x=exp["date"], y=exp["total"], name="Expense",
                                     fill="tozeroy", line=dict(color="#dc2626", width=3),
                                     fillcolor="rgba(220,38,38,0.05)"))
            fig.update_layout(
                paper_bgcolor="white", plot_bgcolor="white",
                font=dict(color="#1e293b", size=12), 
                legend=dict(bgcolor="white", font=dict(color="#1e293b")),
                margin=dict(l=0, r=0, t=10, b=0), height=350,
                xaxis=dict(gridcolor="#f1f5f9", tickfont=dict(color="#64748b")),
                yaxis=dict(gridcolor="#f1f5f9", tickprefix="₹", tickfont=dict(color="#64748b")),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No data yet.")

    with ch2:
        st.markdown('<div class="section-title">🥧 True Expense Mix</div>', unsafe_allow_html=True)
        brk = db.get_category_breakdown(uid, month_start, today)
        exp_cats = ["petrol","home_cash","home_upi","other"]
        if not brk.empty:
            brk_exp = brk[brk["category"].isin(exp_cats)].copy()
            if not brk_exp.empty:
                brk_exp["label"] = brk_exp["category"].map(CATEGORY_LABELS)
                fig2 = px.pie(brk_exp, names="label", values="total",
                              color_discrete_sequence=[CATEGORY_COLORS.get(c, "#475569") for c in brk_exp["category"]])
                fig2.update_layout(
                    paper_bgcolor="white", 
                    font=dict(color="#1e293b", size=14),
                    legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
                    margin=dict(l=0, r=0, t=10, b=0), height=350,
                )
                fig2.update_traces(textinfo="percent+label", textfont_size=12, marker=dict(line=dict(color='white', width=2)))
                st.plotly_chart(fig2, use_container_width=True)

    # ── Recent Table ──────────────────────────────────────────────────────────
    st.markdown('<div class="section-title">🕐 Recent Activity</div>', unsafe_allow_html=True)
    df = db.get_transactions_df(uid)
    if not df.empty:
        recent = df.head(10)[["date","type","category","amount","description"]].copy()
        recent["category"] = recent["category"].map(CATEGORY_LABELS)
        recent["amount"]   = recent["amount"].apply(format_inr)
        recent["type"]     = recent["type"].str.capitalize()
        recent.columns     = ["Date","Type","Category","Amount","Description"]
        st.dataframe(recent, use_container_width=True, hide_index=True)
