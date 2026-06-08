import streamlit as st
import pandas as pd
from datetime import date, timedelta
import database as db
from utils import format_inr, CATEGORY_LABELS


def show(uid):
    st.markdown('<div class="section-title">📋 Transaction History</div>', unsafe_allow_html=True)

    # ── Filters ──────────────────────────────────────────────────────────────
    with st.expander("🔍 Filters", expanded=True):
        f1, f2, f3, f4 = st.columns(4)
        with f1:
            period = st.selectbox("Period", ["All Time","Today","This Week","This Month","Custom"])
        with f2:
            txn_type = st.selectbox("Type", ["All","Income","Expense"])
        with f3:
            cat_opts = ["All"] + list(CATEGORY_LABELS.values())
            cat_sel  = st.selectbox("Category", cat_opts)
        with f4:
            if period == "Custom":
                start_d = st.date_input("From", value=date.today() - timedelta(days=30))
                end_d   = st.date_input("To",   value=date.today())
            else:
                start_d = end_d = None

    # Resolve period
    today = date.today()
    if period == "Today":
        start_d, end_d = today, today
    elif period == "This Week":
        start_d = today - timedelta(days=today.weekday()); end_d = today
    elif period == "This Month":
        start_d = today.replace(day=1); end_d = today

    # Category reverse map
    cat_rev = {v: k for k, v in CATEGORY_LABELS.items()}
    cat_filter = cat_rev.get(cat_sel) if cat_sel != "All" else None
    type_filter = txn_type.lower() if txn_type != "All" else None

    df = db.get_transactions_df(uid, start_d, end_d, type_filter, cat_filter)

    if df.empty:
        st.info("No transactions found for selected filters.")
        return

    # ── Summary Row ───────────────────────────────────────────────────────────
    total_in  = df[df["type"]=="income"]["amount"].sum()
    total_out = df[df["type"]=="expense"]["amount"].sum()
    net       = total_in - total_out
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("📥 Total Income",  format_inr(total_in))
    c2.metric("📤 Total Expense", format_inr(total_out))
    c3.metric("💰 Net",           format_inr(net))
    c4.metric("🔢 Transactions",  len(df))
    st.markdown("---")

    # ── Table ─────────────────────────────────────────────────────────────────
    display_df = df.copy()
    display_df["category"] = display_df["category"].map(CATEGORY_LABELS)
    display_df["type"]     = display_df["type"].str.capitalize()
    display_df["payment_mode"] = display_df["payment_mode"].str.upper()
    display_df["amount"]   = display_df["amount"].apply(format_inr)
    
    # Selection of columns
    cols = ["date", "type", "category", "amount", "payment_mode", "description"]
    display_df = display_df[cols]
    display_df.columns = ["Date", "Type", "Category", "Amount", "Mode", "Description"]

    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # ── Edit / Delete ─────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown('<div class="section-title">✏️ Edit / Delete a Transaction</div>', unsafe_allow_html=True)

    txn_ids = df["id"].tolist()
    sel_id  = st.selectbox("Select Transaction ID to edit/delete", txn_ids,
                           format_func=lambda i: f"ID {i} | {df[df['id']==i]['date'].values[0]} | "
                                                  f"{CATEGORY_LABELS.get(df[df['id']==i]['category'].values[0],'')} | "
                                                  f"₹{float(df[df['id']==i]['amount'].values[0]):,.2f}")

    row = df[df["id"] == sel_id].iloc[0]

    col_e, col_d = st.columns([3,1])
    with col_e:
        with st.expander("✏️ Edit this transaction"):
            with st.form("edit_form"):
                e1,e2 = st.columns(2)
                with e1:
                    new_date   = st.date_input("Date", value=pd.to_datetime(row["date"]).date())
                    new_amount = st.number_input("Amount (₹)", value=float(row["amount"]), min_value=0.0, step=10.0)
                with e2:
                    new_type = st.selectbox("Type", ["income","expense"],
                                            index=0 if row["type"]=="income" else 1)
                    new_cat  = st.selectbox("Category", list(CATEGORY_LABELS.keys()),
                                            index=list(CATEGORY_LABELS.keys()).index(row["category"]),
                                            format_func=lambda x: CATEGORY_LABELS[x])
                new_pay  = st.selectbox("Payment Mode", ["cash","upi","bank"],
                                        index=["cash","upi","bank"].index(row["payment_mode"] or "cash"))
                new_desc = st.text_area("Description", value=row["description"] or "")
                if st.form_submit_button("💾 Save Changes", use_container_width=True):
                    db.update_transaction(sel_id, uid, {
                        "date": new_date, "type": new_type, "category": new_cat,
                        "amount": new_amount, "payment_mode": new_pay, "description": new_desc,
                    })
                    st.success("Transaction updated!"); st.rerun()

    with col_d:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🗑️ Delete", use_container_width=True):
            db.delete_transaction(sel_id, uid)
            st.success("Deleted!"); st.rerun()
