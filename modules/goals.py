import streamlit as st
from datetime import date
import database as db
from utils import format_inr


ICONS = ["🎯","🏍️","🏠","📱","🚑","💍","🎓","✈️","💰","🛒"]


def show(uid):
    st.markdown('<div class="section-title">🎯 Savings Goals</div>', unsafe_allow_html=True)

    goals_df = db.get_goals(uid)

    # ── Display Goals ─────────────────────────────────────────────────────────
    if goals_df.empty:
        st.info("No savings goals yet. Add one below!")
    else:
        for _, row in goals_df.iterrows():
            target = float(row["target_amount"])
            saved  = float(row["saved_amount"])
            pct    = min(saved / target * 100, 100) if target > 0 else 0
            remain = max(target - saved, 0)
            bar_w  = f"{pct:.1f}%"
            clr    = "#22c55e" if pct >= 100 else "#f97316"

            st.markdown(f"""
            <div class="flow-card" style="margin-bottom:20px; border-left: 8px solid {clr} !important;">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <div style="font-size:18px;font-weight:800;color:#0f172a;">
                        {row['icon']} {row['title']}
                    </div>
                    <div style="font-size:14px;color:#64748b;font-weight:700;">
                        {'✅ REACHED!' if pct>=100 else f'NEED: {format_inr(remain)}'}
                    </div>
                </div>
                <div style="display:flex;justify-content:space-between;font-size:14px;color:#475569;margin:15px 0 5px;">
                    <span>Saved: <b style="color:{clr};">{format_inr(saved)}</b></span>
                    <span>Target: <b style="color:#0f172a;">{format_inr(target)}</b></span>
                    <span><b style="color:{clr};">{pct:.1f}%</b></span>
                </div>
                <div class="goal-bar-wrap">
                    <div class="goal-bar-fill" style="width:{bar_w};"></div>
                </div>
                {'<div style="color:#16a34a;font-size:14px;text-align:center;font-weight:700;">🎉 Amazing! You hit your goal!</div>' if pct>=100 else ''}
            </div>
            """, unsafe_allow_html=True)

            # Update saved amount + delete
            gu1, gu2 = st.columns([3, 1])
            with gu1:
                new_saved = st.number_input(
                    f"Update saved amount for '{row['title']}'",
                    value=saved, min_value=0.0, step=100.0,
                    key=f"upd_{row['id']}"
                )
                if st.button(f"💾 Update", key=f"save_{row['id']}"):
                    db.update_goal_saved(row["id"], uid, new_saved)
                    st.success("Updated!"); st.rerun()
            with gu2:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("🗑️ Delete", key=f"del_{row['id']}"):
                    db.delete_goal(row["id"], uid)
                    st.rerun()

        st.markdown("---")

    # ── Add New Goal ──────────────────────────────────────────────────────────
    st.markdown('<div class="section-title">➕ Add New Savings Goal</div>', unsafe_allow_html=True)
    with st.form("goal_form", clear_on_submit=True):
        g1, g2 = st.columns(2)
        with g1:
            title  = st.text_input("🏷️ Goal Name", placeholder="e.g. New Bike, Emergency Fund")
            target = st.number_input("🎯 Target Amount (₹)", min_value=0.0, step=500.0)
        with g2:
            saved_init = st.number_input("💰 Already Saved (₹)", min_value=0.0, step=100.0)
            deadline   = st.date_input("📅 Deadline (optional)", value=None)
            icon       = st.selectbox("🎨 Icon", ICONS)

        if st.form_submit_button("✅ Add Goal", use_container_width=True):
            if title and target > 0:
                db.add_goal(uid, title.strip(), target, saved_init,
                            deadline if deadline else None, icon)
                st.success(f"Goal '{title}' added!"); st.rerun()
            else:
                st.warning("Please enter a goal name and target amount.")
