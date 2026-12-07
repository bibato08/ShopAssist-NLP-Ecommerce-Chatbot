import sqlite3

DATABASE = "database/shopassist.db"

conn = sqlite3.connect(DATABASE)

cursor = conn.cursor()

# Check whether demo user already exists
cursor.execute("""
    SELECT user_id
    FROM users
    WHERE email = ?
""", ("demo@shopassist.com",))

existing_user = cursor.fetchone()

if existing_user:

    print("Demo user already exists.")
    print("User ID:", existing_user[0])

else:

    cursor.execute("""
        INSERT INTO users (
            name,
            email,
            password,
            phone
        )
        VALUES (?, ?, ?, ?)
    """, (
        "Demo User",
        "demo@shopassist.com",
        "demo123",
        "9876543210"
    ))

    conn.commit()

    user_id = cursor.lastrowid

    print("Demo user created successfully!")
    print("User ID:", user_id)

conn.close()