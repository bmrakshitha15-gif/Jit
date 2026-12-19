from auth import (
    create_users_table,
    get_auth_connection,
    hash_password
)

create_users_table()

username = input("Enter admin username: ").strip()
email = input("Enter admin email: ").strip()
password = input("Enter admin password: ")

if not username or not email or len(password) < 8:
    print("Enter valid details. Password must be at least 8 characters.")
else:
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
        print("Admin account created successfully!")

    except Exception as e:
        print("Error:", e)

    finally:
        conn.close()