import streamlit as st
from auth import require_admin
require_admin()
import pandas as pd
import sqlite3

from database import (
    create_table,
    get_all_items,
    delete_item,
    mark_returned
)

from auth import require_admin, logout_user

# ---------------------------------
# 1. PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="Admin Panel",
    page_icon="🛡️",
    layout="wide"
)

# ---------------------------------
# 2. ADMIN AUTHENTICATION
# ---------------------------------

require_admin()

create_table()

user = st.session_state.get("user", {})

# ---------------------------------
# 3. SIDEBAR
# ---------------------------------

st.sidebar.title("🛡️ Admin Dashboard")

st.sidebar.success(
    f"Welcome, {user.get('username', 'Admin')}"
)

if st.sidebar.button("Logout", use_container_width=True):
    logout_user()

st.sidebar.divider()

st.sidebar.info("Administrator Access")

# ---------------------------------
# 4. MAIN TITLE
# ---------------------------------

st.title("🛡️ Admin Panel")

st.write(
    "Manage students, lost items and found items "
    "from one place."
)

st.divider()

# ---------------------------------
# 5. FETCH DATABASE RECORDS
# ---------------------------------

items = get_all_items()

# ---------------------------------
# 6. DASHBOARD STATISTICS
# ---------------------------------

lost_items = [
    item for item in items
    if item[8] == "Lost" and item[9] == "Active"
]

found_items = [
    item for item in items
    if item[8] == "Found" and item[9] == "Active"
]

returned_items = [
    item for item in items
    if item[9] == "Returned"
]

total_items = len(items)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Reports", total_items)

col2.metric("Lost Items", len(lost_items))

col3.metric("Found Items", len(found_items))

col4.metric("Returned Items", len(returned_items))

st.divider()

# ---------------------------------
# 7. ADMIN TABS
# ---------------------------------

tab1, tab2, tab3 = st.tabs([
    "📋 All Reports",
    "🔍 Manage Items",
    "👨‍🎓 Students"
])

# ---------------------------------
# TAB 1: ALL REPORTS
# ---------------------------------

with tab1:

    st.subheader("All Lost and Found Reports")

    if not items:

        st.info("No reports available.")

    else:

        for item in items:

            with st.container(border=True):

                col1, col2 = st.columns([1, 2])

                with col1:

                    if item[7]:
                        try:
                            st.image(
                                item[7],
                                width=220
                            )
                        except Exception:
                            st.warning("Image unavailable")

                with col2:

                    st.subheader(item[1])

                    st.write("Report ID:", item[0])
                    st.write("Category:", item[2])
                    st.write("Description:", item[3])
                    st.write("Location:", item[4])
                    st.write("Date:", item[5])
                    st.write("Contact:", item[6])
                    st.write("Type:", item[8])

                    if item[9] == "Returned":
                        st.success("Status: Returned")
                    else:
                        st.warning("Status: Active")

# ---------------------------------
# TAB 2: MANAGE ITEMS
# ---------------------------------

with tab2:

    st.subheader("Manage Lost and Found Items")

    search = st.text_input(
        "Search item by name"
    )

    filter_type = st.selectbox(
        "Filter by item type",
        ["All", "Lost", "Found"]
    )

    filtered_items = items

    if search:
        filtered_items = [
            item for item in filtered_items
            if search.lower() in item[1].lower()
        ]

    if filter_type != "All":
        filtered_items = [
            item for item in filtered_items
            if item[8] == filter_type
        ]

    if not filtered_items:

        st.info("No matching items found.")

    else:

        for item in filtered_items:

            with st.container(border=True):

                st.subheader(item[1])

                st.write("Report ID:", item[0])
                st.write("Type:", item[8])
                st.write("Location:", item[4])
                st.write("Contact:", item[6])
                st.write("Status:", item[9])

                col1, col2 = st.columns(2)

                with col1:

                    if item[9] == "Active":

                        if st.button(
                            "✅ Mark as Returned",
                            key=f"return_{item[0]}",
                            use_container_width=True
                        ):

                            mark_returned(item[0])

                            st.success(
                                "Item marked as returned!"
                            )

                            st.rerun()

                with col2:

                    if st.button(
                        "🗑️ Delete Report",
                        key=f"delete_{item[0]}",
                        use_container_width=True
                    ):

                        st.session_state[
                            "confirm_delete"
                        ] = item[0]

                if st.session_state.get(
                    "confirm_delete"
                ) == item[0]:

                    st.warning(
                        "Are you sure you want to delete this report?"
                    )

                    yes, no = st.columns(2)

                    with yes:

                        if st.button(
                            "Yes, Delete",
                            key=f"yes_{item[0]}"
                        ):

                            delete_item(item[0])

                            st.session_state.pop(
                                "confirm_delete",
                                None
                            )

                            st.success("Report deleted!")

                            st.rerun()

                    with no:

                        if st.button(
                            "Cancel",
                            key=f"no_{item[0]}"
                        ):

                            st.session_state.pop(
                                "confirm_delete",
                                None
                            )

                            st.rerun()

# ---------------------------------
# TAB 3: REGISTERED STUDENTS
# ---------------------------------

with tab3:

    st.subheader("Registered Users")

    try:

        conn = sqlite3.connect("lost_found.db")

        users = pd.read_sql_query("""
            SELECT
                id,
                username,
                email,
                role,
                created_at
            FROM users
            ORDER BY id DESC
        """, conn)

        conn.close()

        if users.empty:

            st.info("No registered users available.")

        else:

            st.metric(
                "Total Registered Users",
                len(users)
            )

            st.dataframe(
                users,
                use_container_width=True,
                hide_index=True
            )

    except Exception as e:

        st.error(
            f"Unable to load registered users: {e}"
        )

# ---------------------------------
# 8. FOOTER
# ---------------------------------

st.divider()

st.caption(
    "Smart Lost and Found College Portal | "
    "Administrator Dashboard"
)
