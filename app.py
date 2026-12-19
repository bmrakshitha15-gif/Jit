import streamlit as st

from database import create_table
from auth import create_users_table

st.set_page_config(
    page_title="Smart Lost and Found",
    page_icon="🔎",
    layout="wide"
)

# Initialize databases
create_table()
create_users_table()

# Show login page if not authenticated
if not st.session_state.get("authenticated", False):

    page = st.Page(
        "auth_page.py",
        title="Login / Register",
        icon="🔐",
        default=True
    )

    navigation = st.navigation([page])

else:

    user = st.session_state.get("user", {})
    role = user.get("role", "student")

    student_pages = [
        st.Page("dashboard.py", title="Dashboard", icon="🏠"),
        st.Page("pages/1_Report_Lost.py", title="Report Lost", icon="📢"),
        st.Page("pages/2_Report_Found.py", title="Report Found", icon="🎁"),
        st.Page("pages/3_Search_Items.py", title="Search Items", icon="🔍"),
        st.Page("pages/4_AI_Matches.py", title="AI Matches", icon="🤖")
    ]

    if role == "admin":

        admin_pages = [
            st.Page(
                "pages/5_Admin_Panel.py",
                title="Admin Panel",
                icon="🛡️"
            )
        ]

        navigation = st.navigation({
            "Student": student_pages,
            "Administration": admin_pages
        })

    else:

        navigation = st.navigation({
            "Student": student_pages
        })

navigation.run()