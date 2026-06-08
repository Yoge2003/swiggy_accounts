import streamlit as st
from datetime import date
import database as db


def show(uid):
    st.markdown('<div class="section-title">➕ Add Transaction</div>', unsafe_allow_html=True)

    # We now have 3 tabs: Income (Profit), Expense (Loss), and Transfer (Cash Swaps)
    tab_income, tab_expense, tab_transfer = st.tabs(["💚 Add Income (Profit)", "🔴 Add Expense (Loss)", "🔄 Record Transfer (Cash Swap)"])

    # ══════════════════════════════════════════════
    # INCOME TAB
    # ══════════════════════════════════════════════
    with tab_income:
        st.info("Record money you earned from Swiggy here. This counts as your profit.")
        with st.form("income_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                txn_date = st.date_input("📅 Date", value=date.today())
                amount   = st.number_input("💰 Amount (₹)", min_value=0.0, step=10.0)
            with col2:
                pay_mode = st.selectbox("💳 Payment Mode", ["bank", "cash", "upi"],
                                        format_func=lambda x: {"bank":"Bank Transfer","cash":"Cash","upi":"UPI"}[x])
                desc = st.text_area("📝 Notes (optional)")
            
            submitted = st.form_submit_button("✅ Add Swiggy Earnings", use_container_width=True)
            if submitted and amount > 0:
                db.add_transaction(uid, {
                    "date": txn_date, "type": "income",
                    "category": "swiggy_earnings", "amount": amount,
                    "payment_mode": pay_mode, "description": desc,
                })
                st.success(f"✅ Swiggy Earnings of ₹{amount:.2f} added!")
            elif submitted and amount <= 0:
                st.warning("Please enter an amount greater than 0.")

    # ══════════════════════════════════════════════
    # EXPENSE TAB
    # ══════════════════════════════════════════════
    with tab_expense:
        st.info("Record money you spent on work or personal needs. This counts as your loss.")
        exp_type = st.radio("Expense Type", ["⛽ Petrol", "🏠 Home Cash", "📲 Home UPI", "🧾 Other"], horizontal=True)
        st.markdown("---")

        with st.form("expense_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                txn_date = st.date_input("📅 Date", value=date.today(), key="exp_date")
                amount   = st.number_input("💰 Amount (₹)", min_value=0.0, step=10.0, key="exp_amt")

            if exp_type == "⛽ Petrol":
                with col2:
                    pay_mode = st.selectbox("💳 Payment Mode", ["cash","upi","bank"],
                                            format_func=lambda x: {"cash":"Cash","upi":"UPI","bank":"Bank"}[x], key="p_pay")
                    desc = st.text_area("📝 Notes (optional)")
                submitted = st.form_submit_button("✅ Add Petrol Expense", use_container_width=True)
                if submitted and amount > 0:
                    db.add_transaction(uid, {
                        "date": txn_date, "type": "expense", "category": "petrol",
                        "amount": amount, "payment_mode": pay_mode, "description": desc,
                    })
                    st.success(f"✅ Petrol expense of ₹{amount:.2f} added!")

            elif exp_type == "🏠 Home Cash":
                with col2:
                    desc = st.text_area("📝 Description")
                submitted = st.form_submit_button("✅ Add Home Cash Transfer", use_container_width=True)
                if submitted and amount > 0:
                    db.add_transaction(uid, {
                        "date": txn_date, "type": "expense", "category": "home_cash",
                        "amount": amount, "payment_mode": "cash", "description": desc,
                    })
                    st.success(f"✅ Home Cash of ₹{amount:.2f} recorded!")

            elif exp_type == "📲 Home UPI":
                with col2:
                    upi_app = st.selectbox("📲 UPI App", ["Google Pay","PhonePe","Paytm","BHIM","Other"])
                    desc    = st.text_area("📝 Description")
                submitted = st.form_submit_button("✅ Add Home UPI Transfer", use_container_width=True)
                if submitted and amount > 0:
                    db.add_transaction(uid, {
                        "date": txn_date, "type": "expense", "category": "home_upi",
                        "amount": amount, "payment_mode": "upi",
                        "upi_app": upi_app, "description": desc,
                    })
                    st.success(f"✅ Home UPI of ₹{amount:.2f} recorded!")

            else:
                with col2:
                    exp_cat = st.selectbox("🏷️ Category",
                        ["Food","Bike Service","Repair","EMI","Mobile Recharge",
                         "Tea / Snacks","Personal","Clothing","Medicine","Other"])
                    pay_mode = st.selectbox("💳 Payment Mode", ["cash","upi","bank"],
                                            format_func=lambda x: {"cash":"Cash","upi":"UPI","bank":"Bank"}[x], key="o_pay")
                    desc = st.text_area("📝 Description")
                submitted = st.form_submit_button("✅ Add Other Expense", use_container_width=True)
                if submitted and amount > 0:
                    db.add_transaction(uid, {
                        "date": txn_date, "type": "expense", "category": "other",
                        "amount": amount, "payment_mode": pay_mode,
                        "expense_category": exp_cat, "description": desc,
                    })
                    st.success(f"✅ {exp_cat} expense of ₹{amount:.2f} added!")

            if submitted and amount <= 0:
                st.warning("Please enter an amount greater than 0.")

    # ══════════════════════════════════════════════
    # TRANSFER TAB (NEW)
    # ══════════════════════════════════════════════
    with tab_transfer:
        st.success("Record COD collections and Swiggy payments here. These are **NOT** profit or loss.")
        trans_type = st.radio("Transfer Type", ["💵 COD Collected (Cash In Hand)", "🔄 Swiggy Settlement (UPI Paid Out)"], horizontal=True)
        st.markdown("---")

        with st.form("transfer_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                txn_date = st.date_input("📅 Date", value=date.today(), key="tr_date")
                amount   = st.number_input("💰 Amount (₹)", min_value=0.0, step=10.0, key="tr_amt")
            
            if trans_type == "💵 COD Collected (Cash In Hand)":
                with col2:
                    desc = st.text_area("📝 Notes (optional)")
                submitted = st.form_submit_button("✅ Record COD Collected", use_container_width=True)
                if submitted and amount > 0:
                    db.add_transaction(uid, {
                        "date": txn_date, "type": "transfer", "category": "cod_collected",
                        "amount": amount, "payment_mode": "cash", "description": desc,
                    })
                    st.success(f"✅ Recorded COD collection of ₹{amount:.2f}")

            else: # Swiggy Settlement
                with col2:
                    desc = st.text_area("📝 Notes (optional)")
                submitted = st.form_submit_button("✅ Record Swiggy Settlement (UPI)", use_container_width=True)
                if submitted and amount > 0:
                    db.add_transaction(uid, {
                        "date": txn_date, "type": "transfer", "category": "upi_to_swiggy",
                        "amount": amount, "payment_mode": "upi", "description": desc,
                    })
                    st.success(f"✅ Recorded UPI settlement to Swiggy of ₹{amount:.2f}")
            
            if submitted and amount <= 0:
                st.warning("Please enter an amount greater than 0.")
