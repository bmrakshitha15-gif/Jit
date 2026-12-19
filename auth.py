
import streamlit as st
import sqlite3
import hashlib
import secrets
import hmac
import re

DB_NAME = "lost_found.db"


# ---------------------------------
# 1. DATABASE CONNECTION
# ---------------------------------

def get_auth_connection():
    return sqlite3.connect(DB_NAME)


# ---------------------------------
# 2. CREATE USERS TABLE
# ---------------------------------

def create_users_table():

    conn = get_auth_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE COLLATE NOCASE,
            email TEXT UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Add role column to existing database
    cursor.execute("PRAGMA table_info(users)")
    columns = [column[1] for column in cursor.fetchall()]

    if "role" not in columns:
        cursor.execute("""
            ALTER TABLE users
            ADD COLUMN role TEXT NOT NULL DEFAULT 'student'
        """)

    conn.commit()
    conn.close()


# ---------------------------------
# 3. PASSWORD HASHING
# ---------------------------------

def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_bytes(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        310000
    )

    return hashed.hex(), salt.hex()


# ---------------------------------
# 4. STUDENT REGISTRATION
# ---------------------------------

def register_user(username, email, password):

    username = username.strip()
    email = email.strip().lower()

    password_hash, salt = hash_password(password)

    conn = get_auth_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO users
            (username, email, password_hash, salt, role)
            VALUES (?, ?, ?, ?, 'student')
        """, (username, email, password_hash, salt))

        user_id = cursor.lastrowid
        conn.commit()

        return True, "Registration successful!", user_id

    except sqlite3.IntegrityError:
        return False, "Username or email already exists.", None

    finally:
        conn.close()


# ---------------------------------
# 5. CREATE ADMIN ACCOUNT
# ---------------------------------

def create_admin_user(username, email, password):

    username = username.strip()
    email = email.strip().lower()

    password_hash, salt = hash_password(password)

    conn = get_auth_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO users
            (username, email, password_hash, salt, role)
            VALUES (?, ?, ?, ?, 'admin')
        """, (username, email, password_hash, salt))

        conn.commit()

        return True, "Admin account created successfully!"

    except sqlite3.IntegrityError:
        return False, "Username or email already exists."

    finally:
        conn.close()


# ---------------------------------
# 6. LOGIN FUNCTION
# ---------------------------------

def login_user(username, password):

    conn = get_auth_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT id, username, password_hash, salt, role
            FROM users
            WHERE username = ?
        """, (username.strip(),))

        user = cursor.fetchone()

    finally:
        conn.close()

    if user is None:
        return None

    user_id, stored_username, stored_hash, salt_hex, role = user

    salt = bytes.fromhex(salt_hex)

    calculated_hash, _ = hash_password(password, salt)

    if hmac.compare_digest(calculated_hash, stored_hash):

        return {
            "id": user_id,
            "username": stored_username,
            "role": role
        }

    return None


# ---------------------------------
# 7. LOGIN AND REGISTRATION PAGE
# ---------------------------------

def render_auth_ui():

    st.title("🎓 Smart Lost and Found Portal")

    st.subheader("Welcome!")

    login_tab, register_tab = st.tabs(
        ["Login", "Register"]
    )

    # LOGIN SECTION
    with login_tab:

        st.subheader("Student / Admin Login")

        with st.form("login_form"):

            username = st.text_input("Username")

            password = st.text_input(
                "Password",
                type="password"
            )

            submit = st.form_submit_button("Login")

            if submit:

                user = login_user(username, password)

                if user:

                    st.session_state["authenticated"] = True
                    st.session_state["user"] = user

                    st.success(
                        f"Welcome, {user['username']}!"
                    )

                    st.rerun()

                else:
                    st.error("Invalid username or password.")

    # REGISTRATION SECTION
    with register_tab:

        st.subheader("Create Student Account")

        with st.form("register_form"):

            username = st.text_input("Create Username")

            email = st.text_input("Email Address")

            password = st.text_input(
                "Create Password",
                type="password"
            )

            confirm = st.text_input(
                "Confirm Password",
                type="password"
            )

            submit = st.form_submit_button("Register")

            if submit:

                if not username.strip() or not email.strip():
                    st.error("Please enter username and email.")

                elif len(username.strip()) < 3:
                    st.error("Username must have at least 3 characters.")

                elif not re.fullmatch(
                    r"[^@\s]+@[^@\s]+\.[^@\s]+",
                    email.strip()
                ):
                    st.error("Please enter a valid email.")

                elif len(password) < 8:
                    st.error("Password must have at least 8 characters.")

                elif password != confirm:
                    st.error("Passwords do not match.")

                else:

                    success, message, user_id = register_user(
                        username,
                        email,
                        password
                    )

                    if success:
                        st.success(message)
                        st.info("Please login with your new account.")

                    else:
                        st.error(message)


# ---------------------------------
# 8. LOGIN PROTECTION
# ---------------------------------

def require_login():

    if not st.session_state.get("authenticated", False):
        st.warning("Please login first.")
        st.stop()


# ---------------------------------
# 9. ADMIN PROTECTION
# ---------------------------------

def require_admin():

    require_login()

    user = st.session_state.get("user", {})

    if user.get("role") != "admin":

        st.error(
            "Access denied! Admin permission required."
        )

        st.stop()


# ---------------------------------
# 10. LOGOUT FUNCTION
# ---------------------------------

def logout_user():

    st.session_state.pop("authenticated", None)
    st.session_state.pop("user", None)

    st.rerun()
def require_admin():

    if not st.session_state.get("authenticated", False):
        st.error("Please login first.")
        st.stop()

    user = st.session_state.get("user", {})

    if user.get("role") != "admin":
        st.error("Access denied! Admins only.")
        st.stop()