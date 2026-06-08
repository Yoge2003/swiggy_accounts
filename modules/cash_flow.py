import streamlit as st
from datetime import date
import database as db
from utils import format_inr


def show(uid):
    st.markdown('<div class="section-title">💰 Cash Flow & Reconciliation</div>', unsafe_allow_html=True)
    st.markdown("""
    _This page helps you track the cycle: **Collected COD Cash** ➔ **Given to Home** ➔ **Settled via UPI**._
    
    **Note:** COD collections and UPI settlements are **not** counted as profit or loss. They are treated as **Transfers** (swapping digital money for cash).
    """)

    s = db.get_summary(uid)

    swiggy_earnings = s.get("swiggy_earnings", 0)
    cod             = s.get("cod_collected",   0)
    upi_settlement  = s.get("upi_to_swiggy",   0)
    petrol          = s.get("petrol",          0)
    home_cash       = s.get("home_cash",       0)
    home_upi        = s.get("home_upi",        0)
    other           = s.get("other",           0)

    # Get payment-mode breakdown
    df = db.get_transactions_df(uid)

    swiggy_cash  = 0.0
    swiggy_bank  = 0.0
    petrol_cash  = 0.0
    other_cash   = 0.0

    if not df.empty:
        sw = df[df["category"] == "swiggy_earnings"]
        swiggy_cash = float(sw[sw["payment_mode"] == "cash"]["amount"].sum())
        swiggy_bank = float(sw[sw["payment_mode"].isin(["bank","upi"])]["amount"].sum())

        pt = df[df["category"] == "petrol"]
        petrol_cash = float(pt[pt["payment_mode"] == "cash"]["amount"].sum())

        ot = df[df["category"] == "other"]
        other_cash  = float(ot[ot["payment_mode"] == "cash"]["amount"].sum())

    # ── 1. The COD Cycle Tracker ──────────────────────────────────────────────
    st.markdown('<div class="section-title">🛵 Swiggy COD Settlement Tracker</div>', unsafe_allow_html=True)
    
    # We want to know: How much COD was collected vs How much was settled back to Swiggy
    settlement_diff = cod - upi_settlement
    
    c1, c2, c3 = st.columns(3)
    c1.metric("💵 Total COD Collected", format_inr(cod))
    c2.metric("📲 Settled via UPI",      format_inr(upi_settlement), delta_color="inverse", delta=f"-{format_inr(upi_settlement)}")
    c3.metric("⚖️ Pending Settlement",  format_inr(settlement_diff), delta_color="normal" if settlement_diff <= 0 else "inverse")
    
    st.info(f"""
    **How to read this:** 
    - You collected **{format_inr(cod)}** in cash from customers.
    - You paid Swiggy **{format_inr(upi_settlement)}** via UPI to settle these orders.
    - The difference is **{format_inr(settlement_diff)}**. If this is positive, it means you still have COD money that needs to be 'replaced' in your bank account.
    """)

    st.markdown("---")

    # ── 2. Cash In Hand (Physical) ────────────────────────────────────────────
    cash_in  = cod + swiggy_cash
    cash_out = home_cash + petrol_cash + other_cash
    cash_balance = cash_in - cash_out

    # ── 3. UPI / Bank Balance (Digital) ───────────────────────────────────────
    upi_in   = swiggy_bank
    upi_out  = home_upi + upi_settlement # Settlement is a digital out
    upi_balance = upi_in - upi_out

    col1, col2 = st.columns(2)

    with col1:
        clr = "#22c55e" if cash_balance >= 0 else "#ef4444"
        st.markdown(f"""
        <div class="flow-card">
            <h4>💵 PHYSICAL CASH IN HAND</h4>
            <div class="flow-row"><span>+ COD Collected</span><b>{format_inr(cod)}</b></div>
            <div class="flow-row"><span>+ Swiggy Cash Payout</span><b>{format_inr(swiggy_cash)}</b></div>
            <div class="flow-row" style="color:#ef4444"><span>− Given to Home (Cash)</span><b>−{format_inr(home_cash)}</b></div>
            <div class="flow-row" style="color:#ef4444"><span>− Petrol (Paid Cash)</span><b>−{format_inr(petrol_cash)}</b></div>
            <div class="flow-row" style="color:#ef4444"><span>− Other Cash Expenses</span><b>−{format_inr(other_cash)}</b></div>
            <div class="flow-row flow-total">
                <span>= Real Cash in Pocket</span>
                <b style="color:{clr};font-size:18px">{format_inr(cash_balance)}</b>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        clr2 = "#22c55e" if upi_balance >= 0 else "#ef4444"
        st.markdown(f"""
        <div class="flow-card">
            <h4>📲 DIGITAL BANK / UPI BALANCE</h4>
            <div class="flow-row"><span>+ Swiggy Direct Bank Payout</span><b>{format_inr(swiggy_bank)}</b></div>
            <div class="flow-row" style="color:#64748b"><span>🔄 Settled to Swiggy (UPI Transfer)</span><b>−{format_inr(upi_settlement)}</b></div>
            <div class="flow-row" style="color:#dc2626"><span>− Home UPI Transfers (Expense)</span><b>−{format_inr(home_upi)}</b></div>
            <div class="flow-row flow-total">
                <span>= Estimated Bank Balance</span>
                <b style="color:{clr2};font-size:18px">{format_inr(upi_balance)}</b>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ── Net Overall ───────────────────────────────────────────────────────────
    net_total = cash_balance + upi_balance
    clr3 = "#22c55e" if net_total >= 0 else "#ef4444"
    st.markdown(f"""
    <div class="net-card">
        <div class="net-label">💰 Total Personal Wealth (Cash + Bank)</div>
        <div class="net-value" style="color:{clr3};">{format_inr(net_total)}</div>
        <div style="color:#94a3b8;font-size:13px;margin-top:8px;">
            This is what you ACTUALLY have after paying Swiggy and giving to home.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # ── Today's Summary ───────────────────────────────────────────────────────
    st.markdown('<div class="section-title">📅 Today\'s Shift Summary</div>', unsafe_allow_html=True)
    today_rows = db.get_daily_summary_today(uid)

    if today_rows:
        t_inc = sum(r["total"] for r in today_rows if r["type"] == "income")
        t_exp = sum(r["total"] for r in today_rows if r["type"] == "expense")
        t_ord = sum(r["orders"] for r in today_rows)
        t_hrs = sum(r["hours"]  for r in today_rows)

        d1, d2, d3, d4 = st.columns(4)
        d1.metric("💚 Earned Today",  format_inr(t_inc))
        d2.metric("🔴 Spent Today",   format_inr(t_exp))
        d3.metric("💰 Net Profit Today", format_inr(t_inc - t_exp))
        d4.metric("📦 Orders Today",  int(t_ord))
    else:
        st.info("No work recorded today yet.")
