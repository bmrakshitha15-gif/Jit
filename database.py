
import sqlite3
import hashlib
import secrets


DB_NAME = "lost_found.db"


# Database connection
def get_connection():
    return sqlite3.connect(DB_NAME)


# Create items table
def create_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            category TEXT,
            description TEXT,
            location TEXT,
            date TEXT,
            contact TEXT,
            image_path TEXT,
            item_type TEXT,
            status TEXT DEFAULT 'Active',
            image_hash TEXT
        )
    """)

    conn.commit()
    conn.close()


# Add new lost or found item
def add_item(item_name, category, description, location,
             date, contact, image_path, item_type, image_hash):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO items
        (item_name, category, description, location,
         date, contact, image_path, item_type, status, image_hash)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Active', ?)
    """, (
        item_name, category, description, location,
        date, contact, image_path, item_type, image_hash
    ))

    conn.commit()
    conn.close()


# Get all items
def get_all_items():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM items ORDER BY id DESC")

    data = cursor.fetchall()

    conn.close()

    return data


# Delete item
def delete_item(item_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM items WHERE id = ?",
        (item_id,)
    )

    conn.commit()
    conn.close()


# Mark item as returned
def mark_returned(item_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE items
        SET status = 'Returned'
        WHERE id = ?
    """, (item_id,))

    conn.commit()
    conn.close()


# ==================================
# STUDENT REGISTRATION AND LOGIN
# ==================================

# Create users table
def create_users_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE COLLATE NOCASE,
            email TEXT UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Generate secure password hash
def hash_password(password, salt):

    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        600000
    ).hex()


# Register new student
def register_user(username, email, password):

    username = username.strip()
    email = email.strip()

    salt = secrets.token_hex(16)

    password_hash = hash_password(password, salt)

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute("""
            INSERT INTO users
            (username, email, password_hash, salt)
            VALUES (?, ?, ?, ?)
        """, (username, email, password_hash, salt))

        conn.commit()

        return True, "Registration successful!"

    except sqlite3.IntegrityError:

        return False, "Username or email already exists."

    finally:

        conn.close()


# Verify student login
def verify_user(username, password):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT password_hash, salt
        FROM users
        WHERE username = ?
    """, (username.strip(),))

    user = cursor.fetchone()

    conn.close()

    if user is None:
        return False

    stored_hash, salt = user

    entered_hash = hash_password(password, salt)

    return secrets.compare_digest(
        stored_hash,
        entered_hash
    )
