import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import date
import database as db
from utils import format_inr, CATEGORY_LABELS, CATEGORY_COLORS


def show(uid):
    st.markdown('<div class="section-title">📈 Detailed Analytics</div>', unsafe_allow_html=True)

    # ── Daily Earnings (30d) ─────────────────────────────────────────────────
    st.markdown('<div class="section-title">📊 Daily Income vs Expense — Last 30 Days</div>', unsafe_allow_html=True)
    daily = db.get_daily_series(uid, 30)
    if not daily.empty:
        inc = daily[daily["type"]=="income"].groupby("date")["total"].sum().reset_index()
        exp = daily[daily["type"]=="expense"].groupby("date")["total"].sum().reset_index()
        fig = go.Figure()
        fig.add_trace(go.Bar(x=inc["date"], y=inc["total"], name="Income",
                             marker_color="#f97316", opacity=0.9))
        fig.add_trace(go.Bar(x=exp["date"], y=exp["total"], name="Expense",
                             marker_color="#dc2626", opacity=0.9))
        fig.update_layout(
            barmode="group", paper_bgcolor="white", plot_bgcolor="white",
            font=dict(color="#1e293b", size=12), 
            legend=dict(bgcolor="white", font=dict(color="#1e293b")),
            margin=dict(l=0,r=0,t=10,b=0), height=350,
            xaxis=dict(gridcolor="#f1f5f9", tickfont=dict(color="#64748b")),
            yaxis=dict(gridcolor="#f1f5f9", tickprefix="₹", tickfont=dict(color="#64748b")),
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data for last 30 days.")

    st.markdown("---")
    c1, c2 = st.columns(2)

    # ── Monthly Bar Chart ────────────────────────────────────────────────────
    with c1:
        st.markdown('<div class="section-title">🗓️ Monthly Performance</div>', unsafe_allow_html=True)
        monthly = db.get_monthly_series(uid, 12)
        if not monthly.empty:
            m_inc = monthly[monthly["type"]=="income"].groupby("month")["total"].sum().reset_index()
            m_exp = monthly[monthly["type"]=="expense"].groupby("month")["total"].sum().reset_index()
            fig2  = go.Figure()
            fig2.add_trace(go.Bar(x=m_inc["month"], y=m_inc["total"], name="Income", marker_color="#f97316"))
            fig2.add_trace(go.Bar(x=m_exp["month"], y=m_exp["total"], name="Expense", marker_color="#dc2626"))
            fig2.update_layout(
                barmode="group", paper_bgcolor="white", plot_bgcolor="white",
                font=dict(color="#1e293b"), legend=dict(bgcolor="white", font=dict(color="#1e293b")),
                margin=dict(l=0,r=0,t=10,b=0), height=300,
                yaxis=dict(tickprefix="₹", gridcolor="#f1f5f9", tickfont=dict(color="#64748b")),
                xaxis=dict(gridcolor="#f1f5f9", tickfont=dict(color="#64748b")),
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No monthly data yet.")

    # ── Expense Breakdown Pie ────────────────────────────────────────────────
    with c2:
        st.markdown('<div class="section-title">🥧 Lifetime Expense Split</div>', unsafe_allow_html=True)
        brk = db.get_category_breakdown(uid)
        if not brk.empty:
            exp_cats = ["petrol","home_cash","home_upi","other"]
            brk_e = brk[brk["category"].isin(exp_cats)].copy()
            if not brk_e.empty:
                brk_e["label"] = brk_e["category"].map(CATEGORY_LABELS)
                colors = [CATEGORY_COLORS.get(c,"#64748b") for c in brk_e["category"]]
                fig3 = px.pie(brk_e, names="label", values="total",
                              color_discrete_sequence=colors, hole=0.5)
                fig3.update_layout(
                    paper_bgcolor="white", font=dict(color="#1e293b", size=13),
                    legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
                    margin=dict(l=0,r=0,t=10,b=0), height=300,
                )
                fig3.update_traces(textinfo="percent+label", textfont_color="#1e293b", marker=dict(line=dict(color='white', width=2)))
                st.plotly_chart(fig3, use_container_width=True)

    st.markdown("---")
    c3, c4 = st.columns(2)

    # ── Net Savings Line ─────────────────────────────────────────────────────
    with c3:
        st.markdown('<div class="section-title">💹 Cumulative Savings</div>', unsafe_allow_html=True)
        daily2 = db.get_daily_series(uid, 60)
        if not daily2.empty:
            pivot = daily2.pivot_table(index="date", columns="type", values="total", aggfunc="sum").fillna(0)
            pivot["net"] = pivot.get("income", 0) - pivot.get("expense", 0)
            pivot = pivot.reset_index()
            pivot["cumnet"] = pivot["net"].cumsum()
            fig4 = go.Figure(go.Scatter(
                x=pivot["date"], y=pivot["cumnet"],
                fill="tozeroy", line=dict(color="#16a34a", width=4),
                fillcolor="rgba(22,163,74,0.1)"
            ))
            fig4.update_layout(
                paper_bgcolor="white", plot_bgcolor="white",
                font=dict(color="#1e293b"), margin=dict(l=0,r=0,t=10,b=0), height=300,
                yaxis=dict(tickprefix="₹", gridcolor="#f1f5f9", tickfont=dict(color="#64748b")),
                xaxis=dict(gridcolor="#f1f5f9", tickfont=dict(color="#64748b")),
            )
            st.plotly_chart(fig4, use_container_width=True)
        else:
            st.info("No data yet.")

    # ── Payment Mode Bar Chart ───────────────────────────────────────────────
    with c4:
        st.markdown('<div class="section-title">💳 How You Pay</div>', unsafe_allow_html=True)
        df_all = db.get_transactions_df(uid)
        if not df_all.empty:
            pay_grp = df_all.groupby("payment_mode")["amount"].sum().reset_index()
            pay_grp.columns = ["Mode","Total"]
            pay_grp["Mode"] = pay_grp["Mode"].str.upper()
            fig5 = px.bar(pay_grp, x="Mode", y="Total",
                          color="Mode",
                          color_discrete_map={"CASH":"#f97316","UPI":"#2563eb","BANK":"#16a34a"})
            fig5.update_layout(
                paper_bgcolor="white", plot_bgcolor="white",
                font=dict(color="#1e293b"), showlegend=False,
                margin=dict(l=0,r=0,t=10,b=0), height=300,
                yaxis=dict(tickprefix="₹", gridcolor="#f1f5f9", tickfont=dict(color="#64748b")),
                xaxis=dict(tickfont=dict(color="#64748b")),
            )
            st.plotly_chart(fig5, use_container_width=True)
