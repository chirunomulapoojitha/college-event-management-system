import sqlite3

conn = sqlite3.connect("events.db")

cursor = conn.cursor()

# USERS TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT,
email TEXT,
password TEXT
)
""")

# EVENTS TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS events(
id INTEGER PRIMARY KEY AUTOINCREMENT,
title TEXT,
description TEXT
)
""")

# REGISTRATIONS TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS registrations(
id INTEGER PRIMARY KEY AUTOINCREMENT,
event_id INTEGER,
user_email TEXT
)
""")

conn.commit()
conn.close()

print("Database Created Successfully")