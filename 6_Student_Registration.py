
import streamlit as st
import re

from database import register_user

st.set_page_config(
    page_title="Student Registration",
    page_icon="🎓",
    layout="centered"
)

st.title("🎓 Student Registration")
st.write("Create your account to access the Lost and Found Portal.")

st.divider()

with st.form("registration_form"):

    full_name = st.text_input("Full Name")

    username = st.text_input("Username")

    email = st.text_input("Email Address")

    password = st.text_input(
        "Password",
        type="password"
    )

    confirm_password = st.text_input(
        "Confirm Password",
        type="password"
    )

    submit = st.form_submit_button(
        "Register",
        use_container_width=True
    )

    if submit:

        if not all([
            full_name.strip(),
            username.strip(),
            email.strip(),
            password,
            confirm_password
        ]):

            st.error("Please fill all the fields.")

        elif not re.fullmatch(
            r"[A-Za-z0-9_]{3,20}",
            username.strip()
        ):

            st.error(
                "Username must be 3-20 characters "
                "and contain only letters, numbers or underscores."
            )

        elif not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            email.strip()
        ):

            st.error("Please enter a valid email address.")

        elif len(password) < 8:

            st.error(
                "Password must contain at least 8 characters."
            )

        elif password != confirm_password:

            st.error("Passwords do not match.")

        else:

            success, message = register_user(
                username,
                email,
                password
            )

            if success:

                st.success(
                    "Registration successful! You can now log in."
                )

            else:

                st.error(message)

st.divider()

st.caption("Smart Lost and Found College Portal")
