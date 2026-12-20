import streamlit as st

from auth import create_users_table, render_auth_ui

create_users_table()

if not st.session_state.get("authenticated", False):
    render_auth_ui()
else:
    st.success("You are already logged in!")
