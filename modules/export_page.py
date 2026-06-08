import streamlit as st
import pandas as pd
from datetime import date
import io
import database as db
from utils import format_inr, CATEGORY_LABELS


def show(uid):
    st.markdown('<div class="section-title">📤 Export Reports</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("📅 From", value=date.today().replace(day=1))
    with col2:
        end_date = st.date_input("📅 To", value=date.today())

    df = db.get_transactions_df(uid, start_date, end_date)

    if df.empty:
        st.warning("No transactions found for the selected period.")
        return

    # Build a clean export dataframe
    export_df = df[["date","type","category","amount","payment_mode",
                     "upi_app","expense_category","description"]].copy()
    export_df["category"]     = export_df["category"].map(CATEGORY_LABELS)
    export_df["type"]         = export_df["type"].str.capitalize()
    export_df["payment_mode"] = export_df["payment_mode"].str.upper()
    export_df.columns = ["Date","Type","Category","Amount (₹)","Payment Mode",
                          "UPI App","Expense Sub-Category","Description"]

    # Summary stats (Explicitly exclude transfers for true profit/loss)
    total_inc = df[df["type"]=="income"]["amount"].sum()
    total_exp = df[df["type"]=="expense"]["amount"].sum()
    net       = total_inc - total_exp

    st.markdown("---")
    m1,m2,m3,m4 = st.columns(4)
    m1.metric("📥 True Income",  format_inr(total_inc))
    m2.metric("📤 True Expense", format_inr(total_exp))
    m3.metric("💰 Net Profit",   format_inr(net))
    m4.metric("🔢 Total Records", len(df))
    st.markdown("---")

    st.dataframe(export_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    ec1, ec2 = st.columns(2)

    # ── CSV Export ────────────────────────────────────────────────────────────
    with ec1:
        st.markdown("### 📊 Export as CSV")
        st.markdown("Download all transactions as a spreadsheet.")
        csv_data = export_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download CSV",
            data=csv_data,
            file_name=f"swiggy_finance_{start_date}_to_{end_date}.csv",
            mime="text/csv",
            use_container_width=True,
        )

    # ── PDF Export ────────────────────────────────────────────────────────────
    with ec2:
        st.markdown("### 📄 Export as PDF")
        st.markdown("Download a formatted monthly report PDF.")
        if st.button("📄 Generate & Download PDF", use_container_width=True):
            pdf_bytes = generate_pdf(export_df, start_date, end_date,
                                     total_inc, total_exp, net,
                                     "Main User")
            st.download_button(
                label="⬇️ Download PDF Report",
                data=pdf_bytes,
                file_name=f"swiggy_report_{start_date}_to_{end_date}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

    # ── Excel Export ──────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 📗 Export as Excel")
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        export_df.to_excel(writer, index=False, sheet_name="Transactions")
        # Summary sheet
        summary_data = {
            "Category": list(CATEGORY_LABELS.values()),
            "Total (₹)": [
                float(df[df["category"]==k]["amount"].sum())
                for k in CATEGORY_LABELS.keys()
            ],
        }
        pd.DataFrame(summary_data).to_excel(writer, index=False, sheet_name="Summary")
    buffer.seek(0)
    st.download_button(
        label="⬇️ Download Excel (.xlsx)",
        data=buffer.getvalue(),
        file_name=f"swiggy_finance_{start_date}_to_{end_date}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )


def generate_pdf(df, start_date, end_date, total_inc, total_exp, net, user_name):
    from fpdf import FPDF

    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Header
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(249, 115, 22)
    pdf.cell(0, 12, "Swiggy Delivery Finance Report", ln=True, align="C")

    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 7, f"Partner: {user_name}   |   Period: {start_date} to {end_date}", ln=True, align="C")
    pdf.ln(4)

    # Summary box
    pdf.set_fill_color(15, 23, 42)
    pdf.set_draw_color(249, 115, 22)
    pdf.set_line_width(0.5)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(34, 197, 94)
    pdf.cell(63, 10, f"Income: Rs {total_inc:,.2f}", border=1, fill=True, align="C")
    pdf.set_text_color(239, 68, 68)
    pdf.cell(63, 10, f"Expense: Rs {total_exp:,.2f}", border=1, fill=True, align="C")
    clr = (34,197,94) if net >= 0 else (239,68,68)
    pdf.set_text_color(*clr)
    pdf.cell(64, 10, f"Net Profit: Rs {net:,.2f}", border=1, fill=True, align="C", ln=True)
    pdf.ln(5)

    # Table header
    cols    = ["Date", "Type", "Category", "Amount (Rs)", "Payment", "Description"]
    widths  = [25, 18, 38, 28, 22, 59]
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(249, 115, 22)
    pdf.set_text_color(255, 255, 255)
    for col, w in zip(cols, widths):
        pdf.cell(w, 8, col, border=1, fill=True, align="C")
    pdf.ln()

    # Table rows
    pdf.set_font("Helvetica", "", 8)
    for _, row in df.iterrows():
        pdf.set_text_color(30, 30, 30)
        pdf.set_fill_color(245, 245, 245) if row["Type"] == "Income" else pdf.set_fill_color(255, 240, 240)
        amt = str(row["Amount (₹)"])
        desc = str(row["Description"] or "")[:35]
        values = [
            str(row["Date"]), row["Type"], str(row["Category"])[:18],
            amt, str(row["Payment Mode"]), desc,
        ]
        for val, w in zip(values, widths):
            pdf.cell(w, 7, val, border=1, fill=True)
        pdf.ln()

    pdf.ln(6)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 6, "Generated by Swiggy Delivery Finance Dashboard", align="C")

    return bytes(pdf.output())
