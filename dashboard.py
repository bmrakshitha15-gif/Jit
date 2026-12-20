

import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path

from auth import require_login, logout_user

# Check student login
require_login()

# Get logged-in user
user = st.session_state.get("user", {})
username = user.get("username", "Student")

# --------------------------------
# PAGE TITLE
# --------------------------------

st.title("🎓 Smart Lost & Found Portal")
st.subheader(f"Welcome, {username}! 👋")

st.write(
    "Manage lost and found items easily "
    "using our college portal."
)

# --------------------------------
# LOGOUT
# --------------------------------

if st.sidebar.button("Logout"):
    logout_user()

st.sidebar.title("Student Dashboard")
st.sidebar.write(f"Logged in as: {username}")

# --------------------------------
# DATABASE CONNECTION
# --------------------------------

DB_NAME = Path(__file__).resolve().parent / "lost_found.db"

try:
    conn = sqlite3.connect(str(DB_NAME))
    items = pd.read_sql_query(
        "SELECT * FROM items",
        conn
    )
    conn.close()

except Exception as e:
    st.error("Unable to load item information.")
    st.code(str(e))
    st.stop()

# --------------------------------
# DASHBOARD STATISTICS
# --------------------------------

if items.empty:
    lost_count = 0
    found_count = 0
    active_count = 0
    matched_count = 0

else:
    item_types = (
        items["item_type"].astype(str).str.lower().str.strip()
        if "item_type" in items.columns
        else pd.Series(dtype=str)
    )

    statuses = (
        items["status"].astype(str).str.lower().str.strip()
        if "status" in items.columns
        else pd.Series(dtype=str)
    )

    lost_count = int((item_types == "lost").sum())
    found_count = int((item_types == "found").sum())
    active_count = int((statuses == "active").sum())
    matched_count = int((statuses == "matched").sum())

# --------------------------------
# DISPLAY STATISTICS
# --------------------------------

st.markdown("### 📊 Portal Overview")

col1, col2 = st.columns(2)

with col1:
    st.metric("Total Lost Items", lost_count)

with col2:
    st.metric("Total Found Items", found_count)

col3, col4 = st.columns(2)

with col3:
    st.metric("Active Items", active_count)

with col4:
    st.metric("Matched Items", matched_count)

st.divider()

# --------------------------------
# RECENTLY REPORTED ITEMS
# --------------------------------

st.markdown("### 🕒 Recently Reported Items")

if items.empty:
    st.info("No items have been reported yet.")

else:
    recent = items.copy()

    if "id" in recent.columns:
        recent = recent.sort_values(
            by="id",
            ascending=False
        )

    display_columns = [
        column for column in [
            "item_name",
            "item_type",
            "category",
            "location",
            "date",
            "status"
        ]
        if column in recent.columns
    ]

    st.dataframe(
        recent[display_columns].head(10),
        use_container_width=True,
        hide_index=True
    )

# --------------------------------
# INFORMATION
# --------------------------------

st.divider()

st.markdown("### 🔍 Portal Features")

st.write("""
- Report Lost Items
- Report Found Items
- Search Reported Items
- AI-Based Image Matching
- View Item Information
- Contact the person who reported an item
""")

st.success(
    "Use the sidebar to navigate through the portal."
)

st.caption(
    "Smart Lost & Found College Portal "
    " | AI-Based Image Matching"
)
